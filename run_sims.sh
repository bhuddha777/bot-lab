#!/usr/bin/env bash
# Roda partidas de bots do OpenArena sem tela, aceleradas, varias em paralelo.
# Cada partida gera um games.log em runs/<mapa>_<n>/baseoa/.
#
# Uso: ./run_sims.sh <pasta-do-openarena> <ioq3ded> [partidas-por-mapa] [paralelo]
#
# Detalhe importante: timescale sozinho quebra os bots (cada quadro do servidor
# pula tempo demais e eles caem na lava). Por isso sv_fps sobe junto:
# timescale 10 x 20 quadros/s normais = sv_fps 200.
set -euo pipefail

OA="$(realpath "$1")"
DED="$(realpath "$2")"
PER_MAP="${3:-3}"
PARALLEL="${4:-8}"
TIMESCALE=10
SV_FPS=$((20 * TIMESCALE))
MINUTES=10
SKILL=4
MAPS=(oa_dm1 oa_dm2 oa_dm3 oa_dm4 oa_dm5 oa_dm6 oa_dm7 aggressor)
BOTS=(Sarge Grism Major Kyonshi Angelyss Gargoyle)

HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HERE/runs"

run_one() {
  local map="$1" n="$2" port="$3"
  local home="$HERE/runs/${map}_${n}"
  [ -f "$home/baseoa/games.log" ] && grep -q "Exit:" "$home/baseoa/games.log" && return 0
  rm -rf "$home"; mkdir -p "$home/baseoa"
  {
    echo "set g_log games.log"
    echo "set g_logsync 1"
    echo "set bot_minplayers 0"
    echo "set fraglimit 0"
    echo "set timelimit $MINUTES"
    echo "set g_doWarmup 0"
    echo "set nextmap quit"   # terminou a partida, fecha o servidor
    for b in "${BOTS[@]}"; do echo "addbot $b $SKILL"; done
    echo "set timescale $TIMESCALE"
  } > "$home/baseoa/sim.cfg"
  timeout $(( MINUTES * 60 / TIMESCALE + 60 )) "$DED" \
    +set fs_basepath "$OA" +set fs_homepath "$home" +set com_basegame baseoa \
    +set dedicated 1 +set net_port "$port" +set sv_pure 0 \
    +set sv_fps "$SV_FPS" +set com_maxfps 0 \
    +devmap "$map" +exec sim.cfg > "$home/server.log" 2>&1 || true
  echo "ok: $map #$n"
}

port=27960
for map in "${MAPS[@]}"; do
  for n in $(seq 1 "$PER_MAP"); do
    run_one "$map" "$n" "$port" &
    port=$((port + 1))
    while [ "$(jobs -rp | wc -l)" -ge "$PARALLEL" ]; do wait -n; done
  done
done
wait
echo "Pronto. Rode: python3 analyze.py runs"
