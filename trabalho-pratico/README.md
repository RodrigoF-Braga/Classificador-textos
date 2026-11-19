# Quando a simplificação deixa a frase mais longa?

**Trabalho prático de PLN | Eduardo, Prince e Rodrigo**

O protótipo receberá duas versões em português da mesma frase e indicará qual o modelo considera original, ou se prefere não decidir. Um uso possível é revisar pares de um acervo de simplificações. O rótulo de referência vem do processo editorial. Acertá-lo não demonstra que um leitor compreendeu melhor a outra versão.

## Pergunta

Quando a simplificação mantém ou aumenta o número de palavras, o modelo híbrido ainda identifica a original melhor que um classificador que usa só as quatro medidas superficiais? Se permitirmos que o modelo deixe alguns pares para revisão humana, qual será a relação entre cobertura e acurácia?

O [seminário](../README.md) já comparou representações e analisou erros. O híbrido atingiu 82,36% nos 1.512 pares de 154 documentos. Esse é um resultado anterior. O trabalho prático acrescenta uma avaliação sistemática por tipo de par e um protótipo local que pode encaminhar casos para revisão. O protocolo foi escrito após conhecermos os resultados agregados e exemplos do seminário; a análise no mesmo corpus será retrospectiva.

## Como avaliar

1. Usar o mesmo recorte ORI–NAT do PorSimplesSent e as predições fora do treino do seminário. Conferir a correspondência dos identificadores, a orientação dos escores e a contagem de palavras do código original. Separar os pares por comprimento da simplificação em relação à original: menor, igual ou maior. Registrar número de pares e de documentos por grupo antes de interpretar diferenças.
2. Comparação principal: híbrido menos superficial, em pontos percentuais de acurácia, nos pares de comprimento igual ou maior. Informar também os resultados separados para os três grupos e para a regra de comprimento. Para cada modelo, acerto vale 1; empate, 0,5; erro, 0. Calcular a média das três repetições por par. Estimar o intervalo da diferença por reamostragem pareada de documentos. Com poucos documentos, apresentar a contagem e tratar a diferença como descritiva.
3. No protótipo, usar a distância absoluta do escore de decisão até zero para ordenar pares por segurança. Comparar decidir sempre com encaminhar aproximadamente 10% ou 20% para revisão. Fixar os limiares a partir de escores de validação gerados apenas nos documentos do treino externo. Aplicar cada limiar sem ajuste no teste e registrar a cobertura efetiva (fração decidida) e a acurácia entre os pares decididos. Um escore alto não é garantia de acerto. Relatar também a quantidade de erros que ainda passam pela triagem.
4. Dois integrantes revisarão independentemente uma amostra com meta de 30 pares (até dez por grupo, sorteio com semente fixa, ordem A/B aleatória, sem ver original, predições ou resposta do colega). Marcar versão que parece mais simples, empate ou indeterminada, e anotar uma justificativa curta, como termo substituído ou explicação acrescentada. O terceiro integrante registra divergências após a rodada independente. Informar denominador e concordância bruta antes de discutir casos. A amostra descreve o julgamento da equipe e não substitui um estudo com leitores.
5. O protótipo deve rodar em CPU, sem API paga, aceitar duas frases e apresentar a decisão ou o encaminhamento. Testar inversão A/B, entradas vazias e frases idênticas. A demonstração ao vivo e a estimativa de desempenho usarão procedimentos distintos: o desempenho será sempre medido em documentos fora do treino.

## Referências de partida

- [Leal, Duran e Aluísio (2018). A Nontrivial Sentence Corpus for the Task of Sentence Readability Assessment in Portuguese.](https://aclanthology.org/C18-1034/) Fundamenta a escolha do corpus e da comparação por pares. Resultados publicados em outros recortes não constituem comparação direta.
- [Vajjala (2022). Trends, Limitations and Open Challenges in Automatic Readability Assessment Research.](https://aclanthology.org/2022.lrec-1.574/) Situa o problema de estimar dificuldade de leitura e seus limites. Ajuda a discutir o que se pode concluir a partir de rótulos editoriais.

## Retomada e entregas

| Etapa | Entrega | Estado |
|---|---|---|
| 1. Protocolo | Pergunta, comparações e critérios acima | Registrado |
| 2. Piloto | [Contagem, conferência e fichas](PILOTO.md) | Fichas prontas; revisão pela equipe pendente |
| 3. Protótipo | [Aplicação local, execução e triagem](PROTOTIPO.md) | Implementado e verificado |
| 4. Avaliação | Tabelas com incerteza, cobertura, revisão humana e exemplos | Próxima; análise automática já pode começar |
| 5. Entrega | Relatório SBC, slides, demonstração e página inicial para a professora | Pendente |

**Para retomar:** começar pela avaliação automática. Usar `estudo/predicoes_oof.csv` na comparação por comprimento e gerar `triagem_oof.csv` e `limiares.json` conforme [PROTOTIPO.md](PROTOTIPO.md). Comparar cobertura, acurácia entre as decisões e erros mantidos para os alvos de 10% e 20%, sem escolher limiares pelo teste. A concordância e os exemplos anotados entram quando as fichas estiverem preenchidas.

**Calendário:** apresentação em 7 de dezembro de 2026 (até 15 minutos, com participação dos três); entrega em 13 de dezembro (relatório em PDF com pelo menos cinco páginas de texto e uma de referências, código, documentação e slides). Na organização final do GitHub, verificar a execução a partir do README e o acesso da professora.

**Uso de ferramentas de IA — registro da etapa 1:** o ChatGPT apoiou a consulta a referências, a delimitação da pergunta, a elaboração do protocolo e a redação deste documento. A equipe revisará o protocolo e registrará os usos das etapas seguintes e os prompts relevantes para a declaração final.
