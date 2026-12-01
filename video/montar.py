"""Monta o vídeo 01 inteiro: narração (Kokoro, voz pf_dora), cenas, legendas.

Uso: python3 montar.py <cenas_vNN> <pasta-de-trabalho> <pasta-com-imagens>
  <cenas_vNN>: módulo com CENAS, CODIGO, TABELAS e TERMINAL do vídeo (ex.: cenas_v01)
A pasta de imagens precisa ter: lava_cam.mp4, gameplay_openarena.mp4,
follow_dm4.mp4, follow_aggressor.mp4, cena07_timescale.mp4, cena17_ponto_cego.mp4,
causas.png, lava_por_mapa.png, lava_entradas.png, kokoro-v1.0.onnx, voices-v1.0.bin.
Saída: <nome>.mp4 e <nome>.srt na pasta de trabalho (nome = NOME do módulo de cenas).
"""
import importlib
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
VOZ, SR = "pf_dora", 24000
PAUSA_FRASE, PAUSA_CENA = 0.30, 0.70
FUNDO, BRANCO, LARANJA, VERDE, VERMELHO, CINZA = (
    (27, 31, 42), (255, 255, 255), (255, 179, 102), (105, 219, 124), (255, 107, 107), (134, 142, 150))
F_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_REG = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# Como o Kokoro deve LER certas palavras (a legenda continua com a grafia certa).
PRONUNCIA = [
    (r"oa_dm4", "ó á dê ême quatro"), (r"OpenArena", "Ópen Arena"),
    (r"ioquake3", "ai ó quêik três"), (r"Quake 3", "Quêik três"),
    (r"id Software", "aidi sófti uér"), (r"\bjumper\b", "djâmper"),
    (r"\bA/B\b", "á bê"), (r"GitHub", "guít rãb"), (r"\bbots\b", "bóts"), (r"\bbot\b", "bót"),
]

def fonte(caminho, tam):
    return ImageFont.truetype(caminho, tam)


def centro(d, y, texto, f, cor):
    w = d.textlength(texto, font=f)
    d.text(((W - w) / 2, y), texto, font=f, fill=cor)


def img_card(titulo, sub, saida):
    im = Image.new("RGB", (W, H), FUNDO); d = ImageDraw.Draw(im)
    f = fonte(F_BOLD, 64)
    while d.textlength(titulo, font=f) > W - 120:
        f = fonte(F_BOLD, f.size - 4)
    centro(d, 270, titulo, f, BRANCO)
    centro(d, 380, sub, fonte(F_BOLD, 34), LARANJA)
    im.save(saida)


def img_codigo(nome, saida):
    arquivo, linhas, destaque = CODIGO[nome]
    im = Image.new("RGB", (W, H), (22, 24, 30)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 56], fill=(40, 44, 56))
    d.text((24, 14), arquivo, font=fonte(F_BOLD, 24), fill=LARANJA)
    f = fonte(F_MONO, 24); y = 100
    for i, ln in enumerate(linhas):
        if i in destaque:
            d.rectangle([0, y - 4, W, y + 32], fill=(70, 52, 20))
        d.text((24, y), f"{i + 1:>3}", font=f, fill=CINZA)
        cor = (120, 200, 120) if ln.strip().startswith("//") else BRANCO
        d.text((90, y), ln, font=f, fill=cor)
        y += 44
    im.save(saida)


