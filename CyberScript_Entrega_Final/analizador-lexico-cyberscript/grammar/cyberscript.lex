/* =========================================================================
 * cyberscript.lex — Especificación léxica de CyberScript (notación Flex)
 * -------------------------------------------------------------------------
 * El lexer del proyecto está implementado a mano en Python (src/lexer.py).
 * Este archivo documenta, en la notación estándar de Flex, las MISMAS reglas
 * léxicas que implementa ese código, regla por regla.
 *
 * Resolución de ambigüedades (igual que Flex):
 *   1) Coincidencia más larga: "<=" gana a "<";  2.50 gana a 2 + "." + 50.
 *   2) Empate de longitud: gana la regla escrita primero. Por eso las
 *      palabras reservadas aparecen ANTES de {ID}. (En lexer.py se logra igual
 *      reconociendo {ID} completo y consultando PALABRAS_RESERVADAS.)
 * ========================================================================= */

DIGITO          [0-9]
LETRA           [a-zA-Z_]
ID              {LETRA}({LETRA}|{DIGITO})*
ENTERO          {DIGITO}+
FLOTANTE        {DIGITO}+"."{DIGITO}+
ESCAPE          \\[nt"\\]
CADENA          \"([^"\\\n]|{ESCAPE})*\"
BLANCO          [ \t\r]+

/* --- Patrones de ERROR (se reportan, no generan token) --- */
ID_DIGITO       {DIGITO}+{LETRA}({LETRA}|{DIGITO})*      /* 123abc   LEX005 */
ID_SIMBOLO      [@$#]{LETRA}({LETRA}|{DIGITO})*          /* @var     LEX005 */
NUM_PUNTOS      {DIGITO}+"."{DIGITO}+("."{DIGITO}+)+     /* 2.50.99  LEX003 */
NUM_SIN_DEC     {DIGITO}+"."                             /* 3.       LEX003 */
CADENA_ABIERTA  \"([^"\\\n]|\\.)*                        /* "hola    LEX002 */

%%

{BLANCO}            { /* ignorar */ }
\n                  { linea++; columna = 1; }
"//".*              { /* comentario de una línea: ignorar */ }

 /* Tipos de dato */
"entero"            { return TIPO_ENTERO; }
"flotante"          { return TIPO_FLOTANTE; }
"booleano"          { return TIPO_BOOLEANO; }
"cadena"            { return TIPO_CADENA; }

 /* Comandos del punto de venta */
"imprimir"          { return IMPRIMIR; }
"vender"            { return VENDER; }
"cobrar"            { return COBRAR; }
"descuento"         { return DESCUENTO; }

 /* Estructuras de control y funciones */
"si"                { return SI; }
"entonces"          { return ENTONCES; }
"sino"              { return SINO; }
"fin_si"            { return FIN_SI; }
"mientras"          { return MIENTRAS; }
"hacer"             { return HACER; }
"fin_mientras"      { return FIN_MIENTRAS; }
"para"              { return PARA; }
"fin_para"          { return FIN_PARA; }
"repetir"           { return REPETIR; }
"fin_repetir"       { return FIN_REPETIR; }
"funcion"           { return FUNCION; }

 /* Operadores lógicos como palabra y literales booleanos */
"y"                 { return AND; }
"o"                 { return OR; }
"verdadero"|"falso" { return BOOLEANO; }

 /* Errores que deben probarse antes que los patrones válidos más cortos */
{NUM_PUNTOS}        { error(LEX003, "Número inválido"); }
{NUM_SIN_DEC}       { error(LEX003, "Número inválido"); }
{ID_DIGITO}         { error(LEX005, "Identificador inválido: inicia con dígito"); }
{ID_SIMBOLO}        { error(LEX005, "Identificador inválido: inicia con símbolo"); }

 /* Literales e identificadores */
{FLOTANTE}          { return NUMERO_FLOTANTE; }
{ENTERO}            { return NUMERO_ENTERO; }
{CADENA}            { return CADENA; }
{CADENA_ABIERTA}    { error(LEX002, "Cadena sin cerrar"); }
{ID}                { return ID; }

 /* Operadores (los de dos caracteres ganan por coincidencia más larga) */
"=="                { return IGUAL; }
"!="                { return DIFERENTE; }
"<="                { return MENOR_IGUAL; }
">="                { return MAYOR_IGUAL; }
"="                 { return ASIGNACION; }
"<"                 { return MENOR; }
">"                 { return MAYOR; }
"!"                 { return NOT; }
"+"                 { return SUMA; }
"-"                 { return RESTA; }
"*"                 { return MULTIPLICACION; }
"/"                 { return DIVISION; }
"%"                 { return MODULO; }

 /* Delimitadores y agrupación */
";"                 { return PUNTO_COMA; }
","                 { return COMA; }
":"                 { return DOS_PUNTOS; }
"."                 { return PUNTO; }
"("                 { return PAREN_IZQ; }
")"                 { return PAREN_DER; }
"{"                 { return LLAVE_IZQ; }
"}"                 { return LLAVE_DER; }
"["                 { return CORCHETE_IZQ; }
"]"                 { return CORCHETE_DER; }

 /* Cualquier otro carácter: símbolo desconocido (modo pánico, avanza 1) */
.                   { error(LEX001, "Símbolo desconocido"); }

%%
