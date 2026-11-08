# Dicionário das 18 características

Cada frase gera um vetor. O classificador recebe a diferença entre os vetores das duas frases. `estudo_complexidade.py` é a definição executável.

| Grupo | Atributo | Definição |
|---|---|---|
| Superfície | palavras | Quantidade de sequências de letras, preservando hífen/apóstrofo internos. Números não contam. |
| Superfície | letras_por_palavra | Média de caracteres alfabéticos por palavra. |
| Superfície | fracao_longa | Fração de palavras com ao menos 7 letras. Limiar didático fixado antes da extensão. |
| Superfície | ttr | Formas distintas após casefold divididas pelo número de palavras. Sensível ao comprimento. |
| Léxico | zipf_media | Média da frequência Zipf de todas as palavras, obtida no wordfreq em português. |
| Léxico | zipf_p10 | Percentil 10 das frequências, para representar a parte menos frequente do vocabulário. |
| Léxico | fracao_zipf_menor_3 | Fração com Zipf < 3, incluindo formas sem cobertura. É um limiar operacional de frequência, sem norma de dificuldade humana. |
| Léxico | fracao_sem_cobertura | Fração com retorno 0 no recurso. Pode refletir raridade, grafia, nomes ou falta de cobertura. |
| Léxico | zipf_conteudo_media | Média Zipf das formas NOUN, VERB, ADJ ou ADV identificadas pelo spaCy. Exclui PROPN e AUX. |
| Léxico | zipf_conteudo_p10 | Percentil 10 dessas palavras de conteúdo. |
| Sintaxe | dependencia_media | Distância média entre dependente e núcleo, contando posições de tokens sem pontuação/espaços. Exclui a raiz e núcleos ausentes desse conjunto. |
| Sintaxe | dependencia_maxima | Maior distância de dependência. |
| Sintaxe | profundidade_media | Média da quantidade de ancestrais de cada token, até a raiz. |
| Sintaxe | profundidade_maxima | Maior profundidade. |
| Sintaxe | fracao_subordinacao | Fração de tokens com relação básica UD acl, advcl, ccomp, xcomp ou csubj. Proxy de subordinação, não contagem manual de orações. |
| Sintaxe | fracao_verbos | Fração de tokens VERB ou AUX. |
| Sintaxe | fracao_pronomes | Fração de tokens PRON. |
| Sintaxe | fracao_passivas | Fração de tokens com subtipo de dependência `pass` ou traço morfológico `Voice=Pass`. Proxy automático, não proporção de orações passivas. |

## Convenções que afetam a interpretação

- As seis medidas lexicais usam formas de superfície, sem lematização. As duas de conteúdo dependem também da classificação gramatical automática.
- Ausência de palavras de conteúdo produz zero nas duas medidas correspondentes. Isso pode coincidir numericamente com baixa cobertura.
- As proporções sintáticas usam todos os tokens não pontuação/espaço, incluindo números. A contagem superficial tem outra tokenização. Essa diferença é explícita e permanece igual em todas as divisões.
- As frequências vêm de recurso externo fixo. Coesão entre frases, idade de aquisição, conhecimento prévio e interpretação semântica contextual não entram nas 18 medidas.
- TF-IDF representa unigramas e bigramas de palavras. Aprende vocabulário e IDF somente no treino de cada divisão. Não oferece uma representação semântica contextual como um Transformer.
- No híbrido, o bloco numérico padronizado é dividido por √18 antes de concatenar com o TF-IDF. Essa escala foi fixada no código antes da execução.
- Correlação entre atributos impede interpretar o sinal de cada coeficiente isoladamente como uma regra universal ou efeito causal.
