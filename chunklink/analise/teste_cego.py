"""Análise do teste cego com participantes (DSM4).

Junta as respostas exportadas pelo teste-cego.html (um CSV por participante) com o gabarito gerado
por `chunklink teste-cego`, e mede, por estratégia, a taxa de acerto em apontar o trecho original.

Leitura: 50% = os participantes não distinguem o nível montado de um original (acertam por acaso);
100% = distinguem sempre. Quanto mais perto de 50%, melhor para a estratégia.

Métodos:
- taxa de acerto por estratégia (e por bioma) com IC de Wilson (ingênuo, trata ensaios como independentes);
- GEE binomial com correlação permutável por participante (os ensaios de um participante não são
  independentes): IC de 95% e de 90% da taxa de acerto por estratégia e contrastes E2 × E1 e E2 × E0
  (razão de chances);
- equivalência (TOST) com margem de ±10 pp: o IC de 90% do GEE precisa caber em [40%, 60%];
- sensibilidade d′ para escolha forçada entre dois itens: d′ = √2 · Φ⁻¹(acerto);
- recortes por experiência com o jogo e confiança média em acertos e erros.

    python analise/teste_cego.py --gabarito teste-cego/gabarito.json --respostas teste-cego/respostas
    python analise/teste_cego.py ... --simular 20 --saida-simulacao <dir>   # só para testar o pipeline

A simulação gera respostas sintéticas (rotuladas `SIMULADO` na coluna versao) para verificar a
análise antes de haver participantes; nunca deve ser misturada aos dados reais.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ESTRATEGIAS = ["E0", "E1", "E2"]
MARGEM = 0.10


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    meia = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centro - meia), min(1.0, centro + meia))


def dlinha(p: float) -> float:
    p = min(max(p, 0.5 / 1000), 1 - 0.5 / 1000)
    return float(np.sqrt(2) * stats.norm.ppf(p))


def simular(gabarito: dict, n: int, destino: Path, acerto: dict[str, float], semente: int = 7) -> None:
    rng = np.random.default_rng(semente)
    destino.mkdir(parents=True, exist_ok=True)
    ensaios = pd.DataFrame(gabarito["ensaios"])
    for p in range(1, n + 1):
        f = (p - 1) % gabarito["formularios"] + 1
        habilidade = rng.normal(0, 0.6)  # efeito aleatório do participante (log-odds)
        exp = rng.choice(["nunca", "pouco", "muito"])
        linhas = ["versao;participante;experiencia;formulario;ensaio;escolha;confianca;tempo_ms"]
        for _, e in ensaios[ensaios.formulario == f].iterrows():
            base = np.log(acerto[e.estrategia] / (1 - acerto[e.estrategia]))
            ok = rng.random() < 1 / (1 + np.exp(-(base + habilidade)))
            escolha = e.original if ok else ("B" if e.original == "A" else "A")
            linhas.append(f"SIMULADO;{p:02d};{exp};{f};{e.ensaio};{escolha};{rng.integers(1, 4)};{rng.integers(2000, 12000)}")
        (destino / f"teste-cego-{p:02d}.csv").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"{n} participantes simulados → {destino}")


def carregar(gabarito: dict, dir_respostas: Path) -> pd.DataFrame:
    arquivos = sorted(dir_respostas.glob("*.csv"))
    if not arquivos:
        raise SystemExit(f"nenhuma resposta em {dir_respostas}")
    r = pd.concat([pd.read_csv(f, sep=";", dtype={"participante": str}) for f in arquivos], ignore_index=True)
    versoes = set(r.versao)
    if versoes - {gabarito["versao"], "SIMULADO"}:
        raise SystemExit(f"respostas de outra versão do teste: {versoes} (gabarito: {gabarito['versao']})")
    duplicados = r.duplicated(["participante", "ensaio"]).sum()
    if duplicados:
        print(f"aviso: {duplicados} respostas repetidas (mesmo participante e ensaio) descartadas")
        r = r.drop_duplicates(["participante", "ensaio"])
    g = pd.DataFrame(gabarito["ensaios"])
    d = r.merge(g, on=["formulario", "ensaio"], how="inner", validate="many_to_one")
    d["acerto"] = (d.escolha == d.original).astype(int)
    return d


def gee(d: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    import statsmodels.api as sm
    import statsmodels.formula.api as smf

    d = d.sort_values("participante").reset_index(drop=True)
    modelo = smf.gee("acerto ~ 0 + C(estrategia)", groups="participante", data=d,
                     family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit()
    linhas = []
    for e in ESTRATEGIAS:
        nome = f"C(estrategia)[{e}]"
        if nome not in modelo.params:
            continue
        b, se = modelo.params[nome], modelo.bse[nome]
        inv = lambda x: 1 / (1 + np.exp(-x))
        linhas.append(dict(estrategia=e, taxa=inv(b), ic95=(inv(b - 1.96 * se), inv(b + 1.96 * se)),
                           ic90=(inv(b - 1.645 * se), inv(b + 1.645 * se))))
    contrastes = []
    for a, b in [("E2", "E1"), ("E2", "E0"), ("E1", "E0")]:
        na, nb = f"C(estrategia)[{a}]", f"C(estrategia)[{b}]"
        if na not in modelo.params or nb not in modelo.params:
            continue
        L = np.zeros(len(modelo.params))
        L[list(modelo.params.index).index(na)] = 1
        L[list(modelo.params.index).index(nb)] = -1
        t = modelo.t_test(L)
        est, se = float(np.squeeze(t.effect)), float(np.squeeze(t.sd))
        contrastes.append(dict(contraste=f"{a} × {b}", rc=np.exp(est), ic=(np.exp(est - 1.96 * se), np.exp(est + 1.96 * se)),
                               p=float(np.squeeze(t.pvalue))))
    return pd.DataFrame(linhas), contrastes


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gabarito", default="teste-cego/gabarito.json")
    ap.add_argument("--respostas", default="teste-cego/respostas")
    ap.add_argument("--saida", default="analise/saida/teste_cego.md")
    ap.add_argument("--simular", type=int, default=0, help="gera N participantes sintéticos em --saida-simulacao e sai")
    ap.add_argument("--saida-simulacao", default=None)
    ap.add_argument("--acerto-simulado", default="E0=0.85,E1=0.75,E2=0.65")
    ap.add_argument("--excluir", nargs="*", default=[], help="códigos de participante a deixar de fora (análise de sensibilidade)")
    a = ap.parse_args()
    gabarito = json.loads(Path(a.gabarito).read_text(encoding="utf-8"))

    if a.simular:
        if not a.saida_simulacao:
            raise SystemExit("--simular exige --saida-simulacao (nunca use a pasta de respostas reais)")
        acerto = {k: float(v) for k, v in (x.split("=") for x in a.acerto_simulado.split(","))}
        simular(gabarito, a.simular, Path(a.saida_simulacao), acerto)
        return

    d = carregar(gabarito, Path(a.respostas))
    if a.excluir:
        d = d[~d.participante.isin(a.excluir)]
    simulado = (d.versao == "SIMULADO").any()
    n_part = d.participante.nunique()
    md = ["# Teste cego com participantes\n"]
    if simulado:
        md.append("> **DADOS SIMULADOS** — saída de verificação do pipeline, não é resultado do estudo.\n")
    if a.excluir:
        md.append(f"> Análise de sensibilidade: participantes excluídos: {', '.join(a.excluir)}.\n\n")
    md.append(f"{n_part} participantes, {len(d)} julgamentos (versão {gabarito['versao']}). "
              "Taxa = fração dos pares em que o participante apontou o original; 50% = indistinguível.\n")
    if n_part < 10:
        # O erro-padrão robusto (sanduíche) do GEE subestima a variância com poucos grupos: com menos
        # de ~10 participantes, os ICs e p-valores do GEE não são confiáveis.
        md.append(f"\n> **Amostra pequena ({n_part} participantes).** Os ICs e p-valores do GEE dependem de um "
                  "erro-padrão que só é confiável com mais participantes; leia esta saída como descritiva e use o "
                  "IC de Wilson, que é largo, como referência. Nenhuma conclusão de equivalência ou de diferença "
                  "entre estratégias é possível com esta amostra.\n")

    # Análise no nível do participante: a unidade independente é a pessoa, não a tela. Válida com
    # poucos participantes (teste exato de sinal e postos sinalizados sobre as taxas individuais).
    por = d.groupby(["participante", "experiencia"]).acerto.mean().reset_index()
    md.append("\n## Por participante (unidade independente)\n\n| participante | experiência | acerto | "
              + " | ".join(ESTRATEGIAS) + " |\n|---|---|---|" + "---|" * len(ESTRATEGIAS) + "\n")
    for _, r in por.iterrows():
        g = d[d.participante == r.participante]
        md.append(f"| {r.participante} | {r.experiencia} | {100 * r.acerto:.0f}% | "
                  + " | ".join(f"{100 * g[g.estrategia == e].acerto.mean():.0f}%" for e in ESTRATEGIAS) + " |\n")
    acima = int((por.acerto > 0.5).sum())
    sinal = stats.binomtest(acima, int((por.acerto != 0.5).sum()), 0.5).pvalue if (por.acerto != 0.5).any() else 1.0
    wil = stats.wilcoxon(por.acerto - 0.5).pvalue if len(por) >= 5 and (por.acerto != 0.5).any() else float("nan")
    rng = np.random.default_rng(20261202)
    boots = [rng.choice(por.acerto.values, len(por), replace=True).mean() for _ in range(5000)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    md.append(f"\nAcerto médio por participante: **{100 * por.acerto.mean():.1f}%** (IC95 por *bootstrap* sobre "
              f"participantes: {100 * lo:.1f}–{100 * hi:.1f}%). {acima} de {len(por)} participantes acertaram mais "
              f"da metade (teste do sinal: p = {sinal:.3g}; postos sinalizados contra 50%: p = {wil:.3g}).\n")
    # Diferença entre estratégias dentro de cada participante (pareada): E2 − E1 e E2 − E0.
    piv = d.pivot_table(index="participante", columns="estrategia", values="acerto", aggfunc="mean")
    linhas_dif = []
    for x, y in [("E2", "E1"), ("E2", "E0")]:
        if x in piv and y in piv:
            dif = (piv[x] - piv[y]).dropna()
            pv = stats.wilcoxon(dif).pvalue if len(dif) >= 5 and (dif != 0).any() else float("nan")
            linhas_dif.append(f"{x} − {y}: mediana {100 * dif.median():+.0f} pp (p = {pv:.3g})")
    if linhas_dif:
        md.append("Diferença pareada por participante (negativo = a primeira estratégia engana mais): "
                  + "; ".join(linhas_dif) + ".\n")

    md.append("\n## Acerto por estratégia\n\n| estratégia | julgamentos | acerto | IC95 Wilson (ingênuo) | IC95 GEE | IC90 GEE | d′ | equivalente a 50% (±10 pp)? |\n|---|---|---|---|---|---|---|---|\n")
    tab, contrastes = gee(d)
    for e in ESTRATEGIAS:
        g = d[d.estrategia == e]
        if g.empty:
            continue
        k, n = int(g.acerto.sum()), len(g)
        lo, hi = wilson(k, n)
        linha = tab[tab.estrategia == e].iloc[0]
        eq = "sim" if linha.ic90[0] >= 0.5 - MARGEM and linha.ic90[1] <= 0.5 + MARGEM else "não"
        md.append(f"| {e} | {n} | {100 * k / n:.1f}% | [{100 * lo:.1f}, {100 * hi:.1f}] | "
                  f"[{100 * linha.ic95[0]:.1f}, {100 * linha.ic95[1]:.1f}] | [{100 * linha.ic90[0]:.1f}, {100 * linha.ic90[1]:.1f}] | "
                  f"{dlinha(k / n):.2f} | {eq} |\n")

    md.append("\n## Contrastes (GEE; razão de chances de acertar; < 1 = a primeira estratégia engana mais)\n\n"
              "| contraste | razão de chances | IC95 | p |\n|---|---|---|---|\n")
    for c in contrastes:
        md.append(f"| {c['contraste']} | {c['rc']:.2f} | [{c['ic'][0]:.2f}, {c['ic'][1]:.2f}] | {c['p']:.3g} |\n")

    md.append("\n## Por bioma\n\n| bioma | " + " | ".join(ESTRATEGIAS) + " |\n|---|" + "---|" * len(ESTRATEGIAS) + "\n")
    for b, g in d.groupby("bioma"):
        celulas = []
        for e in ESTRATEGIAS:
            x = g[g.estrategia == e]
            lo, hi = wilson(int(x.acerto.sum()), len(x))
            celulas.append(f"{100 * x.acerto.mean():.0f}% [{100 * lo:.0f}–{100 * hi:.0f}] (n={len(x)})")
        md.append(f"| {b} | " + " | ".join(celulas) + " |\n")

    md.append("\n## Por experiência com o jogo\n\n| experiência | participantes | " + " | ".join(ESTRATEGIAS) + " |\n|---|---|" + "---|" * len(ESTRATEGIAS) + "\n")
    for x, g in d.groupby("experiencia"):
        md.append(f"| {x} | {g.participante.nunique()} | " +
                  " | ".join(f"{100 * g[g.estrategia == e].acerto.mean():.0f}%" for e in ESTRATEGIAS) + " |\n")

    conf = d.groupby("acerto").confianca.mean()
    md.append(f"\nConfiança média (1 = chute, 3 = muita certeza): nos acertos {conf.get(1, float('nan')):.2f}, "
              f"nos erros {conf.get(0, float('nan')):.2f}. Tempo mediano por tela: {d.tempo_ms.median() / 1000:.1f} s.\n")

    Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
    Path(a.saida).write_text("".join(md), encoding="utf-8")
    print("".join(md))
    print(f"→ {a.saida}")


if __name__ == "__main__":
    main()
