# CyberScript — Analizador Léxico

**CyberScript** es un lenguaje de dominio específico para escribir los cobros del punto de venta de un **cibercafé**
(impresiones, escaneos, renta de equipo, descuentos). Este repositorio contiene su **analizador léxico**, que convierte un
programa `.cyber` en una lista de tokens y reporta los errores léxicos con línea y columna.

## Información del Curso

- **Materia:** Programación de Sistemas de Base I
- **Institución:** Universidad Autónoma de Tamaulipas
- **Semestre:** 2026-3
- **Profesor:** Dr. Muñoz Quintero Dante Adolfo

## Integrantes del Equipo

| Nombre | Matrícula |
|---|---|
| Rodríguez Hernández Juan Julián | a2223330187 |
| Luis Fernando Ortega Resendiz | 2183330150 |
| Tinajero Guzmán Marco Axel | 2203330165 |
| Mendoza Gómez Gerardo Agustín | 2203330151 |
| Rodrigo Solbes Davalos | a2223330199 |

## Descripción del Lenguaje

- Instrucciones terminadas en `;`, bloques cerrados con palabras `fin_si`, `fin_mientras`, `fin_para`, `fin_repetir`.
- Tipos: `entero`, `flotante`, `booleano`, `cadena`.
- Comandos del punto de venta: `imprimir(...)`, `vender(producto, cantidad)`, `cobrar(total)`, `descuento(porcentaje)`.
- Control: `si ... entonces ... sino ... fin_si`, `mientras ... hacer ... fin_mientras`, `para ... hacer ... fin_para`, `repetir ... fin_repetir`, `funcion nombre(...) { ... }`.
- Comentarios de una línea con `//`. Extensión de archivo: `.cyber`.

```
// Descuento para estudiantes del cibercafe
flotante total = 150.00;
booleano estudiante = verdadero;

si (estudiante == verdadero y total >= 100.00) entonces
    total = total - (total * 0.15);
    descuento(15);
sino
    imprimir("Sin descuento");
fin_si;

cobrar(total);
```

## Tokens Reconocidos

| Categoría | Ejemplos | Patrón (expresión regular) |
|---|---|---|
| KEYWORD | `entero` `si` `fin_si` `mientras` `imprimir` `cobrar` | lista fija de palabras reservadas |
| IDENTIFIER | `total` `cant_copias` `_tmp` `precio2` | `[a-zA-Z_][a-zA-Z0-9_]*` |
| NUMBER | `42` `2.50` `0.15` | `[0-9]+` y `[0-9]+\.[0-9]+` |
| STRING | `"Total a cobrar"` `"Caja\t1\n"` | `"([^"\\\n]\|\\[nt"\\])*"` |
| BOOLEAN | `verdadero` `falso` | palabras reservadas |
| OPERATOR | `+ - * / % = == != < > <= >= ! y o` | símbolos y palabras |
| DELIMITER | `; , : . ( ) { } [ ]` | símbolos |

**Errores léxicos detectados** (cada uno con línea, columna y descripción):

| Código | Error | Ejemplo |
|---|---|---|
| LEX001 | Símbolo desconocido | `x = 10 $ 2;` `a & b` `?` |
| LEX002 | Cadena sin cerrar | `imprimir("hola` |
| LEX003 | Número inválido | `2.50.99`  `3.` |
| LEX004 | Escape desconocido *(advertencia)* | `"Cliente\zVIP"` |
| LEX005 | Identificador inválido | `123abc` `@var` `$precio` `año` |
| LEX006 | Identificador > 31 caracteres *(advertencia)* | `nombre_de_variable_demasiado_largo_cyber` |

## Estructura del repositorio

```
analizador-lexico-cyberscript/
├── README.md  .gitignore  LICENSE
├── src/
│   ├── main.py      ← punto de entrada (CLI)
│   ├── lexer.py     ← lógica central del analizador léxico
│   ├── tokens.py    ← tipos de token, categorías y palabras reservadas
│   └── errors.py    ← catálogo, manejo y reporte de errores léxicos
├── grammar/cyberscript.lex   ← reglas léxicas en notación Flex
├── tests/
│   ├── valid/       ← programas válidos (.cyber)
│   ├── invalid/     ← programas con errores léxicos (.cyber)
│   └── test_lexer.py← 16 pruebas automáticas
├── salidas/         ← salida (.txt) generada para cada programa de prueba
├── docs/  entregable_final.pdf, diagrama_automata.png
└── capturas/        ← captura01.png ... captura06.png
```

## Cómo ejecutar

Requisito: **Python 3.10 o superior** (sin librerías externas).

Extrae el ZIP y abre una terminal dentro de la carpeta `analizador-lexico-cyberscript`, donde se encuentran este README, `src/` y `tests/`. Si descargaste el repositorio completo, entra primero en la carpeta del proyecto.

```bash
# Analizar un programa
python src/main.py tests/valid/venta_simple.cyber

# Analizar y guardar la salida en un .txt
python src/main.py tests/invalid/errores_simbolos.cyber -o salidas/mi_salida.txt

# Analizar TODOS los programas de tests/ y regenerar salidas/
python src/main.py --todos

# Ejecutar las pruebas automáticas
python -m unittest discover -s tests -v
```

Al analizar un archivo, el programa devuelve `0` si termina sin errores léxicos y `1` si encuentra errores. La opción `--todos` procesa también las muestras inválidas, imprime el resultado de cada archivo y devuelve `0` al terminar el lote.

## Ejemplos de uso

**Entrada** `tests/invalid/errores_simbolos.cyber` (primeras líneas):

```
// Prueba de simbolos no permitidos
entero copias = 10;
flotante precio = 2.50;
flotante total = copias @ precio;
flotante descuento_total = total $ 2;
```

**Salida** (fragmento real; completa en `salidas/invalid_errores_simbolos.txt`):

```
Token List:
    1: (KEYWORD, "entero")             TIPO_ENTERO      [L2:C1]
    2: (IDENTIFIER, "copias")          ID               [L2:C8]
    3: (OPERATOR, "=")                 ASIGNACION       [L2:C15]
    4: (NUMBER, "10")                  NUMERO_ENTERO    [L2:C17]
    5: (DELIMITER, ";")                PUNTO_COMA       [L2:C19]
   ...
Error List:
  Línea 4, Columna 25: Símbolo desconocido '@' detectado.
  Línea 5, Columna 34: Símbolo desconocido '$' detectado.

Detalle (código y ubicación):
  [LEX001 ERROR] Línea 4, Columna 25: Símbolo desconocido '@' detectado.
        4 | flotante total = copias @ precio;
          |                         ^
```

La documentación completa (especificación, código, capturas y conclusiones) está en
[`docs/entregable_final.pdf`](docs/entregable_final.pdf).
