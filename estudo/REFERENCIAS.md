# Leituras e relação com o estudo

## Dois artigos centrais

### 1. Leal, Duran e Aluísio (2018) — desenho da tarefa

**A Nontrivial Sentence Corpus for the Task of Sentence Readability Assessment in Portuguese.** COLING, p. 401–413.

[Artigo](https://aclanthology.org/C18-1034/) · [PDF](https://aclanthology.org/C18-1034.pdf)

O artigo transforma simplificações alinhadas em um problema de ordenação de sentenças e examina três formas de tratar a divisão de frases. A Tabela 9 mostra quanto essa escolha altera a avaliação: com 17 atributos e SVMRank, as acurácias são 83,39% no PSS1, 74,20% no PSS2 e 53,67% no PSS3. A regra baseada em extensão também varia muito. O PSS3 exclui divisões de sentença e torna o comprimento menos decisivo.

**Contribuição para nosso trabalho:** fundamenta o pareamento, a escolha de um recorte difícil e o controle do comprimento. **Limite da comparação:** usamos somente ORI→NAT, filtros próprios, outros atributos e separação por documento. Nossos números não constituem reprodução nem superação desses resultados.

### 2. Leal et al. (2024) — representação linguística

**NILC-Metrix: assessing the complexity of written and spoken language in Brazilian Portuguese.** Language Resources and Evaluation, 58, 73–110. Publicação online em 2023.

[Publicação](https://doi.org/10.1007/s10579-023-09693-w) · [Versão aberta dos autores](https://arxiv.org/abs/2201.03445)

O sistema reúne 200 métricas de diferentes níveis linguísticos. As aplicações incluem comparação de modalidades e predição de complexidade. Na versão aberta, a seção 4.3 e a Tabela 10 comparam grupos de atributos na classificação de textos PorSimples: todas as métricas alcançam macro-F1 0,704, contra 0,679 para o conjunto Coh-Metrix-Port.

**Contribuição:** motiva organizar atributos por dimensão e comparar sua contribuição empiricamente. **Limite:** classificação de documentos em três classes difere de ordenação de sentenças. As 18 medidas deste projeto são uma implementação própria inspirada nas dimensões, sem reproduzir NILC-Metrix. Os resultados detalhados acima vêm da versão aberta, e não de acesso ao texto integral da edição da revista.

## Referências complementares em inglês

| Referência | O que acrescenta | Aplicação e limite no seminário |
|---|---|---|
| Vajjala (2022), **Trends, Limitations and Open Challenges in Automatic Readability Assessment Research**. LREC, 5366–5377. [Artigo e PDF](https://aclanthology.org/2022.lrec-1.574/) | Revisão crítica. As seções 3.3 e 3.4 distinguem desempenho no corpus e validação do que os rótulos representam. | Fundamenta a discussão de validade: reconhecer uma edição não demonstra compreensão por leitores. A revisão organiza evidências, sem fornecer um classificador pronto. |
| Deutsch, Jasbi e Shieber (2020), **Linguistic Features for Readability Assessment**. BEA, 1–17. [Artigo e PDF](https://aclanthology.org/2020.bea-1.1/) | Compara atributos linguísticos, modelos neurais e combinações em WeeBit e Newsela. O benefício dos atributos depende do modelo e do volume de dados. | Motiva testar a complementaridade, em vez de presumir que mais atributos sempre ajudam. Nosso híbrido usa TF-IDF, sem reproduzir a arquitetura neural do artigo. |
| Naous et al. (2024), **ReadMe++: Benchmarking Multilingual Language Models for Multi-Domain Readability Assessment**. EMNLP, 12230–12266. [Artigo e PDF](https://aclanthology.org/2024.emnlp-main.682/) | Introduz 9.757 sentenças anotadas por humanos, de 112 fontes, em cinco idiomas. | Fundamenta a necessidade de avaliar transferência de domínio. O conjunto não inclui português e não integra nosso experimento. |

## Leitura adicional sobre validação cognitiva

Leal et al. (2020). **Using Eye-tracking Data to Predict the Readability of Brazilian Portuguese Sentences in Single-task, Multi-task and Sequential Transfer Learning Approaches.** [COLING](https://aclanthology.org/2020.coling-main.512/).

Usa medidas de rastreamento ocular em modelos de complexidade sentencial. Ajuda a explicar uma possível ligação com o processamento humano. Tempos de fixação também exigem interpretação e controle do leitor. Não coletamos dados oculares nem reproduzimos esse experimento.

## Recursos e atribuição

- **PorSimplesSent**, Sidney Evaldo Leal e colaboradores, [repositório](https://github.com/sidleal/porsimplessent), CC BY 4.0. O script fixa o commit e verifica SHA-256. Exemplos no material são desse corpus, salvo indicação contrária.
- **wordfreq 3.1.1**, [documentação do projeto](https://github.com/rspeer/wordfreq). Frequência Zipf em português é um indicador de uso estimado, com limitações de cobertura. Código Apache 2.0, dados redistribuídos com atribuição conforme as licenças descritas pelo projeto. Não redistribuímos a base lexical.
- **spaCy 3.8.11 e pt_core_news_sm 3.8.0**, [modelos em português](https://spacy.io/models/pt). Análise morfossintática automática, sujeita a erros. Não substitui anotação linguística humana.
- **scikit-learn 1.8.0**, [validação cruzada](https://scikit-learn.org/stable/modules/cross_validation.html). Implementação de regressão logística e divisão por grupos.

## Ordem de leitura para a equipe

1. Todos: resumo, construção do corpus e Tabela 9 do artigo de 2018.
2. Todos: organização das métricas e experimento 4.3 da versão aberta de NILC-Metrix.
3. Responsável pela metodologia: seções 3.3–3.4 de Vajjala e `PROTOCOLO.md`.
4. Responsável pela discussão: resultados de Deutsch et al. e motivação de ReadMe++.

Na apresentação, cada referência deve sustentar uma decisão ou uma limitação concreta. Não apresentar os artigos complementares como experimentos que a equipe reproduziu.
