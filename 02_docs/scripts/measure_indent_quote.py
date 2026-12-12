# -*- coding: utf-8 -*-
"""인용 블록 측정 — **들여쓰기가 인용의 근거가 되는가.**

해석은 `02_docs/13_indent_quote.md`. 제품 코드가 아니므로 `03_src` 에 두지
않고, 게이트가 아니므로 `04_check` 에도 두지 않는다.

    PYTHONPATH=03_src python3 -I 02_docs/scripts/measure_indent_quote.py

## 재는 것

본문 문단의 **왼쪽 들여쓰기 최빈값**을 구하고, 그보다 큰 문단을 센다. 목록과
제목과 표 셀은 뺀다 — 목록은 `numPr` 이 들여쓰기를 만들고, 제목은 자기 서식이
있고, 셀은 표 구조가 자리를 정한다.

`leftChars` 가 `left` 를 **덮는다** (ECMA-376). `leftChars=0` 은 "들여쓰기
없음" 이라는 선언이므로 0 으로 읽는다 — 이 구별을 놓치면 들여쓰기를 명시적으로
지운 문단이 들여쓴 것으로 집계된다.
"""

from __future__ import annotations

import collections
import glob
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, parse                            # noqa: E402
from word2md.dla import pipeline                           # noqa: E402

_MARK = re.compile(r"\*{1,3}|`|~~")


def _flat(text: str) -> str:
    """비교용 정규형. **Emitter 와 같은 문자 표**를 쓴다.

    안 쓰면 둥근 따옴표가 보존 실패로 보인다 — I8 에서 겪은 것과 같다.
    """
    out = unicodedata.normalize("NFC", text)
    for old, new in emit.NORMALIZE.items():
        out = out.replace(old, new)
    return "".join(_MARK.sub("", out).split())


def _indent(para) -> int:
    """왼쪽 들여쓰기. `leftChars`(1/100 자) 가 `left`(twip) 를 덮는다."""
    prop = para.props.get("pPr/ind")
    if prop is None:
        return 0
    chars = prop.get("leftChars")
    if chars:
        try:
            return int(int(chars) * 2.4)      # 1 자 ≈ 240 twip
        except ValueError:
            return 0
    left = prop.get("left")
    try:
        return int(left)
    except (TypeError, ValueError):
        return 0


def _quotes(path: str):
    """정답지의 인용 줄."""
    if not os.path.exists(path):
        return []
    out = []
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if line.lstrip().startswith("> "):
                out.append((number, _flat(line.lstrip()[2:])))
    return out


def main() -> int:
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    docs = sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))

    hit = short = extra = 0
    for src in docs:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(src))[:-len(".docx")]
        doc = parse.parse(src)
        out = pipeline.run(doc)
        source = {}
        for site in __import__("word2md.dla.walk",
                               fromlist=["x"]).paragraphs(doc):
            source[site.path] = site.para

        declared = []
        plain = []
        for node in out.refined:
            if node.container != "body":
                continue
            if node.tag in ("list_item", "heading", "artifact", "table"):
                continue
            para = source.get(node.path)
            if para is None or not node.text.strip():
                continue
            if para.style.key == "quote":
                declared.append((node.path, node.text.strip()))
            plain.append((node.path, _indent(para), node.text.strip()))
        if not plain:
            continue

        counts = collections.Counter(x[1] for x in plain)
        mode = counts.most_common(1)[0][0]
        deeper = [x for x in plain if x[1] > mode]
        deeper += [(p, -1, t) for p, t in declared
                   if p not in {x[0] for x in deeper}]
        gold = _quotes(os.path.join(ROOT, "00_test", case + ".golden.md"))

        print("══ %s" % case)
        print("   본문 문단 %d개 · 들여쓰기 분포 %s · 최빈값 %d twip"
              % (len(plain), dict(sorted(counts.items())), mode))
        print("   후보 %d개 (깊은 들여쓰기 + style=quote %d개)"
              % (len(deeper), len(declared)))
        want = {body for _, body in gold}
        got = {_flat(text) for _, _, text in deeper}
        for path, value, text in deeper:
            mark = "정답지 인용" if _flat(text) in want else "**정답지에 없음**"
            why = "style=quote" if value < 0 else "%d twip" % value
            print("      %-12s %-12s %-10s %r"
                  % (path, why, mark, text[:38]))
        for number, body in gold:
            if body not in got:
                print("      (놓침) 정답지 %d줄 %r" % (number, body[:38]))
        if gold or deeper:
            here = len(want & got)
            hit += here
            short += len(want - got)
            extra += len(got - want)
            print("   일치 %d · 누락 %d · 초과 %d"
                  % (here, len(want - got), len(got - want)))
        print()

    print("합계 — 일치 %d · 누락 %d · 초과 %d" % (hit, short, extra))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
