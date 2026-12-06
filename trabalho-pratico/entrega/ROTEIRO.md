# Roteiro de falas | Trabalho prático de PLN

**Quando a simplificação deixa a frase mais longa?**  
Eduardo, Prince e Rodrigo · UFPA · 7 de dezembro de 2026

## Como usar no ensaio

| Pessoa | Slides | Relógio | Assunto |
|---|---:|---:|---|
| Prince | 1 a 3 | 0:00–3:10 | Problema, exemplo e corpus |
| Eduardo | 4 a 7 | 3:10–9:50 | Representações, validação, resultados e triagem |
| Rodrigo | 8 a 10 | 9:50–14:20 | Demonstração, fichas e conclusão |
| Rodrigo | 11 | Apoio | Referências, sem fala prevista |

**Meta: 14min20s, com 40s de margem até o limite de 15 minutos.** O relógio inclui as trocas de pessoa e a demonstração. Os tempos são pontos de passagem para o ensaio, não uma duração medida.

Os parágrafos abaixo são falas sugeridas. As linhas em itálico indicam o que mostrar na tela. Ensaiem uma vez com cronômetro e ajustem as pausas ao ritmo de cada um. Deixem a aplicação aberta, com as duas frases da demonstração prontas para colar. Para abrir sem rede, configurem as dependências antes e usem uma cópia local do corpus com a opção `--dataset`. O comando está no [guia do protótipo](../PROTOTIPO.md).

Se estiverem atrasados na entrada do Rodrigo, mostrem a decisão do primeiro par e o encaminhamento de frases iguais. A inversão de A e B pode ficar para as perguntas.

## Prince | problema e corpus

### Slide 1 · Abertura

**0:00–0:30**

Boa tarde. Somos Prince, Eduardo e Rodrigo. No seminário, comparamos formas de identificar a frase original em pares de português. Neste trabalho, voltamos a esses pares para olhar uma situação em particular: quando a simplificação fica do mesmo tamanho ou até maior que a original. Também testamos se o sistema pode deixar alguns casos para revisão.

### Slide 2 · Uma explicação pode alongar a frase

**0:30–1:45**

*Mostre os dois trechos, de cima para baixo.*

Aqui, na original, temos “outra medida preventiva”. Na simplificação, a expressão passa a ser “outra medida para evitar os males causados pelo sol”. A segunda versão ocupa mais espaço porque explica o que a medida pretende evitar. Os trechos são só uma parte das sentenças: na contagem completa, elas tinham doze e dezoito palavras.

Se a única pista do sistema fosse o tamanho, ele diria que a versão mais longa é a original e erraria esse par. E, nesse exemplo, até o híbrido do seminário errou nas três repetições. Isso nos levou a uma pergunta que dá pra testar: quando a simplificação mantém ou aumenta o tamanho da frase, o híbrido consegue reconhecer a original melhor do que um modelo com medidas mais simples?

### Slide 3 · O corpus fornece a ordem editorial

**1:45–3:10**

Usamos o PorSimplesSent, apresentado por Leal e colegas. Nele, uma frase original já vem alinhada a uma versão que foi reescrita para facilitar a leitura. Usamos pares em que houve alteração. Quando a simplificação dividia a original em duas ou mais frases, deixamos esse exemplo de fora. Depois dos filtros, ficaram mil quinhentos e doze pares de cento e cinquenta e quatro documentos.

Separamos os pares pela contagem de palavras. Em quatrocentos e oitenta pares, a simplificação ficou mais curta. Em quatrocentos e noventa e sete, ficou do mesmo tamanho. Em quinhentos e trinta e cinco, ficou mais longa. Os dois últimos grupos formam o nosso recorte principal, com mil e trinta e dois pares.

O corpus indica qual versão veio primeiro. Por isso, quando falarmos em acerto, estamos falando de reconhecer a original registrada no corpus. Agora, o Eduardo vai explicar o que os modelos observam em cada par.

## Eduardo | método e resultados

### Slide 4 · O híbrido compara duas representações

**3:10–4:45**

Começamos pela regra de comprimento: ela escolhe a frase mais longa como original. O modelo superficial vai um pouco além. Ele combina quatro medidas, como a quantidade de palavras e a média de letras por palavra. O híbrido junta dezoito medidas linguísticas com TF-IDF. Entre as medidas linguísticas, entram, por exemplo, a frequência das palavras e a distância entre palavras ligadas na estrutura da frase. O TF-IDF dá pesos a palavras e sequências de duas palavras com base no uso delas no treino.

