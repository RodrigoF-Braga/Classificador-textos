# Avaliação automática da complexidade sentencial em português

## Contribuição de atributos lexicais e sintáticos em um estudo comparativo

**Natureza:** estudo exploratório para o seminário de PLN, com código e avaliação reprodutíveis. **Execução:** 08/11/2026. **Recorte:** identificação da versão original em pares original/simplificação natural do PorSimplesSent.

## Resumo

Investigamos se informações lexicais e sintáticas acrescentam poder de discriminação às quatro medidas superficiais do protótipo. Comparamos dez configurações no mesmo corpus e nas mesmas divisões. A avaliação usa validação cruzada aninhada por documento, com cinco partes externas e três repetições. Os 1.512 pares pertencem a 154 documentos. O modelo superficial obteve 67,31%; o conjunto completo de 18 atributos, 77,11%; e o híbrido com TF-IDF, 82,36%. A ablação indica que o ganho se concentra nos atributos lexicais. O resultado é sobre a distinção editorial existente no corpus. Não mede diretamente compreensão, grau escolar ou adequação a um público.

## 1. Problema e relevância em PLN

Escolher materiais de leitura, revisar comunicações públicas e apoiar simplificação exige considerar o público e a tarefa. A **complexidade linguística** reúne propriedades observáveis do texto. A **legibilidade**, no sentido de facilidade de leitura, depende também do leitor. **Compreensão** é um resultado que precisa ser observado em uma tarefa humana. A distinção entre bom desempenho preditivo e validade do construto é central em Vajjala (2022).

Uma palavra longa pode ser familiar; uma palavra curta pode ser especializada. “Átomo” tem cinco letras e pode exigir conhecimento que a contagem não representa. Uma explicação pode aumentar a extensão enquanto torna uma expressão mais explícita. Além disso, a oração “O documento que a comissão revisou foi publicado” exige resolver relações entre elementos distantes. Esses exemplos motivam dimensões diferentes, sem atribuir dificuldade universal a qualquer frase.

O trabalho delimita a unidade à **sentença**. Coesão entre sentenças e estrutura global de documentos continuam relevantes conceitualmente, mas ficam fora da implementação.

## 2. Pergunta e contribuição

**Pergunta:** informações lexicais e sintáticas ajudam a reconhecer simplificações além do tamanho das frases?

- **H1:** o conjunto completo supera o modelo superficial.
- **H2:** o ganho permanece em pares com mesmo comprimento e em simplificações mais longas.
- **H3:** combinar a representação textual TF-IDF e atributos explícitos melhora o desempenho em relação ao TF-IDF isolado.

A contribuição desta atividade é um experimento comparativo auditável, com ablação, incerteza e discussão de erros. O método de regressão logística e as famílias de atributos são conhecidos. Não reivindicamos um algoritmo novo nem estado da arte. O [protocolo](PROTOCOLO.md) registra as decisões antes desta extensão. Como o grupo já examinou o protótipo no mesmo corpus, a investigação permanece exploratória.

## 3. Fundamentação e escolhas

O artigo de **Leal, Duran e Aluísio (2018)** orienta a tarefa pareada e a análise do viés de comprimento. **NILC-Metrix, Leal et al. (2024)** orienta as dimensões linguísticas e a comparação entre famílias de atributos. **Deutsch et al. (2020)** motiva testar empiricamente a combinação de representações. **Vajjala (2022)** fundamenta as cautelas sobre o que se mede. **Naous et al. (2024)** motiva discutir transferência entre domínios.

Os [fichamentos e links](REFERENCIAS.md) detalham problema, método, contribuição e limites. Mantivemos os dois artigos centrais, pois são adequados ao português e à tarefa. As referências adicionais ampliam a crítica metodológica e a ligação com pesquisas internacionais.

## 4. Corpus e validade dos rótulos

Usamos o arquivo PSS3 ORI→NAT do PorSimplesSent. O script fixa o commit e verifica SHA-256. Das 2.081 linhas, retém pares marcados como alterados e sem divisão de sentença. Remove igualdade após normalização e repetições do mesmo par dentro da produção. Restam **1.512 pares, 154 documentos e 3.021 frases distintas**.

