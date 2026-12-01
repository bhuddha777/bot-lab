#!/usr/bin/env bash
# Torneio todos-contra-todos de bots do OpenArena: cada par duela 1x1
# (mata-mata com só 2 bots; o modo torneio, g_gametype 1, reinicia a partida sozinho)
# em cada mapa, 5 minutos de jogo, sem tela, acelerado 10x.
#
# Uso: ./run_torneio.sh <pasta-do-openarena> <ioq3ded> [paralelo]
set -euo pipefail

OA="$(realpath "$1")"
DED="$(realpath "$2")"
PARALLEL="${3:-10}"
TIMESCALE=10
SV_FPS=$((20 * TIMESCALE))   # mantém cada quadro do servidor em 50 ms de jogo (ver vídeo 01)
MINUTES=5
SKILL=4
MAPS=(oa_dm1 oa_dm3 oa_dm5)   # mapas sem lava nem abismo (ver vídeo 01)
BOTS=(Gargoyle Grism Kyonshi Major Merman Sergei Penguin Angelyss Assassin Dark Tanisha
      Rai Liz Ayumi Jenna Nekoyss Arachna Beret Tony Skelebot Sarge Grunt S_Marine Sorceress)

HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HERE/duelos"

duelo() {
  local map="$1" a="$2" b="$3" port="$4"
  local home="$HERE/duelos/${map}__${a}__${b}"
  [ -f "$home/baseoa/games.log" ] && grep -q "Exit:" "$home/baseoa/games.log" && return 0
  rm -rf "$home"; mkdir -p "$home/baseoa"
  cat > "$home/baseoa/duelo.cfg" <<EOF
set g_log games.log
set g_logsync 1
set bot_minplayers 0
set fraglimit 0
set timelimit $MINUTES
set g_doWarmup 0
set nextmap quit
addbot $a $SKILL
addbot $b $SKILL
set timescale $TIMESCALE
EOF
  timeout $(( MINUTES * 60 / TIMESCALE + 60 )) "$DED" \
    +set fs_basepath "$OA" +set fs_homepath "$home" +set com_basegame baseoa \
    +set dedicated 1 +set net_port "$port" +set sv_pure 0 +set g_gametype 0 \
    +set sv_fps "$SV_FPS" +set com_maxfps 0 \
    +devmap "$map" +exec duelo.cfg > "$home/server.log" 2>&1 || true
  rm -f "$home/server.log"
}

port=27960; n=0
for map in "${MAPS[@]}"; do
  for ((i = 0; i < ${#BOTS[@]}; i++)); do
    for ((j = 0; j < ${#BOTS[@]}; j++)); do
      [ "$i" -eq "$j" ] && continue
      # cada par joga duas vezes, uma com cada bot entrando primeiro (cliente 0):
      # quem tem o número de cliente menor vence ~65% (ver teste_ordem.sh)
      duelo "$map" "${BOTS[$i]}" "${BOTS[$j]}" $((port + n % 200)) &
      n=$((n + 1))
      while [ "$(jobs -rp | wc -l)" -ge "$PARALLEL" ]; do wait -n; done
    done
  done
done
wait
echo "Pronto: $n duelos. Rode: python3 analisar_torneio.py duelos"
