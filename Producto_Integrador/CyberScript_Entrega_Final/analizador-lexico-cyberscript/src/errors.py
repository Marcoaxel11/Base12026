"""
errors.py — Manejo y reporte de errores léxicos de CyberScript
==============================================================
Contiene:
  * NivelError / FaseError : clasificación de cada problema.
  * ErrorCode              : definición estática de un tipo de error (catálogo).
  * LexError               : ocurrencia concreta con línea y columna.
  * ERRORES_LEXICOS        : catálogo de códigos LEX001..LEX099.
  * ErrorHandler           : almacena errores/advertencias; el lexer NO lanza
                             excepciones, solo llama a sus métodos report_*.
  * ErrorReporter          : imprime los errores con la línea de código y un
                             puntero ^ en la columna exacta (respeta tabuladores).
"""
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List


class NivelError(Enum):
    ADVERTENCIA = "ADVERTENCIA"   # se informa, pero no detiene el análisis
    ERROR = "ERROR"               # el programa no es válido léxicamente
    FATAL = "FATAL"               # se detiene el análisis de inmediato


class FaseError(Enum):
    LEXICA = "LÉXICA"
    SINTACTICA = "SINTÁCTICA"     # reservado para la siguiente fase del proyecto
    SEMANTICA = "SEMÁNTICA"


@dataclass(frozen=True)
class ErrorCode:
    codigo: str
    nivel: NivelError
    fase: FaseError
    descripcion: str


@dataclass
class LexError:
    code: ErrorCode
    linea: int
    columna: int
    mensaje: str
    longitud: int = 1             # caracteres a subrayar con ^~~~

    @property
    def es_advertencia(self) -> bool:
        return self.code.nivel is NivelError.ADVERTENCIA

    def __str__(self) -> str:
        """Formato de la especificación: Línea L, Columna C: descripción."""
        return f"Línea {self.linea}, Columna {self.columna}: {self.mensaje}"


# ----------------------------------------------------------------------------
# Catálogo de errores léxicos
# ----------------------------------------------------------------------------
ERRORES_LEXICOS: Dict[str, ErrorCode] = {
    "SIMBOLO_DESCONOCIDO": ErrorCode("LEX001", NivelError.ERROR, FaseError.LEXICA,
                                     "Símbolo que no pertenece al alfabeto de CyberScript"),
    "CADENA_SIN_CERRAR": ErrorCode("LEX002", NivelError.ERROR, FaseError.LEXICA,
                                   "Cadena de texto sin comilla de cierre"),
    "NUMERO_INVALIDO": ErrorCode("LEX003", NivelError.ERROR, FaseError.LEXICA,
                                 "Número con formato inválido (p. ej. 2.50.99 o 3.)"),
    "ESCAPE_INVALIDO": ErrorCode("LEX004", NivelError.ADVERTENCIA, FaseError.LEXICA,
                                 "Secuencia de escape desconocida dentro de una cadena"),
    "IDENTIFICADOR_INVALIDO": ErrorCode("LEX005", NivelError.ERROR, FaseError.LEXICA,
                                        "Identificador que empieza con dígito o símbolo"),
    "IDENTIFICADOR_LARGO": ErrorCode("LEX006", NivelError.ADVERTENCIA, FaseError.LEXICA,
                                     "Identificador de más de 31 caracteres"),
    "DEMASIADOS_ERRORES": ErrorCode("LEX099", NivelError.FATAL, FaseError.LEXICA,
                                    "Se superó el máximo de errores permitidos"),
}


class FatalError(Exception):
    """La lanza únicamente el ErrorHandler para detener el análisis."""


class ErrorHandler:
    MAX_ERRORES = 50
    MAX_LONGITUD_ID = 31

    def __init__(self):
        self.errores: List[LexError] = []
        self.advertencias: List[LexError] = []

    @property
    def has_errores(self) -> bool:
        return bool(self.errores)

    # --- registro general ---
    def report(self, clave: str, linea: int, columna: int, mensaje: str, longitud: int = 1) -> None:
        code = ERRORES_LEXICOS[clave]
        error = LexError(code, linea, columna, mensaje, max(1, longitud))
        if code.nivel is NivelError.ADVERTENCIA:
            self.advertencias.append(error)
            return
        self.errores.append(error)
        if code.nivel is NivelError.FATAL:
            raise FatalError(mensaje)
        if len(self.errores) >= self.MAX_ERRORES:
            self.report("DEMASIADOS_ERRORES", linea, columna,
                        f"Se alcanzó el máximo de {self.MAX_ERRORES} errores; análisis detenido.")

    # --- métodos utilitarios usados por el lexer ---
    def report_unknown_symbol(self, simbolo: str, linea: int, columna: int) -> None:
        self.report("SIMBOLO_DESCONOCIDO", linea, columna,
                    f"Símbolo desconocido '{simbolo}' detectado.")

    def report_invalid_identifier(self, lexema: str, linea: int, columna: int) -> None:
        if lexema[0].isdigit():
            motivo = "no puede comenzar con un dígito"
        elif lexema[0] in "@$#":
            motivo = f"no puede comenzar con el símbolo '{lexema[0]}'"
        else:
            extra = next(ch for ch in lexema if not ch.isascii())
            motivo = f"no puede contener el carácter '{extra}' (solo letras sin acento, dígitos y _)"
        self.report("IDENTIFICADOR_INVALIDO", linea, columna,
                    f"Identificador inválido '{lexema}': un identificador {motivo}.", len(lexema))

    def report_invalid_number(self, lexema: str, linea: int, columna: int) -> None:
        self.report("NUMERO_INVALIDO", linea, columna,
                    f"Número inválido '{lexema}': se permite un solo punto decimal seguido de dígitos.",
                    len(lexema))

    def report_unterminated_string(self, linea: int, columna: int) -> None:
        self.report("CADENA_SIN_CERRAR", linea, columna,
                    "Cadena sin cerrar: falta la comilla doble (\") de cierre.")

    def report_invalid_escape(self, secuencia: str, linea: int, columna: int) -> None:
        self.report("ESCAPE_INVALIDO", linea, columna,
                    f"Secuencia de escape desconocida '{secuencia}' (válidas: \\n \\t \\\" \\\\).", 2)

    def report_long_identifier(self, lexema: str, linea: int, columna: int) -> None:
        self.report("IDENTIFICADOR_LARGO", linea, columna,
                    f"Identificador '{lexema}' de {len(lexema)} caracteres (máximo recomendado "
                    f"{self.MAX_LONGITUD_ID}).", len(lexema))


class ErrorReporter:
    """Da formato a los errores con la línea de código y el puntero ^."""

    @staticmethod
    def linea_de_codigo(fuente: str, linea: int) -> str:
        lineas = fuente.split("\n")
        return lineas[linea - 1].rstrip("\r") if 1 <= linea <= len(lineas) else ""

    @staticmethod
    def puntero(texto: str, columna: int, longitud: int) -> str:
        # Se copian los tabuladores para que el ^ quede alineado en cualquier terminal
        prefijo = "".join("\t" if ch == "\t" else " " for ch in texto[:columna - 1])
        return prefijo + "^" + "~" * (longitud - 1)

    @classmethod
    def con_contexto(cls, error: LexError, fuente: str) -> str:
        codigo = cls.linea_de_codigo(fuente, error.linea)
        etiqueta = f"[{error.code.codigo} {error.code.nivel.value}]"
        return (f"  {etiqueta} {error}\n"
                f"      {error.linea:>3} | {codigo}\n"
                f"          | {cls.puntero(codigo, error.columna, error.longitud)}")
