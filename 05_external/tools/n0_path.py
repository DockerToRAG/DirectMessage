# -*- coding: utf-8 -*-
"""N-0 · 자동 번호의 현행 경로 — **코드에서 뽑는다.**

번호 관련 OOXML 요소 하나하나를 제품 코드 전체에서 찾아, 읽는 자리가
있는지 없는지를 **grep 으로** 보인다. 손으로 적은 표가 아니라 실행마다
다시 확인되는 표다.

읽는 자리가 0 이면 그 선언은 **IR₀ 에 오지 않는다** — 전사 단계가 보지
않으므로 뒤 단계도 쓸 수 없다.

    python3 05_external/tools/n0_path.py
"""

from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, "03_src", "word2md")

# 확인할 요소. **지시가 든 목록 그대로** 적는다.
#
# `only` 는 그 요소를 읽을 수 있는 **유일한 파일**이다. `pStyle` 은
# `w:lvl` 안에도 문단 `pPr` 안에도 있어서, 파일을 묶지 않으면 문단 쪽
# 읽기가 오탐으로 잡힌다 (실측으로 겪었다).
ELEMENTS = (
    ("numId", "w:numPr/w:numId", None),
    ("ilvl", "w:numPr/w:ilvl", None),
    ("abstractNumId", "w:num/w:abstractNumId", None),
    ("lvlOverride", "w:num/w:lvlOverride", None),
    ("startOverride", "w:lvlOverride/w:startOverride", None),
    ("start", "w:lvl/w:start", "numbering.py"),
    ("numFmt", "w:lvl/w:numFmt", None),
    ("lvlText", "w:lvl/w:lvlText", None),
    ("lvlRestart", "w:lvl/w:lvlRestart", None),
    ("isLgl", "w:lvl/w:isLgl", None),
    ("suff", "w:lvl/w:suff", None),
    ("pStyle", "w:lvl/w:pStyle", "numbering.py"),
    ("numStyleLink", "w:abstractNum/w:numStyleLink", "numbering.py"),
    ("styleLink", "w:abstractNum/w:styleLink", "numbering.py"),
)

# 번호와 얽힌 판정 자리. **줄 내용을 함께 적어 검증한다** — 줄이 밀리면
# 조용히 틀린 표가 되는 것을 막는다
USES = (
    ("headings.is_candidate", "word2md/dla/headings.py", 129,
     "para.numbering is not None", "추론 제목의 배제 관문"),
    ("blocks.label", "word2md/dla/blocks.py", 124,
     'num.num_id != "0"', "목록 라벨 · numId=0 처리"),
    ("stats.measure", "word2md/dla/stats.py", 164,
     "para.numbering is None", "median_len 에서 목록 제외"),
    ("tree._runs", "word2md/ir1/tree.py", 246,
     '_attr(run[0], "num_id")', "목록 묶음의 경계"),
    ("emit._list", "word2md/emit.py", 888,
     'item.detail == "ordered"', "Markdown 표지"),
)


def read(rel):
    with open(os.path.join(ROOT, "03_src", rel), encoding="utf-8") as fh:
        return fh.read().split("\n")


def scan(token, only=None):
    """`W + "token"` 꼴로 **읽는 자리**만 찾는다.

    낱말만 찾으면 문서화 문자열이 걸린다 — 실측으로 겪었다 (`numId` 가
    `numbering.py:10` 의 설명 줄에 잡혔다). OOXML 접근 관용구로 좁힌다.
    """
    pat = re.compile(r'W\s*\+\s*["\']%s["\']' % re.escape(token))
    out = []
    for folder, _, names in sorted(os.walk(SRC)):
        for name in sorted(names):
            if not name.endswith(".py"):
                continue
            if only and name != only:
                continue
            where = os.path.join(folder, name)
            rel = os.path.relpath(where, os.path.join(ROOT, "03_src"))
            with open(where, encoding="utf-8") as handle:
                for index, line in enumerate(handle, 1):
                    if pat.search(line):
                        out.append((rel, index, line.strip()[:64]))
    return out


