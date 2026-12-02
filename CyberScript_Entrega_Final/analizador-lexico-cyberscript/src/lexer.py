"""
lexer.py — Analizador léxico de CyberScript (implementación manual)
====================================================================
Recorre el código fuente carácter por carácter (autómata finito codificado a
mano) y produce una lista de Token. Las anomalías léxicas NO detienen el
análisis: se reportan al ErrorHandler y el lexer continúa (modo pánico),
de modo que en una sola ejecución se informan todos los errores.

Reglas principales (ver grammar/cyberscript.lex):
  * Coincidencia más larga: '<=' es un solo token, '2.50' es un solo número.
  * Palabras reservadas: se reconoce primero el identificador completo y luego
    se consulta PALABRAS_RESERVADAS ('si' -> SI, 'sitio' -> ID).
"""
from typing import List, Optional

from errors import ErrorHandler, FatalError
from tokens import PALABRAS_RESERVADAS, SIMBOLOS_SIMPLES, Token, TokenType

ESCAPES_VALIDOS = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}
PREFIJOS_INVALIDOS = "@$#"          # @var, $total, #x -> identificador inválido


class Lexer:
    def __init__(self, fuente: str, error_handler: Optional[ErrorHandler] = None):
        self.fuente = fuente
        self.error_handler = error_handler if error_handler is not None else ErrorHandler()
        self.tokens: List[Token] = []
        self.inicio = 0          # índice donde empieza el lexema actual
        self.actual = 0          # índice del siguiente carácter por leer
        self.linea = 1
        self.columna = 1         # columna del siguiente carácter por leer
        self.col_inicio = 1      # columna donde empieza el lexema actual

    # ------------------------------------------------------------------
    # Punto de entrada
    # ------------------------------------------------------------------
    def tokenize(self) -> List[Token]:
        try:
            while not self.is_at_end():
                self.inicio = self.actual
                self.col_inicio = self.columna
                self.scan_token()
        except FatalError:
            pass                 # el ErrorHandler ya registró el error fatal
        self.tokens.append(Token(TokenType.EOF, "", self.linea, self.columna))
        return self.tokens

    def scan_token(self) -> None:
        c = self.advance()

        if c in " \t\r":                       # espacios en blanco
            return
        if c == "\n":                          # salto de línea
            self.nueva_linea()
            return
        if c in SIMBOLOS_SIMPLES:              # ( ) { } [ ] , . ; : + - * %
            self.add_token(SIMBOLOS_SIMPLES[c])
            return

        if c == "/":
            if self.match("/"):                # comentario de una línea //...
                while self.peek() != "\n" and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.DIVISION)
        elif c == "=":
            self.add_token(TokenType.IGUAL if self.match("=") else TokenType.ASIGNACION)
        elif c == "!":
            self.add_token(TokenType.DIFERENTE if self.match("=") else TokenType.NOT)
        elif c == "<":
            self.add_token(TokenType.MENOR_IGUAL if self.match("=") else TokenType.MENOR)
        elif c == ">":
            self.add_token(TokenType.MAYOR_IGUAL if self.match("=") else TokenType.MAYOR)
        elif c == '"':
            self.string()
        elif c.isascii() and c.isdigit():
            self.number()
        elif c.isalpha() or c == "_":          # incluye letras no ASCII para reportarlas
            self.identifier()
        elif c in PREFIJOS_INVALIDOS and self.is_alpha(self.peek()):
            self.invalid_identifier()          # @var  $total  #x
        else:
            self.error_handler.report_unknown_symbol(c, self.linea, self.col_inicio)

    # ------------------------------------------------------------------
    # Lexemas compuestos
    # ------------------------------------------------------------------
    def string(self) -> None:
        """Cadena entre comillas dobles, en una sola línea, con escapes \\n \\t \\" \\\\."""
        valor = []
        while self.peek() != '"':
            if self.is_at_end() or self.peek() == "\n":
                self.error_handler.report_unterminated_string(self.linea, self.col_inicio)
                return                         # se descarta la cadena; el \n se procesa después
            c = self.advance()
            if c == "\\":
                col_escape = self.columna - 1
                sig = self.peek()
                if sig in ESCAPES_VALIDOS:
                    valor.append(ESCAPES_VALIDOS[self.advance()])
                    continue
                if sig not in ("\n", "\0"):
                    self.error_handler.report_invalid_escape("\\" + sig, self.linea, col_escape)
                    valor.append(self.advance())
                continue
            valor.append(c)
        self.advance()                         # comilla de cierre
        self.add_token(TokenType.CADENA, "".join(valor))

    def number(self) -> None:
        """Entero (42) o flotante (2.50). Detecta 123abc, 2.50.99 y 3."""
        while self.peek().isdigit():
            self.advance()

        if self.is_alpha(self.peek()):         # 123abc -> identificador que inicia con dígito
            while self.is_alnum(self.peek()):
                self.advance()
            self.error_handler.report_invalid_identifier(self.lexema(), self.linea, self.col_inicio)
            return

        es_flotante = False
        if self.peek() == ".":
            if not self.peek_next().isdigit():   # 3.  -> falta la parte decimal
                self.advance()
                self.error_handler.report_invalid_number(self.lexema(), self.linea, self.col_inicio)
                return
            es_flotante = True
            self.advance()
            while self.peek().isdigit():
                self.advance()
            if self.peek() == "." and self.peek_next().isdigit():   # 2.50.99
                while self.peek().isdigit() or self.peek() == ".":
                    self.advance()
                self.error_handler.report_invalid_number(self.lexema(), self.linea, self.col_inicio)
                return

        texto = self.lexema()
        if es_flotante:
            self.add_token(TokenType.NUMERO_FLOTANTE, float(texto))
        else:
            self.add_token(TokenType.NUMERO_ENTERO, int(texto))

    def identifier(self) -> None:
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()
        texto = self.lexema()
        if not texto.isascii():                # año, cantidad_ñ -> no permitido
            self.error_handler.report_invalid_identifier(texto, self.linea, self.col_inicio)
            return
        if len(texto) > ErrorHandler.MAX_LONGITUD_ID:
            self.error_handler.report_long_identifier(texto, self.linea, self.col_inicio)
        tipo = PALABRAS_RESERVADAS.get(texto, TokenType.ID)
        valor = (texto == "verdadero") if tipo is TokenType.BOOLEANO else texto
        self.add_token(tipo, valor)

    def invalid_identifier(self) -> None:
        while self.is_alnum(self.peek()):
            self.advance()
        self.error_handler.report_invalid_identifier(self.lexema(), self.linea, self.col_inicio)

    # ------------------------------------------------------------------
    # Utilidades de lectura
    # ------------------------------------------------------------------
    def is_at_end(self) -> bool:
        return self.actual >= len(self.fuente)

    def advance(self) -> str:
        c = self.fuente[self.actual]
        self.actual += 1
        self.columna += 1
        return c

    def peek(self) -> str:
        return "\0" if self.is_at_end() else self.fuente[self.actual]

    def peek_next(self) -> str:
        return "\0" if self.actual + 1 >= len(self.fuente) else self.fuente[self.actual + 1]

    def match(self, esperado: str) -> bool:
        if self.peek() != esperado:
            return False
        self.advance()
        return True

    def nueva_linea(self) -> None:
        self.linea += 1
        self.columna = 1

    @staticmethod
    def is_alpha(c: str) -> bool:
        return c.isascii() and (c.isalpha() or c == "_")

    @classmethod
    def is_alnum(cls, c: str) -> bool:
        return cls.is_alpha(c) or (c.isascii() and c.isdigit())

    def lexema(self) -> str:
        return self.fuente[self.inicio:self.actual]

    def add_token(self, tipo: TokenType, valor=None) -> None:
        texto = self.lexema()
        self.tokens.append(Token(tipo, texto, self.linea, self.col_inicio,
                                 texto if valor is None else valor))
