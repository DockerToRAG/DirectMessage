# -*- coding: utf-8 -*-
"""Q-79 · `TX-1` 이 445줄 **안인가 밖인가** — 수로 가른다.

`QUEUE.md` 와 `HANDOFF.md` 가 ② 의 막힘을 "H0_gold 393줄 · D87_gold 52줄 ·
TX-1 역전 12묶음 = 445줄 · 33문서" 로 적었다. 셋을 더해 445 가 되는 것처럼
읽히지만 **393 + 52 가 이미 445** 다. 그러면 `TX-1` 은 445 **안**에 있는가
**밖**에 있는가.

`TX-1` 은 `F-32` — **글상자 묶음의 순서**다 (`DEFECTS.md` §7-7 — 전에는
`7-6` 이 둘이었다). 판정표의 줄은 `body[N]` 블록이므로, `TX-1` 의 묶음이
가리키는 **앵커 문단 블록**이 판정표의 `판정 필요` 줄에 있는가를 묻는다.

**제품을 import 하지 않는다** — 이미 커밋된 측정 결과(`TXBX_order.jsonl`)와
판정표(`*.tsv`)만 읽는다.

판정표의 두 꼴에서 묶음을 세 갈래로 가른다.

| 갈래 | 뜻 |
|---|---|
| **445 안** | 그 `(문서, 블록)` 이 `판정 필요` 줄이다 |
| **445 밖 — 문서가 판정표에 없다** | 표본에 뽑히지 않은 문서다 |
| **445 밖 — 줄이 `판정 필요` 가 아니다** | 문서는 있으나 그 블록이 아니다 (`기본값`·`참고`·판정표에 줄이 없다) |

## §6.6 — 이 도구는 **출력 횟수를 세지 않는다**

묻는 것은 **자리**(묶음의 앵커 블록이 판정표의 어느 줄인가)이고 글자가
몇 번 나갔는가(0번 손실 · 1번 · 2번 이상 중복)를 세지 않는다. 그러므로 이
수를 손실·중복의 근거로 쓸 수 없다.

    python3 -I 05_external/tools/q79_tx1.py

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import collections
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(ROOT, "05_external", "results")


def tables():
    """`판정표 → (원문 이름, {블록ID: 판정필요})`."""
    out = []
    for band in ("H0_gold", "D87_gold"):
        for path in sorted(glob.glob(os.path.join(RES, band, "*.tsv"))):
            with io.open(path, encoding="utf-8") as handle:
                lines = [x.rstrip("\n") for x in handle]
            src = ""
            for one in lines:
                if one.startswith("# ") and ".docx" in one:
                    src = one[2:].strip()
                    break
            data = [x for x in lines if not x.startswith("#")]
            head = data[0].split("\t")
            bi = head.index("블록ID")
            ni = head.index("판정필요")
            flags = {}
            for one in data[1:]:
                cell = one.split("\t")
                flags[cell[bi].strip()] = (cell[ni].strip()
                                           if ni < len(cell) else "")
            out.append((band, os.path.basename(src), flags))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="q79_tx1")
    ap.parse_args(argv)

    rows = [json.loads(x) for x
            in io.open(os.path.join(RES, "TXBX_order.jsonl"),
                       encoding="utf-8") if x.strip()]
    groups = sum(len(r["groups"]) for r in rows)
    docs_with = sum(1 for r in rows if r["groups"])
    flipped = [(r["src"], g["block"]) for r in rows for g in r["groups"]
               if g.get("flipped")]
    worded = [(r["src"], g["block"]) for r in rows for g in r["groups"]
              if g.get("flipped_worded")]

    byname = collections.defaultdict(list)
    for band, name, flags in tables():
        byname[name].append((band, flags))

    verdict = collections.Counter()
    detail = []
    for name, block in worded:
        key = "body[%d]" % block
        seats = byname.get(name)
        if not seats:
            verdict["445 밖 — 문서가 판정표에 없다"] += 1
            detail.append((name, key, "문서가 판정표에 없다", "-"))
            continue
        flag = ""
        band = ""
        for one_band, flags in seats:
            if key in flags:
                flag = flags[key]
                band = one_band
        if flag == "판정 필요":
            verdict["445 안"] += 1
            detail.append((name, key, "445 안", band))
        else:
            verdict["445 밖 — 줄이 `판정 필요` 가 아니다"] += 1
            detail.append((name, key, "줄이 `판정 필요` 가 아니다",
                           flag or "판정표에 줄이 없다"))

    out = []
    add = out.append
    add("# Q-79 · `TX-1` 은 445줄 안인가 밖인가")
    add("")
    add("근거 파일 — `05_external/results/TXBX_order.jsonl` ·"
        " `H0_gold/*.tsv` · `D87_gold/*.tsv`")
    add("")
    add("| | 값 |")
    add("|---|---:|")
    add("| `TXBX_order.jsonl` 의 문서 | %d |" % len(rows))
    add("| 상자 2개 이상인 묶음 | %d |" % groups)
    add("| 묶음이 있는 문서 | %d |" % docs_with)
    add("| XML 차례 ≠ `(y, x)` 차례인 묶음 (`flipped`) | %d |" % len(flipped))
    add("| **글자 있는 상자만 봐도 역전인 묶음** (`flipped_worded`) | **%d** |"
        % len(worded))
    add("| 그 묶음이 든 문서 | %d |" % len({n for n, _b in worded}))
    add("")
    add("## 445 안인가 밖인가")
    add("")
    add("| 갈래 | 묶음 |")
    add("|---|---:|")
    for name in ("445 안", "445 밖 — 문서가 판정표에 없다",
                 "445 밖 — 줄이 `판정 필요` 가 아니다"):
        add("| %s | %d |" % (name, verdict[name]))
    add("| **합** | %d |" % sum(verdict.values()))
    add("")
    add("## 묶음마다")
    add("")
    add("| 문서 | 블록 | 갈래 | 판정표 / 표시 |")
    add("|---|---|---|---|")
    for name, key, kind, extra in detail:
        add("| `%s` | `%s` | %s | %s |" % (name[:48], key, kind, extra))
    add("")
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
