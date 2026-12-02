"""
Pruebas automáticas del analizador léxico de CyberScript.
Ejecutar desde la raíz del repositorio:   python -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from errors import ErrorHandler          # noqa: E402
from lexer import Lexer                  # noqa: E402
from tokens import Categoria, TokenType  # noqa: E402


def lex(fuente):
    h = ErrorHandler()
    toks = [t for t in Lexer(fuente, h).tokenize() if t.type is not TokenType.EOF]
    return toks, h


class TestTokensValidos(unittest.TestCase):
    def test_palabras_reservadas_vs_identificadores(self):
        toks, h = lex("si sitio fin_si fin_sin entero enteros")
        self.assertEqual([t.type for t in toks],
                         [TokenType.SI, TokenType.ID, TokenType.FIN_SI, TokenType.ID,
                          TokenType.TIPO_ENTERO, TokenType.ID])
        self.assertFalse(h.has_errores)

    def test_identificadores_validos(self):
        toks, _ = lex("variable1 my_function _tmp total2026")
        self.assertTrue(all(t.categoria is Categoria.IDENTIFIER for t in toks))

    def test_numeros(self):
        toks, h = lex("42 2.50 0 0.15")
        self.assertEqual([(t.type, t.valor) for t in toks],
                         [(TokenType.NUMERO_ENTERO, 42), (TokenType.NUMERO_FLOTANTE, 2.5),
                          (TokenType.NUMERO_ENTERO, 0), (TokenType.NUMERO_FLOTANTE, 0.15)])
        self.assertFalse(h.has_errores)

    def test_operadores_dos_caracteres(self):
        toks, _ = lex("== != <= >= = ! < >")
        self.assertEqual([t.lexema for t in toks], ["==", "!=", "<=", ">=", "=", "!", "<", ">"])
        self.assertTrue(all(t.is_operator() for t in toks))

    def test_delimitadores(self):
        toks, _ = lex("; , ( ) { } [ ] : .")
        self.assertTrue(all(t.categoria is Categoria.DELIMITER for t in toks))

    def test_cadena_y_escapes(self):
        toks, h = lex('"Total:\\t$15\\n"')
        self.assertEqual(toks[0].type, TokenType.CADENA)
        self.assertEqual(toks[0].valor, "Total:\t$15\n")
        self.assertFalse(h.has_errores)
        self.assertFalse(h.advertencias)

    def test_comentario_ignorado_y_lineas(self):
        toks, _ = lex("// comentario\nentero x = 1; // otro\ncobrar(x);")
        self.assertEqual(toks[0].lexema, "entero")
        self.assertEqual((toks[0].linea, toks[0].columna), (2, 1))
        self.assertEqual((toks[-2].lexema, toks[-2].linea), (")", 3))

    def test_programas_validos_sin_errores(self):
        for ruta in sorted((RAIZ / "tests" / "valid").glob("*.cyber")):
            with self.subTest(programa=ruta.name):
                _, h = lex(ruta.read_text(encoding="utf-8"))
                self.assertFalse(h.has_errores, [str(e) for e in h.errores])


class TestErroresLexicos(unittest.TestCase):
    def assertError(self, fuente, codigo, linea, columna):
        _, h = lex(fuente)
        self.assertTrue(h.errores, "se esperaba un error")
        e = h.errores[0]
        self.assertEqual((e.code.codigo, e.linea, e.columna), (codigo, linea, columna), str(e))

    def test_simbolo_desconocido(self):
        self.assertError("x = 10 $ 2;", "LEX001", 1, 8)
        self.assertError("x = 1;\ny = a & b;", "LEX001", 2, 7)

    def test_identificador_inicia_con_digito(self):
        self.assertError("entero 123abc = 5;", "LEX005", 1, 8)

    def test_identificador_inicia_con_simbolo(self):
        self.assertError("y = @var + 1;", "LEX005", 1, 5)

    def test_identificador_con_letra_no_ascii(self):
        self.assertError("entero año = 1;", "LEX005", 1, 8)

    def test_numero_invalido(self):
        self.assertError("flotante p = 2.50.99;", "LEX003", 1, 14)
        self.assertError("r = 3. + 2;", "LEX003", 1, 5)

    def test_cadena_sin_cerrar_no_detiene_el_analisis(self):
        toks, h = lex('imprimir("hola\ncobrar(total);')
        self.assertEqual(h.errores[0].code.codigo, "LEX002")
        self.assertIn("cobrar", [t.lexema for t in toks])   # siguió con la línea 2

    def test_varios_errores_en_una_ejecucion(self):
        _, h = lex("a = 1 $ 2;\nentero 9x = 0;\nb = #c;")
        self.assertEqual([e.code.codigo for e in h.errores], ["LEX001", "LEX005", "LEX005"])

    def test_programas_invalidos_reportan_errores(self):
        for ruta in sorted((RAIZ / "tests" / "invalid").glob("*.cyber")):
            with self.subTest(programa=ruta.name):
                _, h = lex(ruta.read_text(encoding="utf-8"))
                self.assertTrue(h.has_errores)


if __name__ == "__main__":
    unittest.main(verbosity=2)
