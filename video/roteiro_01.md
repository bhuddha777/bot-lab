# Vídeo 01: o maior assassino dos bots não é uma arma

**Formato:** longo, cerca de 10 a 11 minutos, narração em PT-BR (ElevenLabs), sem rosto.
**Público:** quem joga ou jogou arena shooter e programadores curiosos.
**Contagem:** cerca de 1.360 palavras de narração (cerca de 9 a 10 minutos).

**Opções de título** (até 60 caracteres):
1. Coloquei bots pra lutar 4 horas. O maior assassino é a lava
2. Achei um bug de 1999 na IA dos bots do Quake 3
3. Por que os bots do Quake 3 se jogam na lava? Eu investiguei

**Miniatura:** bot em queda sobre a lava, seta vermelha, texto "31%" grande. Nada de
rosto real nem logo de terceiros.

**Legenda das marcações:**
- `[CENA n]` o que aparece na tela;
- `[SUA ANÁLISE]` trecho seu, a ser escrito por você (a política do YouTube valoriza a
  sua visão própria);
- `[CONFERIR]` dado que você confirma antes de publicar.
Todo número sem `[CONFERIR]` saiu dos nossos próprios testes (repositório bot-lab).

---

## Parte 1: o gancho (0:00 a 0:40)

[CENA 1] Câmera parada sobre o poço de lava (`lava_cam.mp4`). Um bot cai. Na tela,
o texto do jogo: "does a back flip into the lava".

Esse bot acabou de morrer. Ninguém atirou nele. Ele simplesmente... pulou na lava.

[CENA 2] Corte rápido de mais três quedas.

E não foi azar. Eu coloquei bots pra lutar por quatro horas seguidas, contei
cada morte... e, em um dos mapas, a lava matou mais do que qualquer arma do jogo.
Mais até do que o lança-foguete.

[CENA 3] Gráfico `lava_por_mapa.png`, a barra de 31% aparecendo.

Então eu fui descobrir por quê. Abri o código da inteligência artificial desses
bots, escrito há mais de 25 anos... e achei o ponto exato onde eles ficam cegos.

---

## Parte 2: o experimento (0:40 a 2:30)

[CENA 4] Gameplay seguindo um bot (`gameplay_openarena.mp4`), sem interface.

Primeiro, o laboratório. O jogo aqui é o OpenArena: um jogo gratuito e de código
aberto, feito em cima da engine do Quake 3, o ioquake3. A engine do Quake 3 teve o
código liberado pela id Software em 2005 [CONFERIR], e é isso que me deixa abrir
tudo, mexer e medir.

[CENA 5] Terminal rodando `run_sims.sh`, vários servidores subindo ao mesmo tempo.

Eu não joguei nenhuma dessas partidas. Escrevi um script que sobe vários
servidores ao mesmo tempo, sem tela, cada um com seis bots no nível de
dificuldade quatro, lutando por dez minutos. Oito mapas, três partidas em cada.

Vinte e quatro partidas. Quatro horas de jogo. Rodaram em três minutos.

[CENA 6] Texto na tela: "timescale 20 → 95% das mortes na lava".

Só que, no primeiro teste, deu tudo errado. Pra rodar rápido, eu acelerei o tempo
do jogo, e de repente noventa e cinco por cento das mortes eram na lava. Parecia
uma grande descoberta. Não era.

[CENA 7] Animação simples: uma linha do tempo com poucos quadros, o bot "pulando"
de posição em posição.

Acelerar o tempo sem acelerar o servidor faz cada quadro pular meio segundo de
jogo. O bot fica praticamente de olhos fechados. A correção foi aumentar os
quadros por segundo do servidor na mesma proporção. Aí sim, os números bateram com
os de uma partida em velocidade normal.

[SUA ANÁLISE] Um comentário seu sobre esse tipo de armadilha em medição: quando um
resultado bom demais aparece, a primeira suspeita deve ser o próprio experimento.

---

