from typing import List, Dict, Any, Optional
from TokenTypes import TokenType
from Token import Token
from error_handler import ErrorHandler


class Scanner:
    PALABRAS_RESERVADAS: Dict[str, TokenType] = {
        # Estructuras de control (apertura y ramas)
        "si": TokenType.SI,
        "entonces": TokenType.ENTONCES,
        "sino": TokenType.SINO,
        "mientras": TokenType.MIENTRAS,
        "para": TokenType.PARA,
        "repetir": TokenType.REPETIR,
        # Palabras clave de cierre
        "fin_si": TokenType.FIN_SI,
        "fin_mientras": TokenType.FIN_MIENTRAS,
        "fin_para": TokenType.FIN_PARA,
        "fin_repetir": TokenType.FIN_REPETIR,
        # Funciones
        "funcion": TokenType.FUNCION,
        # Operadores lógicos textuales
        "y": TokenType.AND,
        "o": TokenType.OR,
        # Literales booleanos
        "verdadero": TokenType.BOOLEANO,
        "falso": TokenType.BOOLEANO,
        # Sentencias de Turtle
        "avanzar": TokenType.SENTENCIA,
        "girar": TokenType.SENTENCIA,
    }

    def __init__(self, fuente: str, error_handler: Optional[ErrorHandler] = None):
        self.fuente = fuente
        self.tokens: List[Token] = []
        self.inicio = 0
        self.actual = 0
        self.linea = 1
        self.columna = 1
        self.posicion = 0
        # Inyección del manejador de errores
        self.error_handler = error_handler if error_handler is not None else ErrorHandler()

    def scan_tokens(self) -> List[Token]:
        while not self.is_at_end():
            self.inicio = self.actual
            self.scan_token()

        self.tokens.append(Token(TokenType.EOF, "", self.linea, self.columna, self.actual))
        return self.tokens

    def scan_token(self):
        c = self.advance()

        # Símbolos de agrupación
        if c == '(':
            self.add_token(TokenType.PAREN_IZQ)
        elif c == ')':
            self.add_token(TokenType.PAREN_DER)
        elif c == '{':
            self.add_token(TokenType.LLAVE_IZQ)
        elif c == '}':
            self.add_token(TokenType.LLAVE_DER)
        elif c == '[':
            self.add_token(TokenType.CORCHETE_IZQ)
        elif c == ']':
            self.add_token(TokenType.CORCHETE_DER)
        # Símbolos delimitadores
        elif c == ',':
            self.add_token(TokenType.COMA)
        elif c == '.':
            self.add_token(TokenType.PUNTO)
        elif c == ';':
            self.add_token(TokenType.PUNTO_COMA)
        elif c == ':':
            self.add_token(TokenType.DOS_PUNTOS)
        # Operadores de asignación, comparación y lógico NOT (!)
        elif c == '=':
            self.add_token(TokenType.IGUAL if self.match('=') else TokenType.ASIGNACION)
        elif c == '!':
            self.add_token(TokenType.DIFERENTE if self.match('=') else TokenType.NOT)
        elif c == '<':
            self.add_token(TokenType.MENOR_IGUAL if self.match('=') else TokenType.MENOR)
        elif c == '>':
            self.add_token(TokenType.MAYOR_IGUAL if self.match('=') else TokenType.MAYOR)
        # Operadores aritméticos
        elif c == '+':
            self.add_token(TokenType.SUMA)
        elif c == '-':
            self.add_token(TokenType.RESTA)
        elif c == '*':
            self.add_token(TokenType.MULTIPLICACION)
        elif c == '/':
            if self.match('/'):
                while self.peek() != '\n' and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.DIVISION)
        elif c == '%':
            self.add_token(TokenType.MODULO)
        # Espacios y saltos de línea
        elif c in ' \t\r':
            pass
        elif c == '\n':
            self.add_token(TokenType.NUEVA_LINEA)
            self.linea += 1
            self.columna = 1
        # Literales e identificadores
        elif c == '"':
            self.string()
        elif c.isdigit():
            self.number()
        elif c.isalpha() or c == '_':
            self.identifier()
        else:
            # Reporte limpio al error_handler sin lanzar excepciones de Python
            col_error = max(1, self.columna - 1)
            self.error_handler.report_unknown_char(c, self.linea, col_error, self.inicio)

    def string(self):
        linea_inicio = self.linea
        col_inicio = max(1, self.columna - 1)
        pos_inicio = self.inicio

        while self.peek() != '"' and not self.is_at_end():
            if self.peek() == '\\':
                col_escape = self.columna
                pos_escape = self.actual
                self.advance()  # Consume '\'
                if not self.is_at_end() and self.peek() not in ('"', '\\', 'n', 't', 'r'):
                    secuencia = "\\" + self.peek()
                    self.error_handler.report_invalid_escape(
                        secuencia, self.linea, col_escape, pos_escape
                    )
                if not self.is_at_end():
                    self.advance()
                continue

            if self.peek() == '\n':
                self.linea += 1
                self.columna = 1
            self.advance()

        if self.is_at_end():
            self.error_handler.report_unterminated_string(
                linea=linea_inicio,
                columna=col_inicio,
                posicion=pos_inicio,
            )
            return

        # Consumir comilla de cierre '"'
        self.advance()
        value = self.fuente[self.inicio + 1 : self.actual - 1]
        self.add_token(TokenType.CADENA, value)

    def number(self):
        col_inicio = max(1, self.columna - 1)
        es_decimal = False
        error_numerico = False

        while self.peek().isdigit():
            self.advance()

        if self.peek() == '.':
            if self.peek_next().isdigit():
                es_decimal = True
                self.advance()  # Consume '.'
                while self.peek().isdigit():
                    self.advance()
                # Detectar puntos adicionales en el mismo número (ej. 12.34.56)
                if self.peek() == '.':
                    error_numerico = True
                    while self.peek().isdigit() or self.peek() == '.':
                        self.advance()
            else:
                # Punto decimal sin dígitos posteriores (ej. 12.)
                error_numerico = True
                self.advance()

        lexema = self.fuente[self.inicio : self.actual]
        if error_numerico:
            self.error_handler.report_invalid_number(
                lexema, self.linea, col_inicio, self.inicio
            )
            return

        valor = float(lexema) if es_decimal else int(lexema)
        self.add_token(TokenType.NUMERO, valor)

    def identifier(self):
        while self.peek().isalnum() or self.peek() == '_':
            self.advance()

        texto = self.fuente[self.inicio : self.actual]
        tipo = self.PALABRAS_RESERVADAS.get(texto, TokenType.ID)

        if tipo == TokenType.BOOLEANO:
            valor = True if texto == "verdadero" else False
            self.add_token(tipo, valor)
        else:
            self.add_token(tipo, texto)

    def is_at_end(self) -> bool:
        return self.actual >= len(self.fuente)

    def advance(self) -> str:
        c = self.fuente[self.actual]
        self.actual += 1
        self.columna += 1
        return c

    def match(self, expected: str) -> bool:
        if self.is_at_end():
            return False
        if self.fuente[self.actual] != expected:
            return False
        self.actual += 1
        self.columna += 1
        return True

    def peek(self) -> str:
        if self.is_at_end():
            return '\0'
        return self.fuente[self.actual]

    def peek_next(self) -> str:
        if self.actual + 1 >= len(self.fuente):
            return '\0'
        return self.fuente[self.actual + 1]

    def add_token(self, token_type: TokenType, value: Any = None):
        lexema = self.fuente[self.inicio : self.actual]
        valor_final = lexema if value is None else value
        col_inicio = max(1, self.columna - (self.actual - self.inicio))
        self.tokens.append(Token(token_type, valor_final, self.linea, col_inicio, self.inicio))
