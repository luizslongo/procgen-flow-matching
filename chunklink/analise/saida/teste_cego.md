# Teste cego com participantes
7 participantes, 252 julgamentos (versão dsm4-s2026). Taxa = fração dos pares em que o participante apontou o original; 50% = indistinguível.

> **Amostra pequena (7 participantes).** Os ICs e p-valores do GEE dependem de um erro-padrão que só é confiável com mais participantes; leia esta saída como descritiva e use o IC de Wilson, que é largo, como referência. Nenhuma conclusão de equivalência ou de diferença entre estratégias é possível com esta amostra.

## Por participante (unidade independente)

| participante | experiência | acerto | E0 | E1 | E2 |
|---|---|---|---|---|---|
| 00 | muito | 83% | 92% | 83% | 75% |
| 04 | pouco | 44% | 50% | 42% | 42% |
| 04b | nunca | 100% | 100% | 100% | 100% |
| 0811 | nunca | 44% | 33% | 33% | 67% |
| 23 | nunca | 67% | 58% | 75% | 67% |
| 67 | pouco | 94% | 92% | 100% | 92% |
| 69 | pouco | 100% | 100% | 100% | 100% |

Acerto médio por participante: **76.2%** (IC95 por *bootstrap* sobre participantes: 58.7–92.9%). 5 de 7 participantes acertaram mais da metade (teste do sinal: p = 0.453; postos sinalizados contra 50%: p = 0.0781).
Diferença pareada por participante (negativo = a primeira estratégia engana mais): E2 − E1: mediana +0 pp (p = 1); E2 − E0: mediana +0 pp (p = 1).

## Acerto por estratégia

| estratégia | julgamentos | acerto | IC95 Wilson (ingênuo) | IC95 GEE | IC90 GEE | d′ | equivalente a 50% (±10 pp)? |
|---|---|---|---|---|---|---|---|
| E0 | 84 | 75.0% | [64.8, 83.0] | [52.6, 89.0] | [56.5, 87.4] | 0.95 | não |
| E1 | 84 | 76.2% | [66.1, 84.0] | [52.4, 90.3] | [56.6, 88.7] | 1.01 | não |
| E2 | 84 | 77.4% | [67.4, 85.0] | [59.7, 88.8] | [62.9, 87.4] | 1.06 | não |

## Contrastes (GEE; razão de chances de acertar; < 1 = a primeira estratégia engana mais)

| contraste | razão de chances | IC95 | p |
|---|---|---|---|
| E2 × E1 | 1.07 | [0.61, 1.86] | 0.813 |
| E2 × E0 | 1.14 | [0.64, 2.03] | 0.655 |
| E1 × E0 | 1.07 | [0.76, 1.49] | 0.707 |

## Por bioma

| bioma | E0 | E1 | E2 |
|---|---|---|---|
| overworld | 75% [57–87] (n=28) | 82% [64–92] (n=28) | 75% [57–87] (n=28) |
| treetop | 68% [49–82] (n=28) | 68% [49–82] (n=28) | 71% [53–85] (n=28) |
| underground | 82% [64–92] (n=28) | 79% [60–90] (n=28) | 86% [69–94] (n=28) |

## Por experiência com o jogo

| experiência | participantes | E0 | E1 | E2 |
|---|---|---|---|---|
| muito | 1 | 92% | 83% | 75% |
| nunca | 3 | 64% | 69% | 78% |
| pouco | 3 | 81% | 81% | 78% |

Confiança média (1 = chute, 3 = muita certeza): nos acertos 2.04, nos erros 1.77. Tempo mediano por tela: 5.5 s.
