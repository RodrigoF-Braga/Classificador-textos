"""Cruza as previsões fora do treino e avalia comprimento e triagem."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np

EPS = 1e-10
SEEDS = (42, 123, 2026)


def ler(path):
    with path.open(encoding="utf-8", newline="") as f:
        linhas = list(csv.DictReader(f))
    tabela = {(int(r["par_id"]), int(r["semente"])): r for r in linhas}
    if len(tabela) != len(linhas):
        raise ValueError("Par e repetição duplicados")
    return tabela


def acerto(m):
    return np.where(m > EPS, 1., np.where(m < -EPS, 0., .5))


def analisar(base, triagem):
    x, y = ler(base), ler(triagem)
    ids = sorted({i for i, _ in x})
    chaves = [(i, s) for i in ids for s in SEEDS]
    if set(x) != set(y) or set(x) != set(chaves):
        raise ValueError("As previsões não cobrem os mesmos pares e repetições")
    campos = ("documento", "grupo", "parte", "n_original", "n_simplificada")
    for k in chaves:
        if any(x[k][c] != y[k][c] for c in campos) or not np.isclose(
                float(x[k]["hibrido"]), float(y[k]["hibrido"]), atol=1e-8, rtol=0):
            raise ValueError(f"Divisões ou previsões diferentes: {k}")
    def coluna(c):
        return np.array([float(x[k][c]) for k in chaves]).reshape(-1, 3)
    delta = coluna("n_simplificada")[:, 0] - coluna("n_original")[:, 0]
    grupos = np.array([x[i, SEEDS[0]]["grupo"] for i in ids])
    docs = np.array([x[i, SEEDS[0]]["documento"] for i in ids])
    modelos = {c: acerto(coluna(c)).mean(axis=1)
               for c in ("regra_comprimento", "superficie", "hibrido")}
    estratos = {}
    for nome, mask in [("mais curta", delta < 0), ("igual", delta == 0),
                       ("mais longa", delta > 0), ("igual ou maior", delta >= 0),
                       ("todos", np.ones(len(delta), bool))]:
        dif = (modelos["hibrido"] - modelos["superficie"])[mask]
        unicos, inv = np.unique(grupos[mask], return_inverse=True)
        ix = np.random.default_rng(7301).integers(len(unicos), size=(2000, len(unicos)))
        boot = np.bincount(inv, weights=dif)[ix].sum(axis=1) / np.bincount(inv)[ix].sum(axis=1)
        estratos[nome] = dict(pares=int(mask.sum()), documentos=len(set(docs[mask])),
                              **{c: float(v[mask].mean()) for c, v in modelos.items()},
                              ganho_pp=float(dif.mean()*100),
                              ic95_pp=np.quantile(100*boot, [.025, .975]).tolist())
    m = coluna("hibrido").ravel()
    politicas = {}
    for t in (0, 10, 20):
        d = np.full(len(m), True)
        if t:
            dec = np.array([y[k][f"decisao_{t}"] for k in chaves])
            d = dec != "revisar"
            if np.any(dec[d] != np.where(m[d] > EPS, "A", "B")) or np.any(abs(m[d]) <= EPS):
                raise ValueError("Sinal incompatível com decisão")
        politicas[t] = dict(decisoes=int(d.sum()), encaminhadas=int((~d).sum()),
                            cobertura=float(d.mean()), acuracia=float(acerto(m[d]).mean()),
                            erros_mantidos=int((m[d] < -EPS).sum()),
                            erros_encaminhados=int((m[~d] < -EPS).sum()),
                            empates_encaminhados=int((abs(m[~d]) <= EPS).sum()))
    return {"comprimento": estratos, "triagem": politicas}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", type=Path, default=Path("estudo/predicoes_oof.csv"))
    p.add_argument("--triagem", type=Path, required=True)
    args = p.parse_args()
    print(json.dumps(analisar(args.base, args.triagem), ensure_ascii=False, indent=2))
