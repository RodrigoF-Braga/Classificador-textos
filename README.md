# Complexidade textual em português

## Experimento pareado para o seminário

A prática nova identifica a frase original em um par original–simplificada do PorSimplesSent. Compare a regra de comprimento com regressão logística sobre quatro medidas do texto.

- [Notebook do classificador](Classificador_Complexidade.ipynb)
- [Código do experimento](classificar_complexidade.py)
- [Resultados da execução](Resultado_Classificador.json)
- [Roteiro de 18 minutos e leituras](ROTEIRO_SEMINARIO.md)

```bash
uv run --with scikit-learn==1.8.0 python classificar_complexidade.py
uv run --with scikit-learn==1.8.0 jupyter lab Classificador_Complexidade.ipynb
```

Em 316 pares de teste, avaliados nas duas ordens, o modelo atingiu 69,62% de acurácia (macro-F1 0,696) e a regra de comprimento 47,78% (macro-F1 0,463). O resultado é deste recorte e desta divisão por produção. O rótulo indica a versão original; a prática não mede compreensão de leitores.

## Prática exploratória anterior

Prática exploratória em notebook para comparar métricas de complexidade textual entre textos originais e reescritos.

## Executar localmente com `uv`

Instale as dependências e abra o notebook:

```bash
uv sync
uv run jupyter lab Pratica_Complexidade_Textual.ipynb
```

O projeto fixa Python 3.12 em `.python-version`. Se essa versão ainda não estiver disponível, o `uv` pode instalá-la automaticamente.

Para executar o notebook sem abrir a interface do Jupyter:

```bash
uv run jupyter execute Pratica_Complexidade_Textual.ipynb
```

Os resultados são gravados em `resultados_complexidade/` e no arquivo `resultados_complexidade.zip`.
