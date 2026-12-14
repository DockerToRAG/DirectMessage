# -*- coding: utf-8 -*-
"""**DC** 라벨 — 띠 · 본문 구간 · 띠 제목 행 (`dla/segments.py`).

기댓값을 **글자로** 적는다 (AGENTS.md §6.5). 제품 코드의 상수에서 유도하지
않는다.

## 증인 셋

    ① 이력서_작성본 body[0]   띠 넷 · 구간 S1~S5 · 제목 행 `-1·5·10·15·21`
                              글자 `학 력 사 항` · `경 력 사 항` ·
                              `자 격 및 어 학` · `개인정보 수집·이용 동의`
    ② sample body[5]          구간 하나(`r2`) · 띠 **없음**
    ③ 합성                    여러 행짜리 띠에서 제목 행이 **첫 행이 아니다**
                              (외부 `387919cf body[311]` 과 같은 모양.
                              `04_check` 는 `00_test/**` 만 보므로 합성한다)

## 변이

`segments.title_of` 를 "띠의 첫 행" 으로 바꾸면 **① 의 S5 와 ③** 이 깨진다.
① 의 S2·S3·S4 는 띠가 한 행이라 깨지지 않는다 — 그래서 ③ 이 따로 필요하다.

    PYTHONPATH=03_src python3 04_check/segs.py
"""

from __future__ import annotations

import glob
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                      # noqa: E402
from word2md.dla import pipeline, segments, walk     # noqa: E402

# ── 증인 ① 이력서_작성본 body[0] ────────────────────────────────────
RESUME = {
    "bands": ((5,), (10,), (15,), (19, 20, 21, 22)),
    "segs": ((1, 2, 3, 4), (6, 7, 8, 9), (11, 12, 13, 14), (16, 17, 18),
             (23,)),
    "titles": (-1, 5, 10, 15, 21),
    "text": ("", "학 력 사 항", "경 력 사 항", "자 격 및 어 학",
             "개인정보 수집·이용 동의"),
}
# ── 증인 ② sample body[5] ───────────────────────────────────────────
SAMPLE = {"bands": (), "segs": ((2,),), "titles": (-1,)}
# ── 증인 ③ 합성 ─────────────────────────────────────────────────────
MADE = {"bands": ((1,), (3, 4, 5)), "segs": ((0,), (2,), (6,)),
        "titles": (-1, 1, 4)}


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def row_text(table, index: int) -> str:
    """행의 글자를 **원문 그대로** 이어 붙인다."""
    out = []
    for cell in table.rows[index].cells:
        for block in cell.blocks:
            if isinstance(block, ir0.Paragraph) and block.text.strip():
                out.append(block.text.strip())
    return " ".join(out)


def _label(path, case, want, got, bad):
    if got != want:
        bad.append("%s — %s 가 %s 다 (기대 %s)"
                   % (case, path, list(got), list(want)))


def check(case: str, path: str, bad: list) -> None:
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    sites = {s.path: s.table for s in walk.tables(doc)}
    want = (RESUME if case.startswith("이력서")
            else SAMPLE if case == "sample" else None)
    seen = sum(len(item.segs) for item in labels.tables)
    print("%-28s 표 %3d · 구간 %3d" % (case, len(labels.tables), seen))
    if want is None:
        return
    item = next((x for x in labels.tables if x.path == "body[0]"
                 or x.path == "body[5]"), None)
    if item is None:
        bad.append("%s — 증인 표를 못 찾았다" % case)
        return
    _label("bands", case, want["bands"], item.bands, bad)
    _label("segs", case, want["segs"], item.segs, bad)
    _label("titles", case, want["titles"], item.titles, bad)
    if "text" not in want:
        return
    table = sites.get(item.path)
    for index, title in enumerate(item.titles):
        here = row_text(table, title) if title >= 0 else ""
        if index < len(want["text"]) and here != want["text"][index]:
            bad.append("%s — S%d 의 제목 글자가 %r 다 (기대 %r)"
                       % (case, index + 1, here, want["text"][index]))


def _cell(text, span=1, bold=False, shade=False):
    props = {}
    if shade:
        props["tcPr/shd"] = ir0.Prop(attrs=(("fill", "D9D9D9"),
                                            ("val", "clear")))
    run = ir0.Run(text=text, style=ir0.StyleRef(bold=True) if bold
                  else ir0.StyleRef())
    return ir0.Cell(blocks=(ir0.Paragraph(inlines=(run,)),),
                    grid_span=span, props=props)


def witness(bad: list) -> None:
    """합성 — 여러 행짜리 띠의 제목 행이 **첫 행이 아니다**.

        r0  본문 2칸
        r1  전폭 1칸 · 굵게+음영        ← 한 행짜리 띠 (본보기)
        r2  본문 2칸
        r3  전폭 1칸 · 평문             ┐
        r4  전폭 1칸 · 굵게+음영        ├ 세 행짜리 띠 → 제목 행은 r4
        r5  전폭 1칸 · 평문             ┘
        r6  본문 2칸

    기대 — 띠 `((1,), (3,4,5))` · 구간 `((0,), (2,), (6,))` ·
           제목 행 `(-1, 1, 4)`
    """
    def body(mark):
        return ir0.Row(cells=(_cell("왼%s" % mark), _cell("오%s" % mark)))

    def band(mark, strong):
        return ir0.Row(cells=(_cell(mark, span=2, bold=strong,
                                    shade=strong),))
    table = ir0.Table(grid=(1000, 1000), rows=(
        body("0"), band("띠1", True), body("2"),
        band("앞", False), band("제목", True), band("뒤", False),
        body("6"),
    ))
    bands, segs, titles = segments.split(table)
    print("%-28s 띠 %s · 구간 %s · 제목 %s"
          % ("증인 여러 행 띠", list(bands), list(segs), list(titles)))
    _label("bands", "증인", MADE["bands"], bands, bad)
    _label("segs", "증인", MADE["segs"], segs, bad)
    _label("titles", "증인", MADE["titles"], titles, bad)


def main(argv=()) -> int:
    bad: list = []
    print("%-28s %s" % ("문서", "DC 라벨"))
    print("-" * 56)
    witness(bad)
    synthetic = len(bad)
    found = _docs()
    for path in found:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(path))[:-len(".docx")]
        check(case, path, bad)
    print()
    if not bad:
        print("문서 %d개 + 증인 1 · 어긋남 0건" % len(found))
        return 0
    print("── 어긋남 ──")
    for line in bad:
        print("   %s" % line)
    print()
    # 증인과 문서의 어긋남을 **한 수로 세지 않는다** — 분모가 다르다 (Q-56)
    print("어긋남 %d건 — 증인 %d건 · 문서 %d건"
          % (len(bad), synthetic, len(bad) - synthetic))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
