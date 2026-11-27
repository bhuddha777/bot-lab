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

## 5. Como cada bot saiu do chão (`lava_falls.py`)

Classificando o instante em que o bot deixa o chão:

| | engine original | com a correção (seção 6) |
|---|---|---|
| explosão arremessou | 246 (34%) | 235 |
| pulou | 297 (41%) | 334 |
| saiu andando da borda | 182 (25%) | **97 (-47%)** |

Geometria que importa: a passarela do fundo fica em z = -296 e a lava em cerca de
-370. É uma queda de só ~70 unidades.

## 6. Culpado nº 1: a IA olha só 0,2 s à frente

Em `code/botlib/be_ai_move.c`, `BotWalkInDirection` simula o passo antes de andar
pra não entrar na lava, mas simula só 2 quadros de 0,1 s (`maxframes = 2`). Cair 70
unidades com a gravidade do jogo (800) leva cerca de 0,42 s. A simulação acaba com o
bot ainda no ar, acima da lava, e libera o passo.

Teste: subi a simulação para 6 quadros (0,6 s). As quedas "saiu andando da borda"
caíram de 182 para 97. **Provado.**

(A mesma função, nos pulos, solta a direção depois de 1 quadro, `cmdframes = 1`.
Corrigi também, mas isso não mudou os pulos para a lava.)

## 7. Culpado nº 2: os pulos planejados de rota

Marquei na engine cada linha do botlib que manda o bot pular (`JUMPLOG`) e cruzei
com os pulos que acabaram na lava sem o bot levar dano (`lava_jumps.py`):

| origem do pulo | pulos na lava | % desse tipo de pulo que acaba na lava |
|---|---|---|
| pulo de combate (`WalkDirJump`) | 42 | 1,1% |
| pulo de rota da IA (`TravelJump`) | 20 | **12,9%** |
| pulo automático sobre vão (`GapJump`) | 19 | 3,3% |

Os pulos de rota saem quase todos do andar de cima (z ~ -96 a -64), mirando a
passarela estreita ~200 unidades abaixo. **1 em cada 8 erra e cai na lava.** Os
pulos de combate raramente erram, mas acontecem tanto que somam mais.

## 8. Conclusão

As mortes na lava do `oa_dm4` têm três causas, em proporções parecidas:

1. **Explosões (~1/3):** foguetes empurram os bots pra fora da passarela. É jogo
   legítimo, consequência do design do mapa: uma passarela estreita sobre lava.
2. **Ponto cego de 0,2 s (~1/4):** a checagem de segurança da IA termina antes do bot
   tocar a lava. Bug provado: corrigindo, essas quedas caem pela metade.
3. **Pulos (~2/5):** principalmente pulos de combate (muitos, raramente fatais) e
   pulos de rota do andar de cima (poucos, mas 1 em 8 erra a passarela).

Aberto para um próximo vídeo: por que exatamente o pulo de rota erra a passarela
(controle no ar? ponto de pouso calculado muito na beirada?).