Para comparar duas frases, representamos cada uma por um vetor e subtraímos o vetor de B do vetor de A. A regressão logística aprende um peso para cada diferença e combina tudo em um escore. Se o escore for positivo, o modelo favorece A como original. Se for negativo, favorece B. Uma troca de posição inverte o sinal. Quando o escore fica perto de zero, podemos encaminhar o par para revisão.

*Ao mencionar a subtração, fale “A menos B”. Separe a diferença entre os vetores do escore que o modelo calcula a partir dela.*

### Slide 5 · Nenhum documento de teste escolhe o limiar

**4:45–6:40**

Frases de um mesmo documento costumam compartilhar vocabulário e assunto. Se a gente espalhasse essas frases entre treino e teste, o modelo poderia acertar usando padrões de uma notícia que já conhecia. Por isso, separamos por documento e mantivemos juntos documentos que compartilhavam uma mesma frase normalizada.

Na avaliação externa, dividimos os documentos em cinco partes. A cada rodada, treinamos com quatro e testamos na parte que ficou de fora. Fizemos isso com três sementes, ou seja, com três formas de distribuir os documentos entre as partes.

Dentro de cada conjunto de treino, usamos outras três partes para escolher a regularização da regressão e calcular os limiares da triagem. Os limiares vêm da magnitude dos escores obtidos nessas validações internas. Usamos os percentis dez e vinte, o que dá dois alvos de encaminhamento. Depois de fixar os limiares, aplicamos o modelo aos documentos do teste externo e medimos quantos pares foram encaminhados de fato. O vocabulário, os pesos do TF-IDF e a escala das medidas também foram aprendidos no treino de cada divisão.

*Se precisar resumir: “A parte interna escolhe os parâmetros. A parte externa mede o desempenho em documentos que ficaram de fora.”*

### Slide 6 · O ganho se mantém quando a frase cresce

**6:40–8:15**

*Comece pela última linha da tabela. Depois, aponte a linha “Mais longa”.*

No recorte principal, em que a simplificação ficou do mesmo tamanho ou maior, o superficial teve sessenta e seis vírgula oitenta e três por cento de acurácia. O híbrido chegou a oitenta e um vírgula cinquenta e dois. São catorze vírgula setenta pontos percentuais de diferença. Comparamos os modelos nos mesmos pares e reamostramos documentos inteiros para calcular o intervalo de confiança de noventa e cinco por cento. Ele vai de onze vírgula cinquenta a dezessete vírgula noventa e cinco pontos percentuais.

Agora reparem na linha das simplificações mais longas. Como a regra sempre escolhe a frase maior, ela erra todos esses casos por definição. Mesmo nessa linha, o híbrido obteve oitenta e cinco vírgula zero cinco por cento. Isso mostra que ele consegue reconhecer o padrão editorial em muitos casos em que o comprimento favorece a versão errada. Como comparamos conjuntos de medidas, esse resultado não diz qual atributo isolado produziu o ganho.

### Slide 7 · A triagem troca cobertura por menos erros

**8:15–9:50**

A segunda pergunta é o que acontece se o sistema puder encaminhar alguns casos em vez de responder a todos. Cobertura é a porcentagem das previsões que ficaram na fila automática. Sem triagem, a cobertura é de cem por cento e a acurácia é de oitenta e dois vírgula trinta e seis.

Para o alvo de vinte por cento de revisão, a cobertura ficou em setenta e nove vírgula cinquenta por cento. Entre as previsões mantidas, a acurácia foi de oitenta e nove vírgula sessenta e três. Esse percentual se refere só à parte que o modelo decidiu automaticamente.

Dos setecentos e setenta e três erros originais, trezentos e noventa e nove foram encaminhados e trezentos e setenta e quatro ficaram na fila automática. O custo é que a triagem também mandou para revisão casos que já estavam corretos. Contamos previsões ao longo de três repetições, por isso esses números não são pares únicos. Agora, Rodrigo vai mostrar como essa decisão aparece no protótipo.

## Rodrigo | demonstração, fichas e conclusão

### Slide 8 · Demonstração: comparar duas frases

**9:50–12:10**

*Abra o protótipo com a tela já pronta. Use o seguinte par, criado para a demonstração:*

- **Frase A:** O uso de protetor solar é outra medida preventiva.
- **Frase B:** Usar protetor solar é outra medida para evitar problemas causados pelo sol.

Vou colocar as duas versões e clicar em comparar. A ferramenta respondeu que A parece ser a original. O escore veio positivo, o que indica o lado que o modelo favoreceu.

