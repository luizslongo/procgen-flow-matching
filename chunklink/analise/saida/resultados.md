# Resultados dos experimentos da DSM4

Gerado por `analise/analisar.py` a partir de `dados/resultados/`.

## RQ1 — Cooperação e cognição contra baselines com a mesma permissão de edição
Taxa de montagem (IC de Wilson 95%), 30 sementes por célula.

### Montagem — orçamento padrão (e_max 10 por chunk, 40 no nível) para todas as estratégias

| bioma | pool | chunks | E0 | E1 | E2 | E2-a | E2-r |
|---|---|---|---|---|---|---|---|
| overworld | bruto | 10 | 1/30 (3% [1–17]) | 20/30 (67% [49–81]) | 24/30 (80% [63–90]) | 7/30 (23% [12–41]) | 20/30 (67% [49–81]) |
| overworld | bruto | 16 | 1/30 (3% [1–17]) | 12/30 (40% [25–58]) | 30/30 (100% [89–100]) | 29/30 (97% [83–99]) | 30/30 (100% [89–100]) |
| overworld | bruto | 24 | 4/30 (13% [5–30]) | 4/30 (13% [5–30]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) |
| overworld | reparado | 10 | 26/30 (87% [70–95]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 29/30 (97% [83–99]) | 30/30 (100% [89–100]) |
| overworld | reparado | 16 | 25/30 (83% [66–93]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) |
| overworld | reparado | 24 | 27/30 (90% [74–97]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) |
| treetop | bruto | 10 | 12/30 (40% [25–58]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 2/30 (7% [2–21]) |
| treetop | bruto | 16 | 9/30 (30% [17–48]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 23/30 (77% [59–88]) |
| treetop | bruto | 24 | 9/30 (30% [17–48]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 30/30 (100% [89–100]) |
| treetop | reparado | 10 | 10/30 (33% [19–51]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 0/30 (0% [0–11]) |
| treetop | reparado | 16 | 10/30 (33% [19–51]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 10/30 (33% [19–51]) |
| treetop | reparado | 24 | 9/30 (30% [17–48]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 30/30 (100% [89–100]) |
| underground | bruto | 10 | 11/30 (37% [22–54]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 23/30 (77% [59–88]) |
| underground | bruto | 16 | 9/30 (30% [17–48]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 30/30 (100% [89–100]) |
| underground | bruto | 24 | 13/30 (43% [27–61]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 30/30 (100% [89–100]) |
| underground | reparado | 10 | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 7/30 (23% [12–41]) | 30/30 (100% [89–100]) |
| underground | reparado | 16 | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 20/30 (67% [49–81]) | 30/30 (100% [89–100]) |
| underground | reparado | 24 | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 26/30 (87% [70–95]) | 30/30 (100% [89–100]) |

### Montagem — edição livre para todas as estratégias

| bioma | pool | chunks | E0 | E1 | E2 | E2-a | E2-r |
|---|---|---|---|---|---|---|---|
| overworld | bruto | 10 | 27/30 (90% [74–97]) | 30/30 (100% [89–100]) | 28/30 (93% [79–98]) | 14/30 (47% [30–64]) | 24/30 (80% [63–90]) |
| overworld | bruto | 16 | 24/30 (80% [63–90]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 29/30 (97% [83–99]) | 30/30 (100% [89–100]) |
| overworld | bruto | 24 | 28/30 (93% [79–98]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) |
| overworld | reparado | 10 | 26/30 (87% [70–95]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 29/30 (97% [83–99]) | 30/30 (100% [89–100]) |
| overworld | reparado | 16 | 25/30 (83% [66–93]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) |
| overworld | reparado | 24 | 27/30 (90% [74–97]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) |
| treetop | bruto | 10 | 11/30 (37% [22–54]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 2/30 (7% [2–21]) |
| treetop | bruto | 16 | 6/30 (20% [10–37]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 23/30 (77% [59–88]) |
| treetop | bruto | 24 | 8/30 (27% [14–44]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 30/30 (100% [89–100]) |
| treetop | reparado | 10 | 10/30 (33% [19–51]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 0/30 (0% [0–11]) |
| treetop | reparado | 16 | 10/30 (33% [19–51]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 10/30 (33% [19–51]) |
| treetop | reparado | 24 | 9/30 (30% [17–48]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 30/30 (100% [89–100]) |
| underground | bruto | 10 | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 25/30 (83% [66–93]) |
| underground | bruto | 16 | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 30/30 (100% [89–100]) |
| underground | bruto | 24 | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 0/30 (0% [0–11]) | 30/30 (100% [89–100]) |
| underground | reparado | 10 | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 7/30 (23% [12–41]) | 30/30 (100% [89–100]) |
| underground | reparado | 16 | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 20/30 (67% [49–81]) | 30/30 (100% [89–100]) |
| underground | reparado | 24 | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 30/30 (100% [89–100]) | 26/30 (87% [70–95]) | 30/30 (100% [89–100]) |

### Pareado E2 × E1 (A = E2; ΔKL = KL(E2) − KL(outro) nos pares em que ambos montaram; negativo favorece E2)

| bioma | pool | chunks | orçamento | montagem A × B | só A / só B | p (Holm) | ΔKL mediana [IC95] | p KL (Holm) |
|---|---|---|---|---|---|---|---|---|
| overworld | bruto | 10 | livre | 93% × 100% | 0 / 2 | 1 | +0.209 [+0.175, +0.237] | 1.03e-06 |
| overworld | bruto | 10 | padrao | 80% × 67% | 4 / 0 | 1 | -0.003 [-0.048, +0.014] | 1 |
| overworld | bruto | 16 | livre | 100% × 100% | 0 / 0 | 1 | +0.157 [+0.142, +0.190] | 2.68e-07 |
| overworld | bruto | 16 | padrao | 100% × 40% | 18 / 0 | 0.000771 | -0.072 [-0.127, -0.023] | 0.567 |
| overworld | bruto | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.202 [+0.189, +0.230] | 0.000205 |
| overworld | bruto | 24 | padrao | 100% × 13% | 26 / 0 | 3.61e-06 | -0.078 [-0.167, -0.040] | 1 |
| overworld | reparado | 10 | livre | 100% × 100% | 0 / 0 | 1 | -0.030 [-0.055, -0.016] | 0.00327 |
| overworld | reparado | 10 | padrao | 100% × 100% | 0 / 0 | 1 | -0.030 [-0.057, -0.016] | 0.00327 |
| overworld | reparado | 16 | livre | 100% × 100% | 0 / 0 | 1 | -0.039 [-0.052, -0.026] | 1.27e-06 |
| overworld | reparado | 16 | padrao | 100% × 100% | 0 / 0 | 1 | -0.039 [-0.051, -0.026] | 1.27e-06 |
| overworld | reparado | 24 | livre | 100% × 100% | 0 / 0 | 1 | -0.061 [-0.071, -0.056] | 0.000205 |
| overworld | reparado | 24 | padrao | 100% × 100% | 0 / 0 | 1 | -0.061 [-0.071, -0.056] | 0.000205 |
| treetop | bruto | 10 | livre | 100% × 100% | 0 / 0 | 1 | -0.581 [-0.624, -0.516] | 2.68e-07 |
| treetop | bruto | 10 | padrao | 100% × 100% | 0 / 0 | 1 | -0.117 [-0.189, -0.075] | 2.48e-05 |
| treetop | bruto | 16 | livre | 100% × 100% | 0 / 0 | 1 | -0.610 [-0.658, -0.502] | 2.68e-07 |
| treetop | bruto | 16 | padrao | 100% × 100% | 0 / 0 | 1 | -0.134 [-0.166, -0.066] | 0.00576 |
| treetop | bruto | 24 | livre | 100% × 100% | 0 / 0 | 1 | -0.511 [-0.550, -0.497] | 0.000205 |
| treetop | bruto | 24 | padrao | 100% × 100% | 0 / 0 | 1 | -0.106 [-0.158, -0.055] | 0.000849 |
| treetop | reparado | 10 | livre | 100% × 100% | 0 / 0 | 1 | -0.237 [-0.287, -0.197] | 1.75e-06 |
| treetop | reparado | 10 | padrao | 100% × 100% | 0 / 0 | 1 | -0.237 [-0.277, -0.197] | 1.75e-06 |
| treetop | reparado | 16 | livre | 100% × 100% | 0 / 0 | 1 | -0.241 [-0.268, -0.207] | 1.75e-06 |
| treetop | reparado | 16 | padrao | 100% × 100% | 0 / 0 | 1 | -0.241 [-0.269, -0.207] | 1.75e-06 |
| treetop | reparado | 24 | livre | 100% × 100% | 0 / 0 | 1 | -0.210 [-0.226, -0.194] | 0.000216 |
| treetop | reparado | 24 | padrao | 100% × 100% | 0 / 0 | 1 | -0.210 [-0.226, -0.194] | 0.000216 |
| underground | bruto | 10 | livre | 100% × 100% | 0 / 0 | 1 | +0.178 [+0.139, +0.208] | 5.18e-07 |
| underground | bruto | 10 | padrao | 100% × 100% | 0 / 0 | 1 | -0.003 [-0.032, +0.023] | 1 |
| underground | bruto | 16 | livre | 100% × 100% | 0 / 0 | 1 | +0.103 [+0.079, +0.161] | 9.77e-06 |
| underground | bruto | 16 | padrao | 100% × 100% | 0 / 0 | 1 | -0.108 [-0.174, -0.076] | 3.29e-06 |
| underground | bruto | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.128 [+0.112, +0.152] | 0.000205 |
| underground | bruto | 24 | padrao | 100% × 100% | 0 / 0 | 1 | -0.139 [-0.169, -0.092] | 0.0018 |
| underground | reparado | 10 | livre | 100% × 100% | 0 / 0 | 1 | +0.045 [+0.018, +0.056] | 0.046 |
| underground | reparado | 10 | padrao | 100% × 100% | 0 / 0 | 1 | +0.045 [+0.018, +0.056] | 0.046 |
| underground | reparado | 16 | livre | 100% × 100% | 0 / 0 | 1 | +0.063 [+0.040, +0.078] | 2.38e-06 |
| underground | reparado | 16 | padrao | 100% × 100% | 0 / 0 | 1 | +0.063 [+0.040, +0.078] | 2.38e-06 |
| underground | reparado | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.050 [-0.004, +0.066] | 0.0847 |
| underground | reparado | 24 | padrao | 100% × 100% | 0 / 0 | 1 | +0.050 [-0.004, +0.066] | 0.0847 |

### Pareado E2 × E2-a (A = E2; ΔKL = KL(E2) − KL(outro) nos pares em que ambos montaram; negativo favorece E2)

| bioma | pool | chunks | orçamento | montagem A × B | só A / só B | p (Holm) | ΔKL mediana [IC95] | p KL (Holm) |
|---|---|---|---|---|---|---|---|---|
| overworld | bruto | 10 | livre | 93% × 47% | 14 / 0 | 0.0118 | +0.000 [-0.000, +0.061] | 1 |
| overworld | bruto | 10 | padrao | 80% × 23% | 17 / 0 | 0.00151 | -0.000 [-0.002, +0.000] | 1 |
| overworld | bruto | 16 | livre | 100% × 97% | 1 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | bruto | 16 | padrao | 100% × 97% | 1 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | bruto | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | bruto | 24 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 10 | livre | 100% × 97% | 1 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 10 | padrao | 100% × 97% | 1 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 16 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 16 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 24 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| treetop | bruto | 10 | livre | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | bruto | 10 | padrao | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | bruto | 16 | livre | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | bruto | 16 | padrao | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | bruto | 24 | livre | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | bruto | 24 | padrao | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | reparado | 10 | livre | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | reparado | 10 | padrao | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | reparado | 16 | livre | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | reparado | 16 | padrao | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | reparado | 24 | livre | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | reparado | 24 | padrao | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| underground | bruto | 10 | livre | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| underground | bruto | 10 | padrao | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| underground | bruto | 16 | livre | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| underground | bruto | 16 | padrao | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| underground | bruto | 24 | livre | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| underground | bruto | 24 | padrao | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| underground | reparado | 10 | livre | 100% × 23% | 23 / 0 | 2.81e-05 | +0.000 [+0.000, +0.000] | 1 |
| underground | reparado | 10 | padrao | 100% × 23% | 23 / 0 | 2.81e-05 | +0.000 [+0.000, +0.000] | 1 |
| underground | reparado | 16 | livre | 100% × 67% | 10 / 0 | 0.188 | +0.000 [+0.000, +0.000] | 1 |
| underground | reparado | 16 | padrao | 100% × 67% | 10 / 0 | 0.188 | +0.000 [+0.000, +0.000] | 1 |
| underground | reparado | 24 | livre | 100% × 87% | 4 / 0 | 1 | -0.037 [-0.040, -0.033] | 0.00258 |
| underground | reparado | 24 | padrao | 100% × 87% | 4 / 0 | 1 | -0.037 [-0.040, -0.033] | 0.00258 |

### Pareado E2 × E2-r (A = E2; ΔKL = KL(E2) − KL(outro) nos pares em que ambos montaram; negativo favorece E2)

| bioma | pool | chunks | orçamento | montagem A × B | só A / só B | p (Holm) | ΔKL mediana [IC95] | p KL (Holm) |
|---|---|---|---|---|---|---|---|---|
| overworld | bruto | 10 | livre | 93% × 80% | 4 / 0 | 1 | +0.000 [-0.001, +0.002] | 1 |
| overworld | bruto | 10 | padrao | 80% × 67% | 4 / 0 | 1 | -0.001 [-0.002, +0.000] | 1 |
| overworld | bruto | 16 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | bruto | 16 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | bruto | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | bruto | 24 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 10 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 10 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 16 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 16 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| overworld | reparado | 24 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| treetop | bruto | 10 | livre | 100% × 7% | 28 / 0 | 9.16e-07 | -0.176 [-0.209, -0.143] | 1 |
| treetop | bruto | 10 | padrao | 100% × 7% | 28 / 0 | 9.16e-07 | -0.176 [-0.209, -0.143] | 1 |
| treetop | bruto | 16 | livre | 100% × 77% | 7 / 0 | 1 | +0.000 [-0.041, +0.000] | 1 |
| treetop | bruto | 16 | padrao | 100% × 77% | 7 / 0 | 1 | +0.000 [-0.041, +0.000] | 1 |
| treetop | bruto | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| treetop | bruto | 24 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| treetop | reparado | 10 | livre | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | reparado | 10 | padrao | 100% × 0% | 30 / 0 | 2.68e-07 | — | — |
| treetop | reparado | 16 | livre | 100% × 33% | 20 / 0 | 0.000208 | +0.000 [+0.000, +0.035] | 1 |
| treetop | reparado | 16 | padrao | 100% × 33% | 20 / 0 | 0.000208 | +0.000 [+0.000, +0.035] | 1 |
| treetop | reparado | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| treetop | reparado | 24 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| underground | bruto | 10 | livre | 100% × 83% | 5 / 0 | 1 | +0.000 [-0.025, +0.000] | 1 |
| underground | bruto | 10 | padrao | 100% × 77% | 7 / 0 | 1 | -0.020 [-0.052, -0.008] | 0.431 |
| underground | bruto | 16 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| underground | bruto | 16 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| underground | bruto | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| underground | bruto | 24 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| underground | reparado | 10 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| underground | reparado | 10 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| underground | reparado | 16 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| underground | reparado | 16 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| underground | reparado | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |
| underground | reparado | 24 | padrao | 100% × 100% | 0 / 0 | 1 | +0.000 [+0.000, +0.000] | 1 |

### Pareado E2 × E0 (A = E2; ΔKL = KL(E2) − KL(outro) nos pares em que ambos montaram; negativo favorece E2)

| bioma | pool | chunks | orçamento | montagem A × B | só A / só B | p (Holm) | ΔKL mediana [IC95] | p KL (Holm) |
|---|---|---|---|---|---|---|---|---|
| overworld | bruto | 10 | livre | 93% × 90% | 3 / 2 | 1 | +0.213 [+0.164, +0.256] | 7.45e-06 |
| overworld | bruto | 10 | padrao | 80% × 3% | 23 / 0 | 2.81e-05 | -0.101 [-0.101, -0.101] | 1 |
| overworld | bruto | 16 | livre | 100% × 80% | 6 / 0 | 1 | +0.140 [+0.112, +0.182] | 0.000254 |
| overworld | bruto | 16 | padrao | 100% × 3% | 29 / 0 | 4.62e-07 | +0.067 [+0.067, +0.067] | 1 |
| overworld | bruto | 24 | livre | 100% × 93% | 2 / 0 | 1 | +0.214 [+0.180, +0.226] | 1.03e-06 |
| overworld | bruto | 24 | padrao | 100% × 13% | 26 / 0 | 3.61e-06 | -0.183 [-0.305, -0.046] | 1 |
| overworld | reparado | 10 | livre | 100% × 87% | 4 / 0 | 1 | -0.050 [-0.070, -0.039] | 0.00288 |
| overworld | reparado | 10 | padrao | 100% × 87% | 4 / 0 | 1 | -0.050 [-0.070, -0.039] | 0.00288 |
| overworld | reparado | 16 | livre | 100% × 83% | 5 / 0 | 1 | -0.082 [-0.099, -0.050] | 7.45e-06 |
| overworld | reparado | 16 | padrao | 100% × 83% | 5 / 0 | 1 | -0.082 [-0.097, -0.050] | 7.45e-06 |
| overworld | reparado | 24 | livre | 100% × 90% | 3 / 0 | 1 | -0.110 [-0.133, -0.075] | 1.94e-06 |
| overworld | reparado | 24 | padrao | 100% × 90% | 3 / 0 | 1 | -0.110 [-0.133, -0.075] | 1.94e-06 |
| treetop | bruto | 10 | livre | 100% × 37% | 19 / 0 | 0.000393 | -0.587 [-0.713, -0.469] | 0.0908 |
| treetop | bruto | 10 | padrao | 100% × 40% | 18 / 0 | 0.000771 | -0.208 [-0.367, -0.170] | 0.0479 |
| treetop | bruto | 16 | livre | 100% × 20% | 24 / 0 | 1.42e-05 | -0.601 [-0.666, -0.511] | 1 |
| treetop | bruto | 16 | padrao | 100% × 30% | 21 / 0 | 0.000109 | -0.199 [-0.609, -0.157] | 0.359 |
| treetop | bruto | 24 | livre | 100% × 27% | 22 / 0 | 5.48e-05 | -0.664 [-0.812, -0.419] | 0.641 |
| treetop | bruto | 24 | padrao | 100% × 30% | 21 / 0 | 0.000109 | -0.294 [-0.630, -0.169] | 0.359 |
| treetop | reparado | 10 | livre | 100% × 33% | 20 / 0 | 0.000208 | -0.171 [-0.259, -0.077] | 0.498 |
| treetop | reparado | 10 | padrao | 100% × 33% | 20 / 0 | 0.000208 | -0.171 [-0.255, -0.077] | 0.498 |
| treetop | reparado | 16 | livre | 100% × 33% | 20 / 0 | 0.000208 | -0.129 [-0.274, -0.110] | 1 |
| treetop | reparado | 16 | padrao | 100% × 33% | 20 / 0 | 0.000208 | -0.129 [-0.274, -0.110] | 1 |
| treetop | reparado | 24 | livre | 100% × 30% | 21 / 0 | 0.000109 | -0.280 [-0.457, -0.218] | 0.359 |
| treetop | reparado | 24 | padrao | 100% × 30% | 21 / 0 | 0.000109 | -0.280 [-0.457, -0.218] | 0.359 |
| underground | bruto | 10 | livre | 100% × 100% | 0 / 0 | 1 | +0.164 [+0.118, +0.237] | 2.68e-07 |
| underground | bruto | 10 | padrao | 100% × 37% | 19 / 0 | 0.000393 | -0.017 [-0.059, +0.012] | 1 |
| underground | bruto | 16 | livre | 100% × 100% | 0 / 0 | 1 | +0.121 [+0.088, +0.148] | 8.29e-05 |
| underground | bruto | 16 | padrao | 100% × 30% | 21 / 0 | 0.000109 | -0.094 [-0.166, -0.026] | 0.641 |
| underground | bruto | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.141 [+0.112, +0.193] | 2.68e-07 |
| underground | bruto | 24 | padrao | 100% × 43% | 17 / 0 | 0.00151 | -0.020 [-0.093, -0.004] | 1 |
| underground | reparado | 10 | livre | 100% × 100% | 0 / 0 | 1 | +0.034 [+0.014, +0.046] | 0.0319 |
| underground | reparado | 10 | padrao | 100% × 100% | 0 / 0 | 1 | +0.034 [+0.014, +0.046] | 0.0319 |
| underground | reparado | 16 | livre | 100% × 100% | 0 / 0 | 1 | +0.045 [+0.014, +0.080] | 0.0776 |
| underground | reparado | 16 | padrao | 100% × 100% | 0 / 0 | 1 | +0.045 [+0.014, +0.080] | 0.0776 |
| underground | reparado | 24 | livre | 100% × 100% | 0 / 0 | 1 | +0.029 [+0.010, +0.047] | 0.468 |
| underground | reparado | 24 | padrao | 100% × 100% | 0 / 0 | 1 | +0.029 [+0.010, +0.046] | 0.468 |

### Comportamento coletivo de E2 (orçamento padrão; média por execução e % das execuções em que ocorreu)

| bioma | pool | execuções | concessões do curador | estilo suspenso | renegociações | reconsiderações do arquiteto | recuos | Contract Nets | commits | rollbacks | vetos |
|---|---|---|---|---|---|---|---|---|---|---|---|
| overworld | bruto | 90 | 0.82 (50%) | 0.24 (14%) | 0.90 (29%) | 0.22 (18%) | 1.02 (24%) | 1.02 (26%) | 0.00 (0%) | 0.00 (0%) | 0.00 (0%) |
| overworld | reparado | 90 | 0.03 (3%) | 0.00 (0%) | 0.03 (3%) | 0.00 (0%) | 0.00 (0%) | 0.00 (0%) | 0.00 (0%) | 0.00 (0%) | 0.00 (0%) |
| treetop | bruto | 90 | 3.93 (100%) | 2.51 (89%) | 2.13 (56%) | 0.09 (9%) | 0.71 (53%) | 1.06 (53%) | 0.24 (21%) | 0.20 (19%) | 0.00 (0%) |
| treetop | reparado | 90 | 4.46 (100%) | 4.09 (100%) | 2.40 (59%) | 0.01 (1%) | 0.07 (4%) | 1.41 (62%) | 0.44 (31%) | 0.16 (16%) | 0.00 (0%) |
| underground | bruto | 90 | 1.90 (100%) | 0.42 (39%) | 0.54 (40%) | 0.01 (1%) | 0.04 (4%) | 0.27 (27%) | 0.00 (0%) | 0.04 (4%) | 0.00 (0%) |
| underground | reparado | 90 | 0.64 (64%) | 0.38 (38%) | 0.26 (26%) | 0.00 (0%) | 0.00 (0%) | 0.00 (0%) | 0.00 (0%) | 0.00 (0%) | 0.00 (0%) |

## RQ2 — Conflito entre jogabilidade, fidelidade e orçamento de reparo (pool bruto)

Taxa de montagem de E2 (ChunkLink) e E1 (central guloso) com o **mesmo** orçamento de edição.

Células: % E2 / % E1.

| bioma | chunks | e_max 0 | e_max 5 | e_max 10 | e_max 25 | e_max 50 | e_max inf |
|---|---|---|---|---|---|---|---|
| overworld | 8 | 40 / 40 | 40 / 40 | 40 / 40 | 40 / 40 | 87 / 57 | 90 / 100 |
| overworld | 12 | 100 / 63 | 100 / 63 | 100 / 63 | 100 / 63 | 100 / 100 | 100 / 100 |
| overworld | 16 | 100 / 40 | 100 / 40 | 100 / 40 | 100 / 40 | 100 / 100 | 100 / 100 |
| overworld | 24 | 100 / 13 | 100 / 13 | 100 / 13 | 100 / 13 | 100 / 100 | 100 / 100 |
| underground | 8 | 87 / 97 | 87 / 97 | 87 / 97 | 90 / 97 | 90 / 97 | 100 / 100 |
| underground | 12 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |
| underground | 16 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |
| underground | 24 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |
| treetop | 8 | 87 / 87 | 93 / 87 | 93 / 87 | 93 / 90 | 93 / 87 | 93 / 87 |
| treetop | 12 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |
| treetop | 16 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |
| treetop | 24 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |

### Pareado E2 × E1 por orçamento (3 biomas × 4 tamanhos × 30 sementes = 360 pares por linha)

| e_max | E2 | E1 | só E2 / só E1 | p | Δtiles mediana | ΔKL mediana [IC95] |
|---|---|---|---|---|---|---|
| 0 | 93% | 78% | 56 / 4 | 2.73e-12 | +0 | -0.087 [-0.100, -0.067] |
| 5 | 93% | 78% | 58 / 4 | 1.3e-12 | +0 | -0.089 [-0.108, -0.067] |
| 10 | 93% | 78% | 58 / 4 | 1.3e-12 | +0 | -0.089 [-0.104, -0.068] |
| 25 | 94% | 79% | 57 / 3 | 3.75e-13 | +0 | -0.088 [-0.114, -0.069] |
| 50 | 98% | 95% | 14 / 5 | 0.127 | -143 | -0.084 [-0.130, -0.052] |
| inf | 99% | 99% | 3 / 4 | 1 | -261 | +0.098 [+0.081, +0.124] |

## RQ3 — Critério de aceitação do curador: um limiar fixo mais frouxo substitui a negociação?

E2 negocia (concede e suspende o estilo); E2-a usa o limiar fixo, sem concessão. Montagem % e KL médio dos que montaram.

Células: % montagem E2 / % E2-a.

| bioma | pool | chunks | limiar 1 | limiar 1.5 | limiar 2.5 | limiar 4 | limiar inf |
|---|---|---|---|---|---|---|---|
| overworld | reparado | 12 | 100/40 | 100/100 | 100/100 | 100/100 | 100/100 |
| overworld | reparado | 24 | 100/100 | 100/100 | 100/100 | 100/100 | 100/100 |
| overworld | bruto | 12 | 97/50 | 100/57 | 87/87 | 87/87 | 87/87 |
| overworld | bruto | 24 | 100/100 | 100/100 | 100/100 | 100/100 | 100/100 |
| underground | reparado | 12 | 100/0 | 100/43 | 100/100 | 100/100 | 100/100 |
| underground | reparado | 24 | 100/0 | 100/87 | 100/100 | 100/100 | 100/100 |
| underground | bruto | 12 | 100/0 | 100/0 | 100/100 | 100/100 | 100/100 |
| underground | bruto | 24 | 100/0 | 100/0 | 100/100 | 100/100 | 100/100 |
| treetop | reparado | 12 | 100/0 | 100/0 | 100/3 | 100/97 | 100/100 |
| treetop | reparado | 24 | 100/0 | 100/0 | 100/70 | 100/100 | 100/100 |
| treetop | bruto | 12 | 97/0 | 100/0 | 100/50 | 100/100 | 100/100 |
| treetop | bruto | 24 | 100/0 | 100/0 | 100/100 | 100/100 | 100/100 |

### E2 (limiar 1,5 com negociação) × E2-a com limiar fixo (360 pares por linha; ΔKL negativo favorece E2)

| E2-a com limiar fixo | montagem E2 (1,5) | montagem E2-a | só E2 / só E2-a | p | ΔKL mediana [IC95] | pares com ambos |
|---|---|---|---|---|---|---|
| 1.5 | 100% | 41% | 214 / 0 | 3.04e-64 | +0.000 [+0.000, +0.000] | 146 |
| 2.5 | 100% | 84% | 57 / 0 | 4.16e-17 | +0.000 [+0.000, +0.000] | 303 |
| 4 | 100% | 99% | 5 / 0 | 0.125 | +0.000 [-0.001, +0.000] | 355 |
| inf | 100% | 99% | 4 / 0 | 0.125 | +0.000 [-0.001, +0.000] | 356 |

## RQ4 — Ablação da memória episódica (pool bruto, 16 chunks, 5 execuções seguidas por semente)

Δ = com memória − sem memória, pareado por (bioma, semente, posição na sequência); negativo = economia.

| métrica | execuções | pares | Δ mediana [IC95] | Δ total | p |
|---|---|---|---|---|---|
| mensagens | 1ª execução (sem memória acumulada) | 90 | +0.0 [+0.0, +0.0] | +0.0% | 1 |
| mensagens | execuções 2–5 | 360 | +0.0 [+0.0, +0.0] | -1.2% | 0.000772 |
| playtests pedidos | 1ª execução (sem memória acumulada) | 90 | +0.0 [+0.0, +0.0] | +0.0% | 1 |
| playtests pedidos | execuções 2–5 | 360 | +0.0 [+0.0, +0.0] | -1.4% | 8.75e-06 |
| recuos | 1ª execução (sem memória acumulada) | 90 | +0.0 [+0.0, +0.0] | +0.0% | 1 |
| recuos | execuções 2–5 | 360 | +0.0 [+0.0, +0.0] | -31.8% | 4.45e-08 |
| ticks | 1ª execução (sem memória acumulada) | 90 | +0.0 [+0.0, +0.0] | +0.0% | 1 |
| ticks | execuções 2–5 | 360 | +0.0 [+0.0, +0.0] | -0.3% | 1 |

Montagem: com memória 100%, sem memória 100% (só com: 0, só sem: 0; McNemar p = 1).

## RQ5 — Efeito do modelo de movimento na classificação de jogabilidade

Chunks classificados como jogáveis isoladamente (DSM3: sem salto de corrida nem deslize agachado; DSM4: com ambos).

| bioma | pool | P-Peq dsm3 | P-Peq dsm4 | P-Gde dsm3 | P-Gde dsm4 |
|---|---|---|---|---|---|
| overworld | reparado | 30/30 | 30/30 | 29/30 | 29/30 |
| overworld | bruto | 22/30 | 23/30 | 19/30 | 19/30 |
| underground | reparado | 30/30 | 30/30 | 30/30 | 30/30 |
| underground | bruto | 21/30 | 22/30 | 21/30 | 22/30 |
| treetop | reparado | 21/30 | 21/30 | 21/30 | 21/30 |
| treetop | bruto | 22/30 | 22/30 | 22/30 | 22/30 |

Classificações que mudaram de DSM3 para DSM4: 3 de 360 (todas de 'falha' para 'jogável': 3).

Montagem (24 chunks, orçamento padrão, 30 sementes) com cada modelo:

| bioma | pool | E1 dsm3 | E1 dsm4 | E2 dsm3 | E2 dsm4 |
|---|---|---|---|---|---|
| overworld | bruto | 100% | 13% | 100% | 100% |
| overworld | reparado | 100% | 100% | 100% | 100% |
| treetop | bruto | 100% | 100% | 100% | 100% |
| treetop | reparado | 100% | 100% | 100% | 100% |
| underground | bruto | 100% | 100% | 100% | 100% |
| underground | reparado | 100% | 100% | 100% | 100% |
