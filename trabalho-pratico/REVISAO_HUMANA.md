# Revisão dos pares pela equipe

Dois integrantes preencheram fichas com os mesmos 30 pares de documentos distintos: dez em que a simplificação ficou mais curta, dez com a mesma contagem de palavras e dez em que ficou mais longa. As fichas apresentaram os pares em ordens diferentes. Em 14 pares, A e B também trocaram de lado. Para comparar as respostas, usamos o código do par e identificamos a frase escolhida em cada ficha.

As respostas “frase A” e “frase B” foram registradas como A e B, inclusive uma grafia “fase B”. Houve seis respostas “nenhuma”, contando uma grafia “neenhuma”. As seis justificativas descreviam as frases como equivalentes em dificuldade. Por isso, essas respostas foram registradas como **IGUAL**. Nenhuma foi registrada como **INDETERMINADO**.

| Comprimento da simplificação | Concordância | Escolheram frases opostas | Um escolheu uma frase e o outro indicou empate |
|---|---:|---:|---:|
| Mais curta | 4 | 6 | 0 |
| Mesmo tamanho | 5 | 2 | 3 |
| Mais longa | 4 | 3 | 3 |
| Total | **13** | **11** | **6** |

A concordância bruta foi de **13/30 (43,3%)**: ambos escolheram a simplificação em dez pares e a original em três. Se olharmos apenas os 24 pares em que os dois escolheram uma frase, a concordância foi de 13/24 (54,2%). Esse é um recorte complementar; o resultado principal inclui os empates.

No par **P11**, a original usa “choque térmico” e a simplificação usa “choque de temperatura”. A reescrita foi de 14 para 18 palavras. Os dois anotaram B, mas B correspondia a frases diferentes. Um escolheu a reescrita e o outro, a original. As justificativas desse par mencionam palavras mais comuns ou simples; elas não identificam com segurança qual parte da frase gerou a divergência.

A amostra descreve os julgamentos de dois integrantes, em dez pares de cada estrato. Ela não estima acurácia do modelo, não mede compreensão de leitores e não permite concluir que um grupo de comprimento produza mais desacordo que outro. Parte das justificativas foi genérica, o que limita a análise das razões de cada escolha.

## Reproduzir

Gere o gabarito local com [piloto.py](piloto.py), conforme [PILOTO.md](PILOTO.md). Na raiz, execute o script com as duas fichas na ordem original:

```bash
python trabalho-pratico/avaliar_fichas.py /caminho/Ficha_1.csv /caminho/Ficha_2.csv /caminho/gabarito.csv
```

O script confere os códigos e a correspondência das frases nas fichas. Ele imprime apenas contagens e proporções. As respostas individuais e o gabarito não fazem parte do repositório.
