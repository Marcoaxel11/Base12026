from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional, Dict


class NivelError(Enum):
    WARNING = "WARNING"
    ERROR = "ERROR"
    FATAL = "FATAL"


class FaseError(Enum):
    LEXICO = "LÉXICO"
    SINTACTICO = "SINTÁCTICO"
    SEMANTICO = "SEMÁNTICO"


@dataclass
class ErrorCode:
    codigo: str
    nivel: NivelError
    fase: FaseError
    descripcion: str = ""


@dataclass
class CompilerError:
    error_codigo: ErrorCode
    mensaje: str
    linea: int
    columna: int
    posicion: int = 0
    token: Optional[Any] = None
    contexto: Any = None

    def __str__(self) -> str:
        return (
            f"[{self.error_codigo.nivel.value} - {self.error_codigo.fase.value} "
            f"({self.error_codigo.codigo})] Línea {self.linea}, Columna {self.columna}: {self.mensaje}"
        )


# ==========================================
# Catálogos de Códigos de Error por Fase
# ==========================================

ERRORES_LEXICOS: Dict[str, ErrorCode] = {
    "UNKNOWN_CHAR": ErrorCode(
        "LEX001", NivelError.ERROR, FaseError.LEXICO, "Carácter no reconocido"
    ),
    "UNTERMINATED_STRING": ErrorCode(
        "LEX002", NivelError.ERROR, FaseError.LEXICO, "Cadena de texto sin cerrar"
    ),
    "INVALID_NUMBER": ErrorCode(
        "LEX003", NivelError.ERROR, FaseError.LEXICO, "Formato numérico inválido"
    ),
    "INVALID_ESCAPE": ErrorCode(
        "LEX004", NivelError.WARNING, FaseError.LEXICO, "Secuencia de escape inválida"
    ),
    "SOURCE_CORRUPTED": ErrorCode(
        "LEX999", NivelError.FATAL, FaseError.LEXICO, "Entrada fuente vacía o corrupta"
    ),
}

ERRORES_SINTACTICOS: Dict[str, ErrorCode] = {
    "UNEXPECTED_TOKEN": ErrorCode(
        "SIN001", NivelError.ERROR, FaseError.SINTACTICO, "Token inesperado en la sentencia"
    ),
    "MISSING_DELIMITER": ErrorCode(
        "SIN002", NivelError.ERROR, FaseError.SINTACTICO, "Se esperaba delimitador o cierre"
    ),
    "UNCLOSED_BLOCK": ErrorCode(
        "SIN003", NivelError.ERROR, FaseError.SINTACTICO, "Estructura de control sin cierre"
    ),
    "INVALID_EXPRESSION": ErrorCode(
        "SIN004", NivelError.ERROR, FaseError.SINTACTICO, "Expresión mal formada"
    ),
    "SYNTAX_OVERFLOW": ErrorCode(
        "SIN999", NivelError.FATAL, FaseError.SINTACTICO, "Demasiados errores sintácticos"
    ),
}

ERRORES_SEMANTICOS: Dict[str, ErrorCode] = {
    "UNDECLARED_VARIABLE": ErrorCode(
        "SEM001", NivelError.ERROR, FaseError.SEMANTICO, "Identificador no declarado"
    ),
    "REDECLARED_VARIABLE": ErrorCode(
        "SEM002", NivelError.ERROR, FaseError.SEMANTICO, "Identificador ya declarado en este ámbito"
    ),
    "TYPE_MISMATCH": ErrorCode(
        "SEM003", NivelError.ERROR, FaseError.SEMANTICO, "Incompatibilidad de tipos en operación"
    ),
    "UNUSED_VARIABLE": ErrorCode(
        "SEM004", NivelError.WARNING, FaseError.SEMANTICO, "Variable declarada pero nunca utilizada"
    ),
    "DIVISION_BY_ZERO": ErrorCode(
        "SEM999", NivelError.FATAL, FaseError.SEMANTICO, "División constante entre cero detectada"
    ),
}
