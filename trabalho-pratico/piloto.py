"""Confere as previsões do seminário e gera as fichas da revisão."""
import argparse
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from classificar_complexidade import PALAVRA, grupos_sem_vazamento, ler_pares

SEMENTES = {42, 123, 2026}
ESTRATOS = ("mais curta", "mesmo tamanho", "mais longa")


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def conferir(pares, grupos, arquivo):
    vistos = set()
    partes = defaultdict(set)
    with arquivo.open(encoding="utf-8", newline="") as entrada:
        for linha in csv.DictReader(entrada):
            i, semente, parte = (int(linha[c]) for c in ("par_id", "semente", "parte"))
            exigir(0 <= i < len(pares), f"Par inexistente: {i}")
            exigir(semente in SEMENTES and parte in range(5), f"Divisão inválida: {linha}")
            exigir((i, semente) not in vistos, f"Previsão repetida: {i}, {semente}")
            vistos.add((i, semente))
            doc, ori, nat = pares[i]
            exigir((linha["documento"], linha["grupo"]) == (doc, grupos[i]),
                   f"Documento ou grupo divergente no par {i}")
            n_ori, n_nat = [len(PALAVRA.findall(t)) for t in (ori, nat)]
            exigir((int(linha["n_original"]), int(linha["n_simplificada"])) == (n_ori, n_nat),
                   f"Contagem de palavras divergente no par {i}")
            exigir(float(linha["regra_comprimento"]) == n_ori - n_nat,
                   f"Orientação da regra divergente no par {i}")
            for nome in ("superficie", "hibrido"):
                exigir(math.isfinite(float(linha[nome])), f"Margem inválida no par {i}: {nome}")
            partes[semente, grupos[i]].add(parte)
    exigir(len(vistos) == len(pares) * len(SEMENTES), "Faltam previsões")
    exigir(all(len(p) == 1 for p in partes.values()), "Grupo aparece em partes diferentes")
    exigir(all(set().union(*(p for (s, _), p in partes.items() if s == seed)) == set(range(5))
               for seed in SEMENTES), "Há parte externa vazia")
    return len(vistos)


def escrever_csv(caminho, cabecalho, linhas):
    with caminho.open("w", newline="", encoding="utf-8-sig") as arquivo:
        w = csv.writer(arquivo)
        w.writerow(cabecalho)
        w.writerows(linhas)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", type=Path, help="Cópia local do corpus; omita para baixar.")
    ap.add_argument("--predicoes", type=Path, default=Path("estudo/predicoes_oof.csv"))
    ap.add_argument("--saida", type=Path, required=True)
    args = ap.parse_args()
    pares, _ = ler_pares(args.dataset)
    grupos = grupos_sem_vazamento(pares)
    n_pred = conferir(pares, grupos, args.predicoes)
    por_estrato = {e: [] for e in ESTRATOS}
    for i, (_, ori, nat) in enumerate(pares):
        a, b = (len(PALAVRA.findall(t)) for t in (ori, nat))
        estrato = "mais curta" if b < a else "mais longa" if b > a else "mesmo tamanho"
        por_estrato[estrato].append(i)

    def contagens(ids):
        docs = Counter(pares[i][0] for i in ids)
        return {"pares": len(ids), "documentos": len(docs),
                "grupos": len({grupos[i] for i in ids}),
                "max_pares_por_documento": max(docs.values(), default=0)}

    resumo = {e: contagens(ids) for e, ids in por_estrato.items()}
    resumo["igual ou maior"] = contagens(por_estrato[ESTRATOS[1]] + por_estrato[ESTRATOS[2]])
    resumo["total"] = contagens(range(len(pares)))
    rng = random.Random(27119)
    # Sortear sem repetir documentos ou grupos de frases compartilhadas.
    usados = set()
    amostra = []
    for e in sorted(ESTRATOS, key=lambda x: len(por_estrato[x])):
        candidatos = por_estrato[e][:]
        rng.shuffle(candidatos)
        n = 0
        for i in candidatos:
            if grupos[i] in usados:
                continue
            usados.add(grupos[i])
            amostra.append((i, e))
            n += 1
            if n == 10:
                break
        exigir(n == 10, f"Amostra insuficiente: {e}")
    rng.shuffle(amostra)
    args.saida.mkdir(parents=True, exist_ok=True)
    chave = []
    fichas = [[], []]
    for j, (i, e) in enumerate(amostra, 1):
        codigo = f"P{j:02}"
        doc, ori, nat = pares[i]
        lados = []
        for ficha in fichas:
            ori_em_a = bool(rng.getrandbits(1))
            lados.append("A" if ori_em_a else "B")
            a, b = (ori, nat) if ori_em_a else (nat, ori)
            ficha.append((codigo, a, b, "", ""))
        chave.append((codigo, i, doc, e, *lados))
    for j, ficha in enumerate(fichas, 1):
        rng.shuffle(ficha)
        escrever_csv(args.saida / f"Ficha_{j}.csv",
                     ("par", "frase_a", "frase_b", "mais_simples", "justificativa"), ficha)
    escrever_csv(args.saida / "gabarito.csv",
                 ("par", "par_id", "documento", "estrato", "original_ficha_1", "original_ficha_2"),
                 chave)
    print(json.dumps({"previsoes_conferidas": n_pred, "contagens": resumo,
                      "amostra": dict(Counter(e for _, e in amostra))},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
