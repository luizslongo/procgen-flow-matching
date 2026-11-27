# Teste cego com participantes
> Análise de sensibilidade: participantes excluídos: 00.

6 participantes, 216 julgamentos (versão dsm4-s2026). Taxa = fração dos pares em que o participante apontou o original; 50% = indistinguível.

> **Amostra pequena (6 participantes).** Os ICs e p-valores do GEE dependem de um erro-padrão que só é confiável com mais participantes; leia esta saída como descritiva e use o IC de Wilson, que é largo, como referência. Nenhuma conclusão de equivalência ou de diferença entre estratégias é possível com esta amostra.

## Por participante (unidade independente)

| participante | experiência | acerto | E0 | E1 | E2 |
|---|---|---|---|---|---|
| 04 | pouco | 44% | 50% | 42% | 42% |
| 04b | nunca | 100% | 100% | 100% | 100% |
| 0811 | nunca | 44% | 33% | 33% | 67% |
| 23 | nunca | 67% | 58% | 75% | 67% |
| 67 | pouco | 94% | 92% | 100% | 92% |
| 69 | pouco | 100% | 100% | 100% | 100% |

Acerto médio por participante: **75.0%** (IC95 por *bootstrap* sobre participantes: 56.5–93.5%). 4 de 6 participantes acertaram mais da metade (teste do sinal: p = 0.688; postos sinalizados contra 50%: p = 0.156).
Diferença pareada por participante (negativo = a primeira estratégia engana mais): E2 − E1: mediana +0 pp (p = 1); E2 − E0: mediana +0 pp (p = 0.75).

## Acerto por estratégia

| estratégia | julgamentos | acerto | IC95 Wilson (ingênuo) | IC95 GEE | IC90 GEE | d′ | equivalente a 50% (±10 pp)? |
|---|---|---|---|---|---|---|---|
| E0 | 72 | 72.2% | [61.0, 81.2] | [47.8, 88.1] | [52.0, 86.2] | 0.83 | não |
| E1 | 72 | 75.0% | [63.9, 83.6] | [47.5, 90.9] | [52.3, 89.1] | 0.95 | não |
| E2 | 72 | 77.8% | [66.9, 85.8] | [56.6, 90.4] | [60.4, 88.9] | 1.08 | não |

## Contrastes (GEE; razão de chances de acertar; < 1 = a primeira estratégia engana mais)

| contraste | razão de chances | IC95 | p |
|---|---|---|---|
| E2 × E1 | 1.17 | [0.65, 2.11] | 0.61 |
| E2 × E0 | 1.35 | [0.79, 2.30] | 0.277 |
| E1 × E0 | 1.15 | [0.81, 1.64] | 0.423 |

## Por bioma

| bioma | E0 | E1 | E2 |
|---|---|---|---|
| overworld | 75% [55–88] (n=24) | 79% [60–91] (n=24) | 79% [60–91] (n=24) |
| treetop | 62% [43–79] (n=24) | 67% [47–82] (n=24) | 67% [47–82] (n=24) |
| underground | 79% [60–91] (n=24) | 79% [60–91] (n=24) | 88% [69–96] (n=24) |

## Por experiência com o jogo

| experiência | participantes | E0 | E1 | E2 |
|---|---|---|---|---|
| nunca | 3 | 64% | 69% | 78% |
| pouco | 3 | 81% | 81% | 78% |

Confiança média (1 = chute, 3 = muita certeza): nos acertos 1.94, nos erros 1.72. Tempo mediano por tela: 5.2 s.
