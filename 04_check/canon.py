# -*- coding: utf-8 -*-
"""정규형 격자 — **기호 격자 · 행 서명 · 분류** (T2-1 · D-49).

## 왜 기댓값을 손으로 적는가

`03_src/word2md/canon.py` 에서 값을 꺼내 비교하면 상수를 바꿔도 기대가 같이
바뀌어 변이를 잡지 못한다 (AGENTS.md §6.5). 그래서 `이력서_작성본` 의 격자
25줄과 행 서명 25개를 **글자로 적어 둔다.** 측정(T1a~T1a-5)에서 사람이
확인한 값이고 `05_external/results/CANON_*.txt` 가 그 기록이다.

## 보는 것 넷

    ① 기호 격자        25줄이 글자 그대로 같은가
    ② 행 서명          25개가 같은가
    ③ 분류와 c′        서식 후보 · c′ = 6 · 되풀이 없음
    ④ 가장자리         뗀 행이 `[0, 24]` 인가

## 전수 대조는 어디서 하는가

`660표 전수`(외부 304문서 포함)는 저장소에 문서가 없어 여기서 돌릴 수
없다 (`.gitignore` · D-26). `05_external/tools/canon_final.py` 가 그
대조를 하고 결과는 `CANON_final.txt` 다. 여기서는 `00_test` 의 표를 모두
돌려 **터지지 않는지**와 분류가 세 값뿐인지를 본다.

    PYTHONPATH=03_src python3 04_check/canon.py
"""

from __future__ import annotations

import glob
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import canon, parse                      # noqa: E402
from word2md.dla import pipeline, walk                 # noqa: E402

GRID = (
    "■←←←←←←←", "■←■■←■■←", "↑↑■■←■■←", "↑↑■■←■■←", "↑↑■■←←←←",
    "■←←←←←←←", "■←■←■←■■", "■←■←■←■■", "■←↑↑■←■■", "■←■←■←■■",
    "■←←←←←←←", "■←■←■■←←", "■■↑↑↑↑↑↑", "■■■←■■←←", "■■■←■■←←",
    "■←←←←←←←", "■←■←←■←■", "■←■←←■←■", "■←■←←■←■", "■←←←←←←←",
    "■←←←←←←←", "■←←←←←←←", "■←←←←←←←", "■←■←←←←←", "■←←←←←←←",
)
SIGS = (
    [8], [2, 1, 2, 1, 2], [2, 1, 2, 1, 2], [2, 1, 2, 1, 2], [2, 1, 5],
    [8], [2, 2, 2, 1, 1], [2, 2, 2, 1, 1], [2, 2, 2, 1, 1], [2, 2, 2, 1, 1],
    [8], [2, 2, 1, 3], [1, 1, 2, 1, 3], [1, 1, 2, 1, 3], [1, 1, 2, 1, 3],
    [8], [2, 3, 2, 1], [2, 3, 2, 1], [2, 3, 2, 1], [8],
    [8], [8], [8], [2, 6], [8],
)
KINDS = ("퇴화", "레코드 후보", "서식 후보")


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def fixture(bad: list) -> None:
    """`이력서_작성본` 한 표를 글자로 적은 기댓값과 견준다."""
    path = os.path.join(ROOT, "00_test", "이력서_작성본.docx")
    if not os.path.exists(path):
        for name in _docs():
            if unicodedata.normalize("NFC",
                                     os.path.basename(name)).startswith("이력서"):
                path = name
                break
    if not os.path.exists(path):
        bad.append("픽스처 — `이력서_작성본.docx` 가 없다")
        return
    doc = parse.parse(path)
    table = walk.tables(doc)[0].table
    got = canon.analyze(table)

    if len(got.grid) != len(GRID):
        bad.append("픽스처 — 격자가 %d줄이다 (기대 %d줄)"
                   % (len(got.grid), len(GRID)))
    else:
        for index, (here, want) in enumerate(zip(got.grid, GRID)):
            if here != want:
                bad.append("픽스처 — r%d 격자 %r (기대 %r)"
                           % (index, here, want))
    if len(got.sigs) != len(SIGS):
        bad.append("픽스처 — 서명이 %d개다 (기대 %d개)"
                   % (len(got.sigs), len(SIGS)))
    else:
        for index, (here, want) in enumerate(zip(got.sigs, SIGS)):
            if list(here) != want:
                bad.append("픽스처 — r%d 서명 %s (기대 %s)"
                           % (index, list(here), want))
    if got.kind != "서식 후보":
        bad.append("픽스처 — 분류 %r (기대 '서식 후보')" % got.kind)
    if got.cprime != 6:
        bad.append("픽스처 — c′ = %s (기대 6)" % got.cprime)
    if got.repeat:
        bad.append("픽스처 — 되풀이가 참이다 (기대 거짓)")
    if list(got.edge) != [0, 24]:
        bad.append("픽스처 — 가장자리 %s (기대 [0, 24])" % list(got.edge))
    if got.width != 8:
        bad.append("픽스처 — 격자 폭 %d (기대 8)" % got.width)


def corpus(bad: list) -> int:
    """코퍼스 전체 — 터지지 않는가 · 분류가 세 값뿐인가 · 라벨에 실렸는가."""
    total = 0
    for path in _docs():
        case = unicodedata.normalize("NFC", os.path.basename(path))
        doc = parse.parse(path)
        labels = pipeline.run(doc)
        sites = {s.path: s.table for s in walk.tables(doc)}
        for label in labels.tables:
            table = sites.get(label.path)
            if table is None:
                continue
            total += 1
            got = canon.analyze(table)
            if got.kind not in KINDS:
                bad.append("%s %s — 모르는 분류 %r"
                           % (case, label.path, got.kind))
            if len(got.grid) != len(table.rows):
                bad.append("%s %s — 격자 줄이 %d (행 %d)"
                           % (case, label.path, len(got.grid),
                              len(table.rows)))
            if getattr(label, "canon", "") != got.kind:
                bad.append("%s %s — 라벨의 canon %r ≠ %r"
                           % (case, label.path,
                              getattr(label, "canon", ""), got.kind))
            for line in got.grid:
                if set(line) - set("■□←↑·"):
                    bad.append("%s %s — 모르는 기호 %r"
                               % (case, label.path, line))
    return total


def main(argv=()) -> int:
    bad: list = []
    fixture(bad)
    total = corpus(bad)
    print("표 %d개 · 픽스처 25줄 대조" % total)
    if not bad:
        print("정규형 격자 — 어긋남 0건")
        return 0
    print()
    print("── 어긋남 ──")
    for line in bad[:20]:
        print("   %s" % line)
    print()
    print("어긋남 %d건" % len(bad))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
