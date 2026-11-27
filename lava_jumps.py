"""Qual linha do codigo da IA mandou o bot pular para dentro da lava?

Precisa da engine com o patch engine/ioq3-botlab.patch: cada pulo do botlib
imprime "JUMPLOG <origem> <cliente> <tempo_ms> x y z" no server.log.
Uso: python3 lava_jumps.py trace_fix
"""
import bisect
import collections
import glob
import sys

import lava_why as L


def main(pasta):
    origem = collections.Counter()
    total = collections.Counter()
    for m in sorted(glob.glob(pasta + "/m*")):
        pulos = collections.defaultdict(list)
        for ln in open(m + "/server.log", errors="ignore"):
            if ln.startswith("JUMPLOG"):
                _, tag, cl, t, *_ = ln.split()
                pulos[int(cl)].append((float(t), tag))
                total[tag] += 1
        for cl, s in L.carrega(m + "/trace.txt").items():
            tempos = [p[0] for p in pulos[cl]]
            for i in range(1, len(s)):
                if not (s[i - 1]["hp"] > 0 and s[i]["hp"] <= 0
                        and any(a["lava"] for a in s[max(0, i - 4):i + 1])):
                    continue
                e = i
                while e > 0 and s[e - 1]["lava"] and s[e - 1]["hp"] > 0:
                    e -= 1
                d = e - 1
                while d > 0 and not s[d]["chao"]:
                    d -= 1
                if e - d > 60 or d + 1 >= len(s) or s[d + 1]["vz"] <= 150:
                    continue  # nao foi pulo
                if any(s[k]["hp"] < s[k - 1]["hp"] for k in range(max(1, d - 1), e)):
                    continue  # levou dano no caminho: conta como explosao/tiro
                k = bisect.bisect_right(tempos, s[d + 1]["t"]) - 1
                ok = k >= 0 and s[d + 1]["t"] - tempos[k] <= 150
                origem[pulos[cl][k][1] if ok else "sem log"] += 1
    n = sum(origem.values())
    print(f"pulos para a lava sem levar dano: {n}")
    for tag, v in origem.most_common():
        taxa = f"  {v / total[tag]:.1%} desses pulos acabam na lava" if total[tag] else ""
        print(f"  {tag:14}{v:4} {v / n:5.0%}{taxa}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "trace_fix")
