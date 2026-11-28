"""Monta o vídeo 01 inteiro: narração (Kokoro, voz pf_dora), cenas, legendas.

Uso: python3 montar.py <pasta-de-trabalho> <pasta-com-imagens>
A pasta de imagens precisa ter: lava_cam.mp4, gameplay_openarena.mp4,
follow_dm4.mp4, follow_aggressor.mp4, cena07_timescale.mp4, cena17_ponto_cego.mp4,
causas.png, lava_por_mapa.png, lava_entradas.png, kokoro-v1.0.onnx, voices-v1.0.bin.
Saída: video01.mp4 e video01.srt na pasta de trabalho.
"""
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

# Cada cena: (visual, [frases]). Visual: ("video", arquivo, inicio[, velocidade])
# ("imagem", arquivo) ("anim", arquivo) ("card", titulo, subtitulo) ("codigo", nome)
# ("tabela", nome) ("terminal",) ("barras",)
CENAS = [
    (("video", "lava_cam.mp4", 74), [
        "Esse bot acabou de morrer.", "Ninguém atirou nele.", "Ele simplesmente... pulou na lava."]),
    (("video", "lava_cam.mp4", 84), [
        "E não foi azar.", "Eu coloquei bots pra lutar por quatro horas seguidas, contei cada morte...",
        "e, em um dos mapas, a lava matou mais do que qualquer arma do jogo.",
        "Mais até do que o lança-foguete."]),
    (("imagem", "lava_por_mapa.png"), [
        "Então eu fui descobrir por quê.",
        "Abri o código da inteligência artificial desses bots, escrito há mais de vinte e cinco anos...",
        "e achei o ponto exato onde eles ficam cegos."]),
    (("video", "gameplay_openarena.mp4", 0), [
        "Primeiro, o laboratório.",
        "O jogo aqui é o OpenArena: um jogo gratuito e de código aberto, feito em cima da engine do Quake 3, o ioquake3.",
        "A id Software liberou o código da engine do Quake 3 em dois mil e cinco,",
        "e é isso que me deixa abrir tudo, mexer e medir."]),
    (("terminal",), [
        "Eu não joguei nenhuma dessas partidas.",
        "Escrevi um script que sobe vários servidores ao mesmo tempo, sem tela,",
        "cada um com seis bots no nível de dificuldade quatro, lutando por dez minutos.",
        "Oito mapas, três partidas em cada.",
        "Vinte e quatro partidas. Quatro horas de jogo. Rodaram em três minutos."]),
    (("card", "timescale 20", "95% das mortes na lava?"), [
        "Só que, no primeiro teste, deu tudo errado.",
        "Pra rodar rápido, eu acelerei o tempo do jogo,",
        "e de repente noventa e cinco por cento das mortes eram na lava.",
        "Parecia uma grande descoberta. Não era."]),
    (("anim", "cena07_timescale.mp4"), [
        "Acelerar o tempo sem acelerar o servidor faz cada quadro pular meio segundo de jogo.",
        "O bot fica praticamente de olhos fechados.",
        "A correção foi aumentar os quadros por segundo do servidor na mesma proporção.",
        "Aí sim, os números bateram com os de uma partida em velocidade normal."]),
    (("imagem", "causas.png"), [
        "Cinco mil setecentas e noventa mortes.",
        "A arma mais mortal, com folga: o lança-foguete, com trinta por cento de todas as mortes.",
        "Depois a escopeta, com dezenove, e a metralhadora, com dezessete.",
        "E lá embaixo, em laranja, a lava: cinco por cento.",
        "Parece pouco... até você separar por mapa."]),
    (("imagem", "lava_por_mapa.png"), [
        "Em sete dos oito mapas, a lava é praticamente zero.",
        "Mas num mapa, o oa_dm4, ela responde por trinta e um por cento das mortes.",
        "Trezentas e uma mortes na lava, contra duzentas e sessenta e cinco do lança-foguete.",
        "Nesse mapa, o maior assassino não é um jogador. É o chão."]),
    (("codigo", "tracelog"), [
        "O registro do jogo só diz quem morreu e como.",
        "Pra saber o porquê, eu precisava ver o que acontece nos segundos antes de cada queda.",
        "Então eu modifiquei a engine:",
        "a cada cinquenta milissegundos, ela passa a gravar a posição, a velocidade e a vida de cada bot."]),
    (("card", "95% foram empurrados?", "Errado: era a própria lava queimando os pés"), [
        "E o primeiro resultado foi lindo:",
        "noventa e cinco por cento dos bots tinham levado dano logo antes de cair.",
        "Caso encerrado: eles eram empurrados por explosões.",
        "Só que não.",
        "Eu estava testando a lava no centro do corpo do bot, e os pés tocam a lava antes.",
        "Aquele dano era a própria lava queimando. Corrigi pra medir na sola do pé."]),
    (("barras",), [
        "E mesmo corrigido, faltava uma pergunta: comparado com o quê?",
        "Num mata-mata, todo mundo leva tiro o tempo todo.",
        "Em um momento qualquer da partida, trinta e nove por cento dos bots tinham acabado de levar dano.",
        "Antes de cair na lava, cinquenta e oito.",
        "Levar tiro aumenta a chance, sim. Mas não explica tudo."]),
    (("codigo", "jumper"), [
        "Segunda suspeita.",
        "No código da IA, cada bot tem uma personalidade, e um dos traços se chama jumper:",
        "o quanto ele pula pra desviar de tiro.",
        "No nível quatro, ele fica entre noventa e cem por cento.",
        "Faz sentido: um bot pulando a cada segundo, ao lado de um poço de lava."]),
    (("tabela", "ab_pulo"), [
        "Então eu fiz um teste A/B: as mesmas partidas, com o pulo de combate desligado.",
        "Os bots pularam setenta por cento menos.",
        "E as mortes na lava caíram... de vinte e seis pra vinte e dois por cento. Quase nada.",
        "Eu estava errado de novo."]),
    (("imagem", "lava_entradas.png"), [
        "Então eu parei de chutar e classifiquei cada uma das setecentas e vinte e cinco quedas",
        "pelo jeito que o bot saiu do chão.",
        "Um terço foi arremessado por explosão. Quarenta por cento pularam.",
        "E um quarto... simplesmente saiu andando da borda, sem pular e sem levar tiro nenhum."]),
    (("video", "follow_dm4.mp4", 30), [
        "E aí apareceu um número que muda tudo:",
        "a passarela fica só setenta unidades acima da lava. É um degrau."]),
    (("codigo", "maxframes"), [
        "Esse é o trecho do código que decide se o bot pode dar um passo.",
        "Antes de andar, ele simula o movimento pra ver se vai cair na lava.",
        "Ele simula dois quadros de um décimo de segundo.",
        "Ou seja, olha dois décimos de segundo pro futuro."]),
    (("anim", "cena17_ponto_cego.mp4"), [
        "Só que cair setenta unidades, com a gravidade desse jogo, leva uns quarenta e dois centésimos de segundo.",
        "A simulação termina com o bot ainda no ar, acima da lava.",
        "Ela não vê lava nenhuma e diz: pode ir.",
        "O bot olha pro chão por dois décimos de segundo, conclui que está tudo bem... e cai."]),
    (("tabela", "correcao"), [
        "Pra provar, eu mudei a simulação pra seis quadros, seis décimos de segundo, e rodei tudo de novo.",
        "As quedas de quem saiu andando da borda caíram quase pela metade:",
        "de cento e oitenta e duas pra noventa e sete.",
        "Achamos o ponto cego."]),
    (("tabela", "pulos"), [
        "E os pulos? Eu marquei na engine cada linha de código que manda um bot pular.",
        "Os pulos de combate são muitos, mas quase nunca dão errado: um vírgula um por cento.",
        "Já os pulos que a IA planeja pra descer do andar de cima até a passarela...",
        "um em cada oito erra e termina na lava."]),
    (("video", "lava_cam.mp4", 20, 0.5), [
        "Então, por que os bots se jogam na lava? Não é um motivo só.",
        "Um terço é jogo legítimo: foguete empurrando gente de uma passarela estreita sobre a lava,",
        "que é exatamente o que o mapa foi desenhado pra fazer.",
        "Mas outra parte é um ponto cego de dois décimos de segundo,",
        "no código de movimento dos bots, que veio da engine do Quake 3."]),
    (("card", "github.com/bhuddha777/bot-lab", "scripts · engine modificada · análises"), [
        "Todo o código deste vídeo está aberto no GitHub, link na descrição:",
        "os scripts que rodam as partidas, a modificação na engine e as análises.",
        "Dá pra repetir o experimento no seu computador."]),
    (("video", "follow_aggressor.mp4", 10), [
        "E ainda sobrou uma pergunta: por que um em cada oito pulos de rota erra a passarela?",
        "Se você quiser esse vídeo, comenta aqui.",
        "E se inscreve, porque eu ainda tenho muita coisa pra medir dentro desse jogo."]),
]