*Troque as frases de posição e clique de novo.*

Agora a frase que a ferramenta escolheu está no campo B. O escore mudou de sinal porque invertemos a ordem. Se o escore tiver magnitude pequena, a indicação pode ser de revisão. Vou mostrar o caso mais fácil de ver: colocar a mesma frase nos dois campos.

*Cole a mesma frase em A e B. Mostre a mensagem de encaminhamento.*

Aqui não há diferença entre as duas versões, então aparece o pedido de revisão. A aplicação roda no computador e pode ser usada para conferir pares de um acervo. Se houver encaminhamento, cabe a uma pessoa ler as versões e decidir o que fazer com aquele caso.

*Se o navegador falhar, volte ao slide 8. Leia a saída já testada do exemplo: “A frase A parece ser a original. Escore de decisão: mais um vírgula cinco sete sete”. Depois descreva a troca de lados e a mensagem de revisão.*

### Slide 9 · Os revisores concordaram em 13 de 30 pares

**12:10–13:20**

Eu e o Prince também avaliamos trinta pares. A pergunta era qual das versões parecia mais fácil de entender para um adulto que não conhecesse o assunto. Cada um preencheu sua ficha. Em alguns pares, a mesma frase aparecia como A para um e como B para o outro. Para contar a concordância, alinhamos as frases, porque comparar só a letra daria um resultado errado.

Concordamos em treze pares, ou quarenta e três vírgula três por cento. Em onze, escolhemos frases diferentes. Em seis, um escolheu uma frase e o outro considerou as duas equivalentes. Um exemplo é o par que usa “choque térmico” em uma versão e “choque de temperatura” na outra. Nós dois marcamos B, mas eram versões diferentes. Esse percentual mede o nosso acordo ao ler os pares; a acurácia do classificador foi calculada com os rótulos do corpus.

### Slide 10 · O que podemos concluir

**13:20–14:20**

Voltando à pergunta do início: nesse corpus, o híbrido superou o modelo superficial mesmo quando a simplificação manteve ou aumentou a contagem de palavras. O protótipo também mostrou como encaminhar casos em que o modelo tem pouca evidência para escolher. Isso reduz o número de erros que passam automaticamente, mas deixa trabalho para quem revisa.

A tarefa que avaliamos foi reconhecer a original. Para descobrir se alguém compreendeu melhor uma versão, precisaríamos de uma atividade com leitores e perguntas sobre o conteúdo. Os dados, os resultados e as instruções para executar o protótipo estão no repositório da equipe. Obrigado.

### Slide 11 · Referências

*Deixem o slide disponível para perguntas. Não há leitura programada.*

## Perguntas para ensaiar

### Prince · Por que usar esse corpus?

O PorSimplesSent já indica qual versão é a original e como ela se alinha à reescrita. O recorte sem divisão evita comparar uma frase inteira com apenas um fragmento. A avaliação parte desse rótulo editorial, que serve para identificar a original.

### Eduardo · Por que usar regressão logística?

Usamos o mesmo tipo de modelo para comparar duas representações sem trocar também o algoritmo. A regressão aprende pesos para as diferenças e, sem intercepto, o escore troca de sinal quando invertemos A e B. Isso também torna simples encaminhar exemplos próximos de zero.

### Eduardo · O híbrido teve 89,63% no corpus inteiro?

A acurácia sem triagem foi 82,36%. Com alvo de revisão de 20%, a acurácia foi 89,63% entre os 79,50% de previsões que o sistema manteve. O restante foi encaminhado. A revisão por uma pessoa não foi medida como etapa da triagem.

### Eduardo · Vocês provam que o ganho vem da sintaxe?

Não dá para isolar a sintaxe por essa comparação. O híbrido junta TF-IDF e medidas de superfície, léxico e sintaxe. O que verificamos aqui é o ganho da combinação inteira sobre as quatro medidas superficiais naquele recorte.

### Rodrigo · Os 43,3% significam que o classificador errou mais da metade?

Treze de trinta é a concordância entre os dois integrantes sobre qual frase parecia mais fácil. Para o modelo, um acerto é identificar a original que o corpus registra. São perguntas e dados de referência diferentes.

### Rodrigo · Por que a demonstração não conta como teste?

Para demonstrar, ajustamos o aplicativo com todo o corpus. Os resultados do estudo vêm das previsões em documentos que ficaram fora de cada treino externo. A demonstração serve para mostrar a interface e os tipos de saída.