O rótulo significa que uma sentença era a original e a outra resultou de simplificação natural no processo de elaboração do corpus. Não recebemos uma medida individual de esforço de leitura. A referência editorial é um indicador indireto, sujeito a escolhas de edição, contexto ausente e possíveis inconsistências.

Os pares se distribuem em 480 com original mais longa, 497 de mesmo comprimento e 535 com simplificação mais longa. A comparação de extensão utiliza o tokenizador do projeto, que ignora números e mantém hífen/apóstrofo internos. Essa composição explica por que a regra “a mais longa é a original” fica perto de 50%.

## 5. Representações e modelos

### 5.1 Atributos explícitos

- **Superfície, 4:** número de palavras, comprimento médio, proporção de palavras longas e diversidade lexical TTR.
- **Léxico, 6:** frequências Zipf médias e baixas, cobertura e medidas de palavras de conteúdo, usando wordfreq em português.
- **Sintaxe, 8:** distâncias de dependência, profundidade e proporções morfossintáticas calculadas com spaCy.

O [dicionário](DICIONARIO_ATRIBUTOS.md) especifica denominadores, filtros e valores ausentes. As métricas são próprias e não equivalem à implementação NILC-Metrix. Frequência aproxima familiaridade, mas depende do corpus externo. A sintaxe vem de um analisador automático e pode conter erros.

### 5.2 Comparação pareada

Para duas sentenças A e B, construímos a diferença de representações:

`d = φ(A) − φ(B)`

Uma regressão logística regularizada aprende `s(A,B) = wᵀd`, sem intercepto. Margem positiva favorece A como original; negativa favorece B. A inversão das frases troca o sinal: `s(B,A) = −s(A,B)`. Durante o treino, cada par aparece nas duas ordens com rótulos opostos. O sistema pode aprender sinais de simplificação sem favorecer a posição A ou B.

A escala numérica é estimada apenas no treino, depois do espelhamento. A probabilidade logística é uma probabilidade da classe editorial sob o modelo; não é uma probabilidade calibrada de compreensão. Os relatórios guardam margens, sem interpretá-las como confiança humana.

### 5.3 TF-IDF e híbrido

TF-IDF usa palavras e sequências de duas palavras, mínimo de duas ocorrências documentais e até 20.000 termos. O vocabulário e IDF são aprendidos exclusivamente no treino de cada divisão. Para cada par, subtraímos as representações das duas frases. O híbrido concatena essa diferença aos 18 atributos padronizados, com escala fixa do bloco numérico de `1/√18`.

Todos os modelos aprendidos usam o mesmo algoritmo linear, permitindo estudar as representações. A regra de comprimento oferece uma referência sem aprendizagem. Não executamos ajuste fino de BERT ou de outro Transformer. A comparação com métodos neurais aparece na revisão bibliográfica, sem apresentar resultados que não foram medidos.

## 6. Avaliação e controles

### 6.1 Validação cruzada aninhada

Em cada uma das três repetições, dividimos os documentos em cinco partes externas. Cada parte atua uma vez como teste. Dentro dos quatro blocos restantes, três partes internas escolhem a regularização `C ∈ {0,01; 0,1; 1; 10}`. Empates na seleção favorecem o menor C. O modelo final daquela divisão é treinado somente no treino externo.

Usamos sementes 42, 123 e 2026. Todas as configurações recebem as mesmas divisões. Cada par gera três predições fora da amostra, uma por repetição. São **1.512 pares observados repetidamente**, e não 4.536 observações independentes. Cada orientação de um par fica no mesmo bloco. O agrupamento também une documentos que compartilham frases normalizadas, com verificações executáveis em todas as divisões.

### 6.2 Métricas e incerteza

A métrica principal é a média de acertos por par. Empate recebe 0,5, equivalente a avaliar ambas as posições com desempate fixo. Também registramos macro-F1 nas duas ordens, taxa de empate e média de acurácia por grupo documental.

O intervalo de 95% usa 2.000 reamostragens de **grupos inteiros**, preservando seus pares. Antes disso, agregamos as três pontuações de cada par. As diferenças entre métodos usam os mesmos grupos sorteados. Esse intervalo é **condicional às predições obtidas**: não retreina os modelos e não cobre toda a incerteza do procedimento. O desvio entre repetições é descritivo. Não usamos as 15 partes como observações independentes em um teste t.