CODIGO = {
    "tracelog": ("code/server/sv_main.c  (patch bot-lab)", [
        "static void SV_TraceLog( void ) {",
        "    ...",
        "    if ( !path->string[0] || sv.time % 50 ) return;",
        "    for ( i = 0; i < sv_maxclients->integer; i++ ) {",
        "        ps = SV_GameClientNum( i );",
        "        fprintf( f, \"%d %d %d %.0f %.0f %.0f ...\",",
        "            sv.time, i, ps->stats[STAT_HEALTH],",
        "            ps->origin[0], ps->origin[1], ps->origin[2], ...",
        "            SV_FeetInLava( ps->origin ), ... );",
        "    }",
        "}"], {2, 5, 6, 7, 8}),
    "jumper": ("code/game/ai_dmq3.c  (BotAttackMove)", [
        "jumper = trap_Characteristic_BFloat(bs->character,",
        "                                   CHARACTERISTIC_JUMPER, 0, 1);",
        "...",
        "if (bs->attackcrouch_time < FloatTime() - 1) {",
        "    if (random() < jumper) {",
        "        movetype = MOVE_JUMP;",
        "    }",
        "",
        "// botfiles/bots/sarge_c.c, nível 4:",
        "CHARACTERISTIC_JUMPER    0.900   (Grism 0.900, outros 1.000)"], {0, 1, 4, 5, 9}),
    "maxframes": ("code/botlib/be_ai_move.c  (BotWalkInDirection)", [
        "else",
        "{",
        "    maxframes = 2;      // 2 quadros",
        "    cmdframes = 2;      // de 0,1 s = 0,2 s",
        "    stopevent = SE_HITGROUNDDAMAGE|",
        "                SE_ENTERWATER|SE_ENTERSLIME|SE_ENTERLAVA;",
        "}",
        "AAS_PredictClientMovement(&move, ..., maxframes, 0.1f, stopevent, ...);",
        "//don't enter slime or lava and don't fall from too high",
        "if (move.stopevent & (SE_ENTERSLIME|SE_ENTERLAVA|SE_HITGROUNDDAMAGE))",
        "    return qfalse;"], {2, 3, 7}),
}

