from enum import Enum, auto


class TokenType(Enum):
    # Instrucciones de Turtle
    SENTENCIA = auto()

    # Tipos de datos primitivos
    NUMERO = auto()
    CADENA = auto()
    BOOLEANO = auto()

    # Delimitadores
    COMA = auto()
    DOS_PUNTOS = auto()
    PUNTO = auto()
    PUNTO_COMA = auto()

    # Operadores aritméticos
    SUMA = auto()
    RESTA = auto()
    MULTIPLICACION = auto()
    DIVISION = auto()
    MODULO = auto()
    ASIGNACION = auto()

    # Operadores de comparación
    IGUAL = auto()
    DIFERENTE = auto()
    MENOR = auto()
    MAYOR = auto()
    MENOR_IGUAL = auto()
    MAYOR_IGUAL = auto()

    # Operadores lógicos
    AND = auto()
    OR = auto()
    NOT = auto()

    # Estructuras de control (apertura y cierre)
    SI = auto()
    ENTONCES = auto()
    SINO = auto()
    FIN_SI = auto()
    MIENTRAS = auto()
    FIN_MIENTRAS = auto()
    PARA = auto()
    FIN_PARA = auto()
    REPETIR = auto()
    FIN_REPETIR = auto()

    # Símbolos de agrupación
    LLAVE_IZQ = auto()
    LLAVE_DER = auto()
    CORCHETE_IZQ = auto()
    CORCHETE_DER = auto()
    PAREN_IZQ = auto()
    PAREN_DER = auto()

    # Identificadores y funciones
    ID = auto()
    FUNCION = auto()

    # Literales especiales
    COLOR = auto()
    DIRECCION = auto()

    # Especiales
    COMENTARIO = auto()
    NUEVA_LINEA = auto()
    INDENT = auto()
    DEDENT = auto()
    EOF = auto()

    # Tokens adicionales
    PREGUNTA = auto()
    AMPERSAND = auto()
