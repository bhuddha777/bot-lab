"""Cenas do vídeo 02: o torneio de bots e a vantagem do cliente 0 (usado por montar.py).

Todos os números vêm de torneio/ (run_torneio.sh, teste_ordem.sh, analisar_torneio.py,
grafico_armas.py). Ver torneio/RESULTADOS.md.
"""

NOME = "video02"

CENAS = [
    (("video", "duelo_dm3.mp4", 5), [
        "Eu coloquei os vinte e quatro bots do OpenArena pra duelar. Todos contra todos.",
        "Oitocentos e vinte e oito duelos.",
        "E o ranking saiu limpinho... e completamente falso."]),
    (("imagem", "ranking_falso.png"), [
        "Grism, Gargoyle, Kyonshi e Major no topo. Parecia uma hierarquia clara.",
        "Até eu reparar num detalhe esquisito:",
        "o ranking era quase a mesma ordem da lista de bots no meu script."]),
    (("card", "75%", "dos duelos foram vencidos por quem entrou primeiro no servidor"), [
        "O bot que entrava primeiro no servidor venceu setenta e cinco por cento dos duelos.",
        "Não era o melhor bot que ganhava. Era o primeiro da fila.",
        "E pra entender por quê, eu tive que descer até o loop principal da engine."]),
    (("video", "follow_aggressor.mp4", 10), [
        "Primeiro, como o torneio funciona.",
        "Cada duelo é um servidor do Quake 3 rodando sem tela, com dois bots no nível quatro, por cinco minutos de jogo.",
        "Três mapas, escolhidos a dedo: sem lava e sem abismo, por causa do que a gente descobriu no último vídeo.",
        "Tudo acelerado dez vezes, com a correção que mantém os bots enxergando direito.",
        "Dezesseis duelos rodando ao mesmo tempo."]),
    (("terminal",), [
        "E o jogo tinha um controle perfeito escondido.",
        "Quatro pares de bots usam exatamente o mesmo arquivo de cérebro. Só muda a aparência.",
        "Olha aqui: quando a Sorceress entra no jogo, ela carrega o cérebro do Major.",
        "Mesma mira, mesma personalidade, mesmas armas favoritas. São gêmeos."]),
    (("tabela", "gemeos"), [
        "Então eu coloquei os gêmeos pra duelar oitenta vezes.",
        "Quarenta com o Major entrando primeiro, quarenta com a Sorceress entrando primeiro.",
        "Com o Major na frente, ele venceu vinte e quatro de quarenta.",
        "Com a Sorceress na frente, ela venceu vinte e oito.",
        "Mesmo cérebro. Quem entra primeiro vence sessenta e cinco por cento das vezes."]),
    (("card", "Sorte de nascimento?", "Os itens do mapa ficaram meio a meio"), [
        "Primeira suspeita: quem entra primeiro nasce num lugar melhor e pega as armas antes.",
        "Eu contei cada item recolhido em cada duelo.",
        "Lança-foguete, railgun, mega vida: tudo dividido praticamente meio a meio.",
        "Não era o ponto de nascimento."]),
    (("imagem", "armas.png"), [
        "Então eu separei os abates por arma, e apareceu um padrão.",
        "Nas armas de acerto instantâneo, como raio, escopeta e railgun,",
        "quem entrou primeiro faz entre sessenta e um e sessenta e cinco por cento dos abates.",
        "Nos projéteis lentos, a vantagem quase some: lança-granada, cinquenta e dois.",
        "A vantagem está no momento exato do tiro."]),
    (("codigo", "loop"), [
        "E está aqui. Esse é o trecho do código de jogo do Quake 3 que faz os bots agirem.",
        "A cada quadro, um laço passa pelos bots em ordem: cliente zero, cliente um, cliente dois.",
        "E cada comando é executado na hora: o bot se move e atira antes do próximo sequer pensar."]),
    (("anim", "v02_ordem.mp4"), [
        "Imagina dois bots com a mira um no outro, no mesmo quadro.",
        "O cliente zero pensa, atira e acerta.",
        "Quando chega a vez do cliente um... ele já está morto.",
        "Os dois viram o inimigo ao mesmo tempo. Mas só um chegou a apertar o gatilho."]),
    (("codigo", "slots"), [
        "Mas correlação não é prova. Então eu modifiquei a engine.",
        "Normalmente, o primeiro bot a entrar ganha a vaga zero.",
        "Eu inverti: agora o primeiro a entrar ganha a última vaga, a sete."]),
    (("tabela", "reverso"), [
        "Se a vantagem fosse de quem entra primeiro, nada mudaria.",
        "Se fosse do número da vaga, ela tinha que inverter.",
        "E inverteu. Os mesmos gêmeos, oitenta duelos: quem entrou primeiro passou a vencer só quarenta e um por cento.",
        "Não é sobre chegar primeiro. É sobre ter o número menor."]),
    (("imagem", "ranking.png"), [
        "Com isso, eu refiz o torneio do jeito certo:",
        "cada par jogando duas vezes, uma com cada bot na vaga zero. Mil seiscentos e cinquenta e seis duelos.",
        "E o ranking real é bem menos glamuroso.",
        "Os dez primeiros ficaram entre cinquenta e sete e cinquenta e nove por cento, com margem de erro de oito pontos.",
        "Empate técnico. Não existe um campeão."]),
    (("tabela", "fraco_forte"), [
        "Agora, o número que mais me impressionou.",
        "Quando um dos seis piores bots pega a vaga zero contra um dos dez melhores,",
        "ele vence quarenta e nove por cento das vezes. Cara ou coroa.",
        "A vaga apaga toda a diferença de habilidade entre eles."]),
    (("video", "duelo_dm3.mp4", 60), [
        "E por que alguns bots são piores?",
        "No nível quatro, todos têm a mira no máximo. O que muda é a personalidade:",
        "o quanto pulam, o quanto se agacham, o quanto ficam parados esperando.",
        "E nenhum desses traços explicou bem o resultado.",
        "Até o Sarge, o rosto do jogo, ficou em vigésimo lugar."]),
    (("card", "Cliente 0", "vence 72% dos 1.656 duelos"), [
        "No fim, o fator que mais decide um duelo entre esses bots não é a personalidade.",
        "É um detalhe de um quadro, dentro de um laço de repetição, escrito há mais de vinte e cinco anos.",
        "A vaga zero venceu setenta e dois por cento de todos os duelos."]),
    (("card", "github.com/bhuddha777/bot-lab", "torneio · teste dos gêmeos · engine modificada"), [
        "Todo o código está no GitHub, link na descrição:",
        "o torneio, o teste dos gêmeos e a modificação na engine. Dá pra repetir tudo.",
        "E no próximo vídeo: um bot no nível cinco contra três bots no nível um. Quem vence?",
        "Se inscreve pra não perder."]),
]

