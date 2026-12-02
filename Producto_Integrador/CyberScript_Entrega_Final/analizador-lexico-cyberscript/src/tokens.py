"""
tokens.py — Definición de tokens de CyberScript
================================================
Contiene:
  * TokenType  : enumeración con TODOS los tipos de token del lenguaje.
  * Categoria  : agrupación de los tipos en las categorías generales que pide
                 la especificación (KEYWORD, IDENTIFIER, NUMBER, OPERATOR, ...).
  * PALABRAS_RESERVADAS : diccionario lexema -> TokenType.
  * Token      : unidad léxica reconocida (tipo, lexema, valor, línea, columna).

Centralizar estas definiciones permite que el lexer y las fases futuras del
compilador (parser, análisis semántico) compartan exactamente los mismos tipos.
"""
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Dict


class TokenType(Enum):
    # --- Tipos de dato (declaraciones) ---
    TIPO_ENTERO = auto()        # entero
    TIPO_FLOTANTE = auto()      # flotante
    TIPO_BOOLEANO = auto()      # booleano
    TIPO_CADENA = auto()        # cadena

    # --- Comandos del punto de venta del cibercafé ---
    IMPRIMIR = auto()           # imprimir("...")
    VENDER = auto()             # vender(producto, cantidad)
    COBRAR = auto()             # cobrar(total)
    DESCUENTO = auto()          # descuento(porcentaje)

    # --- Estructuras de control y funciones ---
    SI = auto(); ENTONCES = auto(); SINO = auto(); FIN_SI = auto()
    MIENTRAS = auto(); HACER = auto(); FIN_MIENTRAS = auto()
    PARA = auto(); FIN_PARA = auto()
    REPETIR = auto(); FIN_REPETIR = auto()
    FUNCION = auto()            # funcion nombre(...)

    # --- Literales ---
    NUMERO_ENTERO = auto()      # 42
    NUMERO_FLOTANTE = auto()    # 2.50
    CADENA = auto()             # "Total a cobrar"
    BOOLEANO = auto()           # verdadero | falso

    # --- Identificadores ---
    ID = auto()                 # cant_copias, total2, _tmp

    # --- Operadores aritméticos y de asignación ---
    SUMA = auto(); RESTA = auto(); MULTIPLICACION = auto(); DIVISION = auto(); MODULO = auto()
    ASIGNACION = auto()         # =

    # --- Operadores de comparación ---
    IGUAL = auto(); DIFERENTE = auto(); MENOR = auto(); MAYOR = auto()
    MENOR_IGUAL = auto(); MAYOR_IGUAL = auto()

    # --- Operadores lógicos ---
    AND = auto()                # y
    OR = auto()                 # o
    NOT = auto()                # !

    # --- Delimitadores y agrupación ---
    COMA = auto(); DOS_PUNTOS = auto(); PUNTO = auto(); PUNTO_COMA = auto()
    PAREN_IZQ = auto(); PAREN_DER = auto()
    LLAVE_IZQ = auto(); LLAVE_DER = auto()
    CORCHETE_IZQ = auto(); CORCHETE_DER = auto()

    # --- Control interno ---
    EOF = auto()


class Categoria(Enum):
    """Categorías generales usadas en la salida (formato de la especificación)."""
    KEYWORD = "KEYWORD"
    IDENTIFIER = "IDENTIFIER"
    NUMBER = "NUMBER"
    STRING = "STRING"
    BOOLEAN = "BOOLEAN"
    OPERATOR = "OPERATOR"
    DELIMITER = "DELIMITER"
    EOF = "EOF"


# Palabras reservadas: después de reconocer un identificador se busca aquí;
# si existe, el token se reclasifica (identificador -> palabra reservada).
PALABRAS_RESERVADAS: Dict[str, TokenType] = {
    # tipos de dato
    "entero": TokenType.TIPO_ENTERO, "flotante": TokenType.TIPO_FLOTANTE,
    "booleano": TokenType.TIPO_BOOLEANO, "cadena": TokenType.TIPO_CADENA,
    # control
    "si": TokenType.SI, "entonces": TokenType.ENTONCES, "sino": TokenType.SINO,
    "fin_si": TokenType.FIN_SI, "mientras": TokenType.MIENTRAS, "hacer": TokenType.HACER,
    "fin_mientras": TokenType.FIN_MIENTRAS, "para": TokenType.PARA, "fin_para": TokenType.FIN_PARA,
    "repetir": TokenType.REPETIR, "fin_repetir": TokenType.FIN_REPETIR,
    "funcion": TokenType.FUNCION,
    # comandos del punto de venta
    "imprimir": TokenType.IMPRIMIR, "vender": TokenType.VENDER,
    "cobrar": TokenType.COBRAR, "descuento": TokenType.DESCUENTO,
    # operadores lógicos escritos como palabra
    "y": TokenType.AND, "o": TokenType.OR,
    # literales booleanos
    "verdadero": TokenType.BOOLEANO, "falso": TokenType.BOOLEANO,
}