TABELAS = {
    "ab_pulo": ("Teste A/B: pulo de combate desligado", ["", "pulos", "mortes na lava"],
                [["normal", "4.554", "26%"], ["sem pulo de combate", "1.369  (-70%)", "22%"]], {(1, 1), (1, 2)}),
    "correcao": ("Correção: simular 0,6 s em vez de 0,2 s", ["", "saiu andando da borda"],
                 [["engine original", "182"], ["com a correção", "97  (-47%)"]], {(1, 1)}),
    "pulos": ("Qual pulo acaba na lava?", ["origem do pulo", "pulos na lava", "% que erra"],
              [["combate", "42", "1,1%"], ["rota da IA", "20", "12,9%"], ["vão automático", "19", "3,3%"]], {(1, 2)}),
}

TERMINAL = [
    "$ ./run_sims.sh openarena-0.8.8 ioq3ded 3 8",
    "ok: oa_dm1 #1", "ok: oa_dm2 #2", "ok: oa_dm4 #1", "ok: oa_dm3 #3", "ok: oa_dm5 #2",
    "...", "ok: aggressor #3", "ok: oa_dm7 #2", "ok: oa_dm7 #3",
    "Pronto. Rode: python3 analyze.py runs", "",
    "real    3m8.487s", "",
    "$ python3 analyze.py runs",
    "24 partidas, 5790 mortes",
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


def main(trab, midia):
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
           "-c:a", "aac", "-b:a", "192k", "-shortest", f"{trab}/video01.mp4")
    with open(f"{trab}/video01.srt", "w") as f:
        for n, (a, b, txt) in enumerate(legendas, 1):
            f.write(f"{n}\n{srt_tempo(a)} --> {srt_tempo(b)}\n{txt}\n\n")
    print(f"pronto: {trab}/video01.mp4  ({t / 60:.1f} min)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
