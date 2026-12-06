"""Compara duas fichas preenchidas com a chave local do piloto."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

ESTRATOS = ("mais curta", "mesmo tamanho", "mais longa")
CATEGORIAS = ("NAT", "ORI", "IGUAL", "INDETERMINADO")
EQUIVALENCIAS = {
    "FRASE A": "A", "FRASE B": "B", "FASE B": "B",
    # Nesta coleta, as seis justificativas indicam dificuldade semelhante.
    "NENHUMA": "IGUAL", "NEENHUMA": "IGUAL",
}


def ler(caminho, colunas):
    with caminho.open(encoding="utf-8-sig", newline="") as f:
        dialeto = csv.Sniffer().sniff(f.readline(), delimiters=",;\t")
        f.seek(0)
        leitor = csv.DictReader(f, delimiter=dialeto.delimiter)
        if not set(colunas).issubset(leitor.fieldnames or []):
            raise ValueError(f"Colunas ausentes: {caminho.name}")
        registros = {}
        for r in leitor:
            codigo = r["par"].strip()
            if not codigo or codigo in registros:
                raise ValueError(f"Código vazio ou duplicado: {codigo!r}")
            registros[codigo] = r
        return registros


def organizar(ficha, codigo, lado_original):
    r = ficha[codigo]
    voto = r["mais_simples"].strip().upper()
    voto = EQUIVALENCIAS.get(voto, voto)
    if lado_original not in {"A", "B"} or not r["justificativa"].strip():
        raise ValueError(f"Chave inválida ou justificativa ausente: {codigo}")
    ori, nat = (r["frase_a"], r["frase_b"]) if lado_original == "A" else (
        r["frase_b"], r["frase_a"])
    if not ori or not nat or ori == nat:
        raise ValueError(f"Frases inválidas: {codigo}")
    if voto in {"A", "B"}:
        voto = "ORI" if voto == lado_original else "NAT"
    if voto not in CATEGORIAS:
        raise ValueError(f"Resposta inválida em {codigo}: {voto!r}")
    return voto, (ori, nat)


def analisar(caminho1, caminho2, caminho_chave):
    colunas = ("par", "frase_a", "frase_b", "mais_simples", "justificativa")
    a, b = (ler(p, colunas) for p in (caminho1, caminho2))
    chave = ler(caminho_chave, ("par", "documento", "estrato",
                               "original_ficha_1", "original_ficha_2"))
    if a.keys() != b.keys() or a.keys() != chave.keys():
        raise ValueError("Os códigos não coincidem nas duas fichas e na chave.")
    if Counter(r["estrato"] for r in chave.values()) != Counter({e: 10 for e in ESTRATOS}):
        raise ValueError("A amostra não contém dez pares por estrato.")
    if len({r["documento"] for r in chave.values()}) != len(chave):
        raise ValueError("Há documentos repetidos na amostra.")

    cruzamento = Counter()
    estratos = {e: Counter() for e in ESTRATOS}
    for par, item in chave.items():
        va, textos_a = organizar(a, par, item["original_ficha_1"])
        vb, textos_b = organizar(b, par, item["original_ficha_2"])
        if textos_a != textos_b:
            raise ValueError(f"As frases não coincidem após o alinhamento: {par}")
        cruzamento[va, vb] += 1
        if va == vb:
            categoria = "concordancias"
        elif "INDETERMINADO" in (va, vb):
            categoria = "discordancias_com_indeterminado"
        elif "IGUAL" in (va, vb):
            categoria = "discordancias_com_empate"
        else:
            categoria = "escolhas_opostas"
        estratos[item["estrato"]][categoria] += 1

    iguais = sum(cruzamento[c, c] for c in CATEGORIAS)
    return {
        "pares": len(chave),
        "concordancias": iguais,
        "proporcao_concordancia": iguais / len(chave),
        "ambos_escolheram_uma_frase": sum(cruzamento[x, y]
                                          for x in ("NAT", "ORI") for y in ("NAT", "ORI")),
        "por_comprimento": estratos,
        "cruzamento": {a: {b: cruzamento[a, b] for b in CATEGORIAS} for a in CATEGORIAS},
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ficha_1", type=Path)
    p.add_argument("ficha_2", type=Path)
    p.add_argument("gabarito", type=Path)
    args = p.parse_args()
    print(json.dumps(analisar(args.ficha_1, args.ficha_2, args.gabarito),
                     ensure_ascii=False, indent=2))
