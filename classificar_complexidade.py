"""Comparação pareada de frases em português no PorSimplesSent (ORI→NAT)."""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import unicodedata
from urllib.request import urlopen

import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

DATA_URL = (
    "https://raw.githubusercontent.com/sidleal/porsimplessent/"
    "c0b7bb6ccda6b40ebd7f5524b08a5699b2266ffe/pss/pss3_align_no_splits_ori_nat.tsv"
)
DATA_SHA256 = "eefe437715ec39f39f9113d317e6dd4a0f7c9d9c03211a16a3562f179e3ac323"
PALAVRA = re.compile(r"[^\W\d_]+(?:[-’'][^\W\d_]+)*", re.UNICODE)
SEED = 42
FEATURES = ["palavras", "letras_por_palavra", "fracao_longa", "ttr"]


def chave(texto):
    """Normalização usada apenas para detectar repetições e evitar vazamento."""
    return " ".join(unicodedata.normalize("NFKC", texto).casefold().split())


def medidas(texto):
    palavras = PALAVRA.findall(texto)
    n = len(palavras)
    if n == 0:
        raise ValueError("Informe uma frase com pelo menos uma palavra.")
    letras = [sum(c.isalpha() for c in palavra) for palavra in palavras]
    return np.array([n, np.mean(letras), np.mean(np.array(letras) >= 7),
                     len({p.casefold() for p in palavras}) / n])


def ler_pares(arquivo=None):
    if arquivo is not None:
        raw = Path(arquivo).read_bytes()
    else:
        with urlopen(DATA_URL, timeout=30) as resposta:
            raw = resposta.read(2_000_000)
    if hashlib.sha256(raw).hexdigest() != DATA_SHA256:
        raise ValueError("O arquivo não corresponde à versão fixada do PorSimplesSent.")
    linhas = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")),
                                delimiter="\t", quoting=csv.QUOTE_NONE))
    pares = []
    vistos = set()
    for linha in linhas:
        if (linha["level"], linha["changed"], linha["split"]) != ("ORI->NAT", "S", "N"):
            continue
        a, b = linha["sentence_text_from"], linha["sentence_text_to"]
        ka, kb = chave(a), chave(b)
        if ka == kb or not PALAVRA.search(a) or not PALAVRA.search(b):
            continue
        # Remove pares repetidos dentro da produção. Repetições entre produções
        # são agrupadas abaixo, para que não atravessem a divisão treino/teste.
        item = (linha["production_id"], *sorted([ka, kb]))
        if item not in vistos:
            pares.append((linha["production_id"], a, b))
            vistos.add(item)
    return pares, len(linhas)


def grupos_sem_vazamento(pares):
    """Une produções que compartilham uma frase normalizada."""
    pais = {doc: doc for doc, _, _ in pares}
    def raiz(doc):
        while pais[doc] != doc:
            pais[doc] = pais[pais[doc]]
            doc = pais[doc]
        return doc
    visto = {}
    for doc, a, b in pares:
        for texto in (a, b):
            k = chave(texto)
            outro = visto.setdefault(k, doc)
            pais[raiz(doc)] = raiz(outro)
    return [raiz(doc) for doc, _, _ in pares]


def avaliar(y, previsao):
    return {
        "acuracia": float(accuracy_score(y, previsao)),
        "macro_f1": float(f1_score(y, previsao, average="macro")),
        "corretas": int(np.sum(y == previsao)),
        "matriz_real_predito": confusion_matrix(y, previsao, labels=[0, 1]).tolist(),
    }


def experimento(arquivo=None):
    pares, n_linhas = ler_pares(arquivo)
    grupos = grupos_sem_vazamento(pares)
    treino, teste = next(GroupShuffleSplit(n_splits=1, test_size=0.2,
                                           random_state=SEED).split(pares, groups=grupos))
    frases = lambda ix: {chave(t) for i in ix for t in pares[i][1:]}
    if (set(np.asarray(grupos)[treino]) & set(np.asarray(grupos)[teste])
            or frases(treino) & frases(teste)):
        raise RuntimeError("Há grupos ou frases compartilhados entre treino e teste.")
    dif = np.array([medidas(a) - medidas(b) for _, a, b in pares])

    def espelhar(ix):
        d = dif[ix]
        # 1: a original está em A; 0: a original está em B.
        return np.vstack([d, -d]), np.repeat([1, 0], len(d))

    X_treino, y_treino = espelhar(treino)
    X_teste, y_teste = espelhar(teste)
    modelo = make_pipeline(StandardScaler(with_mean=False),
                           LogisticRegression(fit_intercept=False, max_iter=1000,
                                              random_state=SEED))
    modelo.fit(X_treino, y_treino)
    regra = (X_teste[:, 0] >= 0).astype(int)  # empate: A; ambos os lados são avaliados
    predito = modelo.predict(X_teste)
    iguais = X_teste[:, 0] == 0
    testes_comprimento_igual = int(np.sum(iguais))
    exemplos = []
    for j, i in enumerate(teste):
        if predito[j] == y_teste[j] or len(exemplos) >= 3:
            continue
        _, a, b = pares[i]
        exemplos.append({"original": a, "simplificada": b,
                         "palavras_original": int(medidas(a)[0]),
                         "palavras_simplificada": int(medidas(b)[0])})
    resumo = {
        "fonte": DATA_URL, "sha256": DATA_SHA256, "seed": SEED,
        "sklearn": sklearn.__version__, "linhas_fonte": n_linhas,
        "pares_total": len(pares), "pares_treino": len(treino), "pares_teste": len(teste),
        "grupos_treino": len(set(np.asarray(grupos)[treino])),
        "grupos_teste": len(set(np.asarray(grupos)[teste])),
        "documentos_treino": len({pares[i][0] for i in treino}),
        "documentos_teste": len({pares[i][0] for i in teste}),
        "ordens_teste": len(y_teste),
        "por_lado_real": dict(sorted(Counter(map(int, y_teste)).items())),
        "regra_comprimento": avaliar(y_teste, regra),
        "regressao_logistica": avaliar(y_teste, predito),
        "pares_mesmo_comprimento": testes_comprimento_igual // 2,
        "mesmo_comprimento": {
            "regra": avaliar(y_teste[iguais], regra[iguais]),
            "modelo": avaliar(y_teste[iguais], predito[iguais]),
        } if testes_comprimento_igual else None,
        "exemplos_de_erro": exemplos,
    }
    return resumo, modelo


def comparar(modelo, frase_a, frase_b):
    delta = medidas(frase_a) - medidas(frase_b)
    margem = float(modelo.decision_function(delta.reshape(1, -1))[0])
    if abs(margem) < 1e-12:
        return "Empate pelas medidas usadas"
    return "A parece a original" if margem > 0 else "B parece a original"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, help="Cópia local do TSV fixado")
    parser.add_argument("--saida", type=Path, default=Path("resultado_classificador.json"))
    args = parser.parse_args()
    resumo, _ = experimento(args.dataset)
    args.saida.write_text(json.dumps(resumo, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{resumo['pares_teste']} pares de teste; {resumo['ordens_teste']} ordenações.")
    for chave_modelo in ("regra_comprimento", "regressao_logistica"):
        m = resumo[chave_modelo]
        print(f"{chave_modelo}: acurácia {m['acuracia']:.2%}; macro-F1 {m['macro_f1']:.3f}")
    print(f"Resultados em {args.saida}.")


if __name__ == "__main__":
    main()
