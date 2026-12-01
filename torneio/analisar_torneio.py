"""Analisa o torneio: ranking, confronto direto, gêmeos e o que faz um bot vencer.

Uso: python3 analisar_torneio.py duelos <pasta-botfiles>
  <pasta-botfiles>: onde estão scripts/bots.txt e botfiles/bots/*_c.c
  (extraídos de baseoa/pak6-misc.pk3 do OpenArena 0.8.8)
Lê o placar final de cada duelo (linhas "score:" depois de "Exit:" no games.log).
"""
import collections
import itertools
import math
import pathlib
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SKILL = 4
TRACOS = {  # característica -> nome no vídeo
    "CHARACTERISTIC_AIM_ACCURACY": "precisão da mira",
    "CHARACTERISTIC_AIM_SKILL": "habilidade de mira",
    "CHARACTERISTIC_REACTIONTIME": "tempo de reação",
    "CHARACTERISTIC_ATTACK_SKILL": "habilidade de ataque",
    "CHARACTERISTIC_AGGRESSION": "agressividade",
    "CHARACTERISTIC_SELFPRESERVATION": "autopreservação",
    "CHARACTERISTIC_JUMPER": "pulador",
    "CHARACTERISTIC_CROUCHER": "agachador",
    "CHARACTERISTIC_CAMPER": "campeiro",
    "CHARACTERISTIC_ALERTNESS": "atenção",
    "CHARACTERISTIC_VIEW_FACTOR": "velocidade de virar a câmera",
    "CHARACTERISTIC_FIRETHROTTLE": "segura o gatilho",
}


def placar(log):
    linhas = log.read_text(errors="ignore").splitlines()
    for i, ln in enumerate(linhas):
        if "Exit:" in ln:
            pts = {}
            for s in linhas[i + 1:]:
                m = re.search(r"score: (-?\d+)\s+ping: \d+\s+client: \d+ (\S+)", s)
                if not m:
                    break
                pts[m.group(2)] = int(m.group(1))
            return pts
    return None


def personalidades(pasta):
    pasta = pathlib.Path(pasta)
    bots = re.findall(r"\{(.*?)\}", (pasta / "scripts/bots.txt").read_text(errors="ignore"), re.S)
    arq, tracos = {}, {}
    for b in bots:
        nome = re.search(r"name\s+(\S+)", b).group(1)
        arq[nome] = re.search(r'aifile\s+"?([^\s"]+)', b).group(1)
    for nome, a in arq.items():
        texto = (pasta / "botfiles" / a).read_text(errors="ignore")
        bloco = re.search(rf"skill {SKILL}\s*\{{(.*?)\}}", texto, re.S).group(1)
        tracos[nome] = {k: float(v) for k, v in
                        re.findall(r"(CHARACTERISTIC_\w+)\s+([0-9.]+)\b", bloco)}
    return arq, tracos


