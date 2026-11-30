from Scanner import Scanner
from error_handler import ErrorHandler
from error_reporter import ErrorReporter


def main():
    code = """
    // Prueba del analizador léxico
    x = 10;
    y_val = 20;
    mensaje = "Hola mundo";

    si (x >= 5 y !falso o y_val == 20) entonces
        avanzar(100);
    fin_si

    mientras (x < 15)
        x = x + 1;
    fin_mientras
    """

    print("--- INICIANDO ANÁLISIS LÉXICO ---")
    # 1. Instanciar el manejador de errores
    error_handler = ErrorHandler()

    # 2. Instanciar el Scanner pasando el error_handler
    scanner = Scanner(code, error_handler)

    # 3. Escanear tokens
    tokens = scanner.scan_tokens()

    # 4. Mostrar tokens reconocidos y probar los métodos clasificadores de Token
    print("\n=== TOKENS GENERADOS ===")
    for token in tokens:
        etiquetas = []
        if token.is_arithmetic_operator():
            etiquetas.append("OP_ARITMETICO")
        if token.is_comparison_operator():
            etiquetas.append("OP_COMPARACION")
        if token.is_logical_operator():
            etiquetas.append("OP_LOGICO")
        if token.is_grouping():
            etiquetas.append("AGRUPACION")
        if token.is_delimiter():
            etiquetas.append("DELIMITADOR")
        if token.is_closing_keyword():
            etiquetas.append("CIERRE_BLOQUE")

        extra = f" -> [{', '.join(etiquetas)}]" if etiquetas else ""
        print(f"{token}{extra}")

    # 5. Imprimir errores y advertencias formateados con contexto de código
    ErrorReporter.print_errors(
        error_handler.errores,
        error_handler.warnings,
        source_code=code
    )

    # 6. Resumen de estado
    if error_handler.has_errores:
        print("\n⚠️ El análisis léxico encontró errores. La ejecución posterior se ha detenido.")
    else:
        print("\n✅ Análisis léxico completado sin errores.")


if __name__ == "__main__":
    main()
