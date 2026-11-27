"""Análise estatística dos experimentos da DSM4 (ChunkLink).

Lê os CSVs de `dados/resultados/` (gerados por `chunklink experimento`) e grava tabelas e figuras em
`analise/saida/`. Todas as comparações entre estratégias são pareadas: na mesma condição e semente,
as estratégias rodam sobre o mesmo subconjunto de chunks.

    python analise/analisar.py [--dados dados/resultados] [--saida analise/saida]

Métodos:
- taxa de montagem com IC de Wilson (95%);
- sucesso pareado: teste exato de McNemar (binomial nos pares discordantes);
- qualidade (KL, tiles, mensagens) nos pares em que ambos montaram: Wilcoxon pareado e diferença
  mediana com IC de bootstrap (95%, 2000 reamostragens, semente fixa);
- correção de Holm para comparações múltiplas dentro de cada pergunta.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

RNG = np.random.default_rng(20261127)
BIOMAS = ["overworld", "underground", "treetop"]
CORES = {"E0": "#9aa3ad", "E1": "#e07b39", "E2": "#2b6cb0", "E2-a": "#7fb3e0", "E2-r": "#6b8e23"}
NOMES = {"E0": "E0 aleatória", "E1": "E1 central", "E2": "E2 ChunkLink", "E2-a": "E2 sem cognição",
         "E2-r": "E2 sem renegociação"}
ESTRATEGIAS = ["E0", "E1", "E2", "E2-a", "E2-r"]


# ---------------------------------------------------------------------------- estatística

def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    meia = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centro - meia), min(1.0, centro + meia))


def mcnemar(a: np.ndarray, b: np.ndarray) -> tuple[int, int, float]:
    """a, b: vetores 0/1 pareados. Devolve (só a montou, só b montou, p exato bilateral)."""
    so_a = int(np.sum((a == 1) & (b == 0)))
    so_b = int(np.sum((a == 0) & (b == 1)))
    n = so_a + so_b
    p = 1.0 if n == 0 else stats.binomtest(so_a, n, 0.5).pvalue
    return so_a, so_b, p


def mediana_pareada(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float, float]:
    """Diferença mediana x − y com IC de bootstrap e p do Wilcoxon pareado."""
    d = x - y
    if len(d) == 0:
        return (float("nan"),) * 4
    boot = [np.median(RNG.choice(d, len(d), replace=True)) for _ in range(2000)]
    p = 1.0 if np.all(d == 0) else stats.wilcoxon(x, y, zero_method="pratt").pvalue
    return float(np.median(d)), float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5)), float(p)


def holm(pvalores: list[float]) -> list[float]:
    ordem = np.argsort(pvalores)
    m = len(pvalores)
    ajust = np.empty(m)
    acumulado = 0.0
    for rank, i in enumerate(ordem):
        acumulado = max(acumulado, min(1.0, (m - rank) * pvalores[i]))
        ajust[i] = acumulado
    return list(ajust)


def fmt_taxa(k: int, n: int) -> str:
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100 * k / n:.0f}% [{100 * lo:.0f}–{100 * hi:.0f}])"


def tabela_md(df: pd.DataFrame) -> str:
    cab = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
    return cab + "".join("| " + " | ".join(str(v) for v in linha) + " |\n" for linha in df.itertuples(index=False))


def pareado(df: pd.DataFrame, chaves: list[str], a: str, b: str) -> pd.DataFrame:
    """Junta as execuções das estratégias a e b na mesma condição e semente."""
    pa = df[df.estrategia == a].set_index(chaves)
    pb = df[df.estrategia == b].set_index(chaves)
    return pa.join(pb, lsuffix="_a", rsuffix="_b", how="inner").reset_index()


# ---------------------------------------------------------------------------- RQ1: cooperação

def rq1(dados: Path, saida: Path, md: list[str]) -> None:
    df = pd.read_csv(dados / "cooperacao.csv", sep=";")
    md.append("## RQ1 — Cooperação e cognição contra baselines com a mesma permissão de edição\n")
    md.append("Taxa de montagem (IC de Wilson 95%), 30 sementes por célula.\n")
    for orc in ["padrao", "livre"]:
        sub = df[df.orcamento == orc]
        linhas = []
        for (b, pool, t), g in sub.groupby(["bioma", "pool", "tamanho"], sort=False):
            linha = {"bioma": b, "pool": pool, "chunks": t}
            for e in ESTRATEGIAS:
                ge = g[g.estrategia == e]
                linha[e] = fmt_taxa(int(ge.montou.sum()), len(ge))
            linhas.append(linha)
        titulo = "orçamento padrão (e_max 10 por chunk, 40 no nível) para todas as estratégias" if orc == "padrao" else \
            "edição livre para todas as estratégias"
        md.append(f"\n### Montagem — {titulo}\n\n" + tabela_md(pd.DataFrame(linhas)))

    # Comparações pareadas de sucesso (McNemar + Holm) e de qualidade (KL, tiles) nos pares em que ambos montaram.
    chaves = ["bioma", "pool", "tamanho", "orcamento", "semente"]
    comps = []
    for (a, b) in [("E2", "E1"), ("E2", "E2-a"), ("E2", "E2-r"), ("E2", "E0")]:
        par = pareado(df, chaves, a, b)
        for (bio, pool, t, orc), g in par.groupby(["bioma", "pool", "tamanho", "orcamento"], sort=False):
            so_a, so_b, p = mcnemar(g.montou_a.values, g.montou_b.values)
            ambos = g[(g.montou_a == 1) & (g.montou_b == 1)]
            kl = mediana_pareada(ambos.kl_a.values, ambos.kl_b.values)
            tiles = mediana_pareada(ambos.tiles_a.values.astype(float), ambos.tiles_b.values.astype(float))
            comps.append(dict(comparacao=f"{a} × {b}", bioma=bio, pool=pool, chunks=t, orcamento=orc,
                              taxa_a=g.montou_a.mean(), taxa_b=g.montou_b.mean(), so_a=so_a, so_b=so_b, p=p,
                              n_ambos=len(ambos), dkl=kl[0], dkl_lo=kl[1], dkl_hi=kl[2], p_kl=kl[3], dtiles=tiles[0]))
    comp = pd.DataFrame(comps)
    comp["p_holm"] = holm(list(comp.p))
    comp["p_kl_holm"] = holm(list(comp.p_kl.fillna(1.0)))
    comp.to_csv(saida / "tabelas" / "rq1_comparacoes.csv", index=False, sep=";")

    def resumo(c: pd.DataFrame) -> pd.DataFrame:
        return pd.DataFrame({
            "bioma": c.bioma, "pool": c.pool, "chunks": c.chunks, "orçamento": c.orcamento,
            "montagem A × B": [f"{100 * x:.0f}% × {100 * y:.0f}%" for x, y in zip(c.taxa_a, c.taxa_b)],
            "só A / só B": [f"{x} / {y}" for x, y in zip(c.so_a, c.so_b)],
            "p (Holm)": [f"{p:.3g}" for p in c.p_holm],
            "ΔKL mediana [IC95]": ["—" if np.isnan(d) else f"{d:+.3f} [{lo:+.3f}, {hi:+.3f}]" for d, lo, hi in zip(c.dkl, c.dkl_lo, c.dkl_hi)],
            "p KL (Holm)": ["—" if np.isnan(d) else f"{p:.3g}" for d, p in zip(c.dkl, c.p_kl_holm)],
        })

    for nome in ["E2 × E1", "E2 × E2-a", "E2 × E2-r", "E2 × E0"]:
        md.append(f"\n### Pareado {nome} (A = E2; ΔKL = KL(E2) − KL(outro) nos pares em que ambos montaram; negativo favorece E2)\n\n")
        md.append(tabela_md(resumo(comp[comp.comparacao == nome])))

    # Figura: taxa de montagem por bioma, pool e tamanho, nas duas condições de orçamento.
    fig, eixos = plt.subplots(2, 3, figsize=(13, 6.5), sharey=True)
    for i, orc in enumerate(["padrao", "livre"]):
        for j, b in enumerate(BIOMAS):
            ax = eixos[i, j]
            sub = df[(df.bioma == b) & (df.orcamento == orc)]
            grupos = [(pool, t) for pool in ["reparado", "bruto"] for t in [10, 16, 24]]
            x = np.arange(len(grupos))
            for k, e in enumerate(ESTRATEGIAS):
                taxas = [sub[(sub.pool == p) & (sub.tamanho == t) & (sub.estrategia == e)].montou.mean() for p, t in grupos]
                ax.bar(x + (k - 2) * 0.16, taxas, 0.16, color=CORES[e], label=NOMES[e])
            ax.set_xticks(x, [f"{p[:3]}\n{t}" for p, t in grupos], fontsize=8)
            ax.set_title(f"{b} · orçamento {orc}", fontsize=10)
            ax.set_ylim(0, 1.05)
            if j == 0:
                ax.set_ylabel("taxa de montagem")
    eixos[0, 0].legend(fontsize=8, loc="lower left")
    fig.suptitle("RQ1 — montagem por estratégia (pool rep = reparado pelo TCC, bru = bruto; nº de chunks)")
    fig.tight_layout()
    fig.savefig(saida / "figuras" / "rq1_montagem.png", dpi=150)
    plt.close(fig)
    coletivo(df, md)


def coletivo(df: pd.DataFrame, md: list[str]) -> None:
    """Comportamento coletivo de E2: quantas vezes cada mecanismo de interação entrou em ação."""
    md.append("\n### Comportamento coletivo de E2 (orçamento padrão; média por execução e % das execuções em que ocorreu)\n\n")
    campos = [("concessoes", "concessões do curador"), ("suspensoes_de_estilo", "estilo suspenso"),
              ("renegociacoes", "renegociações"), ("reconsideracoes_arquiteto", "reconsiderações do arquiteto"),
              ("recuos", "recuos"), ("contract_nets", "Contract Nets"), ("commits", "commits"),
              ("rollbacks", "rollbacks"), ("vetos", "vetos")]
    e2 = df[(df.estrategia == "E2") & (df.orcamento == "padrao")]
    linhas = []
    for (b, pool), g in e2.groupby(["bioma", "pool"], sort=False):
        linha = {"bioma": b, "pool": pool, "execuções": len(g)}
        for campo, nome in campos:
            linha[nome] = f"{g[campo].mean():.2f} ({100 * (g[campo] > 0).mean():.0f}%)"
        linhas.append(linha)
    md.append(tabela_md(pd.DataFrame(linhas)))


# ---------------------------------------------------------------------------- RQ2: orçamento

def rq2(dados: Path, saida: Path, md: list[str]) -> None:
    df = pd.read_csv(dados / "orcamento.csv", sep=";")
    ordem = ["0", "5", "10", "25", "50", "inf"]
    # "inf" faz o pandas ler a coluna como float (0.0, 5.0, inf): normaliza para os rótulos da tabela.
    df["emax"] = df.emax_chunk.map(lambda v: "inf" if str(v) == "inf" or float(v) == float("inf") else str(int(float(v))))
    md.append("\n## RQ2 — Conflito entre jogabilidade, fidelidade e orçamento de reparo (pool bruto)\n\n")
    md.append("Taxa de montagem de E2 (ChunkLink) e E1 (central guloso) com o **mesmo** orçamento de edição.\n\n")
    linhas = []
    for b in BIOMAS:
        for t in [8, 12, 16, 24]:
            linha = {"bioma": b, "chunks": t}
            for e in ordem:
                g = df[(df.bioma == b) & (df.tamanho == t) & (df.emax == e)]
                r2 = g[g.estrategia == "E2"].montou.mean()
                r1 = g[g.estrategia == "E1"].montou.mean()
                linha[f"e_max {e}"] = f"{100 * r2:.0f} / {100 * r1:.0f}"
            linhas.append(linha)
    md.append("Células: % E2 / % E1.\n\n" + tabela_md(pd.DataFrame(linhas)))

    # Pareado E2 × E1 por e_max (somando biomas e tamanhos): onde a negociação ajuda e onde trava.
    chaves = ["bioma", "tamanho", "emax", "semente"]
    par = pareado(df, chaves, "E2", "E1")
    linhas, ps = [], []
    for e in ordem:
        g = par[par.emax == e]
        so_a, so_b, p = mcnemar(g.montou_a.values, g.montou_b.values)
        ambos = g[(g.montou_a == 1) & (g.montou_b == 1)]
        tiles = mediana_pareada(ambos.tiles_a.values.astype(float), ambos.tiles_b.values.astype(float))
        kl = mediana_pareada(ambos.kl_a.values, ambos.kl_b.values)
        ps.append(p)
        linhas.append({"e_max": e, "E2": f"{100 * g.montou_a.mean():.0f}%", "E1": f"{100 * g.montou_b.mean():.0f}%",
                       "só E2 / só E1": f"{so_a} / {so_b}", "p": p, "Δtiles mediana": f"{tiles[0]:+.0f}",
                       "ΔKL mediana [IC95]": f"{kl[0]:+.3f} [{kl[1]:+.3f}, {kl[2]:+.3f}]"})
    for linha, p in zip(linhas, holm(ps)):
        linha["p"] = f"{p:.3g}"
    md.append("\n### Pareado E2 × E1 por orçamento (3 biomas × 4 tamanhos × 30 sementes = 360 pares por linha)\n\n")
    md.append(tabela_md(pd.DataFrame(linhas)))

    fig, eixos = plt.subplots(1, 3, figsize=(13, 3.8), sharey=True)
    for j, b in enumerate(BIOMAS):
        ax = eixos[j]
        for t, cor in zip([8, 12, 16, 24], ["#c6dbef", "#6baed6", "#2171b5", "#08306b"]):
            for e_, estilo in [("E2", "-"), ("E1", "--")]:
                g = df[(df.bioma == b) & (df.tamanho == t) & (df.estrategia == e_)]
                taxas = [g[g.emax == e].montou.mean() for e in ordem]
                ax.plot(range(len(ordem)), taxas, estilo, color=cor, marker="o", ms=3,
                        label=f"{e_} · {t} chunks" if j == 0 else None)
        ax.set_xticks(range(len(ordem)), ["0", "5", "10", "25", "50", "∞"])
        ax.set_xlabel("e_max (tiles por chunk)")
        ax.set_title(b)
        ax.set_ylim(0, 1.05)
    eixos[0].set_ylabel("taxa de montagem")
    eixos[0].legend(fontsize=7, ncol=2, loc="lower right")
    fig.suptitle("RQ2 — orçamento de reparo × tamanho do pool (pool bruto): E2 contínua, E1 tracejada")
    fig.tight_layout()
    fig.savefig(saida / "figuras" / "rq2_orcamento.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------- RQ3: aceitação

def rq3(dados: Path, saida: Path, md: list[str]) -> None:
    df = pd.read_csv(dados / "aceitacao.csv", sep=";")
    ordem = ["1", "1.5", "2.5", "4", "inf"]
    df["lim"] = df.limiar.astype(str).str.replace(".0", "", regex=False)
    md.append("\n## RQ3 — Critério de aceitação do curador: um limiar fixo mais frouxo substitui a negociação?\n\n")
    md.append("E2 negocia (concede e suspende o estilo); E2-a usa o limiar fixo, sem concessão. "
              "Montagem % e KL médio dos que montaram.\n\n")
    linhas = []
    for b in BIOMAS:
        for pool in ["reparado", "bruto"]:
            for t in [12, 24]:
                linha = {"bioma": b, "pool": pool, "chunks": t}
                for l in ordem:
                    g = df[(df.bioma == b) & (df.pool == pool) & (df.tamanho == t) & (df.lim == l)]
                    e2, ea = g[g.estrategia == "E2"], g[g.estrategia == "E2-a"]
                    linha[f"limiar {l}"] = f"{100 * e2.montou.mean():.0f}/{100 * ea.montou.mean():.0f}"
                linhas.append(linha)
    md.append("Células: % montagem E2 / % E2-a.\n\n" + tabela_md(pd.DataFrame(linhas)))

    # A pergunta central: E2 com o limiar padrão (1,5) contra E2-a com limiar fixo frouxo (2,5, 4, ∞).
    linhas, ps = [], []
    chaves = ["bioma", "pool", "tamanho", "semente"]
    e2 = df[(df.estrategia == "E2") & (df.lim == "1.5")].set_index(chaves)
    for l in ["1.5", "2.5", "4", "inf"]:
        ea = df[(df.estrategia == "E2-a") & (df.lim == l)].set_index(chaves)
        par = e2.join(ea, lsuffix="_a", rsuffix="_b", how="inner")
        so_a, so_b, p = mcnemar(par.montou_a.values, par.montou_b.values)
        ambos = par[(par.montou_a == 1) & (par.montou_b == 1)]
        kl = mediana_pareada(ambos.kl_a.values, ambos.kl_b.values)
        ps.append(p)
        linhas.append({"E2-a com limiar fixo": l, "montagem E2 (1,5)": f"{100 * par.montou_a.mean():.0f}%",
                       "montagem E2-a": f"{100 * par.montou_b.mean():.0f}%", "só E2 / só E2-a": f"{so_a} / {so_b}", "p": p,
                       "ΔKL mediana [IC95]": f"{kl[0]:+.3f} [{kl[1]:+.3f}, {kl[2]:+.3f}]", "pares com ambos": len(ambos)})
    for linha, p in zip(linhas, holm(ps)):
        linha["p"] = f"{p:.3g}"
    md.append("\n### E2 (limiar 1,5 com negociação) × E2-a com limiar fixo (360 pares por linha; ΔKL negativo favorece E2)\n\n")
    md.append(tabela_md(pd.DataFrame(linhas)))

    fig, eixos = plt.subplots(1, 3, figsize=(13, 3.8), sharey=True)
    for j, b in enumerate(BIOMAS):
        ax = eixos[j]
        for pool, estilo in [("reparado", "-"), ("bruto", "--")]:
            for e_ in ["E2", "E2-a"]:
                g = df[(df.bioma == b) & (df.pool == pool) & (df.estrategia == e_)]
                ax.plot(range(len(ordem)), [g[g.lim == l].montou.mean() for l in ordem], estilo, color=CORES[e_], marker="o", ms=3,
                        label=f"{NOMES[e_]} · {pool}" if j == 0 else None)
        ax.set_xticks(range(len(ordem)), ["1,0", "1,5", "2,5", "4,0", "∞"])
        ax.set_xlabel("limiar de estilo do curador")
        ax.set_title(b)
        ax.set_ylim(0, 1.05)
    eixos[0].set_ylabel("taxa de montagem")
    eixos[0].legend(fontsize=7, loc="lower right")
    fig.suptitle("RQ3 — negociação (E2) × limiar fixo (E2-a)")
    fig.tight_layout()
    fig.savefig(saida / "figuras" / "rq3_aceitacao.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------- RQ4: memória

def rq4(dados: Path, saida: Path, md: list[str]) -> None:
    df = pd.read_csv(dados / "memoria.csv", sep=";")
    md.append("\n## RQ4 — Ablação da memória episódica (pool bruto, 16 chunks, 5 execuções seguidas por semente)\n\n")
    chaves = ["bioma", "semente", "sequencia"]
    com = df[df.memoria == 1].set_index(chaves)
    sem = df[df.memoria == 0].set_index(chaves)
    par = com.join(sem, lsuffix="_com", rsuffix="_sem", how="inner").reset_index()  # noqa
    linhas, ps = [], []
    for metrica, nome in [("mensagens", "mensagens"), ("playtests_pedidos", "playtests pedidos"), ("backtracks", "recuos"),
                          ("ticks", "ticks")]:
        for faixa, filtro in [("1ª execução (sem memória acumulada)", par.sequencia == 1), ("execuções 2–5", par.sequencia >= 2)]:
            g = par[filtro & (par.montou_com == 1) & (par.montou_sem == 1)]
            d = mediana_pareada(g[f"{metrica}_com"].values.astype(float), g[f"{metrica}_sem"].values.astype(float))
            media_rel = (g[f"{metrica}_com"].sum() - g[f"{metrica}_sem"].sum()) / max(1, g[f"{metrica}_sem"].sum())
            ps.append(d[3])
            linhas.append({"métrica": nome, "execuções": faixa, "pares": len(g), "Δ mediana [IC95]": f"{d[0]:+.1f} [{d[1]:+.1f}, {d[2]:+.1f}]",
                           "Δ total": f"{100 * media_rel:+.1f}%", "p": d[3]})
    for linha, p in zip(linhas, holm(ps)):
        linha["p"] = f"{p:.3g}"
    md.append("Δ = com memória − sem memória, pareado por (bioma, semente, posição na sequência); negativo = economia.\n\n")
    md.append(tabela_md(pd.DataFrame(linhas)))
    so_c, so_s, p = mcnemar(par.montou_com.values, par.montou_sem.values)
    md.append(f"\nMontagem: com memória {100 * par.montou_com.mean():.0f}%, sem memória {100 * par.montou_sem.mean():.0f}% "
              f"(só com: {so_c}, só sem: {so_s}; McNemar p = {p:.3g}).\n")

    fig, eixos = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax, metrica, nome in [(eixos[0], "mensagens", "mensagens"), (eixos[1], "backtracks", "recuos")]:
        for mem, cor, rot in [(0, "#9aa3ad", "sem memória"), (1, "#2b6cb0", "com memória")]:
            g = df[df.memoria == mem].groupby("sequencia")[metrica].mean()
            ax.plot(g.index, g.values, marker="o", color=cor, label=rot)
        ax.set_xlabel("execução na sequência")
        ax.set_ylabel(f"{nome} (média)")
        ax.set_xticks([1, 2, 3, 4, 5])
    eixos[0].legend()
    fig.suptitle("RQ4 — memória episódica entre execuções")
    fig.tight_layout()
    fig.savefig(saida / "figuras" / "rq4_memoria.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------- RQ5: movimento

def rq5(dados: Path, saida: Path, md: list[str]) -> None:
    ch = pd.read_csv(dados / "chunks.csv", sep=";")
    md.append("\n## RQ5 — Efeito do modelo de movimento na classificação de jogabilidade\n\n")
    md.append("Chunks classificados como jogáveis isoladamente (DSM3: sem salto de corrida nem deslize agachado; "
              "DSM4: com ambos).\n\n")
    linhas = []
    for (b, pool), g in ch.groupby(["bioma", "pool"], sort=False):
        linha = {"bioma": b, "pool": pool}
        for perfil in ["P-Peq", "P-Gde"]:
            for modelo in ["dsm3", "dsm4"]:
                gg = g[(g.perfil == perfil) & (g.modelo == modelo)]
                linha[f"{perfil} {modelo}"] = f"{gg.concluiu.sum()}/{len(gg)}"
        linhas.append(linha)
    md.append(tabela_md(pd.DataFrame(linhas)))
    mudou = ch.pivot_table(index=["bioma", "pool", "chunk", "perfil"], columns="modelo", values="concluiu").reset_index()
    md.append(f"\nClassificações que mudaram de DSM3 para DSM4: {int((mudou.dsm3 != mudou.dsm4).sum())} de {len(mudou)} "
              f"(todas de 'falha' para 'jogável': {int(((mudou.dsm3 == 0) & (mudou.dsm4 == 1)).sum())}).\n")

    df = pd.read_csv(dados / "movimento.csv", sep=";")
    linhas = []
    for (b, pool), g in df.groupby(["bioma", "pool"], sort=False):
        linha = {"bioma": b, "pool": pool}
        for e in ["E1", "E2"]:
            for modelo in ["dsm3", "dsm4"]:
                gg = g[(g.estrategia == e) & (g.modelo == modelo)]
                linha[f"{e} {modelo}"] = f"{100 * gg.montou.mean():.0f}%"
        linhas.append(linha)
    md.append("\nMontagem (24 chunks, orçamento padrão, 30 sementes) com cada modelo:\n\n" + tabela_md(pd.DataFrame(linhas)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", default="dados/resultados")
    ap.add_argument("--saida", default="analise/saida")
    a = ap.parse_args()
    dados, saida = Path(a.dados), Path(a.saida)
    (saida / "tabelas").mkdir(parents=True, exist_ok=True)
    (saida / "figuras").mkdir(parents=True, exist_ok=True)
    md = ["# Resultados dos experimentos da DSM4\n\nGerado por `analise/analisar.py` a partir de `dados/resultados/`.\n\n"]
    for rq in (rq1, rq2, rq3, rq4, rq5):
        rq(dados, saida, md)
    (saida / "resultados.md").write_text("".join(md), encoding="utf-8")
    print(f"resultados: {saida / 'resultados.md'}; figuras em {saida / 'figuras'}")


if __name__ == "__main__":
    main()