## Parte 3: os resultados (2:30 a 3:30)

[CENA 8] Gráfico `causas.png`, barras entrando uma a uma.

Cinco mil setecentas e noventa mortes. A arma mais mortal, com folga: o
lança-foguete, com trinta por cento de todas as mortes. Depois a escopeta, com
dezenove, e a metralhadora, com dezessete.

E lá embaixo, em laranja, a lava: cinco por cento. Parece pouco... até você
separar por mapa.

[CENA 9] Gráfico `lava_por_mapa.png`.

Em sete dos oito mapas, a lava é praticamente zero. Mas num mapa, o oa_dm4, ela
responde por trinta e um por cento das mortes. Trezentas e uma mortes na lava,
contra duzentas e sessenta e cinco do lança-foguete.

Nesse mapa, o maior assassino não é um jogador. É o chão.

---

## Parte 4: a investigação (3:30 a 6:30)

[CENA 10] Trecho do patch em C no editor, com destaque nas linhas do `SV_TraceLog`.

O registro do jogo só diz quem morreu e como. Pra saber o porquê, eu precisava ver
o que acontece nos segundos antes de cada queda. Então eu modifiquei a engine: a
cada cinquenta milissegundos, ela passa a gravar a posição, a velocidade e a vida de
cada bot.

[CENA 11] Texto na tela: "95% foram empurrados?" com um X vermelho por cima.

E o primeiro resultado foi lindo: noventa e cinco por cento dos bots tinham levado
dano logo antes de cair. Caso encerrado: eles eram empurrados por explosões.

Só que não. Eu estava testando a lava no centro do corpo do bot, e os pés tocam a
lava antes. Aquele "dano" era a própria lava queimando. Corrigi pra medir na sola do
pé.

[CENA 12] Duas barras lado a lado: 58% e 39%.

E mesmo corrigido, faltava uma pergunta: comparado com o quê? Num mata-mata, todo
mundo leva tiro o tempo todo. Em um momento qualquer da partida, trinta e nove por
cento dos bots tinham acabado de levar dano. Antes de cair na lava, cinquenta e oito.
Levar tiro aumenta a chance, sim. Mas não explica tudo.

[SUA ANÁLISE] Por que comparar com uma linha de base muda a conclusão. Se tiver um
exemplo do seu trabalho em que isso aconteceu, aqui é o lugar.

[CENA 13] Código de `ai_dmq3.c` com `CHARACTERISTIC_JUMPER` destacado.

Segunda suspeita. No código da IA, cada bot tem uma personalidade, e um dos traços
se chama "jumper": o quanto ele pula pra desviar de tiro. No nível quatro, ele está
no máximo. Faz sentido: um bot pulando a cada segundo, ao lado de um poço de lava.

[CENA 14] Tabela A/B: pulos 4.554 → 1.369, lava 26% → 22%.

Então eu fiz um teste A/B: as mesmas partidas, com o pulo de combate desligado. Os
bots pularam setenta por cento menos. E as mortes na lava caíram... de vinte e seis
pra vinte e dois por cento. Quase nada.

Eu estava errado de novo.

---

## Parte 5: o ponto cego (6:30 a 9:00)

[CENA 15] Mapa visto de cima `lava_entradas.png` e, ao lado, gameplay da passarela.

Então eu parei de chutar e classifiquei cada uma das setecentas e vinte e cinco
quedas pelo jeito que o bot saiu do chão. Um terço foi arremessado por explosão.
Quarenta por cento pularam. E um quarto... simplesmente saiu andando da borda, sem
pular e sem levar tiro nenhum.

E aí apareceu um número que muda tudo: a passarela fica só setenta unidades acima da
lava. É um degrau.

[CENA 16] Código de `be_ai_move.c`, linhas `maxframes = 2; cmdframes = 2;` em destaque.

Esse é o trecho do código que decide se o bot pode dar um passo. Antes de andar, ele
simula o movimento pra ver se vai cair na lava. Ele simula dois quadros de um décimo
de segundo. Ou seja, olha dois décimos de segundo pro futuro.

