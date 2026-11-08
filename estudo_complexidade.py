"""Estudo exploratório de complexidade: ablação e CV aninhada por documento.

Execute a partir da raiz do repositório. Consulte estudo/PROTOCOLO.md.
As margens positivas indicam a original; a avaliação nunca separa as duas
orientações de um par nem produções que compartilham frases normalizadas.
"""

import argparse
import csv
from functools import lru_cache
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import time
import warnings

import numpy as np
from scipy import sparse
from sklearn.exceptions import ConvergenceWarning
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from classificar_complexidade import (
    DATA_SHA256, DATA_URL, FEATURES, PALAVRA, chave,
    grupos_sem_vazamento, ler_pares, medidas,
)

LEXICO = ["zipf_media", "zipf_p10", "fracao_zipf_menor_3", "fracao_sem_cobertura",
          "zipf_conteudo_media", "zipf_conteudo_p10"]
SINTAXE = ["dependencia_media", "dependencia_maxima", "profundidade_media",
           "profundidade_maxima", "fracao_subordinacao", "fracao_verbos",
           "fracao_pronomes", "fracao_passivas"]
NOMES = FEATURES + LEXICO + SINTAXE
COLUNAS = {
    "superficie": list(range(4)), "lexico": list(range(4, 10)),
    "sintaxe": list(range(10, 18)), "superficie_lexico": list(range(10)),
    "superficie_sintaxe": list(range(4)) + list(range(10, 18)),
    "lexico_sintaxe": list(range(4, 18)), "completo": list(range(18)),
}
MODELOS = list(COLUNAS) + ["tfidf", "hibrido"]
SEMENTES = (42, 123, 2026)
CS = (0.01, 0.1, 1.0, 10.0)
EPS = 1e-10
MODEL_NAME = "pt_core_news_sm"
MODEL_VERSION = "3.8.0"
SCHEMA = "atributos-v1"


def assinatura_pares(pares):
    return hashlib.sha256(json.dumps(pares, ensure_ascii=False).encode()).hexdigest()


def extrair_medidas(textos):
    """Recursos externos fixos, sem aprender estatísticas do corpus-alvo."""
    import spacy
    from wordfreq import zipf_frequency
    nlp = spacy.load(MODEL_NAME, disable=["ner"])
    if nlp.meta["version"] != MODEL_VERSION:
        raise ValueError(f"Instale {MODEL_NAME}=={MODEL_VERSION}.")

    @lru_cache(maxsize=100000)
    def freq(w):
        return zipf_frequency(w.casefold(), "pt", wordlist="best")

    result = {}
    for texto, doc in zip(textos, nlp.pipe(textos, batch_size=64)):
        ws = PALAVRA.findall(texto)
        z = np.array([freq(w) for w in ws])
        # Frequência é proxy de familiaridade. Nomes próprios ficam fora apenas
        # das duas medidas de conteúdo, não das outras quatro.
        content = [freq(t.text) for t in doc
                   if t.is_alpha and t.pos_ in {"NOUN", "VERB", "ADJ", "ADV"}]
        content = np.asarray(content if content else [0.0])
        lex = [z.mean(), np.quantile(z, .1), np.mean(z < 3), np.mean(z == 0),
               content.mean(), np.quantile(content, .1)]
        tokens = [t for t in doc if not t.is_space and not t.is_punct]
        n = max(1, len(tokens))
        ranks = {t.i: j for j, t in enumerate(tokens)}
        deps = [abs(ranks[t.i] - ranks[t.head.i]) for t in tokens
                if t.head.i in ranks and t.head.i != t.i]
        depths = [sum(1 for _ in t.ancestors) for t in tokens]
        # Distâncias em posições de tokens sem pontuação. Profundidade conta
        # arestas até a raiz. Proporções usam tokens não pontuação/espaço.
        syn = [float(np.mean(deps)) if deps else 0.0, max(deps, default=0),
               float(np.mean(depths)) if depths else 0.0, max(depths, default=0),
               sum(t.dep_.split(":")[0] in {"acl", "advcl", "ccomp", "xcomp", "csubj"}
                   for t in tokens) / n,
               sum(t.pos_ in {"VERB", "AUX"} for t in tokens) / n,
               sum(t.pos_ == "PRON" for t in tokens) / n,
               sum("pass" in t.dep_.split(":") or "Pass" in t.morph.get("Voice")
                   for t in tokens) / n]
        result[texto] = np.concatenate([medidas(texto), lex, syn]).tolist()
    return result