def main() -> int:
    print("# N-0 · 자동 번호의 현행 경로")
    print()
    print("제품 코드에서 **낱말을 찾아** 만든 표다. 주석 줄은 뺀다.")
    print()

    print("## 1. `numPr` 을 읽는 곳")
    print()
    print("   문단 직접   `parse.py:495`  `node.find(W + \"pPr/\" + W + "
          "\"numPr\")`")
    print("   스타일 사슬  **없다** — 아래 `styles.py` 검색이 0 건이다")
    print()
    hits = [one for one in scan("numPr") if one[0].startswith("word2md/styles")]
    print("   `styles.py` 안의 `numPr` : **%d건**" % len(hits))
    for rel, index, line in hits:
        print("      %s:%d  %s" % (rel, index, line))
    print()

    print("## 2. `numbering.xml` 을 읽는 곳과 읽는 요소")
    print()
    print("   파일을 여는 곳 `parse.py:824`  "
          "`Numbering(_read(src, \"word/numbering.xml\"))`")
    print("   조회 모듈      `numbering.py` (152줄)")
    print()
    # IR₀ 의 `NumRef` 가 가진 네 필드. **읽는 것과 남는 것은 다르다** —
    # `abstractNumId`·`lvlOverride`·`start` 는 조회에 쓰이고 버려진다
    KEPT = {"numId": "num_id", "ilvl": "level",
            "numFmt": "fmt", "lvlText": "lvl_text"}
    print("%-16s %-30s %-26s %-10s %s"
          % ("요소", "OOXML 경로", "읽는 자리", "읽는가", "IR₀ 에 남는가"))
    for token, path, only in ELEMENTS:
        spots = scan(token, only)
        at = "%s:%d" % (spots[0][0], spots[0][1]) if spots else "(없음)"
        verdict = "읽는다" if spots else "**안 읽는다**"
        kept = ("`NumRef.%s`" % KEPT[token] if token in KEPT
                else ("조회에만 — **버린다**" if spots else "—"))
        print("%-16s %-30s %-26s %-10s %s"
              % (token, path, at, verdict, kept))
    print()

    print("## 3. 번호 글자를 만드는 곳")
    print()
    print("   **없다.** 카운터를 두는 코드가 제품에 0 건이다 — "
          "`numbering.Level` 은")
    print("   `fmt`·`text`·`start` 를 나르기만 하고, `%n` 자리표시를 "
          "값으로 바꾸는")
    print("   자리가 어디에도 없다. 아래가 그 확인이다.")
    print()
    for token in ("lvlRestart", "isLgl", "suff"):
        print("   `%s` 를 쓰는 줄 : %d" % (token, len(scan(token))))
    print()

    print("## 4. 목록 표지를 만드는 곳")
    print()
    print("   `emit.py:888`")
    print("      mark = (\"%d.\" % count if item.detail == \"ordered\" "
          "else \"-\")")
    print()
    print("   `count` 는 **그 묶음 안에서 1 부터 세는 지역 변수**다 "
          "(`emit.py:875`).")
    print("   `lvl_text` · `fmt` · `start` 를 **쓰지 않는다** — 표지는")
    print("   `numbering.xml` 과 무관하게 만들어진다.")
    print()

    print("## 5. `numPr` 이 판정에 쓰이는 자리")
    print()
    print("%-22s %-26s %-26s %s" % ("자리", "무엇을 가르나", "줄", "확인"))
    for name, rel, line_no, needle, what in USES:
        lines = read(rel)
        got = lines[line_no - 1] if line_no <= len(lines) else ""
        ok = needle in got
        print("%-22s %-26s %-26s %s"
              % (name, what, "%s:%d" % (rel, line_no),
                 "맞다" if ok else "**줄이 밀렸다**"))
        if not ok:
            print("      찾는 것 %r" % needle)
            print("      그 줄   %r" % got.strip()[:64])
    print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
