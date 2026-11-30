from Scanner import Scanner
from error_handler import ErrorHandler, CompilerFatalException
from error_reporter import ErrorReporter


def main():
    code = """// Prueba del analizador léxico con manejo de errores
\tx = 10 @ 5;
\tprecio = 12.34.56;
\tsaludo = "Hola\\qmundo";
\ttexto = "Cadena sin cerrar
"""

    print("--- INICIANDO ANÁLISIS LÉXICO ---")
    # 1. Instanciar el manejador de errores
    error_handler = ErrorHandler()

    # 2. Instanciar el Scanner inyectando el error_handler
    scanner = Scanner(code, error_handler)

    # 3. Escanear tokens controlando posibles errores fatales
    tokens = []
    try:
        tokens = scanner.scan_tokens()
    except CompilerFatalException as fatal_err:
        print(f"\n[ABORTADO] Se detectó un error fatal: {fatal_err}")

    # 4. Mostrar tokens reconocidos
    print("\n=== TOKENS GENERADOS ===")
    for token in tokens:
        print(token)

    # 5. Imprimir errores y advertencias formateados con contexto de código
    ErrorReporter.print_errors(
        error_handler.errores,
        error_handler.warnings,
        show_warnings=True,
        source_code=code,
    )

    # 6. Resumen de estado y control de ejecución posterior
    if error_handler.has_errores:
        print("\n⚠️ El análisis léxico encontró errores. La ejecución posterior se ha detenido.")
        return

    print("\n✅ Análisis léxico completado sin errores. Continuando hacia análisis sintáctico...")


if __name__ == "__main__":
    main()
