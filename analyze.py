"""Le os games.log das simulacoes e gera estatisticas e graficos.

Uso: python3 analyze.py runs
Linha de morte no log do Quake 3 / OpenArena:
  " 3:12 Kill: 2 4 6: Sarge killed Grism by MOD_ROCKET"
Quando quem mata e o mapa (lava, queda...), o assassino aparece como <world>.
"""
import collections
import pathlib
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

KILL = re.compile(r"Kill: \d+ \d+ \d+: (.+?) killed (.+?) by (MOD_\w+)")

# nome tecnico -> nome que o publico entende
NOMES = {
    "MOD_LAVA": "Lava", "MOD_SLIME": "Ácido", "MOD_FALLING": "Queda",
    "MOD_TRIGGER_HURT": "Abismo", "MOD_CRUSH": "Esmagado", "MOD_WATER": "Afogado",
    "MOD_TELEFRAG": "Telefrag", "MOD_SUICIDE": "Suicídio",
    "MOD_GAUNTLET": "Manopla", "MOD_MACHINEGUN": "Metralhadora",
    "MOD_SHOTGUN": "Escopeta", "MOD_GRENADE": "Granada (direta)",
    "MOD_GRENADE_SPLASH": "Granada", "MOD_ROCKET": "Foguete (direto)",
    "MOD_ROCKET_SPLASH": "Foguete", "MOD_PLASMA": "Plasma (direto)",
    "MOD_PLASMA_SPLASH": "Plasma", "MOD_RAILGUN": "Railgun",
    "MOD_LIGHTNING": "Raio", "MOD_BFG": "BFG (direto)", "MOD_BFG_SPLASH": "BFG",
}
AMBIENTE = {"MOD_LAVA", "MOD_SLIME", "MOD_FALLING", "MOD_TRIGGER_HURT",
            "MOD_CRUSH", "MOD_WATER", "MOD_SUICIDE"}
# "direto" e "splash" sao a mesma arma
ARMA = {"MOD_ROCKET_SPLASH": "MOD_ROCKET", "MOD_GRENADE_SPLASH": "MOD_GRENADE",
        "MOD_PLASMA_SPLASH": "MOD_PLASMA", "MOD_BFG_SPLASH": "MOD_BFG"}
NOME_ARMA = {"MOD_ROCKET": "Lança-foguete", "MOD_GRENADE": "Lança-granada",
             "MOD_PLASMA": "Plasma", "MOD_BFG": "BFG"}


def nome(mod):
    return NOME_ARMA.get(mod) or NOMES.get(mod, mod)


def main(pasta):
    logs = sorted(pathlib.Path(pasta).glob("*/baseoa/games.log"))
    causa = collections.Counter()
    por_mapa = collections.defaultdict(collections.Counter)
    frags = collections.Counter()
    mortes = collections.Counter()
    pela_lava = collections.Counter()
    for log in logs:
        mapa = log.parent.parent.name.rsplit("_", 1)[0]
        for linha in log.read_text(errors="ignore").splitlines():
            m = KILL.search(linha)
            if not m:
                continue
            assassino, vitima, mod = m.groups()
            mod = ARMA.get(mod, mod)
            causa[mod] += 1
            por_mapa[mapa][mod] += 1
            mortes[vitima] += 1
            if mod == "MOD_LAVA":
                pela_lava[vitima] += 1
            if assassino not in ("<world>", vitima):
                frags[assassino] += 1

    total = sum(causa.values())
    amb = sum(v for k, v in causa.items() if k in AMBIENTE)
    print(f"{len(logs)} partidas, {total} mortes")
    print(f"Mortes pelo mapa (lava, queda...): {amb} ({amb / total:.0%})\n")
    print("Causas de morte:")
    for mod, n in causa.most_common():
        print(f"  {nome(mod):18} {n:5}  {n / total:5.1%}")
    print("\nLava por mapa:")
    for mapa, c in sorted(por_mapa.items()):
        t = sum(c.values())
        print(f"  {mapa:10} {c['MOD_LAVA'] / t:5.1%} de {t} mortes")
    print("\nPlacar dos bots (frags / mortes / mortes na lava):")
    for bot, f in frags.most_common():
        print(f"  {bot:9} {f:4} / {mortes[bot]:4} / {pela_lava[bot]:3}")

    # grafico 1: o ranking das causas de morte
    top = causa.most_common(10)[::-1]
    cores = ["#e8590c" if k in AMBIENTE else "#4c6ef5" for k, _ in top]
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=150)
    ax.barh([nome(k) for k, _ in top], [v / total * 100 for _, v in top], color=cores)
    for i, (_, v) in enumerate(top):
        ax.text(v / total * 100 + 0.4, i, f"{v / total:.0%}", va="center", fontsize=14)
    ax.set_xlabel("% de todas as mortes", fontsize=13)
    ax.set_title(f"O que mais mata os bots: {len(logs)} partidas, {total} mortes"
                 "\nlaranja = o próprio mapa | azul = arma", fontsize=16)
    ax.tick_params(labelsize=13)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("causas.png")

    # grafico 2: lava por mapa (so mapas que tem lava)
    linhas = sorted(((m, c["MOD_LAVA"] / sum(c.values()) * 100)
                     for m, c in por_mapa.items() if c["MOD_LAVA"]), key=lambda x: x[1])
    if linhas:
        fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=150)
        ax.barh([m for m, _ in linhas], [p for _, p in linhas], color="#e8590c")
        for i, (_, p) in enumerate(linhas):
            ax.text(p + 0.4, i, f"{p:.0f}%", va="center", fontsize=14)
        ax.set_xlabel("% das mortes que foram na lava", fontsize=13)
        ax.set_title("Em quais mapas os bots mais se jogam na lava", fontsize=16)
        ax.tick_params(labelsize=13)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        fig.savefig("lava_por_mapa.png")
    print("\nGraficos: causas.png, lava_por_mapa.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "runs")
