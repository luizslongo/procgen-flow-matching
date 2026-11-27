"""Teste de duas amostras por classificador (C2ST) para a indistinguibilidade automática.

Para cada bioma e estratégia, treina uma regressão logística que tenta separar janelas de 28
colunas dos níveis originais do VGLC de janelas dos níveis montados (dados/resultados/niveis/).
As características são histogramas normalizados de padrões 2×2 de tiles. A validação cruzada é
agrupada por nível de origem (StratifiedGroupKFold), para que janelas sobrepostas do mesmo nível
nunca fiquem em treino e teste ao mesmo tempo.

Leitura: acurácia balanceada perto de 50% = o classificador não distingue; perto de 100% =
distingue facilmente. Equivalência (TOST, δ = 5 pp): o IC de 90% da acurácia balanceada, por
bootstrap sobre os níveis, precisa caber em [45%, 55%].

    python analise/c2st.py --vglc "<TheVGLC>/Super Mario Bros/Processed" [--niveis dados/resultados/niveis]
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import StratifiedGroupKFold

ORIGINAIS = {
    "overworld": ["1-1", "2-1", "3-1", "4-1", "5-1", "6-1", "6-2", "7-1", "8-1"],
    "underground": ["1-2", "4-2"],
    "treetop": ["1-3", "3-3", "5-3", "6-3"],
}
LARGURA, PASSO = 28, 7
RNG = np.random.default_rng(20261127)


def ler(caminho: Path) -> list[str]:
    return [linha.rstrip("\n") for linha in caminho.read_text(encoding="utf-8").splitlines() if linha.strip()]


def janelas(linhas: list[str]) -> list[list[str]]:
    w = min(len(l) for l in linhas)
    return [[l[x:x + LARGURA] for l in linhas] for x in range(0, w - LARGURA + 1, PASSO)]


def caracteristicas(janela: list[str]) -> dict[str, float]:
    c = Counter(janela[y][x:x + 2] + janela[y + 1][x:x + 2] for y in range(len(janela) - 1) for x in range(LARGURA - 1))
    total = sum(c.values())
    return {k: v / total for k, v in c.items()}


def c2st(orig: list[tuple[str, list[str]]], mont: list[tuple[str, list[str]]]) -> tuple[float, float, float, int, int]:
    X, y, g = [], [], []
    for rotulo, grupo in ((0, orig), (1, mont)):
        for nome, linhas in grupo:
            for j in janelas(linhas):
                X.append(caracteristicas(j))
                y.append(rotulo)
                g.append(f"{rotulo}:{nome}")
    X = DictVectorizer(sparse=False).fit_transform(X)
    y, g = np.array(y), np.array(g)
    pred = np.empty_like(y)
    for treino, teste in StratifiedGroupKFold(n_splits=min(5, len(orig)), shuffle=True, random_state=0).split(X, y, g):
        modelo = LogisticRegression(max_iter=2000, class_weight="balanced").fit(X[treino], y[treino])
        pred[teste] = modelo.predict(X[teste])
    acc = balanced_accuracy_score(y, pred)
    # IC por bootstrap sobre os níveis (as janelas de um nível não são independentes).
    grupos = np.unique(g)
    por_grupo = {k: np.where(g == k)[0] for k in grupos}
    boots = []
    for _ in range(1000):
        idx = np.concatenate([por_grupo[k] for k in RNG.choice(grupos, len(grupos), replace=True)])
        if len(set(y[idx])) == 2:
            boots.append(balanced_accuracy_score(y[idx], pred[idx]))
    lo, hi = np.percentile(boots, [5, 95])  # IC de 90% para o TOST
    return acc, lo, hi, int((y == 0).sum()), int((y == 1).sum())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vglc", required=True)
    ap.add_argument("--niveis", default="dados/resultados/niveis")
    ap.add_argument("--saida", default="analise/saida/c2st.md")
    a = ap.parse_args()
    linhas_md = ["# C2ST — discriminador automático (originais × montados)\n",
                 "Acurácia balanceada na validação cruzada agrupada por nível. 50% = indistinguível para o classificador.\n",
                 "| bioma | estratégia | janelas originais | janelas montadas | acurácia | IC 90% | equivalente (±5 pp)? |",
                 "|---|---|---|---|---|---|---|"]
    for bioma, nomes in ORIGINAIS.items():
        orig = [(n, ler(Path(a.vglc) / f"mario-{n}.txt")) for n in nomes]
        for estrategia in ["E0", "E1", "E2", "E2-a"]:
            pasta = Path(a.niveis) / bioma / estrategia
            arquivos = sorted(pasta.glob("*.txt")) if pasta.exists() else []
            if len(arquivos) < 5:
                linhas_md.append(f"| {bioma} | {estrategia} | — | {len(arquivos)} níveis | — | — | amostra insuficiente |")
                continue
            mont = [(f.stem, ler(f)) for f in arquivos]
            acc, lo, hi, n0, n1 = c2st(orig, mont)
            eq = "sim" if lo >= 0.45 and hi <= 0.55 else "não"
            linhas_md.append(f"| {bioma} | {estrategia} | {n0} | {n1} ({len(arquivos)} níveis) | {100 * acc:.1f}% | "
                             f"[{100 * lo:.1f}, {100 * hi:.1f}] | {eq} |")
            print(f"{bioma:12} {estrategia:5} acc={acc:.3f} IC90=[{lo:.3f}, {hi:.3f}]")
    Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
    Path(a.saida).write_text("\n".join(linhas_md) + "\n", encoding="utf-8")
    print(f"→ {a.saida}")


if __name__ == "__main__":
    main()
