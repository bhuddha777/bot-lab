"""Classifica cada queda na lava pelo jeito que o bot saiu do chao.

Uso: python3 lava_falls.py trace trace_fix
  explosao arremessou: levou dano com mudanca brusca de velocidade (> 150 u/s)
  pulou: saiu do chao subindo (vz > 150) sem explosao
  saiu andando da borda: nem pulo nem explosao
"""
import collections, glob, sys
import lava_why as L
def run(pasta):
  c=collections.Counter(); zs=collections.Counter(); ex=[]
  for arq in sorted(glob.glob(pasta+"/m*/trace.txt")):
    for cl,s in L.carrega(arq).items():
      for i in range(1,len(s)):
        if not(s[i-1]["hp"]>0 and s[i]["hp"]<=0 and any(a["lava"] for a in s[max(0,i-4):i+1])): continue
        e=i
        while e>0 and s[e-1]["lava"] and s[e-1]["hp"]>0: e-=1
        d=e-1
        while d>0 and not s[d]["chao"]: d-=1
        if e-d>60: c["?"]+=1; continue
        voo=s[d:e+1]
        hit=[k for k in range(max(1,d-1),e) if s[k]["hp"]<s[k-1]["hp"]]
        dv=max((((b["vx"]-a["vx"])**2+(b["vy"]-a["vy"])**2+(b["vz"]-a["vz"])**2)**.5) for a,b in zip(s[d-1:e],s[d:e+1]))
        kb=[k for k in hit if (((s[k]["vx"]-s[k-1]["vx"])**2+(s[k]["vy"]-s[k-1]["vy"])**2+(s[k]["vz"]-s[k-1]["vz"])**2)**.5)>150]
        vz0=s[d+1]["vz"] if d+1<len(s) else 0
        if kb: t="explosao arremessou"
        elif vz0>150: t="pulou"
        else: t="saiu andando da borda"
        c[t]+=1; zs[(t, s[d]["z"]-s[e]["z"]>100)]+=1
        if t=="saiu andando da borda" and len(ex)<6: ex.append((arq.split('/')[-2],s[d]["t"],s[d]["name"] if "name" in s[d] else cl, s[d]["x"],s[d]["y"],s[d]["z"],s[e]["z"]))
  n=sum(v for k,v in c.items() if k!="?")
  print(pasta, n)
  for k,v in c.most_common(): print(f"   {k:24}{v:5} {v/n:5.0%}")
  return ex
if __name__ == "__main__":
    for p in sys.argv[1:]: run(p)
