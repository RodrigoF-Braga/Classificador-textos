"""Testes das garantias que afetam a validade do experimento."""
import csv
import json
from pathlib import Path
import unittest

import numpy as np

from classificar_complexidade import grupos_sem_vazamento
from estudo_complexidade import (acertos, ajustar, bootstrap_grupos,
                                construir_design, metricas, verificar_divisao)


class ProtocoloTests(unittest.TestCase):
    def test_producoes_com_frase_repetida_ficam_juntas(self):
        pares = [("d1", "A FRASE.", "Uma frase."), ("d2", "a frase.", "Outra frase."),
                 ("d3", "Sentença nova.", "Texto novo.")]
        grupos = np.asarray(grupos_sem_vazamento(pares))
        self.assertEqual(grupos[0], grupos[1])
        self.assertNotEqual(grupos[0], grupos[2])
        with self.assertRaises(AssertionError):
            verificar_divisao(pares, grupos, np.array([0]), np.array([1]))
        verificar_divisao(pares, grupos, np.array([0, 1]), np.array([2]))

    def test_simetria_e_empate_nao_favorecem_posicao(self):
        x = np.array([[1., 2.], [2., -1.], [3., 1.]])
        model = ajustar(x, 1.)
        self.assertTrue(np.allclose(model.decision_function(x), -model.decision_function(-x)))
        self.assertEqual(metricas(np.array([1., -1., 0.]))["acuracia_pareada"], .5)
        self.assertEqual(acertos(np.array([0.]))[0], .5)

    def test_tfidf_nao_aprende_vocabulario_do_teste(self):
        pares = [("d1", "abacate verde", "banana madura"),
                 ("d2", "abacate verde", "banana madura"),
                 ("d3", "jurisprudência inédita", "embarcação rara")]
        design, vocab = construir_design(pares, np.zeros((3, 18)), np.array([0, 1]), np.array([2]))
        self.assertGreater(vocab, 0)
        self.assertGreater(design["tfidf"][0].nnz, 0)
        self.assertEqual(design["tfidf"][1].nnz, 0)

    def test_bootstrap_preserva_escore_constante(self):
        interval = bootstrap_grupos(np.repeat(.75, 5), np.array(["a", "a", "b", "c", "c"]), vezes=100)
        self.assertEqual(interval, [.75, .75])

    def test_relatorio_concorda_com_predicoes_salvas(self):
        base = Path(__file__).parent / "estudo"
        if not (base / "resultados.json").exists():
            self.skipTest("Execute o estudo antes da auditoria de resultados.")
        r = json.loads((base / "resultados.json").read_text())
        with (base / "predicoes_oof.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), r["dados"]["pares"] * 3)
        self.assertEqual(len({(x["par_id"], x["semente"]) for x in rows}), len(rows))
        for seed in r["avaliacao"]["sementes"]:
            docs = {}
            for x in rows:
                if int(x["semente"]) == seed:
                    docs.setdefault(x["grupo"], set()).add(x["parte"])
            self.assertTrue(all(len(s) == 1 for s in docs.values()))
        for nome, res in r["resultados"].items():
            acc = acertos(np.array([float(x[nome]) for x in rows])).mean()
            self.assertAlmostEqual(acc, res["acuracia"], places=12)


if __name__ == "__main__":
    unittest.main()
