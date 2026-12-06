# -*- coding: utf-8 -*-
"""검증 전용 — 라벨 쏟음 여러 벌을 자리마다 견준다. 분모를 사다리로 찍는다."""
import io, sys

def load(p):
    docs, lab, broken, loaded = [], {}, [], ""
    for line in io.open(p, encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if f[0] == "# loaded":
            loaded = f[1]
        elif f[0] == "DOC":
            docs.append(f[1])
        elif f[0] == "L":
            lab[(f[1], f[2])] = (f[3], f[4], f[5], f[6])
        elif f[0] == "BROKEN":
            broken.append(f[1])
    return docs, lab, broken, loaded

names, data = [], {}
for arg in sys.argv[1:]:
    n, p = arg.split("=", 1)
    names.append(n); data[n] = load(p)

shared = [d for d in data[names[0]][0] if all(d in set(data[n][0]) for n in names)]
ss = set(shared)
keys = set()
for n in names:
    keys |= {k for k in data[n][1] if k[0] in ss}
diff, missing = [], []
for k in sorted(keys):
    got = [data[n][1].get(k) for n in names]
    if any(g is None for g in got):
        missing.append((k, got)); continue
    if len({g[0] for g in got}) > 1:
        diff.append((k, got))
print("적재: " + " · ".join("%s=%s" % (n, data[n][3]) for n in names))
print("견준 문서 %d · 터진 %s"
      % (len(shared), sorted(set().union(*[set(data[n][2]) for n in names]))))
print("라벨 붙은 자리 %d" % len(keys))
print("갈린 자리 %d · 갈린 문서 %d" % (len(diff), len({k[0] for k, _ in diff})))
print("한쪽에만 라벨 %d" % len(missing))
pref = "00_test/"
print("앞머리 %s 견준 %d · 갈린 문서 %d"
      % (pref, len([d for d in shared if d.startswith(pref)]),
         len({k[0] for k, _ in diff if k[0].startswith(pref)})))
print()
for k, got in diff:
    bm = ",".join(x for x in got[0][3].split(",") if x.startswith("_Toc"))
    print("%-44s %-12s numId=%-3s ilvl=%s  %s  _Toc=%s"
          % (k[0].split("/")[-1][:44], k[1], got[0][1], got[0][2],
             " ".join("%s=%r" % (n, data[n][1][k][0]) for n in names), bm))