CODIGO = {
    "loop": ("code/game/ai_main.c  (BotAIStartFrame)", [
        "// execute bot user commands every frame",
        "for( i = 0; i < MAX_CLIENTS; i++ ) {",
        "    if( !botstates[i] || !botstates[i]->inuse ) {",
        "        continue;",
        "    }",
        "    ...",
        "    BotUpdateInput(botstates[i], time, elapsed_time);",
        "    trap_BotUserCommand(botstates[i]->client,",
        "                        &botstates[i]->lastucmd);",
        "}",
        "// trap_BotUserCommand -> SV_ClientThink: move e atira NA HORA"], {1, 7, 8, 10}),
    "slots": ("code/server/sv_bot.c  (SV_BotAllocateClient, patch bot-lab)", [
        "if ( reverso->integer ) {",
        "    // distribui as vagas de trás pra frente",
        "    for ( i = sv_maxclients->integer - 1; i >= 0; i-- ) {",
        "        if ( svs.clients[i].state == CS_FREE ) break;",
        "    }",
        "} else {",
        "    // original: primeira vaga livre, a partir da 0",
        "    for ( i = 0; i < sv_maxclients->integer; i++ ) {",
        "        if ( cl->state == CS_FREE ) break;",
        "    }",
        "}"], {2, 7}),
}

TABELAS = {
    "gemeos": ("Gêmeos (mesmo cérebro), 80 duelos no oa_dm3", ["quem entrou primeiro", "venceu", "perdeu"],
               [["Major", "24", "16"], ["Sorceress", "28", "12"], ["quem entrou primeiro", "52 de 80", "65%"]],
               {(2, 1), (2, 2)}),
    "reverso": ("Engine com as vagas invertidas", ["quem entrou primeiro", "vaga", "venceu"],
                [["engine original", "0", "65%"], ["vagas invertidas", "7", "41%"]], {(1, 1), (1, 2)}),
    "fraco_forte": ("Quem está na vaga 0 decide", ["na vaga 0", "contra", "vence"],
                    [["6 piores bots", "10 melhores", "49%"], ["10 melhores", "6 piores", "92%"]], {(0, 2)}),
}

TERMINAL = [
    "$ ioquake3 +devmap oa_dm3 +exec duelo.cfg",
    "# duelo.cfg: addbot Major 4 / addbot Sorceress 4",
    "",
    "loaded skill 4 from bots/major_c.c",
    "loaded bots/major_i.c",
    "loaded bots/major_w.c",
    "loaded Major from bots/major_t.c",
    "loaded cached skill 4.000000 from bots/major_c.c   <- Sorceress",
    "",
    "# scripts/bots.txt",
    "Major      aifile bots/major_c.c",
    "Sorceress  aifile bots/major_c.c",
    "Sergei     aifile bots/sergei_c.c    Assassin  aifile bots/sergei_c.c",
    "Ayumi      aifile bots/ayumi_c.c     Jenna     aifile bots/ayumi_c.c",
    "Grunt      aifile bots/grunt_c.c     S_Marine  aifile bots/grunt_c.c",
]
