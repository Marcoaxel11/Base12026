from dataclasses import dataclass
from typing import Any, Optional
from TokenTypes import TokenType

@dataclass
class Token:
    type: TokenType
    value: Any
    linea: int
    columna: int = 1
    posicion: int = 0

    def __str__(self) -> str:
        return f"Token({self.type}, {repr(self.value)}, linea={self.linea}, col={self.columna})"

    def __repr__(self) -> str:
        return (
            f"Token(type={self.type}, value={self.value!r}, "
            f"linea={self.linea}, columna={self.columna}, posicion={self.posicion})"
        )

    def __eq__(self, other) -> bool:
        if not isinstance(other, Token):
            return False
        return self.type == other.type and self.value == other.value

    def is_type(self, token_type: TokenType) -> bool:
        return self.type == token_type

    def has_value(self, expected_value: Any) -> bool:
        return self.value == expected_value

    def matches(self, token_type: TokenType, value: Optional[Any] = None) -> bool:
        if value is None:
            return self.is_type(token_type)
        return self.is_type(token_type) and self.has_value(value)

    # ==========================================
    # Tipos de datos e identificadores
    # ==========================================
    def is_sentence(self) -> bool:
        return self.is_type(TokenType.SENTENCIA)

    def is_numeric(self) -> bool:
        return self.is_type(TokenType.NUMERO)

    def is_identifier(self) -> bool:
        return self.is_type(TokenType.ID)

    def is_string(self) -> bool:
        return self.is_type(TokenType.CADENA)

    def is_boolean(self) -> bool:
        return self.is_type(TokenType.BOOLEANO)

    def is_color(self) -> bool:
        return self.is_type(TokenType.COLOR)

    def is_direction(self) -> bool:
        return self.is_type(TokenType.DIRECCION)

    def is_eof(self) -> bool:
        return self.is_type(TokenType.EOF)

    def is_comment(self) -> bool:
        return self.is_type(TokenType.COMENTARIO)

    # ==========================================
    # Validadores de Operadores
    # ==========================================
    def is_assignment_operator(self) -> bool:
        return self.matches(TokenType.ASIGNACION, "=")

    def is_arithmetic_operator(self) -> bool:
        """Valida operadores aritméticos: +, -, *, /, %"""
        return (
            self.matches(TokenType.SUMA, "+")
            or self.matches(TokenType.RESTA, "-")
            or self.matches(TokenType.MULTIPLICACION, "*")
            or self.matches(TokenType.DIVISION, "/")
            or self.matches(TokenType.MODULO, "%")
        )

    def is_comparison_operator(self) -> bool:
        """Valida operadores de comparación: ==, !=, <, >, <=, >="""
        return (
            self.matches(TokenType.IGUAL, "==")
            or self.matches(TokenType.DIFERENTE, "!=")
            or self.matches(TokenType.MENOR, "<")
            or self.matches(TokenType.MAYOR, ">")
            or self.matches(TokenType.MENOR_IGUAL, "<=")
            or self.matches(TokenType.MAYOR_IGUAL, ">=")
        )

    def is_logical_operator(self) -> bool:
        """Valida operadores lógicos: y, o, !"""
        return (
            self.matches(TokenType.AND, "y")
            or self.matches(TokenType.OR, "o")
            or self.matches(TokenType.NOT, "!")
        )

    def is_operator(self) -> bool:
        """Valida cualquier operador (asignación, aritmético, comparación o lógico)"""
        return (
            self.is_assignment_operator()
            or self.is_arithmetic_operator()
            or self.is_comparison_operator()
            or self.is_logical_operator()
        )

    # ==========================================
    # Validadores de Delimitadores y Agrupación
    # ==========================================
    # -- Métodos individuales de agrupación --
    def is_lparen(self) -> bool:
        return self.matches(TokenType.PAREN_IZQ, "(")

    def is_rparen(self) -> bool:
        return self.matches(TokenType.PAREN_DER, ")")

    def is_lbrace(self) -> bool:
        return self.matches(TokenType.LLAVE_IZQ, "{")

    def is_rbrace(self) -> bool:
        return self.matches(TokenType.LLAVE_DER, "}")

    def is_lbracket(self) -> bool:
        return self.matches(TokenType.CORCHETE_IZQ, "[")

    def is_rbracket(self) -> bool:
        return self.matches(TokenType.CORCHETE_DER, "]")

    def is_grouping(self) -> bool:
        """Valida símbolos de agrupación: ( ) { } [ ]"""
        return (
            self.is_lparen()
            or self.is_rparen()
            or self.is_lbrace()
            or self.is_rbrace()
            or self.is_lbracket()
            or self.is_rbracket()
        )

    # -- Métodos individuales delimitadores --
    def is_comma(self) -> bool:
        return self.matches(TokenType.COMA, ",")

    def is_dot(self) -> bool:
        return self.matches(TokenType.PUNTO, ".")

    def is_semicolon(self) -> bool:
        return self.matches(TokenType.PUNTO_COMA, ";")

    def is_colon(self) -> bool:
        return self.matches(TokenType.DOS_PUNTOS, ":")

    def is_delimiter(self) -> bool:
        """Valida símbolos delimitadores: , . ; :"""
        return (
            self.is_comma()
            or self.is_dot()
            or self.is_semicolon()
            or self.is_colon()
        )

    # ==========================================
    # Palabras Clave y Estructuras de Control
    # ==========================================
    def is_keyword(self) -> bool:
        return self.type in [
            TokenType.SI,
            TokenType.ENTONCES,
            TokenType.SINO,
            TokenType.FIN_SI,
            TokenType.MIENTRAS,
            TokenType.FIN_MIENTRAS,
            TokenType.PARA,
            TokenType.FIN_PARA,
            TokenType.REPETIR,
            TokenType.FIN_REPETIR,
            TokenType.FUNCION,
        ]

    # Estructuras de apertura / control
    def is_if(self) -> bool:
        return self.matches(TokenType.SI, "si")

    def is_else(self) -> bool:
        return self.matches(TokenType.SINO, "sino")

    def is_while(self) -> bool:
        return self.matches(TokenType.MIENTRAS, "mientras")

    def is_for(self) -> bool:
        return self.matches(TokenType.PARA, "para")

    def is_repeat(self) -> bool:
        return self.matches(TokenType.REPETIR, "repetir")

    # Palabras clave de cierre específicas
    def is_end_if(self) -> bool:
        return self.matches(TokenType.FIN_SI, "fin_si")

    def is_end_while(self) -> bool:
        return self.matches(TokenType.FIN_MIENTRAS, "fin_mientras")

    def is_end_for(self) -> bool:
        return self.matches(TokenType.FIN_PARA, "fin_para")

    def is_end_repeat(self) -> bool:
        return self.matches(TokenType.FIN_REPETIR, "fin_repetir")

    def is_closing_keyword(self) -> bool:
        """Valida cualquiera de las palabras clave de cierre: fin_si, fin_mientras, fin_para, fin_repetir"""
        return (
            self.is_end_if()
            or self.is_end_while()
            or self.is_end_for()
            or self.is_end_repeat()
        )