# Símbolos de un solo carácter (los de dos caracteres se resuelven en el lexer)
SIMBOLOS_SIMPLES: Dict[str, TokenType] = {
    "(": TokenType.PAREN_IZQ, ")": TokenType.PAREN_DER,
    "{": TokenType.LLAVE_IZQ, "}": TokenType.LLAVE_DER,
    "[": TokenType.CORCHETE_IZQ, "]": TokenType.CORCHETE_DER,
    ",": TokenType.COMA, ".": TokenType.PUNTO, ";": TokenType.PUNTO_COMA, ":": TokenType.DOS_PUNTOS,
    "+": TokenType.SUMA, "-": TokenType.RESTA, "*": TokenType.MULTIPLICACION, "%": TokenType.MODULO,
}

_T = TokenType
CATEGORIA_DE: Dict[TokenType, Categoria] = {}
for _t in (_T.TIPO_ENTERO, _T.TIPO_FLOTANTE, _T.TIPO_BOOLEANO, _T.TIPO_CADENA,
           _T.IMPRIMIR, _T.VENDER, _T.COBRAR, _T.DESCUENTO,
           _T.SI, _T.ENTONCES, _T.SINO, _T.FIN_SI, _T.MIENTRAS, _T.HACER, _T.FIN_MIENTRAS,
           _T.PARA, _T.FIN_PARA, _T.REPETIR, _T.FIN_REPETIR, _T.FUNCION):
    CATEGORIA_DE[_t] = Categoria.KEYWORD
for _t in (_T.SUMA, _T.RESTA, _T.MULTIPLICACION, _T.DIVISION, _T.MODULO, _T.ASIGNACION,
           _T.IGUAL, _T.DIFERENTE, _T.MENOR, _T.MAYOR, _T.MENOR_IGUAL, _T.MAYOR_IGUAL,
           _T.AND, _T.OR, _T.NOT):
    CATEGORIA_DE[_t] = Categoria.OPERATOR
for _t in (_T.COMA, _T.DOS_PUNTOS, _T.PUNTO, _T.PUNTO_COMA, _T.PAREN_IZQ, _T.PAREN_DER,
           _T.LLAVE_IZQ, _T.LLAVE_DER, _T.CORCHETE_IZQ, _T.CORCHETE_DER):
    CATEGORIA_DE[_t] = Categoria.DELIMITER
CATEGORIA_DE.update({
    _T.NUMERO_ENTERO: Categoria.NUMBER, _T.NUMERO_FLOTANTE: Categoria.NUMBER,
    _T.CADENA: Categoria.STRING, _T.BOOLEANO: Categoria.BOOLEAN,
    _T.ID: Categoria.IDENTIFIER, _T.EOF: Categoria.EOF,
})


@dataclass
class Token:
    """Unidad léxica reconocida por el lexer."""
    type: TokenType
    lexema: str                 # texto exacto tomado del código fuente
    linea: int
    columna: int
    valor: Any = field(default=None)   # valor convertido (int, float, bool, str)

    @property
    def categoria(self) -> Categoria:
        return CATEGORIA_DE[self.type]

    def __str__(self) -> str:
        """Formato de la especificación:  (KEYWORD, "si")"""
        texto = self.lexema[1:-1] if self.type is TokenType.CADENA else self.lexema
        return f'({self.categoria.value}, "{texto}")'

    # --- validadores auxiliares (útiles para el futuro analizador sintáctico) ---
    def is_keyword(self) -> bool:
        return self.categoria is Categoria.KEYWORD

    def is_operator(self) -> bool:
        return self.categoria is Categoria.OPERATOR

    def is_delimiter(self) -> bool:
        return self.categoria is Categoria.DELIMITER

    def is_identifier(self) -> bool:
        return self.type is TokenType.ID

    def is_pos_command(self) -> bool:
        return self.type in (TokenType.IMPRIMIR, TokenType.VENDER, TokenType.COBRAR, TokenType.DESCUENTO)

    def is_closing_keyword(self) -> bool:
        return self.type in (TokenType.FIN_SI, TokenType.FIN_MIENTRAS, TokenType.FIN_PARA, TokenType.FIN_REPETIR)