def img_tabela(nome, saida):
    titulo, cab, linhas, destaque = TABELAS[nome]
    im = Image.new("RGB", (W, H), FUNDO); d = ImageDraw.Draw(im)
    centro(d, 90, titulo, fonte(F_BOLD, 44), BRANCO)
    n = len(cab); col0 = 460
    xs = [80] + [80 + col0 + i * ((W - 160 - col0) // (n - 1)) for i in range(n - 1)]
    fc, fl = fonte(F_BOLD, 28), fonte(F_BOLD, 36)
    for x, c in zip(xs, cab):
        d.text((x, 220), c, font=fc, fill=CINZA)
    d.line([80, 268, W - 80, 268], fill=CINZA, width=2)
    y = 300
    for i, ln in enumerate(linhas):
        for j, (x, c) in enumerate(zip(xs, ln)):
            cor = LARANJA if (i, j) in destaque else BRANCO
            d.text((x, y), c, font=fl, fill=cor)
        y += 90
    im.save(saida)


def img_terminal(saida):
    im = Image.new("RGB", (W, H), (12, 14, 18)); d = ImageDraw.Draw(im)
    f = fonte(F_MONO, 26); y = 40
    for ln in TERMINAL:
        d.text((40, y), ln, font=f, fill=VERDE if ln.startswith("$") else BRANCO)
        y += 40
    im.save(saida)


def img_barras(saida):
    im = Image.new("RGB", (W, H), FUNDO); d = ImageDraw.Draw(im)
    centro(d, 70, "Levaram dano no meio segundo antes de...", fonte(F_BOLD, 40), BRANCO)
    base = 600
    for x, pct, rot, cor in ((330, 39, "um momento qualquer", CINZA), (750, 58, "cair na lava", (232, 89, 12))):
        h = pct * 7
        d.rectangle([x, base - h, x + 200, base], fill=cor)
        f = fonte(F_BOLD, 52); t = f"{pct}%"
        d.text((x + 100 - d.textlength(t, font=f) / 2, base - h - 70), t, font=f, fill=BRANCO)
        f2 = fonte(F_BOLD, 28)
        d.text((x + 100 - d.textlength(rot, font=f2) / 2, base + 20), rot, font=f2, fill=BRANCO)
    im.save(saida)


def falar(kokoro, frase):
    texto = frase
    for padrao, troca in PRONUNCIA:
        texto = re.sub(padrao, troca, texto)
    audio, sr = kokoro.create(texto, voice=VOZ, speed=1.0, lang="pt-br")
    assert sr == SR
    return audio.astype(np.float32)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def clipe(visual, dur, midia, trab, i):
    saida = f"{trab}/c{i:02d}.mp4"
    enc = ["-an", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS)]
    tipo = visual[0]
    if tipo == "video":
        arq, ini = visual[1], visual[2]
        vel = visual[3] if len(visual) > 3 else 1.0
        ffmpeg("-stream_loop", "-1", "-ss", str(ini), "-i", f"{midia}/{arq}", "-t", f"{dur / (1 / vel):.3f}",
               "-vf", f"setpts=PTS/{vel},scale={W}:{H},fps={FPS}", "-t", f"{dur:.3f}", *enc, saida)
        return saida
    if tipo == "anim":
        ffmpeg("-i", f"{midia}/{visual[1]}", "-vf", f"tpad=stop_mode=clone:stop_duration={dur},scale={W}:{H}",
               "-t", f"{dur:.3f}", *enc, saida)
        return saida
    png = f"{trab}/c{i:02d}.png"
    if tipo == "imagem":
        im = Image.open(f"{midia}/{visual[1]}").convert("RGB")
        im.thumbnail((W, H)); fundo = Image.new("RGB", (W, H), (255, 255, 255))
        fundo.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); fundo.save(png)
    elif tipo == "card":
        img_card(visual[1], visual[2], png)
    elif tipo == "codigo":
        img_codigo(visual[1], png)
    elif tipo == "tabela":
        img_tabela(visual[1], png)
    elif tipo == "terminal":
        img_terminal(png)
    elif tipo == "barras":
        img_barras(png)
    n = int(dur * FPS) + 1
    # zoom lento (efeito Ken Burns) pra imagem parada não parecer congelada
    ffmpeg("-loop", "1", "-i", png, "-vf",
           f"scale={W * 2}:{H * 2},zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
           f":d=1:s={W}x{H}:fps={FPS}", "-t", f"{dur:.3f}", *enc, saida)
    return saida


def srt_tempo(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main(modulo, trab, midia):
    global CENAS, CODIGO, TABELAS, TERMINAL
    m = importlib.import_module(modulo)
    CENAS, CODIGO, TABELAS = m.CENAS, getattr(m, "CODIGO", {}), getattr(m, "TABELAS", {})
    TERMINAL, nome = getattr(m, "TERMINAL", []), getattr(m, "NOME", modulo)
    from kokoro_onnx import Kokoro
    os.makedirs(trab, exist_ok=True)
    kokoro = Kokoro(f"{midia}/kokoro-v1.0.onnx", f"{midia}/voices-v1.0.bin")
    trilha, legendas, clipes, t = [], [], [], 0.0
    for i, (visual, frases) in enumerate(CENAS, 1):
        inicio = t
        for frase in frases:
            a = falar(kokoro, frase)
            legendas.append((t, t + len(a) / SR, frase))
            trilha += [a, np.zeros(int(SR * PAUSA_FRASE), np.float32)]
            t += len(a) / SR + PAUSA_FRASE
        trilha.append(np.zeros(int(SR * PAUSA_CENA), np.float32)); t += PAUSA_CENA
        clipes.append(clipe(visual, t - inicio, midia, trab, i))
        print(f"cena {i:2d}: {t - inicio:5.1f} s  (total {t / 60:.1f} min)", flush=True)
    audio = np.concatenate(trilha)
    audio = audio / max(1e-6, np.abs(audio).max()) * 0.89          # normaliza o volume
    sf.write(f"{trab}/narracao.wav", audio, SR)
    with open(f"{trab}/lista.txt", "w") as f:
        f.writelines(f"file '{c}'\n" for c in clipes)
    ffmpeg("-f", "concat", "-safe", "0", "-i", f"{trab}/lista.txt", "-c", "copy", f"{trab}/imagem.mp4")
    ffmpeg("-i", f"{trab}/imagem.mp4", "-i", f"{trab}/narracao.wav", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "192k", "-shortest", f"{trab}/{nome}.mp4")
    with open(f"{trab}/{nome}.srt", "w") as f:
        for n, (a, b, txt) in enumerate(legendas, 1):
            f.write(f"{n}\n{srt_tempo(a)} --> {srt_tempo(b)}\n{txt}\n\n")
    print(f"pronto: {trab}/{nome}.mp4  ({t / 60:.1f} min)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
