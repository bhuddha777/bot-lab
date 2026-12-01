"""% dos abates feitos pelo cliente 0 (quem entrou primeiro), por arma.

Uso: python3 grafico_armas.py duelos
Armas de acerto instantâneo deveriam favorecer mais o cliente 0, que age antes no quadro.
"""
import collections
import pathlib
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NOME = {"MOD_SHOTGUN": "Escopeta", "MOD_PLASMA": "Plasma", "MOD_LIGHTNING": "Raio",
        "MOD_MACHINEGUN": "Metralhadora", "MOD_RAILGUN": "Railgun",
        "MOD_ROCKET": "Lança-foguete", "MOD_GRENADE": "Lança-granada"}
INSTANT = {"MOD_SHOTGUN", "MOD_LIGHTNING", "MOD_MACHINEGUN", "MOD_RAILGUN"}

k = collections.defaultdict(lambda: [0, 0])
for d in pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "duelos").iterdir():
    for ln in open(d / "baseoa/games.log", errors="ignore"):
        m = re.search(r"Kill: ([01]) ([01]) \d+: .* by (MOD_\w+)", ln)
        if m and m.group(1) != m.group(2):
            k[m.group(3).replace("_SPLASH", "")][int(m.group(1))] += 1
dados = sorted(((w, a / (a + b), a + b) for w, (a, b) in k.items() if w in NOME), key=lambda x: x[1])
for w, p, n in dados[::-1]:
    print(f"{NOME[w]:15} {p:5.0%}  de {n} abates")
fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=150)
ax.barh([NOME[w] for w, _, _ in dados], [p * 100 for _, p, _ in dados],
        color=["#4c6ef5" if w in INSTANT else "#e8590c" for w, _, _ in dados])
for i, (_, p, _) in enumerate(dados):
    ax.text(p * 100 + .6, i, f"{p:.0%}", va="center", fontsize=15)
ax.axvline(50, color="#868e96", lw=1.5, ls="--")
ax.set_xlim(0, 80)
ax.set_xlabel("% dos abates feitos por quem é processado primeiro (cliente 0)", fontsize=13)
ax.set_title("Vantagem do cliente 0 por arma\nazul = acerto instantâneo | laranja = projétil", fontsize=16)
ax.tick_params(labelsize=14)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("armas.png")
