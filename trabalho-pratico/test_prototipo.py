"""Testa a decisão do modelo e o formulário local."""

from contextlib import contextmanager
import os
from pathlib import Path
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

from app import comparar, servidor_local
from estudo_complexidade import treinar_demonstracao
from triagem import CACHE, decisao

A = "O uso de protetor solar é outra medida preventiva."
B = "Usar protetor solar é outra medida para evitar problemas causados pelo sol."


@contextmanager
def formulario(modelo):
    with servidor_local(modelo, 0, 0) as servidor:
        thread = Thread(target=servidor.serve_forever)
        thread.start()
        try:
            yield f"http://127.0.0.1:{servidor.server_port}"
        finally:
            servidor.shutdown()
            thread.join()


class TesteTriagem(unittest.TestCase):
    def test_limite_e_sinal(self):
        for m in (-0.7, -0.2, 0.0, 0.2, 0.7):
            with self.subTest(margem=m):
                self.assertEqual(decisao(m, 0.7), "revisar")
        self.assertEqual(decisao(0.71, 0.7), "A")
        self.assertEqual(decisao(-0.71, 0.7), "B")


class TesteModelo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        dataset = os.environ.get("PLN_DATASET")
        cache = Path(os.environ.get("PLN_CACHE", str(CACHE)))
        cls.modelo = treinar_demonstracao(dataset, cache)

    def test_inversao(self):
        r_ab, m_ab = comparar(self.modelo, 0, A, B)
        r_ba, m_ba = comparar(self.modelo, 0, B, A)
        self.assertNotAlmostEqual(m_ab, 0.0)
        self.assertAlmostEqual(m_ab, -m_ba, places=9)
        self.assertEqual({r_ab, r_ba}, {"A frase A parece ser a original.",
                                       "A frase B parece ser a original."})
        r, _ = comparar(self.modelo, abs(m_ab), A, B)
        self.assertIn("Encaminhar", r)

    def test_iguais(self):
        r, m = comparar(self.modelo, 0, A, A.upper().replace(" ", "  "))
        self.assertEqual(m, 0)
        self.assertIn("iguais", r)

    def test_texto_invalido(self):
        for frase in ("  ", "2026 ... ", "a" * 2001):
            with self.subTest(frase=frase[:10]):
                with self.assertRaises(ValueError):
                    comparar(self.modelo, 0, A, frase)

    def test_formulario(self):
        with formulario(self.modelo) as url:
            with urlopen(url, timeout=5) as r:
                self.assertIn("Comparar frases", r.read().decode())
            with urlopen(url, data=urlencode({"a": A, "b": B}).encode(), timeout=5) as r:
                self.assertIn("parece ser a original", r.read().decode())
            invalido = {"a": " ", "b": "B <i>texto</i>"}
            with self.assertRaises(HTTPError) as ctx:
                urlopen(url, data=urlencode(invalido).encode(), timeout=5)
            with ctx.exception as erro:
                self.assertEqual(erro.code, 400)
                resposta = erro.read().decode()
            self.assertIn("pelo menos uma palavra", resposta)
            self.assertIn("B &lt;i&gt;texto&lt;/i&gt;", resposta)


if __name__ == "__main__":
    unittest.main()