## 7. Resultados

| Configuração | Acurácia | IC 95% por grupos | Macro-F1 | Desvio entre repetições |
|---|---:|---:|---:|---:|
| Regra de comprimento | 48,18% | 45,66–50,75% | 0.467 | 0,00% |
| Superfície (4) | 67,31% | 65,10–69,41% | 0.673 | 0,27% |
| Léxico (6) | 75,29% | 72,96–77,42% | 0.753 | 0,19% |
| Sintaxe (8) | 56,83% | 54,57–59,14% | 0.566 | 0,71% |
| Superfície + léxico (10) | 77,23% | 74,92–79,45% | 0.772 | 0,28% |
| Superfície + sintaxe (12) | 69,71% | 67,60–71,85% | 0.697 | 0,17% |
| Léxico + sintaxe (14) | 77,13% | 74,87–79,29% | 0.771 | 0,25% |
| Completo (18) | 77,11% | 74,90–79,12% | 0.771 | 0,23% |
| TF-IDF | 72,62% | 70,64–74,61% | 0.725 | 0,35% |
| Híbrido: TF-IDF + 18 | 82,36% | 79,93–84,59% | 0.824 | 0,59% |

O híbrido teve o maior valor observado entre as configurações avaliadas. Esse resultado se refere a este corpus, a esta grade de parâmetros e a este protocolo. Os 69,62% do protótipo antigo vieram de uma única divisão, portanto não devem ser comparados diretamente aos 67,31% da nova avaliação superficial.

### 7.1 Ablação e diferenças pareadas

Ablação significa retirar um grupo de informação e repetir a avaliação. Todas as diferenças abaixo estão em **pontos percentuais**.

| Comparação | Diferença | IC 95% da diferença |
|---|---:|---:|
| Completo − superfície | +9.80 | [+7.38; +12.19] |
| Adicionar léxico à superfície | +9.92 | [+7.58; +12.18] |
| Adicionar sintaxe à superfície | +2.40 | [+0.71; +4.06] |
| Adicionar sintaxe a superfície + léxico | -0.12 | [-1.53; +1.24] |
| Híbrido − TF-IDF | +9.74 | [+7.41; +12.19] |

O ganho completo sobre superfície sustenta H1 neste recorte. A adição lexical apresenta ganho maior que a adição sintática. Ao acrescentar sintaxe ao conjunto superfície + léxico, o intervalo da diferença atravessa zero. Portanto, os dados não mostram um ganho incremental claro nesse caso. Isso não implica que sintaxe seja irrelevante para compreensão: pode haver redundância, limitações das métricas ou erros do analisador.

O híbrido supera TF-IDF isolado nesta avaliação, apoiando H3. O melhor C do híbrido foi 10 nas 15 divisões externas, a borda superior da grade. Isso sinaliza que a busca não esgotou a regularização possível. A grade permaneceu fixa após a observação dos resultados.

### 7.2 Comprimento como possível atalho

| Subgrupo | Pares | Regra | Superfície | Completo | Híbrido |
|---|---:|---:|---:|---:|---:|
| Original mais longa | 480 | 100,00% | 68,33% | 77,22% | 84,17% |
| Mesmo comprimento | 497 | 50,00% | 62,91% | 73,61% | 77,73% |
| Simplificação mais longa | 535 | 0,00% | 70,47% | 80,25% | 85,05% |

Nos pares de mesmo comprimento, o completo e o híbrido mantêm acurácia acima da regra. Quando a simplificação é mais longa, a regra erra todos os pares por construção, enquanto os modelos aprendidos continuam discriminando as versões. Isso apoia H2 descritivamente. Controlar a contagem de palavras não controla todas as diferenças de extensão, conteúdo ou estrutura.

## 8. Erros e interpretação

As frases abaixo vêm do PorSimplesSent, CC BY 4.0. A escolha dos exemplos é exploratória. O relatório JSON guarda os primeiros cinco casos de categorias definidas no código, em ordem do corpus, e o CSV contém todas as predições.

