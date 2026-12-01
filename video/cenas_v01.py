"""Cenas, telas de código e tabelas do vídeo 01 (usado por montar.py)."""


NOME = "video01"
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
