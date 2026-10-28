# Complexidade textual em português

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
