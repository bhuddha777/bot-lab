"""Por que os bots morrem na lava? Le os trace.txt gravados pela engine instrumentada.

Cada linha do trace: t cl health x y z vx vy vz lava ground name (a cada 50 ms de jogo).
Para cada morte na lava, olha os 2 segundos anteriores.
ATENCAO: "levou dano nos 2 s antes" NAO prova empurrao: num deathmatch os bots
levam dano o tempo todo (39% de qualquer janela de 0,5 s). Compare sempre com
uma linha de base.
Uso: python3 lava_why.py trace/m*/trace.txt
"""
import collections
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

JANELA = 40  # amostras de 50 ms = 2 s


def carrega(caminho):
    por_bot = collections.defaultdict(list)
    with open(caminho) as f:
        next(f)
        for linha in f:
            p = linha.split()
            t, cl, hp, x, y, z, vx, vy, vz, lava, chao = map(int, map(float, p[:11]))
            por_bot[cl].append(dict(t=t, hp=hp, x=x, y=y, z=z, vx=vx, vy=vy, vz=vz,
                                    lava=lava, chao=chao, nome=p[11]))
    return por_bot


def main(arquivos):
    resumo = collections.Counter()
    tempo_na_lava = []
    entradas = {"empurrado": [], "andou sozinho": []}
    mortes = 0
    for arq in arquivos:
        for cl, s in carrega(arq).items():
            for i in range(1, len(s)):
                if not (s[i - 1]["hp"] > 0 and s[i]["hp"] <= 0):
                    continue
                mortes += 1
                if not any(a["lava"] for a in s[max(0, i - 4):i + 1]):
                    continue
                # primeiro instante na lava antes dessa morte
                e = i
                while e > 0 and s[e - 1]["lava"] and s[e - 1]["hp"] > 0:
                    e -= 1
                antes = s[max(0, e - JANELA):e]
                if not antes:
                    continue
                tempo_na_lava.append((s[i]["t"] - s[e]["t"]) / 1000)
                levou_dano = any(b["hp"] < a["hp"] for a, b in zip(antes, antes[1:]))
                vel = max((a["vx"] ** 2 + a["vy"] ** 2) ** 0.5 for a in antes[-6:])
                tipo = "empurrado" if levou_dano else "andou sozinho"
                resumo[tipo] += 1
                resumo["entrou correndo > 400 u/s"] += vel > 400
                resumo["entrou pelo ar (sem chao)"] += not antes[-1]["chao"]
                entradas[tipo].append((s[e]["x"], s[e]["y"]))

    lava = resumo["empurrado"] + resumo["andou sozinho"]
    print(f"{len(arquivos)} partidas, {mortes} mortes, {lava} na lava ({lava / mortes:.0%})\n")
    for k in ("empurrado", "andou sozinho", "entrou correndo > 400 u/s",
              "entrou pelo ar (sem chao)"):
        print(f"  {k:28} {resumo[k]:4}  {resumo[k] / lava:5.0%}")
    tempo_na_lava.sort()
    print(f"\n  tempo entre entrar na lava e morrer: mediana "
          f"{tempo_na_lava[len(tempo_na_lava) // 2]:.1f} s")

    fig, ax = plt.subplots(figsize=(9, 9), dpi=150)
    pts = entradas["empurrado"] + entradas["andou sozinho"]
    ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=18, alpha=.5,
               color="#e8590c", label=f"{len(pts)} mortes na lava")
    ax.set_aspect("equal")
    ax.set_title("oa_dm4 visto de cima: onde cada bot entrou na lava", fontsize=15)
    ax.legend(fontsize=12)
    ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout()
    fig.savefig("lava_entradas.png")
    print("\nGrafico: lava_entradas.png")


if __name__ == "__main__":
    main(sys.argv[1:])
