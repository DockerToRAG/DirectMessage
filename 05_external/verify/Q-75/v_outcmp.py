# -*- coding: utf-8 -*-
"""검증 전용 — 두 벌의 `.md` 를 견준다. §6.6 세 갈래를 **같은 표에** 찍는다.

| 갈래 | 뜻 |
|---|---|
| **줄어든 (0번 · 손실)** | 앞에 있고 뒤에 없다 |
| 그대로 (1번) | 양쪽에 같은 횟수 |
| **늘어난 (2번 이상 · 추가)** | 뒤에만 있다 |

한 갈래가 0 이어도 **칸을 비우지 않는다.** 줄은 바뀐 줄 · **더해진 줄** ·
**지워진 줄**을 따로 센다. 마크업을 뺀 글자도 같은 표에 찍고, 줄어든 글자를
**줄 단위로** 나열한다.
"""
import argparse, collections, difflib, io, os, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("--before", required=True)
ap.add_argument("--after", required=True)
ap.add_argument("--subset", default="")
ap.add_argument("--prefix", default="00_test/")
a = ap.parse_args()


def man(where):
    rows, broken = {}, []
    for line in io.open(where + "/manifest.tsv", encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if f[0] == "BROKEN":
            broken.append(f[1])
        else:
            rows[f[0]] = f[1]
    return rows, broken


MARK = re.compile(r"[#*_`>|\[\]()!\-\s]")


def strip_markup(t):
    return MARK.sub("", t)


A, bA = man(a.before)
B, bB = man(a.after)
shared = [k for k in sorted(A) if k in B and A[k] == B[k]]
subset = set()
if a.subset:
    subset = {l.strip() for l in io.open(a.subset, encoding="utf-8") if l.strip()}

changed = []
for k in shared:
    x = io.open(a.before + "/md/%s.md" % k, encoding="utf-8", newline="").read()
    y = io.open(a.after + "/md/%s.md" % k, encoding="utf-8", newline="").read()
    if x != y:
        changed.append((k, A[k], x, y))

print("## 사다리 — 분모를 줄이지 않는다")
print("| 칸 | 수 |")
print("|---|---:|")
print("| 목록 줄 | %d |" % (len(A) + len(bA)))
print("| 변환이 터진 문서 | %d (%s) |" % (len(bA), bA))
print("| 견준 문서 | %d |" % len(shared))
print("| **출력이 바뀐 문서** | **%d** |" % len(changed))
if subset:
    inside = [k for k in shared if A[k] in subset]
    hit = [k for k, r, _, _ in changed if r in subset]
    print("| 부분집합(목록 %d줄) 견준 %d · 바뀐 %d | **%d / %d** |"
          % (len(subset), len(inside), len(hit), len(hit), len(inside)))
pre = [k for k in shared if A[k].startswith(a.prefix)]
hitp = [k for k, r, _, _ in changed if r.startswith(a.prefix)]
print("| 앞머리 `%s` 견준 %d · 바뀐 %d | **%d / %d** |"
      % (a.prefix, len(pre), len(hitp), len(hitp), len(pre)))
print()
print("## 바뀐 문서마다 — §6.6 세 갈래를 **같은 표에**")
print("| 문서 | 줄어든 글자(0번·손실) | 그대로(1번) | 늘어난 글자(2번↑·추가) "
      "| 길이 차 | 바뀐 줄 | 더해진 줄 | 지워진 줄 | 마크업 뺀 줄어든 | "
      "마크업 뺀 그대로 | 마크업 뺀 늘어난 |")
print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for k, rel, x, y in changed:
    cx, cy = collections.Counter(x), collections.Counter(y)
    gone, same, more = sum((cx - cy).values()), sum((cx & cy).values()), sum((cy - cx).values())
    sx, sy = collections.Counter(strip_markup(x)), collections.Counter(strip_markup(y))
    g2, s2, m2 = sum((sx - sy).values()), sum((sx & sy).values()), sum((sy - sx).values())
    la, lb = x.split("\n"), y.split("\n")
    rep = add = rem = 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        if tag == "replace":
            rep += max(i2 - i1, j2 - j1)
        elif tag == "insert":
            add += j2 - j1
        elif tag == "delete":
            rem += i2 - i1
    print("| `%s` | **%d** | %d | **%d** | %+d | %d | **%d** | **%d** | **%d** | %d | **%d** |"
          % (rel, gone, same, more, len(y) - len(x), rep, add, rem, g2, s2, m2))
print()
print("## 바뀐 줄 전부 — **줄어든 쪽을 따로 나열한다**")
for k, rel, x, y in changed:
    print()
    print("### `%s`" % rel)
    la, lb = x.split("\n"), y.split("\n")
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        for one in la[i1:i2]:
            print("-%s" % one)
        for one in lb[j1:j2]:
            print("+%s" % one)
    print()
    print("**마크업을 뺀 글자 — 줄 단위로 줄어든 것**")
    cb = collections.Counter(strip_markup(x))
    ca = collections.Counter(strip_markup(y))
    lost = cb - ca
    gain = ca - cb
    print("  줄어든 글자 다중집합: %s" % dict(lost))
    print("  늘어난 글자 다중집합: %s" % dict(gain))
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        for oi in range(i1, i2):
            before = strip_markup(la[oi])
            after = strip_markup(lb[j1 + (oi - i1)]) if j1 + (oi - i1) < j2 else ""
            d = collections.Counter(before) - collections.Counter(after)
            print("    줄 %d: 줄어든 글자 %s | 앞=%r 뒤=%r"
                  % (oi + 1, dict(d) or "{없다}", la[oi],
                     lb[j1 + (oi - i1)] if j1 + (oi - i1) < j2 else "(없다)"))
