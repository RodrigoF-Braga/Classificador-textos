# Avaliação automática: comprimento e triagem

Nos 1.032 pares em que a versão simplificada manteve ou aumentou o número de palavras, o modelo híbrido identificou a original com 81,52% de acurácia, contra 66,83% do superficial. O ganho foi de 14,70 pontos percentuais (IC 95%: 11,50 a 17,95). Os 151 documentos desse recorte ficaram fora do treino nas respectivas previsões externas. O híbrido combina TF-IDF e 18 atributos linguísticos; o superficial usa quatro atributos. A comparação não permite atribuir o ganho a um atributo isolado.

| Versão simplificada | Pares | Regra de comprimento | Superficial | Híbrido | Diferença híbrido − superficial (pp) |
|---|---:|---:|---:|---:|---:|
| Mais curta | 480 | 100,00% | 68,33% | 84,17% | +15,83 |
| Mesmo tamanho | 497 | 50,00% | 62,91% | 77,73% | +14,82 |
| Mais longa | 535 | 0,00% | 70,47% | 85,05% | +14,58 |
| Mesmo tamanho ou mais longa | 1.032 | 24,08% | 66,83% | 81,52% | +14,70 |
| Todos | 1.512 | 48,18% | 67,31% | 82,36% | +15,06 |

A regra escolhe a frase mais longa como original. Por isso, erra por definição quando a simplificação é mais longa. Cada empate vale meio acerto. Para os modelos, calculamos a média das três repetições por par e a diferença entre modelos no mesmo par. O intervalo usa 2.000 reamostragens de grupos inteiros de documentos, com reposição, semente 7301 e percentis 2,5 e 97,5. Ele descreve a incerteza condicional às previsões salvas, sem retreinar os modelos. O seminário já trazia acurácias por estrato; a comparação pareada no recorte combinado e a triagem aprofundam esse resultado.

## Quanto trabalho a triagem encaminha?

| Alvo de revisão | Previsões encaminhadas | Cobertura automática | Acurácia entre as previsões mantidas | Erros encaminhados | Erros que ficaram |
|---|---:|---:|---:|---:|---:|
| Sem filtro | 0 | 100,00% | 82,36% | 0 | 773 |
| 10% | 450 | 90,08% | 86,44% | 219 | 554 |
| 20% | 930 | 79,50% | 89,63% | 399 | 374 |

As contagens são de previsões, não de pares únicos: 1.512 pares × três repetições = 4.536. Na referência sem filtro, houve 54 empates, contabilizados separadamente dos 773 erros e pontuados com meio acerto. Ambas as políticas encaminharam todos os empates.

Com o alvo de 20%, os 930 encaminhamentos incluem 399 erros, 54 empates e 477 previsões que já estavam corretas. A triagem retirou 51,6% dos erros originais da fila automática. Isso não informa quantos foram corrigidos por uma pessoa. Os limiares foram definidos na validação interna de cada treino; não foram ajustados para obter uma cobertura específica no teste.

## Alcance e reprodução

Os resultados dizem respeito ao rótulo editorial do PorSimplesSent. A análise é retrospectiva e não mede compreensão de leitores nem desempenho em outro corpus. Na [revisão humana](REVISAO_HUMANA.md), os dois integrantes concordaram em 13 dos 30 pares (43,3%). As fichas avaliaram a facilidade de leitura percebida pelos integrantes.

Na raiz, use o ambiente e o comando de geração descritos em [PROTOTIPO.md](PROTOTIPO.md). Em seguida:

```bash
.venv-estudo/bin/python trabalho-pratico/avaliar.py --triagem .cache-complexidade/triagem/triagem_oof.csv
```

A saída completa está em [avaliacao.json](avaliacao.json). O programa confere as chaves, divisões e margens antes de cruzar as tabelas. O ChatGPT auxiliou na implementação do cálculo, na execução, na interpretação dos resultados e na redação desta análise.