def matriz_atributos(pares, cache):
    meta = {"schema": SCHEMA, "pares_sha256": assinatura_pares(pares),
            "corpus_sha256": DATA_SHA256, "spacy": version("spacy"),
            "modelo": MODEL_NAME, "modelo_versao": version(MODEL_NAME),
            "wordfreq": version("wordfreq"), "nomes": NOMES}
    if cache.exists():
        obj = json.loads(cache.read_text())
        if obj.get("meta") != meta:
            raise ValueError("Cache incompatível. Use outro caminho ou remova o cache antigo.")
    else:
        textos = sorted({t for _, a, b in pares for t in (a, b)})
        print(f"Extraindo 18 atributos de {len(textos)} frases únicas...", flush=True)
        obj = {"meta": meta, "valores": extrair_medidas(textos)}
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    a = np.asarray([obj["valores"][a] for _, a, _ in pares], dtype=float)
    b = np.asarray([obj["valores"][b] for _, _, b in pares], dtype=float)
    if a.shape != (len(pares), len(NOMES)) or not np.isfinite(a - b).all():
        raise ValueError("Matriz de atributos inválida.")
    return a, b, meta


def verificar_divisao(pares, grupos, treino, teste):
    if set(grupos[treino]) & set(grupos[teste]):
        raise AssertionError("Grupo compartilhado entre treino e teste.")
    frases = lambda ix: {chave(t) for i in ix for t in pares[i][1:]}
    if frases(treino) & frases(teste):
        raise AssertionError("Frase normalizada compartilhada entre treino e teste.")


def espelhar(x):
    xx = sparse.vstack([x, -x], format="csr") if sparse.issparse(x) else np.vstack([x, -x])
    return xx, np.repeat([1, 0], x.shape[0])


def criar_vetorizador():
    return TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=20000,
                          lowercase=True, sublinear_tf=True, norm="l2",
                          token_pattern=r"(?u)\b[^\W\d_]+\b")


def construir_design(pares, dif, treino, teste):
    """Escala e IDF novos em CADA treino, inclusive na validação interna."""
    scaler = StandardScaler(with_mean=False).fit(espelhar(dif[treino])[0])
    dt, dv = scaler.transform(dif[treino]), scaler.transform(dif[teste])
    designs = {nome: (dt[:, cols], dv[:, cols]) for nome, cols in COLUNAS.items()}
    vec = criar_vetorizador()
    # Somente frases do treino participam da aprendizagem do vocabulário/IDF.
    vec.fit([t for i in treino for t in pares[i][1:]])
    def diferencas(ix):
        return (vec.transform([pares[i][1] for i in ix]) -
                vec.transform([pares[i][2] for i in ix])).tocsr()
    tt, tv = diferencas(treino), diferencas(teste)
    designs["tfidf"] = tt, tv
    # Normaliza a escala do bloco numérico pela raiz da dimensão, fixada
    # antes da execução. Não força normas por frase nem ajusta usando teste.
    designs["hibrido"] = (sparse.hstack([tt, dt / np.sqrt(len(NOMES))], format="csr"),
                           sparse.hstack([tv, dv / np.sqrt(len(NOMES))], format="csr"))
    return designs, len(vec.vocabulary_)


def ajustar(x, c):
    xx, yy = espelhar(x)
    model = LogisticRegression(C=c, fit_intercept=False, solver="liblinear",
                               max_iter=3000, tol=1e-6, random_state=42)
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        model.fit(xx, yy)
    return model


def acertos(margens):
    m = np.asarray(margens)
    return np.where(m > EPS, 1., np.where(m < -EPS, 0., .5))


