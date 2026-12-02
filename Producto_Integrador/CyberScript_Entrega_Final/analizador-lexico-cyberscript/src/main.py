"""
main.py — Punto de entrada del analizador léxico de CyberScript
================================================================
Uso:
    python src/main.py <archivo.cyber>              analiza un archivo
    python src/main.py <archivo.cyber> -o out.txt   además guarda la salida en un .txt
    python src/main.py --todos                      analiza tests/valid y tests/invalid
                                                    y guarda cada salida en salidas/

Salida (formato de la especificación del proyecto):
    Token List:
      1: (KEYWORD, "entero")
      ...
    Error List:
      Línea 2, Columna 8: Identificador inválido '123abc' ...
Código de salida: 0 si no hay errores léxicos, 1 si los hay.
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

from errors import ErrorHandler, ErrorReporter
from lexer import Lexer
from tokens import TokenType

RAIZ = Path(__file__).resolve().parent.parent


def analizar(fuente: str, nombre: str) -> tuple[str, bool]:
    """Ejecuta el lexer y devuelve (texto de salida, hubo_errores)."""
    handler = ErrorHandler()
    tokens = [t for t in Lexer(fuente, handler).tokenize() if t.type is not TokenType.EOF]
    out = []

    out.append("=" * 72)
    out.append(f" CyberScript Lexer  |  archivo: {nombre}")
    out.append("=" * 72)
    out.append("Código fuente:")
    for n, linea in enumerate(fuente.rstrip("\n").split("\n"), 1):
        out.append(f"  {n:>3} | {linea}")
    out.append("")

    # 1) Lista de tokens (formato de la especificación + detalle)
    out.append("Token List:")
    for i, tok in enumerate(tokens, 1):
        out.append(f"  {f'{i:>3}: {tok}':<36} {tok.type.name:<16} [L{tok.linea}:C{tok.columna}]")
    if not tokens:
        out.append("  (sin tokens)")
    out.append("")

    # 2) Lista de errores (formato de la especificación)
    if handler.errores:
        out.append("Error List:")
        for e in handler.errores:
            out.append(f"  {e}")
        out.append("")
    if handler.advertencias:
        out.append("Warning List:")
        for w in handler.advertencias:
            out.append(f"  {w}")
        out.append("")

    # 3) Detalle con la línea de código y el puntero ^
    problemas = sorted(handler.errores + handler.advertencias, key=lambda e: (e.linea, e.columna))
    if problemas:
        out.append("Detalle (código y ubicación):")
        for e in problemas:
            out.append(ErrorReporter.con_contexto(e, fuente))
        out.append("")

    # 4) Resumen por categoría
    cats = Counter(t.categoria.value for t in tokens)
    out.append("Resumen: " + f"{len(tokens)} tokens  |  "
               + ", ".join(f"{k} {v}" for k, v in sorted(cats.items())))
    if handler.has_errores:
        out.append(f"RESULTADO: {len(handler.errores)} error(es) léxico(s), "
                   f"{len(handler.advertencias)} advertencia(s). El programa NO es válido.")
    else:
        extra = f" ({len(handler.advertencias)} advertencia(s))" if handler.advertencias else ""
        out.append(f"RESULTADO: No lexical errors found{extra}. Programa listo para el análisis sintáctico.")
    return "\n".join(out) + "\n", handler.has_errores


def analizar_archivo(ruta: Path, salida: Path | None = None) -> bool:
    try:
        fuente = ruta.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"No se pudo leer '{ruta}': {e}")
        return True
    texto, hubo_errores = analizar(fuente, ruta.as_posix())
    print(texto)
    if salida is not None:
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_text(texto, encoding="utf-8")
        print(f"[salida guardada en {salida.as_posix()}]\n")
    return hubo_errores


def main() -> int:
    p = argparse.ArgumentParser(description="Analizador léxico de CyberScript")
    p.add_argument("archivo", nargs="?", help="programa fuente .cyber")
    p.add_argument("-o", "--salida", help="guardar la salida en este archivo .txt")
    p.add_argument("--todos", action="store_true",
                   help="analizar todos los programas de tests/ y guardar en salidas/")
    args = p.parse_args()

    if args.todos:
        archivos = sorted((RAIZ / "tests").glob("*/*.cyber"))
        resumen = []
        for ruta in archivos:
            rel = ruta.relative_to(RAIZ)
            destino = RAIZ / "salidas" / f"{ruta.parent.name}_{ruta.stem}.txt"
            hubo = analizar_archivo(rel, destino.relative_to(RAIZ))
            resumen.append((rel.as_posix(), "CON ERRORES" if hubo else "VÁLIDO"))
        print("=" * 72)
        for nombre, estado in resumen:
            print(f"  {nombre:<48} {estado}")
        return 0

    if not args.archivo:
        p.print_help()
        return 2
    return 1 if analizar_archivo(Path(args.archivo), Path(args.salida) if args.salida else None) else 0


if __name__ == "__main__":
    sys.exit(main())
