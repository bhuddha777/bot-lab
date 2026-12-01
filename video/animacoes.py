"""Animações do vídeo 01, geradas com matplotlib (1280x720, 30 fps).

Uso: python3 animacoes.py <pasta-de-saida>
Gera:
  cena17_ponto_cego.mp4  a simulação de 0,2 s termina no ar; a queda real leva 0,42 s
  cena07_timescale.mp4   quadros grandes demais fazem o bot "pular" pra dentro da lava
Física do Quake 3: gravidade 800 u/s², corrida 320 u/s.
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter
from matplotlib.patches import Rectangle

G, V = 800.0, 320.0      # gravidade e velocidade do jogo
ALTURA = 70.0            # passarela acima da lava, medido no oa_dm4
FUNDO, TEXTO, LAVA = "#1b1f2a", "#ffffff", "#e8590c"
AZUL, VERDE, VERMELHO = "#74c0fc", "#69db7c", "#ff6b6b"
FPS = 30
plt.rcParams.update({"font.family": "Inter", "font.weight": "bold"})


def figura():
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor=FUNDO)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=FUNDO)
    ax.set_xlim(-260, 300); ax.set_ylim(-60, 255)
    ax.set_aspect("equal"); ax.axis("off")
    return fig, ax


def cenario(ax):
    ax.add_patch(Rectangle((-260, ALTURA - 40), 260, 40, color="#5c5f66"))   # passarela
    ax.add_patch(Rectangle((0, -60), 300, 60, color=LAVA))                   # lava
    ax.text(150, -32, "LAVA", color="white", ha="center", va="center", fontsize=26)
    ax.annotate("", xy=(-20, 0), xytext=(-20, ALTURA),
                arrowprops=dict(arrowstyle="<->", color=TEXTO, lw=2))
    ax.text(-30, ALTURA / 2, "70 unidades", color=TEXTO, ha="right", va="center", fontsize=18)


def trajeto(t):
    """posição do pé do bot t segundos depois de sair da borda (x=0)"""
    return V * t, ALTURA - 0.5 * G * t * t


def bot(ax, x, y, cor=AZUL):
    return ax.add_patch(Rectangle((x - 16, y), 32, 56, color=cor, zorder=5))


def cena17(saida):
    fig, ax = figura()
    w = FFMpegWriter(fps=FPS, bitrate=6000)
    queda = (2 * ALTURA / G) ** 0.5           # 0,418 s
    with w.saving(fig, saida, dpi=100):
        def quadro(desenha, n):
            for _ in range(n):
                ax.clear(); ax.set_xlim(-260, 300); ax.set_ylim(-60, 255)
                ax.set_aspect("equal"); ax.axis("off"); cenario(ax); desenha(); w.grab_frame()

        def titulo(txt, cor=TEXTO):
            ax.text(20, 235, txt, color=cor, ha="center", fontsize=30)

        def previsao(seg, cor):
            pts = [trajeto(seg * i / 60) for i in range(61)]
            pts = [p for p in pts if p[1] >= 0] or pts[:1]   # a simulação para ao tocar a lava
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "--", color=cor, lw=3)
            ax.plot(*pts[-1], "X" if pts[-1][1] < 2 else "o", color=cor, ms=16)
            return pts[-1]

        # 1) o bot anda até a borda
        for i in range(45):
            x = -200 + 180 * i / 44
            quadro(lambda: (bot(ax, x, ALTURA), titulo("O bot quer dar um passo")), 1)
        # 2) simulação de 0,2 s: termina no ar
        def p2():
            bot(ax, -20, ALTURA); fx, fy = previsao(0.2, VERDE)
            titulo("A IA simula 0,2 s à frente...")
            ax.text(fx + 20, fy + 30, f"fim da simulação\nainda {fy:.0f} u acima da lava\n= sem lava, pode ir",
                    color=VERDE, fontsize=17, va="bottom")
        quadro(p2, 90)
        # 3) a queda real, em câmera lenta (4x)
        n = int(queda * 4 * FPS)
        for i in range(n + 1):
            t = queda * i / n
            def p3(t=t):
                previsao(0.2, VERDE); x, y = trajeto(t); bot(ax, x, max(y, -10), AZUL if y > 0 else LAVA)
                titulo("...mas a queda real leva 0,42 s      t = " + f"{t:.2f}".replace(".", ",") + " s")
            quadro(p3, 1)
        quadro(lambda: (previsao(0.2, VERDE), bot(ax, trajeto(queda)[0], -10, LAVA),
                        titulo("0,2 s  <  0,42 s: ele nunca vê a lava", VERMELHO)), 75)
        # 4) a correção: 0,6 s
        def p4():
            bot(ax, -20, ALTURA); previsao(0.2, VERDE); fx, fy = previsao(0.6, VERMELHO)
            titulo("Correção: simular 0,6 s")
            ax.text(trajeto(0.42)[0] + 15, 12, "a simulação toca a lava\n= não anda",
                    color=VERMELHO, fontsize=18, va="bottom")
        quadro(p4, 90)
        quadro(lambda: (bot(ax, -20, ALTURA),
                        titulo("Quedas da borda: 182 → 97", VERDE)), 60)
    plt.close(fig)


def cena07(saida):
    fig, ax = figura()
    w = FFMpegWriter(fps=FPS, bitrate=6000)
    borda = 0.0
    linhas = [("velocidade normal: a IA pensa a cada 50 ms", 150, 0.05),
              ("acelerado sem ajuste: a cada 500 ms", 30, 0.5)]
    dur = 1.6  # segundos de jogo mostrados
    with w.saving(fig, saida, dpi=100):
        total = 240
        for f in range(total + 60):
            ax.clear(); ax.set_xlim(-260, 300); ax.set_ylim(-60, 255)
            ax.set_aspect("equal"); ax.axis("off")
            agora = min(f, total) / total * dur
            for rotulo, y0, passo in linhas:
                ax.add_patch(Rectangle((-260, y0 - 14), 260, 14, color="#5c5f66"))
                ax.add_patch(Rectangle((0, y0 - 14), 300, 14, color=LAVA))
                ax.text(-250, y0 + 48, rotulo, color=TEXTO, fontsize=20)
                # o bot anda a 200 u/s e, a cada decisão, para se o PRÓXIMO passo cair na lava
                x, t, caiu = -230.0, 0.0, False
                marcas = [x]
                while t + passo <= agora + 1e-9:
                    prox = x + 200 * passo
                    if passo < 0.1 and prox > borda - 8:
                        prox = x            # decisão frequente: vê a borda e para
                    x, t = prox, t + passo
                    marcas.append(x)
                    if x > borda:
                        caiu = True; break
                for m in marcas[:-1]:
                    ax.plot(m, y0 + 4, "o", color="#868e96", ms=5)
                cor = LAVA if caiu else AZUL
                ax.add_patch(Rectangle((x - 12, y0 - (14 if caiu else 0)), 24, 44, color=cor, zorder=5))
                if caiu:
                    ax.text(x + 30, y0 + 15, "pulou a borda\nentre dois quadros", color=VERMELHO, fontsize=17)
            ax.text(20, 240, "Acelerar o tempo sem acelerar o servidor", color=TEXTO,
                    ha="center", fontsize=28)
            w.grab_frame()
    plt.close(fig)


def cena_ordem(saida):
    """Vídeo 02: dentro de um quadro do servidor, o cliente 0 age antes do cliente 1."""
    fig, ax = figura()
    w = FFMpegWriter(fps=FPS, bitrate=6000)
    passos = [
        (0, "Um quadro do servidor (50 ms de jogo)", None),
        (45, "1. Cliente 0 pensa: inimigo na mira", AZUL),
        (95, "2. Cliente 0 atira: escopeta, acerto instantâneo", AZUL),
        (150, "3. O tiro decisivo zera a vida do cliente 1", VERMELHO),
        (205, "4. Só agora o cliente 1 pensa... e já está morto", VERMELHO),
        (270, "Mesmo cérebro, mesma mira: decide quem é processado primeiro", VERDE),
    ]
    total = 360
    with w.saving(fig, saida, dpi=100):
        for f in range(total):
            ax.clear(); ax.set_xlim(-260, 300); ax.set_ylim(-60, 255)
            ax.set_aspect("equal"); ax.axis("off")
            # os dois bots, frente a frente
            vivo1 = f < 150
            ax.add_patch(Rectangle((-200, 20), 40, 80, color=AZUL))
            ax.text(-180, 0, "cliente 0", color=TEXTO, ha="center", fontsize=16)
            ax.add_patch(Rectangle((200, 20), 40, 80, color=AZUL if vivo1 else LAVA))
            ax.text(220, 0, "cliente 1", color=TEXTO, ha="center", fontsize=16)
            if 95 <= f < 150:
                ax.plot([-155, 195], [70, 70], color="#ffd43b", lw=4)
            if f >= 150:
                ax.text(220, 110, "0 de vida", color=VERMELHO, ha="center", fontsize=16)
            # a lista de passos aparecendo
            y = 235
            for ini, txt, cor in passos:
                if f >= ini:
                    ax.text(20, y, txt, color=cor or TEXTO, ha="center",
                            fontsize=26 if cor is None else 19)
                y -= 26 if cor is None else 22
            w.grab_frame()
    plt.close(fig)


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "v02":
    cena_ordem(f"{sys.argv[1]}/v02_ordem.mp4")
elif __name__ == "__main__":
    pasta = sys.argv[1] if len(sys.argv) > 1 else "."
    cena17(f"{pasta}/cena17_ponto_cego.mp4")
    cena07(f"{pasta}/cena07_timescale.mp4")
    print("ok")
