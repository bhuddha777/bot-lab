# bot-lab: experimentos com bots no Quake 3 / OpenArena

Coloque centenas de bots pra lutar, sem tela e em velocidade acelerada, e descubra
com dados o que acontece de verdade dentro do jogo.

Usa o [ioquake3](https://github.com/ioquake/ioq3) (a engine do Quake 3, código
aberto, GPL) e o [OpenArena](http://openarena.ws) (jogo livre feito sobre ela).

## Resultado do primeiro experimento

24 partidas, 8 mapas, 6 bots no nível 4, 10 minutos cada: **5.790 mortes**.

- O lança-foguete responde por **30%** de todas as mortes.
- No mapa `oa_dm4`, **31% das mortes são na lava** (301 de 982): a lava mata mais
  que qualquer arma, inclusive o lança-foguete (265). Nos outros 7 mapas a lava
  fica perto de 0%.

![causas](causas.png)

## Como rodar (Linux)

```bash
# 1. engine
git clone --depth 1 https://github.com/ioquake/ioq3.git
sudo apt install cmake build-essential libsdl2-dev
cmake -S ioq3 -B ioq3/build -DCMAKE_BUILD_TYPE=Release && cmake --build ioq3/build -j

# 2. jogo (dados livres do OpenArena, ~400 MB)
curl -L -o oa.zip https://downloads.sourceforge.net/project/oarena/openarena-0.8.8.zip
unzip oa.zip

# 3. experimento: 3 partidas por mapa, 8 servidores ao mesmo tempo
./run_sims.sh openarena-0.8.8 ioq3/build/Release/ioq3ded 3 8
pip install matplotlib
python3 analyze.py runs
```

## A pegadinha da aceleração

`timescale 10` sozinho **quebra os bots**: o servidor continua rodando 20 quadros por
segundo, então cada quadro pula 0,5 s de jogo e os bots não conseguem desviar de
nada. Num teste com `timescale 20`, 95% das mortes foram na lava. A correção é
subir `sv_fps` na mesma proporção (`20 x timescale`). Com isso, a proporção de
mortes bate com a de uma partida em velocidade normal.

## Investigação: por que a lava?

Veja [INVESTIGACAO_LAVA.md](INVESTIGACAO_LAVA.md): engine instrumentada, rastros de
725 mortes na lava, duas hipóteses testadas com A/B e o bug encontrado no código da IA.

![entradas](lava_entradas.png)

## Arquivos

- `run_sims.sh` roda as partidas e grava um `games.log` por partida
- `analyze.py` lê os logs, imprime as estatísticas e desenha os gráficos
- `lava_why.py` analisa os rastros gravados pela engine instrumentada
- `lava_falls.py` classifica cada queda: explosão, pulo ou saiu andando
- `lava_jumps.py` descobre qual linha da IA mandou o bot pular
- `engine/ioq3-botlab.patch` patch no ioquake3: rastros (`+set sv_tracelog`), log de pulos e a correção da previsão de queda

Licença: MIT.
