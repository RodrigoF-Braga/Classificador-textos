# Roteiro de 15 minutos

Planejem **14min20s de fala e demonstração**, com 40s de margem. Deixem a aplicação aberta antes de começar.

| Tempo | Pessoa | Slides |
|---|---|---|
| 0:00–3:10 | Prince | 1–3: problema, exemplo e corpus |
| 3:10–9:50 | Eduardo | 4–7: modelo, protocolo e resultados |
| 9:50–14:20 | Rodrigo | 8–11: demonstração, fichas e conclusão |

## Prince — 3min10s
“Nosso trabalho recebe duas versões de uma frase e tenta identificar qual é a original. Uma pista imediata seria o comprimento. Só que, para simplificar, às vezes precisamos explicar um termo. ‘Medida preventiva’ pode dar lugar a uma descrição do que se quer evitar. Nesse exemplo, a versão simplificada fica maior. Então perguntamos se o modelo consegue reconhecer a original mesmo nesses casos.”

“Usamos o PorSimplesSent, que já registra qual é a original e qual foi reescrita. Foram 1.512 pares de 154 documentos. A simplificação manteve ou aumentou a contagem em 1.032 pares. Essa é a parte central da comparação. Agora, Eduardo explica o que o modelo enxerga em cada par.”

## Eduardo — 6min40s
“Comparamos a regra que escolhe a frase mais longa, o modelo superficial com quatro medidas e o híbrido, que junta TF-IDF e 18 atributos. Subtraímos o vetor B do vetor A e a regressão logística combina as diferenças em um escore. O sinal favorece A ou B; quanto mais perto de zero, mais sentido faz encaminhar o caso.”

“Para separar treino e teste, a unidade é o documento. Frases do mesmo documento podem compartilhar estilo e assunto. Em cada treino externo, usamos três partes internas para escolher a regularização e calcular os limiares. Assim, aplicamos ao teste regras que já estavam definidas.”

“No recorte principal, o híbrido passou de 66,83% para 81,52% em relação ao superficial: um ganho de 14,70 pontos. Se olharmos só as 535 simplificações mais longas, a regra de comprimento erra por definição. O híbrido ainda acerta 85,05%. O intervalo foi obtido reamostrando documentos e não tratando todas as frases como independentes.”

“Sem triagem, contamos 773 erros. Com o alvo de 20%, restaram 374 erros na fila automática. A acurácia entre as previsões mantidas chegou a 89,63%, mas a cobertura caiu para 79,50%. Dos 930 casos encaminhados, 477 já estavam corretos. O resultado ajuda a dimensionar o custo de revisão. Rodrigo vai mostrar o que a decisão parece para quem usa a ferramenta.”

## Rodrigo — 4min30s
Cole como A: “O uso de protetor solar é outra medida preventiva.” Como B: “Usar protetor solar é outra medida para evitar problemas causados pelo sol.”

“Este é um exemplo preparado para a demonstração. A ferramenta indica A. Se trocarmos a ordem, a mesma frase passa a ser B e o escore muda de sinal. Se o par ficar perto do limite, a ferramenta recomenda revisão. Para mostrar isso de forma simples, podemos inserir a mesma frase nos dois campos.”

Depois da demonstração (slide 9, cerca de 40s): “Lemos 30 pares de forma independente. Como A e B trocavam de posição, comparamos a frase que cada um escolheu. Concordamos em 13 pares. Em 11 escolhemos frases opostas e, em seis, um de nós indicou empate. Por exemplo, um preferiu a versão com ‘choque térmico’ e o outro a reescrita com ‘choque de temperatura’. Isso mostra que a percepção de simplicidade pode variar, mesmo dentro da equipe.”

“Em resumo, o híbrido reconheceu a original mesmo quando o comprimento apontava na direção errada. A triagem reduziu os erros que passaram automaticamente, mas gerou uma fila de revisão. Nosso experimento mede concordância com o rótulo do corpus. Ele não mede quanto uma pessoa entendeu da frase.”

Caso o navegador não abra, descreva as três ações no slide 8 e use a saída de terminal do exemplo: “A frase A parece ser a original. Escore de decisão: +1.577.”