def metricas(margens):
    m = np.asarray(margens)
    # Empates escolhem A em ambas as ordens: um acerto para cada par empatado.
    labels = np.repeat([1, 0], len(m))
    m = np.where(abs(m) <= EPS, 0., m)
    pred = (np.concatenate([m, -m]) >= 0).astype(int)
    return {"acuracia_pareada": float(acertos(m).mean()),
            "macro_f1_duas_ordens": float(f1_score(labels, pred, average="macro")),
            "empates": int(np.sum(m == 0)),
            "matriz_real_predito_0_1": confusion_matrix(labels, pred, labels=[0, 1]).tolist()}


def bootstrap_grupos(scores, grupos, vezes=2000, seed=7301):
    """Reamostra grupos inteiros, preservando todos os pares de cada grupo."""
    unique, inv = np.unique(grupos, return_inverse=True)
    soma = np.bincount(inv, weights=scores, minlength=len(unique))
    cont = np.bincount(inv, minlength=len(unique))
    rng = np.random.default_rng(seed)
    sorteios = rng.integers(0, len(unique), size=(vezes, len(unique)))
    valores = soma[sorteios].sum(axis=1) / cont[sorteios].sum(axis=1)
    return [float(x) for x in np.quantile(valores, [.025, .975])]


def executar(dataset, destino, cache):
    inicio = time.monotonic()
    pares, n_raw = ler_pares(dataset)
    grupos = np.asarray(grupos_sem_vazamento(pares))
    a, b, meta = matriz_atributos(pares, cache)
    dif = a - b
    n = len(pares)
    margens = {nome: np.full((len(SEMENTES), n), np.nan)
               for nome in ["regra_comprimento"] + MODELOS}
    partes = np.full((len(SEMENTES), n), -1, dtype=int)
    ajustes, splits, coefs = [], [], []
    with threadpool_limits(limits=1):
        for rep, seed in enumerate(SEMENTES):
            outer = GroupKFold(5, shuffle=True, random_state=seed)
            for fold, (treino, teste) in enumerate(outer.split(dif, groups=grupos)):
                verificar_divisao(pares, grupos, treino, teste)
                partes[rep, teste] = fold
                valid_scores = {nome: np.zeros(len(CS)) for nome in MODELOS}
                n_valid = 0
                inner = GroupKFold(3, shuffle=True, random_state=seed + fold + 1000)
                for tr, va in inner.split(treino, groups=grupos[treino]):
                    it, iv = treino[tr], treino[va]
                    verificar_divisao(pares, grupos, it, iv)
                    design, _ = construir_design(pares, dif, it, iv)
                    n_valid += len(iv)
                    for nome in MODELOS:
                        xt, xv = design[nome]
                        for j, c in enumerate(CS):
                            model = ajustar(xt, c)
                            valid_scores[nome][j] += acertos(model.decision_function(xv)).sum()
                design, vocab = construir_design(pares, dif, treino, teste)
                margens["regra_comprimento"][rep, teste] = dif[teste, 0]
                for nome in MODELOS:
                    scores = valid_scores[nome] / n_valid
                    best = int(np.argmax(scores))  # CS crescente: empate prefere regularização maior.
                    xt, xv = design[nome]
                    model = ajustar(xt, CS[best])
                    mm = model.decision_function(xv)
                    assert np.allclose(mm, -model.decision_function(-xv), atol=1e-9)
                    margens[nome][rep, teste] = mm
                    ajustes.append({"semente": seed, "parte": fold, "modelo": nome,
                                    "C": CS[best], "acuracias_internas": scores.tolist()})
                    if nome == "completo":
                        coefs.append({"semente": seed, "parte": fold,
                                      "coeficientes": model.coef_[0].tolist()})
                splits.append({"semente": seed, "parte": fold,
                               "treino_pares": len(treino), "teste_pares": len(teste),
                               "treino_grupos": sorted(set(grupos[treino])),
                               "teste_grupos": sorted(set(grupos[teste])),
                               "vocabulario_tfidf": vocab})
                print(f"Repetição {rep+1}/3, parte {fold+1}/5 concluída", flush=True)
    assert all(np.isfinite(m).all() for m in margens.values())
    assert np.all(partes >= 0)
    subgrupos = {"original_mais_longa": dif[:, 0] > 0,
                "mesmo_comprimento": dif[:, 0] == 0,
                "simplificada_mais_longa": dif[:, 0] < 0}
    resultados, medios = {}, {}
    for nome, mm in margens.items():
        medias = acertos(mm).mean(axis=0)
        medios[nome] = medias
        por_rep = [metricas(m) for m in mm]
        por_grupo = [float(medias[grupos == g].mean()) for g in np.unique(grupos)]
        resultados[nome] = {
            "acuracia": float(medias.mean()),
            "ic95_bootstrap_grupos": bootstrap_grupos(medias, grupos),
            "desvio_acuracia_repeticoes": float(np.std([x["acuracia_pareada"] for x in por_rep], ddof=1)),
            "acuracia_media_por_grupo": float(np.mean(por_grupo)),
            "macro_f1_medio": float(np.mean([x["macro_f1_duas_ordens"] for x in por_rep])),
            "repeticoes": por_rep,
            "subgrupos": {s: {"pares": int(mask.sum()), "acuracia": float(medias[mask].mean()),
                               "ic95_bootstrap_grupos": bootstrap_grupos(medias[mask], grupos[mask])}
                           for s, mask in subgrupos.items()},
        }
    comparacoes = {}
    for nome_a, nome_b in [("completo", "superficie"), ("superficie_lexico", "superficie"),
                           ("superficie_sintaxe", "superficie"), ("completo", "superficie_lexico"),
                           ("completo", "superficie_sintaxe"), ("completo", "lexico_sintaxe"),
                           ("tfidf", "completo"), ("hibrido", "tfidf")]:
        delta = medios[nome_a] - medios[nome_b]
        comparacoes[nome_a + "_menos_" + nome_b] = {
            "diferenca_acuracia": float(delta.mean()),
            "ic95_bootstrap_pareado_grupos": bootstrap_grupos(delta, grupos)}
    coef_matrix = np.array([c["coeficientes"] for c in coefs])
    coef_resumo = [{"atributo": nome, "coef_mediano": float(np.median(coef_matrix[:, i])),
                    "fracao_positiva": float(np.mean(coef_matrix[:, i] > 0))}
                   for i, nome in enumerate(NOMES)]
    # Exemplos exploratórios: primeiras ocorrências em ordem do corpus, sem
    # escolher os de maior margem ou eliminar casos incômodos.
    exemplos = {}
    categorias = {"completo_erra_tres_vezes": (medios["completo"] == 0),
                  "completo_corrige_superficie": (medios["completo"] == 1) & (medios["superficie"] == 0),
                  "tfidf_corrige_completo": (medios["tfidf"] == 1) & (medios["completo"] == 0)}
    for cat, mask in categorias.items():
        exemplos[cat] = [{"par_id": int(i), "documento": pares[i][0], "original": pares[i][1],
                          "simplificada": pares[i][2], "n_original": int(a[i, 0]), "n_simplificada": int(b[i, 0]),
                          "atributos_original": a[i].tolist(), "atributos_simplificada": b[i].tolist(),
                          "margens": {nome: m[:, i].tolist() for nome, m in margens.items()}}
                         for i in np.flatnonzero(mask)[:5]]
    resumo = {"pergunta": "Léxico e sintaxe acrescentam informação às medidas superficiais?",
              "natureza": "Estudo exploratório de identificação da original, sem validação de compreensão humana",
              "fonte": DATA_URL, "corpus_sha256": DATA_SHA256, "atributos": meta,
              "ambiente": {"python": platform.python_version(), **{p: version(p) for p in
                           ["numpy", "scipy", "scikit-learn", "spacy", "wordfreq", MODEL_NAME]}},
              "dados": {"linhas_fonte": n_raw, "pares": n, "documentos": len({p[0] for p in pares}),
                        "grupos": len(set(grupos)), "frases_unicas": len({t for p in pares for t in p[1:]}),
                        "subgrupos": {s: int(mask.sum()) for s, mask in subgrupos.items()}},
              "avaliacao": {"sementes": list(SEMENTES), "partes_externas": 5, "partes_internas": 3,
                            "C_candidatos": list(CS), "bootstrap": 2000, "bootstrap_seed": 7301,
                            "unidade": "par; empates valem 0.5; duas ordens não são independentes",
                            "ic": "percentil, reamostragem de grupos sobre acerto médio das 3 predições OOF por par; condicional às predições, sem retreino"},
              "resultados": resultados, "comparacoes": comparacoes,
              "coeficientes_completo": coef_resumo, "coeficientes_por_parte": coefs,
              "ajustes_internos": ajustes, "divisoes": splits, "exemplos": exemplos,
              "segundos_execucao": round(time.monotonic() - inicio, 2)}
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "resultados.json").write_text(json.dumps(resumo, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # Uma linha por par e repetição. Margem é um escore, não probabilidade calibrada.
    with (destino / "predicoes_oof.csv").open("w", newline="", encoding="utf-8") as out:
        w = csv.writer(out)
        w.writerow(["par_id", "documento", "grupo", "semente", "parte", "n_original", "n_simplificada"] + list(margens))
        for rep, seed in enumerate(SEMENTES):
            for i in range(n):
                w.writerow([i, pares[i][0], grupos[i], seed, partes[rep, i], int(a[i, 0]), int(b[i, 0])] +
                           [format(mm[rep, i], ".10g") for mm in margens.values()])
    for nome, r in resultados.items():
        print(f"{nome:22s} {r['acuracia']:.4f} IC {r['ic95_bootstrap_grupos']}")
    return resumo


def treinar_demonstracao(dataset=None, cache=Path(".cache-complexidade/atributos.json")):
    """Ajusta híbrido em TODOS os dados apenas para uso ilustrativo.

    C=10 foi o valor selecionado nas 15 divisões internas. Este ajuste final
    não produz uma nova estimativa de desempenho nem tem um teste independente.
    """
    pares, _ = ler_pares(dataset)
    a, b, _ = matriz_atributos(pares, Path(cache))
    dif = a - b
    scaler = StandardScaler(with_mean=False).fit(espelhar(dif)[0])
    vec = criar_vetorizador()
    vec.fit([t for p in pares for t in p[1:]])
    text = vec.transform([p[1] for p in pares]) - vec.transform([p[2] for p in pares])
    design = sparse.hstack([text, scaler.transform(dif) / np.sqrt(len(NOMES))], format="csr")
    with threadpool_limits(limits=1):
        model = ajustar(design, 10.)
    return {"modelo": model, "escala": scaler, "vetorizador": vec}


def comparar_demonstracao(demo, frase_a, frase_b):
    """Escores e decomposição linear, sem alegação de explicação causal."""
    if not PALAVRA.search(frase_a) or not PALAVRA.search(frase_b):
        raise ValueError("Cada frase deve conter pelo menos uma palavra.")
    vals = extrair_medidas(list(dict.fromkeys([frase_a, frase_b])))
    delta = np.asarray(vals[frase_a]) - np.asarray(vals[frase_b])
    dnum = demo["escala"].transform(delta.reshape(1, -1)) / np.sqrt(len(NOMES))
    vec, model = demo["vetorizador"], demo["modelo"]
    dtxt = vec.transform([frase_a]) - vec.transform([frase_b])
    xx = sparse.hstack([dtxt, dnum], format="csr")
    margin = float(model.decision_function(xx)[0])
    ntext = dtxt.shape[1]
    numeric = model.coef_[0, ntext:] * dnum[0]
    return {"previsao": "empate" if abs(margin) <= EPS else ("A parece a original" if margin > 0 else "B parece a original"),
            "margem": margin, "contribuicao_tfidf": float(dtxt.dot(model.coef_[0, :ntext])[0]),
            "contribuicoes_atributos": dict(zip(NOMES, numeric.tolist())),
            "atributos_A": dict(zip(NOMES, vals[frase_a])),
            "atributos_B": dict(zip(NOMES, vals[frase_b])),
            "aviso": "Demonstração em frases novas: escore editorial, sem validação de compreensão ou domínio externo."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path)
    parser.add_argument("--saida", type=Path, default=Path("estudo"))
    parser.add_argument("--cache", type=Path, default=Path(".cache-complexidade/atributos.json"))
    args = parser.parse_args()
    executar(args.dataset, args.saida, args.cache)


if __name__ == "__main__":
    main()
