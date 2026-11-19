"""Calibra limiares de revisão com validação interna por documento."""

import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np
from sklearn.model_selection import GroupKFold
from threadpoolctl import threadpool_limits

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from estudo_complexidade import (
    CS, DATA_SHA256, EPS, SEMENTES, acertos, ajustar, construir_design,
    grupos_sem_vazamento, ler_pares, matriz_atributos, verificar_divisao,
)

TAXAS = (10, 20)
CACHE = Path(".cache-complexidade/atributos.json")


def decisao(margem, limiar=0.0):
    """Retorna o lado previsto ou encaminha pares com margem pequena."""
    if abs(margem) <= max(limiar, EPS):
        return "revisar"
    return "A" if margem > 0 else "B"


def calibrar(pares, grupos, dif, treino, semente, candidatos=CS):
    """Estima C e os limiares a partir de margens internas fora do treino."""
    inner = GroupKFold(n_splits=3, shuffle=True, random_state=semente)
    margens = np.full((len(candidatos), len(treino)), np.nan)
    divisoes = []
    for tr, va in inner.split(treino, groups=grupos[treino]):
        it, iv = treino[tr], treino[va]
        verificar_divisao(pares, grupos, it, iv)
        design, _ = construir_design(pares, dif, it, iv)
        xt, xv = design["hibrido"]
        for j, c in enumerate(candidatos):
            margens[j, va] = ajustar(xt, c).decision_function(xv)
        divisoes.append({"validacao_grupos": sorted(set(grupos[iv])), "validacao_pares": len(iv)})
    if not np.isfinite(margens).all():
        raise ValueError("A validação interna não produziu todas as margens.")
    medias = acertos(margens).mean(axis=1)
    melhor = int(np.argmax(medias))
    amplitudes = np.abs(margens[melhor])
    limiares = {taxa: float(np.quantile(amplitudes, taxa / 100)) for taxa in TAXAS}
    return {
        "C": candidatos[melhor],
        "acuracias_internas": dict(zip(candidatos, medias.tolist())),
        "limiares": limiares,
        "divisoes_internas": divisoes,
    }


def avaliar_fora_treino(dataset, cache, saida):
    """Refaz as divisões do seminário e exporta margens e decisões de teste."""
    pares, _ = ler_pares(dataset)
    grupos = np.asarray(grupos_sem_vazamento(pares))
    a, b, _ = matriz_atributos(pares, cache)
    dif = a - b
    ajustes = []
    registros = []
    with threadpool_limits(limits=1):
        for seed in SEMENTES:
            outer = GroupKFold(n_splits=5, shuffle=True, random_state=seed)
            for parte, (treino, teste) in enumerate(outer.split(dif, groups=grupos)):
                verificar_divisao(pares, grupos, treino, teste)
                # O teste externo ainda não foi usado na escolha de C e dos limiares.
                ajuste = calibrar(pares, grupos, dif, treino, seed + parte + 1000)
                design, _ = construir_design(pares, dif, treino, teste)
                xt, xv = design["hibrido"]
                margens = ajustar(xt, ajuste["C"]).decision_function(xv)
                ajustes.append({"semente": seed, "parte": parte,
                                "teste_grupos": sorted(set(grupos[teste])), **ajuste})
                for i, m in zip(teste, margens):
                    registros.append((
                        i, pares[i][0], grupos[i], seed, parte, int(a[i, 0]), int(b[i, 0]),
                        format(m, ".17g"),
                        *(decisao(m, ajuste["limiares"][taxa]) for taxa in TAXAS),
                    ))
                print(f"Semente {seed}, parte {parte + 1}/5 concluída.", flush=True)
    registros.sort(key=lambda r: (r[3], r[0]))
    saida.mkdir(parents=True, exist_ok=True)
    with (saida / "triagem_oof.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["par_id", "documento", "grupo", "semente", "parte", "n_original",
                    "n_simplificada", "hibrido", *(f"decisao_{t}" for t in TAXAS)])
        w.writerows(registros)
    meta = {"corpus_sha256": DATA_SHA256, "taxas_alvo_de_revisao_pct": list(TAXAS),
            "ajustes": ajustes}
    (saida / "limiares.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dataset", type=Path, help="Cópia local do corpus; omita para baixar.")
    p.add_argument("--cache", type=Path, default=CACHE)
    p.add_argument("--saida", type=Path, required=True)
    args = p.parse_args()
    avaliar_fora_treino(args.dataset, args.cache, args.saida)


if __name__ == "__main__":
    main()
