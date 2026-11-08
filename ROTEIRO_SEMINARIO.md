# Roteiro do seminário: complexidade sentencial em português

**Título:** Avaliação automática da complexidade sentencial em português: contribuição de atributos lexicais e sintáticos em um estudo comparativo.

**Objetivo da fala:** explicar o problema, relacionar a literatura às decisões do experimento e interpretar evidências, incluindo resultados que não confirmaram a expectativa de ganho.

## Apresentação principal: 18 minutos

| Slide | Assunto | Tempo | Ideia que a pessoa precisa explicar |
|---|---|---:|---|
| 1 | Tema | 0:30 | Apresentar os integrantes e a pergunta central. |
| 2 | Conceitos | 1:30 | Separar propriedades linguísticas, legibilidade e compreensão. |
| 3 | PorSimplesSent | 1:30 | Mostrar que a construção do corpus altera a dificuldade da tarefa. PSS2 seleciona uma parte por escore de comprimento e sobreposição. |
| 4 | NILC-Metrix | 1:15 | Explicar as dimensões e por que comparar grupos de medidas. |
| 5 | Hipóteses | 1:00 | Definir o que seria evidência de ganho além da superfície. |
| 6 | Dados | 1:30 | 1.512 pares, 154 documentos e rótulo editorial. |
| 7 | Representações | 1:30 | Exemplificar frequência lexical, dependências sintáticas e TF-IDF. |
| 8 | Modelo e validação | 1:45 | Diferenças entre frases, regularização, divisão externa e interna. |
| 9 | Resultado principal | 1:30 | Híbrido 82,4%; intervalo por documento e limite da comparação. |
| 10 | Ablação | 1:15 | Ganho lexical dominante; ganho sintático adicional incerto. |
| 11 | Comprimento | 1:15 | Mesmo tamanho não torna as frases equivalentes para o modelo. |
| 12 | Erro | 1:30 | Explicação pode alongar a frase e ainda confundir os modelos. |
| 13 | Limitações | 1:15 | Ausência de teste externo e de evidência com leitores. |
| 14 | Conclusão | 0:45 | Responder à pergunta com o alcance exato dos resultados. |

Slides 15–16 são apoio para referências e demonstração. Não precisam entrar na sequência principal. Se houver demonstração ao vivo, substituir parte da discussão, preservando o limite de 20 minutos. O notebook contém saídas salvas para apresentação sem rede.

## Distribuição da fala

Como os nomes e o tamanho final da equipe não foram informados, definir pessoas antes do ensaio. Meta por pessoa: aproximadamente 6 minutos em uma equipe de 3, 4min30 em uma de 4 ou 3min36 em uma de 5. A pessoa responsável pelo código deve ensaiar também a explicação conceitual.

Para quatro pessoas, uma divisão possível é:

- Pessoa A: slides 1–3 e 5, total de 4min30.
- Pessoa B: slides 4, 6 e 7, mais a introdução de 15 segundos do slide 8, total de 4min30.
- Pessoa C: restante do slide 8, slides 9–10 e abertura de 15 segundos do slide 11, total de 4min30.
- Pessoa D: restante do slide 11 e slides 12–14, total de 4min30.

O retorno da pessoa A no slide 5 é uma transição deliberada da literatura para a pergunta. Outra distribuição é válida se o ensaio mostrar equilíbrio. Inserir os nomes na capa antes da entrega.

## Explicações para estudar

### O que é ablação?

Comparar o sistema completo com versões que retiram uma família de informação. Se o desempenho cai ao retirar léxico, isso é evidência de contribuição preditiva naquele protocolo. Não demonstra causalidade da dificuldade de leitura.

### Por que separar por documento?

Frases de uma mesma notícia compartilham assunto e estilo. Misturá-las entre treino e teste pode facilitar a tarefa artificialmente. O código mantém a produção inteira no mesmo grupo e verifica também repetição de frases normalizadas.

### Por que validação aninhada?

Escolher C olhando o desempenho no teste faria o teste participar do ajuste. A divisão interna escolhe o parâmetro. A divisão externa estima o desempenho em documentos não usados naquele ajuste.

### O que significa 82,4%?

Acurácia pareada média do híbrido no protocolo descrito, com meio acerto para empate. O intervalo condicional por grupos é de 79,9% a 84,6%. Não significa que 82,4% dos leitores compreenderiam o texto.

### Aumentar o número de medidas sempre ajuda?

Não. Superfície + léxico alcançou 77,2%; o conjunto completo, 77,1%. A diferença de acrescentar sintaxe ficou em −0,12 ponto percentual, com intervalo de −1,53 a +1,24. O estudo não encontrou ganho adicional claro nessa combinação.

### Então por que usar regressão logística em um trabalho de mestrado?

O modelo linear permite controlar o algoritmo enquanto se investigam representações. A profundidade está na pergunta, no desenho experimental, nos controles, na análise de erros e na relação com a literatura. A revisão discute redes neurais, mas o experimento não mede seu desempenho.

### O resultado supera os artigos?

Não é uma comparação direta. Mudam variantes do corpus, filtros, unidade, atributos e validação. A Tabela 9 de Leal et al. (2018) demonstra a sensibilidade ao cenário. Os resultados de NILC-Metrix em documentos também correspondem a outra tarefa.

### O que falta para ser um avaliador de compreensão?

Definir público e tarefa, obter respostas de leitores, relacionar essas respostas aos escores e avaliar um domínio externo. Tempos de leitura podem complementar respostas de compreensão, com controle do desenho. Essas etapas não foram executadas.

## Atendimento aos critérios da professora

| Critério | Peso | Evidência preparada | Responsabilidade da equipe |
|---|---:|---|---|
| Conteúdo | 40% | Conceitos, aplicações, corpus, método, resultados e limites | Entender o que cada medida observa e o que a tarefa prediz |
| Leituras | 20% | Dois artigos centrais, três complementares, fichamentos e notas com fontes | Ler as seções indicadas e explicar decisões ligadas às referências |
| Slides | 15% | Sequência de 14 slides principais e 2 de apoio, tabelas editáveis e fontes | Inserir nomes e conferir no computador da apresentação |
| Oral | 25% | Roteiro de 18 minutos e sugestão de divisão | Ensaiar com cronômetro e equilibrar a fala |

## Ensaio final

1. Ler o resumo e as limitações do [relatório](estudo/RELATORIO.md).
2. Conferir os [fichamentos](estudo/REFERENCIAS.md) com os PDFs dos artigos.
3. Cada integrante explicar um resultado e um erro sem ler a tela.
4. Ensaiar em 18 minutos, deixando 2 minutos de margem.
5. Abrir os slides e o notebook no computador que será usado, com uma cópia local.