**Par 0, reorganização da estrutura.** Original: “O que chamou a atenção das autoridades foi o aumento no número de ataques em relação aos outros anos.” Simplificação: “O aumento no número de ataques em relação aos outros anos chamou a atenção das autoridades.” O completo erra nas três repetições, enquanto TF-IDF e híbrido acertam. Uma interpretação possível é que o padrão de palavras ajuda a distinguir essa reformulação; não isolamos causalmente a característica responsável.

**Par 4, explicação mais longa.** A expressão “outra medida preventiva” aparece como “outra medida para evitar os males causados pelo sol”. A sentença passa de 12 para 18 palavras. Completo e híbrido erram nas três repetições. Frequência e estrutura automáticas não capturam suficientemente o efeito dessa explicação no contexto.

**Par 6, nominalização.** Original: “A retirada de chapéus e bonés da cabeça em ambientes fechados.” Simplificação: “Retirar chapéus e bonés da cabeça em ambientes fechados.” Completo e híbrido também erram nas três repetições. A mudança de construção pode exigir informação que a combinação adotada representa inadequadamente.

Os pesos do modelo completo são registrados nas 15 divisões. Algumas medidas de frequência têm sinal negativo consistente, associando maior frequência à versão simplificada. Esse sinal é uma associação condicional a outras variáveis correlacionadas. Não demonstra causa nem permite dizer que uma palavra específica determina a compreensão.

## 9. Limitações e ameaças à validade

1. **Validade do construto:** identificação de uma versão editorial não equivale à compreensão de leitores reais.
2. **Generalização:** um único recorte jornalístico em português. Não há teste externo em textos escolares, jurídicos ou clínicos.
3. **Cobertura linguística:** faltam coesão entre frases, semântica contextual, conhecimento prévio e medidas cognitivas.
4. **Ferramentas externas:** frequências e parser podem ter vieses e erros. A sobreposição entre fontes de pré-treino desses recursos e notícias do corpus não foi auditada.
5. **Dependência:** o controle bloqueia documentos e frases exatamente iguais após normalização. Paráfrases e notícias relacionadas podem permanecer em grupos distintos.
6. **Escolhas exploratórias:** o corpus já havia sido examinado. Os intervalos não substituem validação confirmatória em dados novos e não corrigem todas as comparações exploratórias.
7. **Comparabilidade bibliográfica:** filtros, unidade de análise e protocolos diferem dos artigos. Acurácias publicadas não formam uma tabela de competição com estes resultados.
8. **Generalização semântica:** TF-IDF pode reconhecer convenções de edição ou expressões recorrentes. Seu ganho não prova compreensão da linguagem.

## 10. Conclusão e próximos experimentos

As medidas superficiais constituem uma referência útil, mas deixam informação disponível no vocabulário. Neste estudo, atributos lexicais aumentaram a discriminação das versões. A combinação com TF-IDF teve o melhor desempenho observado. A sintaxe isolada teve resultado modesto e não acrescentou ganho claro ao conjunto que já incluía superfície e léxico.

Para avançar além deste seminário, a prioridade científica seria testar um domínio externo e medir desempenho em uma tarefa de compreensão com leitores do público-alvo. Uma comparação com um Transformer em português, nas mesmas divisões e com orçamento de ajuste explícito, investigaria a contribuição de representações contextuais. Essas etapas estão propostas, não executadas.

## 11. Como reproduzir e auditar

Na raiz do repositório, consulte o README. O ambiente completo está em `estudo/requirements-lock.txt`. `estudo_complexidade.py` reproduz extração, seleção e avaliação. `estudo/resultados.json` guarda métricas, divisões e escolhas de C. `estudo/predicoes_oof.csv` registra uma margem por modelo, par e repetição. `Estudo_Complexidade.ipynb` oferece uma leitura guiada e pode ser aberto com resultados salvos, sem refazer o treinamento.

Os testes verificam agrupamento de frases repetidas, simetria, ausência de aprendizagem do vocabulário de teste, bootstrap constante e concordância entre CSV e relatório. A análise linguística dos erros é uma interpretação exploratória, sem anotação independente por avaliadores.