[CENA 17] Animação: o bot sai da borda; uma linha pontilhada da "simulação" termina no
ar, acima da lava; o bot real continua caindo e entra na lava.

Só que cair setenta unidades, com a gravidade desse jogo, leva uns quarenta e dois
centésimos de segundo. A simulação termina com o bot ainda no ar, acima da lava. Ela
não vê lava nenhuma e diz: pode ir.

O bot olha pro chão por dois décimos de segundo, conclui que está tudo bem e cai.

[CENA 18] Diff da correção: `maxframes = 6`. Depois a tabela: 182 → 97.

Pra provar, eu mudei a simulação pra seis quadros, seis décimos de segundo, e rodei
tudo de novo. As quedas de quem saiu andando da borda caíram quase pela metade: de
cento e oitenta e duas pra noventa e sete.

Achamos o ponto cego.

[CENA 19] Tabela dos pulos: combate 1,1%, rota 12,9%, vão 3,3%.

E os pulos? Eu marquei na engine cada linha de código que manda um bot pular. Os
pulos de combate são muitos, mas quase nunca dão errado: um vírgula um por cento. Já
os pulos que a IA planeja pra descer do andar de cima até a passarela... um em cada
oito erra e termina na lava.

[SUA ANÁLISE] O que você acha que faz o pulo de rota errar. Fica como pergunta aberta
pro próximo vídeo.

---

## Parte 6: conclusão e chamada (9:00 a 10:30)

[CENA 20] Gameplay da passarela em câmera lenta, com três rótulos aparecendo: explosão,
ponto cego, pulo de rota.

Então, por que os bots se jogam na lava? Não é um motivo só. Um terço é jogo
legítimo: foguete empurrando gente de uma passarela estreita sobre a lava, que é
exatamente o que o mapa foi desenhado pra fazer. Mas outra parte é um ponto cego de
dois décimos de segundo, no código de movimento dos bots, que está lá desde o código
original do Quake 3 [CONFERIR].

[SUA ANÁLISE] O que esse bug ensina sobre previsão curta demais em qualquer sistema,
não só em jogo.

[CENA 21] Página do repositório no GitHub.

Todo o código deste vídeo está aberto no GitHub, link na descrição: os scripts que
rodam as partidas, a modificação na engine e as análises. Dá pra repetir o
experimento no seu computador.

[CENA 22] Gameplay de fundo, bots lutando.

E ainda sobrou uma pergunta: por que um em cada oito pulos de rota erra a
passarela? Se você quiser esse vídeo, comenta aqui. E se inscreve, porque eu ainda
tenho muita coisa pra medir dentro desse jogo.

---

## Checklist antes de publicar

- [ ] Conferir os 2 itens `[CONFERIR]`: o ano da liberação do código pela id
      (2005) e se `maxframes = 2` já está no código original do Quake 3 de 1999.
- [ ] Escrever os 4 trechos `[SUA ANÁLISE]`.
- [ ] Narração em plano pago do ElevenLabs (licença comercial).
- [ ] YouTube Studio, Atributos, Uso de IA: marcar conforme a narração usada.
- [ ] Imagens: só OpenArena (conteúdo livre) e as nossas, nada do Quake 3 original.
- [ ] Na descrição: link do repositório e créditos do OpenArena e do ioquake3.

## Imagens já gravadas

| Arquivo | Uso |
|---|---|
| `lava_cam.mp4` (2 min) | cenas 1, 2, 15, 20 |
| `gameplay_openarena.mp4` (45 s) | cenas 4, 22 |
| `causas.png`, `lava_por_mapa.png`, `lava_entradas.png` | cenas 3, 8, 9, 15 |

**Faltam:** animações das cenas 7 e 17, gravação de tela do código (cenas 10, 13, 16,
18), tabelas das cenas 14 e 19, e a página do GitHub (cena 21).
