from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional, Dict


class NivelError(Enum):
    WARNING = "WARNING"
    ERROR = "ERROR"
    FATAL = "FATAL"


@dataclass
class ErrorCode:
    codigo: str
    nivel: NivelError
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
            f"[{self.error_codigo.nivel.value} {self.error_codigo.codigo}] "
            f"Línea {self.linea}, Columna {self.columna}: {self.mensaje}"
        )


ERRORES_LEXICOS: Dict[str, ErrorCode] = {
    "UNKNOWN_CHAR": ErrorCode("LEX001", NivelError.ERROR, "Carácter no reconocido"),
    "UNTERMINATED_STRING": ErrorCode("LEX002", NivelError.ERROR, "Cadena de texto sin cerrar"),
    "INVALID_NUMBER": ErrorCode("LEX003", NivelError.ERROR, "Formato numérico inválido"),
    "INVALID_ESCAPE": ErrorCode("LEX004", NivelError.WARNING, "Secuencia de escape inválida"),
}
