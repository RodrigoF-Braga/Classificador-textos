# Protocolo da extensão experimental

Registro de decisões antes da execução desta extensão, em 08/11/2026. O grupo já examinou o experimento preliminar no mesmo corpus. Este estudo é exploratório, sem pré-registro independente nem teste externo intocado.

## Pergunta e hipóteses
Informações lexicais e sintáticas acrescentam capacidade de reconhecer a versão original em pares original/simplificada, além de medidas superficiais? H1: o conjunto de 18 características supera as quatro superficiais. H2: o ganho persiste em pares de comprimento igual e quando a simplificação é mais longa. H3: combinar TF-IDF e características explícitas pode melhorar o desempenho. São hipóteses a testar, não conclusões antecipadas.

## Dados e unidades
PorSimplesSent PSS3 ORI→NAT, versão e SHA-256 do script preliminar. Somente pares alterados, sem divisão de sentença. Mesmos filtros e agrupamento por produção, unindo produções com frases normalizadas repetidas. Unidade de observação: par. As duas ordens de um par ficam sempre juntas.

## Representações fixadas
Superfície: quatro medidas anteriores. Léxico: seis medidas de frequência externa wordfreq 3.1.1, incluindo média, percentil 10, proporção Zipf<3, proporção sem cobertura, média e percentil 10 de palavras de conteúdo, excluindo nomes próprios. Sintaxe: oito indicadores do spaCy pt_core_news_sm 3.8.0 (distância média/máxima de dependência, profundidade média/máxima, proporções de subordinação, verbos/auxiliares, pronomes e passivas). TF-IDF: unigramas/bigramas de palavras, min_df=2, até 20.000 características.

## Modelos
Regra de comprimento; regressão logística sem intercepto sobre diferenças: superfície, léxico, sintaxe, superfície+léxico, superfície+sintaxe, léxico+sintaxe, completo; TF-IDF; híbrido TF-IDF+completo. Mesmo algoritmo linear para isolar a representação. Nenhum ajuste fino de Transformer nesta execução.

## Avaliação
Validação cruzada externa de 5 partes por grupos, repetida com sementes 42, 123, 2026. Em cada treino externo, validação interna de 3 partes por grupos escolhe C em {0,01;0,1;1;10}. Empate escolhe menor C. Escala e vocabulário/IDF são ajustados apenas no treino de cada divisão interna/externa.

Métrica primária: acurácia pareada, com 0,5 para empate, equivalente à acurácia nas duas ordens. Também macro-F1 nas duas ordens, taxa de empate e acurácia média por documento. Subgrupos definidos antes da execução: original mais longa, mesmo número de palavras, simplificação mais longa.

Incerteza: bootstrap por grupo de documentos (2.000 reamostragens, semente 7301), preservando pares e agregando as três predições fora da amostra de cada par antes de reamostrar. Intervalo percentil 95% condicionado às predições obtidas; não inclui toda a incerteza de retreino. Desvio entre as três repetições é descritivo; repetições não são amostras independentes. Diferenças entre modelos usam os mesmos grupos reamostrados. Sem testes múltiplos de significância.

## Diagnóstico e transparência
Guardar divisões, hiperparâmetros, predições fora da amostra, coeficientes padronizados e exemplos de erros. Analisar ablação e erros sem excluir casos por desempenho. Pesos não indicam causalidade. A referência é a operação editorial de simplificação, não compreensão observada, escolaridade ou acessibilidade garantida. Avaliação humana e transferência de domínio permanecem limitações.
