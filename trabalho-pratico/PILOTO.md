# Piloto do corpus e revisão das frases

O piloto conferiu 4.536 registros de previsão: um para cada um dos 1.512 pares em cada uma das três repetições. O script comparou identificadores, documentos, grupos, contagens de palavras e sinais da regra de comprimento com o corpus fixado. Também verificou que cada grupo aparece em uma única parte de teste por repetição. A orientação dos escores foi conferida pela leitura do código do seminário: o sinal positivo favorece a versão apresentada como original no CSV.

| Comprimento da simplificação | Pares | Documentos |
|---|---:|---:|
| Mais curta | 480 | 140 |
| Mesmo tamanho | 497 | 139 |
| Mais longa | 535 | 139 |
| Mesmo tamanho ou mais longa | 1.032 | 151 |
| Total | 1.512 | 154 |

Um documento pode contribuir para vários grupos. O recorte principal inclui 68,3% dos pares e 151 documentos; o documento com mais exemplos nesse recorte contribui com 23 pares. A contagem usa a regra do seminário: entradas numéricas e pontuação não contam como palavras. O piloto mede a composição da amostra. A comparação de desempenho fica para a avaliação.

## Como preencher as fichas

1. Distribuam [Ficha 1](fichas/Ficha_1.csv) a um integrante e [Ficha 2](fichas/Ficha_2.csv) a outro. As fichas contêm os mesmos 30 pares, com ordens diferentes de linhas e de frases. Foram sorteados dez pares por grupo, sem repetir documentos.
2. Baixem o CSV e importem na planilha com separador vírgula, codificação UTF-8 e colunas de frases como texto. Leiam apenas sua ficha, sem consultar o corpus nem o gabarito.
3. Na coluna `mais_simples`, marquem **A** ou **B** conforme a frase que seria mais fácil para um leitor adulto não especialista. Usem **IGUAL** se as duas parecerem igualmente simples e **INDETERMINADO** quando faltar contexto ou houver diferença de sentido que impeça a comparação. Uma frase mais longa pode ser mais clara.
4. Na coluna `justificativa`, anotem o elemento que orientou a decisão. Exemplo: “B explica o termo em linguagem mais comum”. Preencham todas as linhas individualmente e devolvam suas cópias ao terceiro integrante, antes da discussão.
5. O terceiro integrante gera a chave localmente após receber as respostas. Como A e B podem trocar de lado, é preciso alinhar as respostas pelo código do par e pela frase escolhida antes de contar concordâncias. Registrem a concordância com denominador e mantenham as respostas originais separadas da discussão de divergências.

## Reproduzir

No ambiente Python do [seminário](../README.md), execute a partir da raiz:

```bash
python trabalho-pratico/piloto.py --saida /tmp/pln-piloto
```

Para uma execução sem baixar novamente o corpus, acrescente `--dataset /caminho/pss3_align_no_splits_ori_nat.tsv`. O script gera duas fichas, um resumo no terminal e a chave `gabarito.csv`. Guarde a chave fora do GitHub e não a distribua aos revisores. Fonte das frases: [PorSimplesSent, Leal, Duran e Aluísio (2018)](https://aclanthology.org/C18-1034/).

**Uso de ferramentas de IA nesta etapa:** o ChatGPT auxiliou na implementação e na verificação do script do piloto, na geração das fichas e na redação das instruções. Os julgamentos de simplicidade foram feitos por dois integrantes. Os resultados da comparação estão em [REVISAO_HUMANA.md](REVISAO_HUMANA.md).
