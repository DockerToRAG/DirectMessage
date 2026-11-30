# -*- coding: utf-8 -*-
"""판정이 필요한 줄을 **의견이 갈리는 순서로** 모은다.

`H0_gold/*.tsv` 가 "판정 필요" 라고만 적어 둔 것을, 여섯 라벨이 **각각
무엇이라 하는지** 까지 펼쳐 한 파일로 낸다.

    현행 · 선언 · 곱가 · 곱나 · 합가 · 합나

판정자가 빨리 지나갈 수 있게 **갈림 수**(서로 다른 답의 가짓수)로 내림
정렬한다. 여섯이 모두 같은 줄은 대개 "제목이 맞다" 이므로 맨 뒤로 간다.

    python3 05_external/tools/h0_needed.py [--dir 05_external/results/H0_gold]
"""

from __future__ import annotations

import argparse
import collections
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

import h2_recur as H2                                       # noqa: E402

# 열 이름과 `plan` 의 키. **글자로 적는다**
VIEW = (("현행", "now"), ("선언", "decl"), ("곱가", "keep_and"),
        ("곱나", "free_and"), ("합가", "keep_or"), ("합나", "free_or"))


def read_tsv(path):
    """`(원본 경로, 판정 필요 줄)`."""
    src, rows = "", []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if line.startswith("# ") and not src:
                src = line[2:]
            if line.startswith("#") or line.startswith("블록ID"):
                continue
            bits = line.split("\t")
            if len(bits) >= 8 and bits[7] == "판정 필요":
                rows.append(bits)
    return src, rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="h0_needed")
    ap.add_argument("--dir", default="05_external/results/H0_gold")
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)

    bag = []
    for path in sorted(glob.glob(os.path.join(args.dir, "*.tsv"))):
        name = os.path.basename(path)[:-4]
        group, kind, stem = name.split("__", 2)
        src, rows = read_tsv(path)
        if not rows:
            continue
        try:
            got = H2.measure(src)
        except Exception:                                   # noqa: BLE001
            got = None
        for bits in rows:
            block = bits[0]
            says = []
            for _, key in VIEW:
                if got is None:
                    says.append("?")
                    continue
                level = got["plan"][key].get(block)
                says.append("h%d" % level if level else "·")
            split = len(set(says))
            bag.append((split, group, kind, stem, src, block, bits, says))

    bag.sort(key=lambda r: (-r[0], r[1], r[2], r[3], r[5]))
    out = ["# 판정이 필요한 줄 — **갈림이 큰 것부터**", "",
           "여섯 라벨이 각각 무엇이라 하는지 펼쳤다. `·` 는 **제목이 "
           "아니다** 라는 뜻이다.", "",
           "| 열 | 뜻 |", "|---|---|",
           "| 현행 | 지금 제품이 내는 것 |",
           "| 선언 | 문서의 선언만 따른 것 |",
           "| 곱가·곱나 | H-2 논리곱 (가) 선언 존중 / (나) 선언 무시 |",
           "| 합가·합나 | H-2 **논리합** (가) / (나) |", "",
           "`갈림` 은 서로 다른 답의 가짓수다. **1 이면 여섯이 모두 "
           "같다** — 대개 제목이 맞다.", "",
           "정답 칸에 적는다 — `0` 본문 · `1~n` 상대 수준 · `?` 판정 불가.",
           "", "전수 **%d줄**" % len(bag), "",
           "| 갈림 | 집단 | 분류 | 문서 | 블록 | " +
           " | ".join(name for name, _ in VIEW) +
           " | σ2 | 글자 | 정답 |",
           "|---:|---|---|---|---|" + "---|" * len(VIEW) + "---|---|---|"]
    for split, group, kind, stem, _, block, bits, says in bag:
        text = (bits[1].replace("|", "\\|")[:52] or "(빈 글자)")
        out.append("| %d | %s | %s | `%s` | `%s` | %s | %s | %s |  |"
                   % (split, group, kind, stem[:22], block,
                      " | ".join(says), bits[4], text))
    out.append("")
    count = collections.Counter(r[0] for r in bag)
    out.append("갈림별 — " + " · ".join("%d갈래 %d줄" % (k, count[k])
                                        for k in sorted(count, reverse=True)))
    out.append("")
    where = args.out or os.path.join(args.dir, "NEEDED.md")
    with open(where, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(out) + "\n")
    print("판정 필요 %d줄 → %s" % (len(bag), where))
    for key in sorted(count, reverse=True):
        print("   갈림 %d갈래 — %d줄" % (key, count[key]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
