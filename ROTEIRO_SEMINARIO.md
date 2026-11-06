# Complexidade textual em português: comparação automática de frases originais e simplificadas

**Pergunta:** em pares do PorSimplesSent, quatro medidas simples de texto ajudam a identificar a frase original melhor que uma regra de comprimento?

## Roteiro de 18 minutos

| Slide | Tempo | Ponto de fala |
| --- | --- | --- |
| 1. Tema | 0:30 | Apresentar equipe e pergunta. |
| 2. Complexidade e legibilidade | 1:30 | Explicar que propriedades do texto e compreensão do leitor são relacionadas, mas distintas. Aplicação: apoiar a adaptação de materiais. |
| 3. Leituras de base | 2:00 | Explicar uma contribuição de cada artigo e como ela orientou uma decisão do projeto. |
| 4. Medidas | 2:00 | Comprimento, letras por palavra, proporção de palavras longas e diversidade lexical. Dar um exemplo dos limites de medir complexidade com extensão. |
| 5. Dados | 2:00 | PorSimplesSent, pares ORI→NAT, mudanças reais de versão e divisão por produção textual. |
| 6. Métodos | 2:00 | Regra de comprimento e regressão logística sobre diferenças de medidas. Explicar por que avaliar A/B e B/A. |
| 7. Resultados | 2:30 | 316 pares de teste, 632 ordenações; comparar acurácia e macro-F1 e discutir o subconjunto de comprimentos iguais. |
| 8. Erro e limites | 2:00 | Mostrar um erro registrado. Explicar o que o rótulo mede e o que faltaria para avaliar compreensão humana. |
| 9. Demonstração | 2:00 | Mostrar um par e a decisão no notebook. Se a rede falhar, use a saída já registrada no slide 7 e o exemplo do slide 8. |
| 10. Conclusão | 1:30 | Responder à pergunta dentro deste corpus e propor avaliação com leitores como etapa futura. |

O limite do enunciado é **20 minutos**. Ensaiem com meta de 18 minutos e distribuam a fala entre todos: cerca de 6 min para 3 pessoas, 4 min 30 s para 4 ou 3 min 36 s para 5. Com 4 pessoas, uma divisão prática é **slides 1–3 (4 min), 4–5 (4 min), 6–7 (4 min 30 s) e 8–10 (5 min 30 s)**; a pessoa dos slides 4–5 pode apresentar parte da demonstração para equilibrar. Preencham os nomes na capa e na aba Equipes.

## Dois artigos para leitura e explicação

### Leal et al. (2024) — NILC-Metrix

[Artigo publicado](https://doi.org/10.1007/s10579-023-09693-w) · [Versão aberta dos autores](https://arxiv.org/abs/2201.03445).

Os autores organizam 200 medidas para português brasileiro, abrangendo propriedades como léxico, sintaxe e coesão. A ferramenta permite descrever aspectos diferentes do texto. Nosso experimento reaproveita quatro medidas de superfície do notebook didático; ele não implementa o NILC-Metrix. Na fala, expliquem por que palavras longas ou frases extensas não bastam para medir compreensão.

**Leitura prioritária:** resumo, descrição das categorias de medidas e um caso de uso. Quem apresentar deve saber dar um exemplo de uma dimensão que nosso notebook não cobre.

### Leal, Duran e Aluísio (2018) — PorSimplesSent

[Artigo do COLING](https://aclanthology.org/C18-1034/) · [Corpus dos autores](https://github.com/sidleal/porsimplessent).

O trabalho organiza pares de frases em português alinhados por versões de simplificação e discute como reduzir soluções triviais baseadas em extensão. Nosso teste usa apenas o recorte ORI→NAT do PSS3, com mudanças e sem divisão de frases. O experimento tem sua própria seleção, atributos e separação por produção; a acurácia não é uma reprodução nem uma comparação direta com a publicada.

**Leitura prioritária:** construção do corpus, variantes dos pares e seção de avaliação. Quem apresentar deve saber explicar por que “versão original” é um rótulo operacional e por que variantes da mesma produção ficam juntas.

## Critérios do enunciado

| Peso | Onde demonstrar |
| --- | --- |
| Conteúdo (40%) | Conceito e aplicação, corpus real, método, resultado e caso de erro. |
| Leituras (20%) | Slide 3 e vínculos explícitos entre as contribuições dos artigos e o desenho do experimento. |
| Slides e apoio (15%) | Sequência problema → dados → método → evidência → conclusão; fontes junto dos números e exemplos. |
| Oral (25%) | Fala distribuída, explicação em linguagem própria e ensaio cronometrado. |

## Comandos da prática

Da raiz do repositório:

```bash
uv run --with scikit-learn==1.8.0 python classificar_complexidade.py
uv run --with scikit-learn==1.8.0 jupyter lab Classificador_Complexidade.ipynb
```

O corpus é baixado da versão fixada do repositório dos autores e conferido por SHA-256. O script aceita uma cópia local do mesmo TSV em `--dataset`. O resultado desta execução está em `Resultado_Classificador.json`. A licença do corpus é CC BY 4.0; o material cita Leal, Duran e Aluísio (2018).