def main(pasta, botfiles):
    duelos = []
    for d in sorted(pathlib.Path(pasta).iterdir()):
        mapa, a, b = d.name.split("__")
        p = placar(d / "baseoa/games.log") if (d / "baseoa/games.log").exists() else None
        if p and a in p and b in p:
            duelos.append((mapa, a, b, p[a], p[b]))
    bots = sorted({x for d in duelos for x in d[1:3]})
    v = collections.Counter(); e = collections.Counter(); jogos = collections.Counter()
    frags = collections.Counter(); h2h = collections.defaultdict(lambda: [0, 0])
    por_mapa = collections.defaultdict(collections.Counter)
    primeiro = [0, 0]  # [vitórias de quem entrou primeiro (cliente 0), duelos decididos]
    for mapa, a, b, pa, pb in duelos:
        if pa != pb:
            primeiro[0] += pa > pb; primeiro[1] += 1
        jogos[a] += 1; jogos[b] += 1; frags[a] += pa; frags[b] += pb
        par = tuple(sorted((a, b)))  # as duas ordens do mesmo par contam juntas
        if pa == pb:
            e[a] += 1; e[b] += 1; h2h[par][0] += .5; h2h[par][1] += .5
            continue
        w, l = (a, b) if pa > pb else (b, a)
        v[w] += 1; por_mapa[mapa][w] += 1
        h2h[par][0 if w == par[0] else 1] += 1
    pct = {x: (v[x] + .5 * e[x]) / jogos[x] for x in bots}
    rank = sorted(bots, key=lambda x: -pct[x])

    print(f"{len(duelos)} duelos válidos, {len(bots)} bots, empates: {sum(e.values()) // 2}")
    print(f"Quem entrou primeiro (cliente 0) venceu {primeiro[0]} de {primeiro[1]} "
          f"= {primeiro[0] / primeiro[1]:.0%}\n")
    print(" #  bot         vitórias  derrotas  empates  aproveitamento  frags/duelo")
    for i, x in enumerate(rank, 1):
        d = jogos[x] - v[x] - e[x]
        print(f"{i:2d}  {x:10} {v[x]:8} {d:9} {e[x]:8}   {pct[x]:12.1%}   {frags[x] / jogos[x]:8.1f}")

    arq, tracos = personalidades(botfiles)
    print("\nGêmeos (mesmo arquivo de personalidade):")
    grupos = collections.defaultdict(list)
    for x in bots:
        grupos[arq[x]].append(x)
    gemeos = [g for g in grupos.values() if len(g) > 1]
    for g in gemeos:
        print("  " + "  x  ".join(f"{x} {pct[x]:.0%} (#{rank.index(x) + 1})" for x in g))

    # margem de erro de 95% pra uma taxa de vitórias com n jogos
    n = jogos[rank[0]]
    print(f"\nMargem de erro (95%) por bot com {n} duelos: ±{1.96 * math.sqrt(.25 / n):.0%}")

    print("\nCorrelação entre cada traço e o aproveitamento (cérebros únicos):")
    unicos = [g[0] for g in grupos.values()]
    alvo = [sum(pct[x] for x in grupos[arq[u]]) / len(grupos[arq[u]]) for u in unicos]
    cor = {}
    for k, nome in TRACOS.items():
        xs = [tracos[u].get(k) for u in unicos]
        if None in xs or len(set(xs)) < 2:
            continue
        mx, my = sum(xs) / len(xs), sum(alvo) / len(alvo)
        num = sum((a - mx) * (b - my) for a, b in zip(xs, alvo))
        den = math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in alvo))
        cor[k] = num / den
    for k in sorted(cor, key=lambda k: -abs(cor[k])):
        print(f"  {TRACOS[k]:30} r = {cor[k]:+.2f}")

    print("\nCampeão por mapa:")
    for m, c in sorted(por_mapa.items()):
        print(f"  {m:8} " + ", ".join(f"{x} {n}" for x, n in c.most_common(3)))

    # gráfico 1: ranking
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=150)
    ys = rank[::-1]
    cores = ["#4c6ef5" if any(x in g for g in gemeos) else "#868e96" for x in ys]
    ax.barh(ys, [pct[x] * 100 for x in ys], color=cores)
    for i, x in enumerate(ys):
        ax.text(pct[x] * 100 + .5, i, f"{pct[x]:.0%}", va="center", fontsize=10)
    ax.axvline(50, color="#e8590c", lw=1.5, ls="--")
    ax.set_xlabel("% de aproveitamento nos duelos (empate vale meio)", fontsize=12)
    ax.set_title(f"Ranking do torneio: {len(duelos)} duelos 1x1, todos contra todos\n"
                 "azul = bots que dividem o cérebro com um gêmeo", fontsize=15)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig("ranking.png")

    # gráfico 2: matriz de confronto direto
    fig, ax = plt.subplots(figsize=(10, 10), dpi=150)
    mat = [[float("nan")] * len(rank) for _ in rank]
    for i, a in enumerate(rank):
        for j, b in enumerate(rank):
            if a == b:
                continue
            k = tuple(sorted((a, b)))
            va, vb = h2h[k] if k == (a, b) else h2h[k][::-1]
            mat[i][j] = va / (va + vb) if va + vb else float("nan")
    im = ax.imshow(mat, cmap="RdBu", vmin=0, vmax=1)
    ax.set_xticks(range(len(rank)), rank, rotation=90, fontsize=9)
    ax.set_yticks(range(len(rank)), rank, fontsize=9)
    ax.set_title("Confronto direto: % de vitórias da linha contra a coluna", fontsize=14)
    fig.colorbar(im, fraction=.046)
    fig.tight_layout(); fig.savefig("confronto.png")

    # gráfico 3: o traço que mais explica a vitória
    if cor:
        k = max(cor, key=lambda k: abs(cor[k]))
        xs = [tracos[u][k] for u in unicos]
        fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=150)
        ax.scatter(xs, [a * 100 for a in alvo], s=120, color="#4c6ef5")
        for u, x, y in zip(unicos, xs, alvo):
            ax.annotate(" / ".join(grupos[arq[u]]), (x, y * 100), fontsize=10,
                        xytext=(6, 4), textcoords="offset points")
        ax.set_xlabel(f"{TRACOS[k]} (ficha do bot, nível {SKILL})", fontsize=13)
        ax.set_ylabel("% de aproveitamento", fontsize=13)
        ax.set_title(f"O traço que mais acompanha a vitória: {TRACOS[k]} (r = {cor[k]:+.2f})", fontsize=15)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout(); fig.savefig("traco.png")
    print("\nGráficos: ranking.png, confronto.png, traco.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "duelos",
         sys.argv[2] if len(sys.argv) > 2 else "botfiles")
