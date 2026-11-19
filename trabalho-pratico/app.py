"""Demonstração local: compara duas versões de uma frase em português."""

import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

import numpy as np
from threadpoolctl import threadpool_limits

from triagem import CACHE, TAXAS, calibrar, decisao
from estudo_complexidade import (
    PALAVRA, chave, comparar_demonstracao, grupos_sem_vazamento, ler_pares,
    matriz_atributos, treinar_demonstracao,
)

MAX_FRASE = 2000
AVISO = ("O modelo tenta reconhecer a versão original. O escore não é uma "
         "probabilidade nem uma medida da compreensão do leitor.")


def comparar(modelo, limiar, a, b):
    a, b = a.strip(), b.strip()
    if not PALAVRA.search(a) or not PALAVRA.search(b):
        raise ValueError("Digite pelo menos uma palavra em cada frase.")
    if max(len(a), len(b)) > MAX_FRASE:
        raise ValueError(f"Use até {MAX_FRASE} caracteres em cada frase.")
    if chave(a) == chave(b):
        return "Encaminhar para revisão: as frases são iguais após a normalização.", 0.0
    margem = comparar_demonstracao(modelo, a, b)["margem"]
    lado = decisao(margem, limiar)
    if lado == "revisar":
        return "Encaminhar para revisão: escore perto demais de zero.", margem
    return f"A frase {lado} parece ser a original.", margem


def pagina(a="", b="", resposta="", margem=None):
    detalhe = "" if margem is None else f"<p>Escore de decisão: {margem:+.3f}</p>"
    return f"""<!doctype html>
<html lang="pt-BR">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Comparar duas versões de uma frase</title>
<style>
body {{font: 1.05rem/1.55 system-ui, sans-serif; margin: 2rem auto; padding: 0 1rem; max-width: 44rem; color: #17272b;}}
textarea {{display: block; width: 100%; box-sizing: border-box; margin: .25rem 0 1rem; font: inherit;}}
button {{font: inherit; padding: .45rem 1rem;}}
section {{padding: .5rem 1rem; margin-top: 1rem; background: #ebf5f3;}}
</style></head>
<body><main>
<h1>Comparar duas versões de uma frase</h1>
<p>Insira a frase original e sua reescrita em qualquer ordem.</p>
<form method="post" action="/">
<label for="a">Frase A</label>
<textarea id="a" name="a" rows="3" maxlength="{MAX_FRASE}" required>{escape(a)}</textarea>
<label for="b">Frase B</label>
<textarea id="b" name="b" rows="3" maxlength="{MAX_FRASE}" required>{escape(b)}</textarea>
<button type="submit">Comparar frases</button>
</form>
<section aria-live="polite"><strong>{escape(resposta)}</strong>{detalhe}<p>{AVISO}</p></section>
</main></body></html>"""


def servidor_local(modelo, limiar, porta):
    class Tela(BaseHTTPRequestHandler):
        def responder(self, html, codigo=200):
            corpo = html.encode("utf-8")
            self.send_response(codigo)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(corpo)

        def do_GET(self):
            if self.path != "/":
                self.send_error(404)
                return
            self.responder(pagina())

        def do_POST(self):
            if self.path != "/":
                self.send_error(404)
                return
            if self.headers.get_content_type() != "application/x-www-form-urlencoded":
                self.send_error(415)
                return
            tamanho = self.headers.get("Content-Length", "")
            if not tamanho.isdecimal() or len(tamanho) > 5 or not 0 < int(tamanho) <= 50_000:
                self.send_error(400)
                return
            a = b = ""
            try:
                campos = parse_qs(self.rfile.read(int(tamanho)).decode("utf-8"),
                                  keep_blank_values=True, max_num_fields=2, errors="strict")
                a, b = (campos.get(c, [""])[0] for c in ("a", "b"))
                mensagem, margem = comparar(modelo, limiar, a, b)
            except ValueError as erro:
                self.responder(pagina(a[:MAX_FRASE], b[:MAX_FRASE], str(erro)), 400)
                return
            self.responder(pagina(a, b, mensagem, margem))

    return HTTPServer(("127.0.0.1", porta), Tela)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dataset", type=Path, help="Cópia local do corpus; omita para baixar.")
    p.add_argument("--cache", type=Path, default=CACHE)
    p.add_argument("--porta", type=int, default=8000)
    p.add_argument("--revisao", type=int, choices=TAXAS, default=20,
                   help="Percentil de referência no treino para encaminhar pares.")
    p.add_argument("--frases", nargs=2, metavar=("A", "B"),
                   help="Compara as duas frases no terminal sem abrir o servidor.")
    args = p.parse_args()
    # A demonstração parte do C=10 adotado no seminário. As margens da
    # validação deste ajuste ilustrativo não são uma avaliação independente.
    pares, _ = ler_pares(args.dataset)
    grupos = np.asarray(grupos_sem_vazamento(pares))
    a, b, _ = matriz_atributos(pares, args.cache)
    with threadpool_limits(limits=1):
        ajuste = calibrar(pares, grupos, a - b, np.arange(len(pares)), 27119, candidatos=(10.,))
    modelo = treinar_demonstracao(args.dataset, args.cache)
    limiar = ajuste["limiares"][args.revisao]
    if args.frases is not None:
        try:
            resultado, margem = comparar(modelo, limiar, *args.frases)
        except ValueError as erro:
            p.error(str(erro))
        print(f"{resultado}\nEscore de decisão: {margem:+.3f}\n{AVISO}")
        return
    with servidor_local(modelo, limiar, args.porta) as servidor:
        print(f"Abra http://127.0.0.1:{servidor.server_port} no navegador. Use Ctrl+C para sair.",
              flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
