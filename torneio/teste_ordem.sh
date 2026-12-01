#!/usr/bin/env bash
# Teste com gêmeos (mesmo cérebro: bots/major_c.c): quem entra primeiro vence?
# Uso: ./teste_ordem.sh <pasta-do-openarena> <ioq3ded> [duelos-por-ordem] [paralelo] [mapa]
# Variaveis: SAIDA=pasta (padrao: ordem)  EXTRA="+set sv_botSlotsReverse 1" (engine com patch)
set -euo pipefail
OA="$(realpath "$1")"; DED="$(realpath "$2")"
N="${3:-40}"; PARALLEL="${4:-16}"; MAPA="${5:-oa_dm3}"
HERE="$(cd "$(dirname "$0")" && pwd)"; SAIDA="${SAIDA:-ordem}"; mkdir -p "$HERE/$SAIDA"

duelo() {
  local primeiro="$1" segundo="$2" n="$3" port="$4"
  local home="$HERE/$SAIDA/${MAPA}__${primeiro}__${segundo}__$n"
  [ -f "$home/baseoa/games.log" ] && grep -q "Exit:" "$home/baseoa/games.log" && return 0
  rm -rf "$home"; mkdir -p "$home/baseoa"
  printf 'set g_log games.log\nset g_logsync 1\nset bot_minplayers 0\nset fraglimit 0\nset timelimit 5\nset g_doWarmup 0\nset nextmap quit\naddbot %s 4\naddbot %s 4\nset timescale 10\n' \
    "$primeiro" "$segundo" > "$home/baseoa/d.cfg"
  timeout 90 "$DED" +set fs_basepath "$OA" +set fs_homepath "$home" +set com_basegame baseoa \
    +set dedicated 1 +set net_port "$port" +set sv_pure 0 +set g_gametype 0 \
    +set sv_fps 200 +set com_maxfps 0 ${EXTRA:-} +devmap "$MAPA" +exec d.cfg > /dev/null 2>&1 || true
}

k=0
for n in $(seq 1 "$N"); do
  for par in "Major Sorceress" "Sorceress Major"; do
    duelo $par "$n" $((28400 + k % 200)) &
    k=$((k + 1))
    while [ "$(jobs -rp | wc -l)" -ge "$PARALLEL" ]; do wait -n; done
  done
done
wait
python3 - "$HERE/$SAIDA" <<'EOF'
import pathlib, re, sys, collections
r = collections.Counter(); vaga = collections.Counter()
for d in pathlib.Path(sys.argv[1]).iterdir():
    _, a, b, _ = d.name.split("__")
    L = (d / "baseoa/games.log").read_text(errors="ignore").splitlines()
    i = next(i for i, l in enumerate(L) if "Exit:" in l)
    p = {m.group(2): int(m.group(1)) for l in L[i + 1:i + 3]
         if (m := re.search(r"score: (-?\d+)\s+ping: \d+\s+client: \d+ (\S+)", l))}
    cl = {m.group(2): m.group(1) for l in L if (m := re.search(r"ClientUserinfoChanged: (\d+) n\\([^\\]+)", l))}
    vaga[cl.get(a, "?")] += 1
    r[(a, "primeiro venceu" if p[a] > p[b] else "segundo venceu" if p[b] > p[a] else "empate")] += 1
print("vaga (numero do cliente) de quem entrou primeiro:", dict(vaga))
for k, v in sorted(r.items()):
    print(f"{k[0]:10} entrou primeiro: {k[1]:16} {v}")
EOF
