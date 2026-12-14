# Protótipo: comparação de duas frases

A ferramenta indica qual das duas versões parece ser a original. Quando o escore está perto de zero, encaminha o par para revisão. Foi feita para pares em português que contêm uma frase e sua reescrita. Ela não atribui um nível de leitura a frases isoladas.

## Como abrir

Baixe ou clone o repositório nesta branch. Na raiz, com Python 3.12 e `uv`:

```bash
uv venv .venv-estudo --python 3.12
uv pip install --python .venv-estudo/bin/python -r estudo/requirements-lock.txt
.venv-estudo/bin/python trabalho-pratico/app.py
```

No Windows, substitua `.venv-estudo/bin/python` por `.venv-estudo\Scripts\python.exe`. Se o ambiente do seminário já estiver instalado, execute apenas o último comando.

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000) no mesmo computador, cole duas frases e clique em **Comparar frases**. Use `Ctrl+C` no terminal para encerrar. Se a porta estiver ocupada, execute com `--porta 8001` e use o endereço informado no terminal. A instalação das dependências e o download do corpus precisam de internet. Para evitar o download do corpus em cada execução, acrescente `--dataset /caminho/pss3_align_no_splits_ori_nat.tsv`. O script confere a versão do arquivo. O ajuste roda em CPU e o formulário processa as frases localmente.

Exemplo criado para demonstração:

- **A:** O uso de protetor solar é outra medida preventiva.
- **B:** Usar protetor solar é outra medida para evitar problemas causados pelo sol.

Nesse exemplo, a ferramenta indicou A e retornou escore +1,577. Trocando as frases de lado, o sinal se inverte. Para testar pelo terminal:

```bash
.venv-estudo/bin/python trabalho-pratico/app.py --frases "O uso de protetor solar é outra medida preventiva." "Usar protetor solar é outra medida para evitar problemas causados pelo sol."
```

## Como funciona a triagem

A regressão logística do seminário compara a diferença entre as representações das duas frases. O híbrido combina TF-IDF e 18 atributos de superfície, léxico e sintaxe. Escore positivo favorece A; escore negativo favorece B. A magnitude do escore determina se o par deve ser encaminhado. Ela não é uma probabilidade de acerto. Frases iguais após a normalização também são encaminhadas.

A demonstração ajusta o modelo em todo o corpus com `C=10`, o valor adotado no seminário. O limiar padrão é o percentil 20 das magnitudes observadas na validação cruzada desse conjunto, com três partes por documento. Use `--revisao 10` para aplicar o percentil 10. O percentil é uma referência do treino: em novos pares, a proporção encaminhada pode mudar.

## Como gerar as previsões para a avaliação

```bash
.venv-estudo/bin/python trabalho-pratico/triagem.py --saida .cache-complexidade/triagem
```

O script repete as cinco partes externas e as três sementes do seminário. Em cada divisão, ele usa três partes internas, dentro do treino externo, para escolher `C` e calcular os dois percentis. O vocabulário, o IDF e as escalas são ajustados no treino correspondente. O teste externo é usado para gerar previsões depois de fixados `C` e os limiares. O script salva:

- `triagem_oof.csv`: escore e decisão por par, repetição e política. O CSV apresenta sempre a original como A para facilitar a pontuação: A é acerto, B é erro, e `revisar` indica encaminhamento.
- `limiares.json`: grupos de cada teste externo e de cada validação interna, `C` selecionado e limiares de cada divisão.

Para verificar o protótipo:

```bash
.venv-estudo/bin/python trabalho-pratico/test_prototipo.py -v
```

Para rodar esses testes com uma cópia local, forneça o caminho na variável de ambiente `PLN_DATASET`. Os testes cobrem inversão A/B, empate, entrada inválida, decisões no limite e envio pelo formulário. Na conferência da execução completa, os 4.536 escores reproduziram as decisões do seminário sem triagem (diferença absoluta máxima de 4,7 × 10⁻⁹). Em todas as 15 divisões, os grupos usados para calcular os limiares estavam fora do teste externo.

**Uso de ferramentas de IA nesta etapa:** o ChatGPT auxiliou na implementação do formulário e da triagem, na escrita e execução dos testes e na revisão deste guia.
