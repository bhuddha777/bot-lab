# Torneio de bots: resultados

Engine original (ioq3ded sem os patches do vídeo 01), OpenArena 0.8.8, bots no nível 4,
mata-mata com 2 bots, 5 min, timescale 10 com sv_fps 200, mapas oa_dm1, oa_dm3, oa_dm5.

## 1. Primeira rodada: 828 duelos (cada par uma vez)
- Quem entrou primeiro (cliente 0) venceu 624 de 828 = **75%**.
- O ranking acompanhava a ordem da lista no script (correlação +0,88): inválido.

## 2. Gêmeos (mesmo `aifile`: Major e Sorceress usam bots/major_c.c), 80 duelos no oa_dm3 (`teste_ordem.sh`)
| quem entrou primeiro | venceu | perdeu |
|---|---|---|
| Major | 24 | 16 |
| Sorceress | 28 | 12 |
Quem entrou primeiro: 52 de 80 = **65%**.

## 3. Causa
- Itens importantes (armas, mega vida, armadura) divididos ~50/50 entre cliente 0 e 1: não é o ponto de nascimento.
- Abates do cliente 0 por arma (1.656 duelos, `grafico_armas.py`): raio 65%, metralhadora, railgun e escopeta 61%,
  plasma 59%, lança-foguete 56%, lança-granada 52%. A vantagem é maior no acerto instantâneo.
- `code/game/ai_main.c`, `BotAIStartFrame`: laço `for (i = 0; i < MAX_CLIENTS; i++)` executa
  `trap_BotUserCommand` -> `SV_ClientThink` na hora, em ordem de cliente.
- Prova: engine com vagas invertidas (`engine/ioq3-botslots-reverse.patch`, `+set sv_botSlotsReverse 1`).
  Quem entra primeiro ganha a vaga 7 e passa a vencer 33 de 80 = **41%**. A vantagem é do número menor.

## 4. Torneio justo: 1.656 duelos (cada par nas duas ordens)
- Cliente 0 venceu 1.188 de 1.656 = **72%**.
- Top 10 entre 57% e 59% (margem de erro ±8% com 138 duelos por bot): empate técnico.
- Fundo: Ayumi 33%, Penguin 36%, Grunt 36%, Jenna 37%, Sarge 38%, S_Marine 38%.
- 6 piores na vaga 0 contra os 10 melhores: vencem 88 de 180 = **49%**. 10 melhores na vaga 0: 165 de 180 = 92%.
- Mira: todos os 24 arquivos têm AIM_ACCURACY e AIM_SKILL = 1,0 no nível 4. Nenhum traço de
  personalidade explica bem o resultado (|r| <= 0,25).
