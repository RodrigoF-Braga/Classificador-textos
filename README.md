# Complexidade sentencial em português

## Trabalho prático de PLN 2026.2

[Protocolo, resultados, protótipo e material de apresentação](trabalho-pratico/README.md).

## Estudo aprofundado para o seminário de PLN

**Pergunta:** informações lexicais e sintáticas ajudam a reconhecer simplificações além do tamanho das frases?

A prática compara dez configurações, incluindo 18 atributos linguísticos, TF-IDF e uma combinação dos dois. Usa **validação cruzada aninhada por documento**, ablação, intervalos por reamostragem de documentos e análise de erros. A tarefa identifica a original em pares do PorSimplesSent. A referência é editorial, sem medir compreensão diretamente.

### Comece por aqui

1. [Notebook com resultados salvos e demonstração](Estudo_Complexidade.ipynb)
2. [Relatório completo](estudo/RELATORIO.md)
3. [Roteiro de apresentação de 18 minutos](ROTEIRO_SEMINARIO.md)
4. [Artigos e fichamentos](estudo/REFERENCIAS.md)
5. [Protocolo](estudo/PROTOCOLO.md) e [dicionário dos atributos](estudo/DICIONARIO_ATRIBUTOS.md)

### Resultados da execução

| Configuração | Acurácia pareada | IC 95% por grupos |
|---|---:|---:|
| Regra de comprimento | 48,18% | 45,66–50,75% |
| Quatro medidas superficiais | 67,31% | 65,10–69,41% |
| Dezoito atributos | 77,11% | 74,90–79,12% |
| TF-IDF | 72,62% | 70,64–74,61% |
| TF-IDF + 18 atributos | 82,36% | 79,93–84,59% |

1.512 pares, 154 documentos, cinco partes externas e três repetições. O bootstrap mantém documentos inteiros e agrega as repetições por par. Os intervalos são condicionais às predições, sem retreino. O ganho lexical domina a ablação; adicionar sintaxe a superfície + léxico não trouxe ganho claro.

### Reproduzir

Python 3.12. Na raiz do repositório, crie um ambiente separado:

```bash
uv venv .venv-estudo --python 3.12
uv pip install --python .venv-estudo/bin/python -r estudo/requirements-lock.txt
.venv-estudo/bin/python estudo_complexidade.py
.venv-estudo/bin/python -m unittest -v test_estudo_complexidade.py
```

No Windows, use `.venv-estudo\Scripts\python.exe` no lugar de `.venv-estudo/bin/python`. A instalação inicial e o primeiro download do corpus precisam de internet. O script verifica a versão do corpus por SHA-256. Para usar uma cópia local:

```bash
.venv-estudo/bin/python estudo_complexidade.py --dataset caminho/pss3_align_no_splits_ori_nat.tsv
```

O cache de atributos fica em `.cache-complexidade/`. O relatório JSON e as predições CSV ficam em `estudo/`. Apague o cache ou escolha outro caminho com `--cache` se trocar ferramentas ou extração. Não use cache de origem desconhecida.

Para abrir no Jupyter, preservando o ambiente:

```bash
.venv-estudo/bin/python -m ipykernel install --user --name complexidade-estudo --display-name "Complexidade (estudo)"
uv run jupyter lab Estudo_Complexidade.ipynb
```

Selecione o kernel **Complexidade (estudo)**. O notebook inicia lendo os resultados já salvos, disponíveis também na visualização do GitHub. A célula de reprodução tem um controle explícito para refazer o experimento. A demonstração usa o modelo híbrido treinado em todos os pares e serve para ilustrar a operação, sem estimar desempenho.

### Auditoria

- [Código](estudo_complexidade.py)
- [Resultados, divisões e escolhas de parâmetros](estudo/resultados.json)
- [Predições fora da amostra por par e repetição](estudo/predicoes_oof.csv)
- [Testes das garantias metodológicas](test_estudo_complexidade.py)
- [Dependências fixadas da execução](estudo/requirements-lock.txt)

## Versão preliminar preservada

[Classificador_Complexidade.ipynb](Classificador_Complexidade.ipynb), [classificar_complexidade.py](classificar_complexidade.py) e [Resultado_Classificador.json](Resultado_Classificador.json) registram o experimento inicial de quatro medidas e uma única divisão. Seus 69,62% não são diretamente comparáveis à nova validação cruzada. O script inicial também fornece as funções de leitura e agrupamento usadas pela extensão.

## Prática exploratória original do grupo

[Pratica_Complexidade_Textual.ipynb](Pratica_Complexidade_Textual.ipynb) compara métricas em textos originais e reescritos.

```bash
uv sync
uv run jupyter lab Pratica_Complexidade_Textual.ipynb
```

O projeto fixa Python 3.12. Os resultados dessa prática ficam em `resultados_complexidade/` e `resultados_complexidade.zip`.
