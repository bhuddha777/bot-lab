# Por que os bots morrem na lava do oa_dm4?

Diário da investigação, com os números exatamente como saíram. Hipóteses derrubadas
ficam registradas, porque elas também fazem parte da história.

## 1. O fato

No experimento de 24 partidas, 31% das mortes no `oa_dm4` foram na lava (301 de 982),
mais que o lança-foguete (265). Nos outros 7 mapas, quase zero.

## 2. Instrumentando a engine

O `games.log` só diz quem morreu e como. Para ver o que acontece antes, a engine
(ioquake3) ganhou um rastreador: a cada 50 ms de jogo ela grava posição, velocidade,
vida, se o pé está na lava e se o jogador está no chão. Patch em
`engine/ioq3-tracelog.patch`, ativado com `+set sv_tracelog arquivo.txt`.

Erro que corrigi no caminho: a primeira versão testava a lava no *centro* do corpo.
Os pés tocam a lava antes, então o "dano antes de entrar" era a própria lava.
Agora o teste é na sola do pé (`origin.z - 23`).

## 3. O que os rastros mostraram (8 partidas, 2.623 mortes, 725 na lava)

- **100%** caíram pelo ar: ninguém "anda" para dentro da lava, eles caem num poço.
- **68%** subiram antes de cair (velocidade vertical ~230, que é um pulo normal).
- Queda mediana de **0,9 s** até a lava.
- Cerca de **3 em cada 4 quedas começam numa mesma área pequena** do mapa.
- Levaram dano no 0,5 s antes de cair: **58%**. Num momento qualquer da partida:
  **39%**. Levar tiro aumenta a chance, mas não explica tudo.

## 4. Hipótese testada e derrubada: "o pulo de combate"

No código da IA (`code/game/ai_dmq3.c`, `BotAttackMove`), no nível 4 os bots têm
`CHARACTERISTIC_JUMPER = 1.0` e pulam pra desviar enquanto atiram. E em
`code/botlib/be_ai_move.c`, `BotWalkInDirection` simula o pulo antes de pular para
evitar lava, mas aplica o comando de movimento por só 1 quadro de 0,1 s.

Teste A/B: as mesmas 8 partidas com `JUMPER = 0` (arquivos de bot sobrescritos).

| | pulos | mortes na lava |
|---|---|---|
| normal | 4.554 | 26% |
| sem pulo de combate | 1.369 (-70%) | 22% |

Os pulos caíram 70%, mas a lava caiu só 4 pontos. **O pulo de combate é uma parte
pequena da explicação.**

## 5. Próximos passos

- Seguir os bots que caem *sem* ter pulado nem levado dano: rota da IA (AAS) passando
  rente à borda do poço?
- Testar as passarelas com buracos quadrados no fundo do poço.
- Gravar a câmera em primeira pessoa do bot nos 3 s antes de cada morte na lava.
