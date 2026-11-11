# -*- coding: utf-8 -*-
"""스타일을 취하는 판과 안 취하는 판의 차이를 잰다.

두 브랜치의 파서는 `styles.xml` 조회 여부만 다르다. 그래서 이 수치가 곧
**스타일 조회가 벌어 주는 전부**다.

판정은 하지 않는다. "역할을 알 수 있는 문단이 몇 개인가"만 센다.
"""

from __future__ import annotations

import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "03_src"))

from word2md import ir0, parse          # noqa: E402

DOCS = ["00_test/L1_naive_spec.docx", "00_test/L1_spec02.docx",
        "00_test/L2_complex_spec.docx", "00_test/L2_math_spec.docx",
        "00_test/sample/sample.docx"]

# OOXML 표준 스타일 이름 → 역할. **표준이지 우리가 만든 어휘가 아니다.**
STANDARD = {"title": "title", "subtitle": "subtitle", "caption": "caption",
            "quote": "quote", "intensequote": "quote",
            "listparagraph": "list"}


def role(style: ir0.StyleRef):
    """선언된 역할. 없으면 None — 그때부터 추론 영역이다."""
    key = style.key
    if key.startswith("heading"):
        tail = key[len("heading"):]
        return ("heading", int(tail)) if tail.isdigit() else ("heading", None)
    name = STANDARD.get(key)
    return (name, None) if name else None


def walk(blocks):
    for block in blocks:
        yield block
        if isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    yield from walk(cell.blocks)
        elif isinstance(block, ir0.Sdt):
            yield from walk(block.blocks)


def main():
    print("%-20s %7s %8s %8s %8s %8s"
          % ("문서", "문단", "역할앎", "수준앎", "keepNext", "체인끊김"))
    print("-" * 64)
    total = collections.Counter()
    for path in DOCS:
        doc = parse.parse(path)
        n = known = level = keep = broken = 0
        for part in (doc.body,) + tuple(p.blocks for p in doc.parts):
            for block in walk(part):
                if not isinstance(block, ir0.Paragraph):
                    continue
                n += 1
                if role(block.style) is not None:
                    known += 1
                # 수준: 문단 직접 선언 또는 스타일이 준 것
                if (block.outline is not None
                        or getattr(block.style, "outline", None) is not None):
                    level += 1
                # 스타일을 보지 않는 판에는 이 필드가 아예 없다. 그 사실
                # 자체가 측정 결과이므로 터뜨리지 않고 0 으로 센다.
                keep += bool(getattr(block.style, "keep_next", False))
                broken += bool(getattr(block.style, "broken", False))
        stem = os.path.basename(path)[:-5]
        print("%-20s %7d %8d %8d %8d %8d"
              % (stem, n, known, level, keep, broken))
        for key, value in (("문단", n), ("역할앎", known), ("수준앎", level),
                           ("keepNext", keep), ("체인끊김", broken)):
            total[key] += value
    print("-" * 64)
    print("%-20s %7d %8d %8d %8d %8d"
          % ("합계", total["문단"], total["역할앎"], total["수준앎"],
             total["keepNext"], total["체인끊김"]))
    print()
    print("역할을 아는 문단 %.1f%% · 수준을 아는 문단 %.1f%%"
          % (100.0 * total["역할앎"] / total["문단"],
             100.0 * total["수준앎"] / total["문단"]))


if __name__ == "__main__":
    main()
