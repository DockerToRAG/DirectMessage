# -*- coding: utf-8 -*-
"""PG-ROW — **한 행 안의 같은 쪽 넘김을 하나로 묶은 독립 셈** (F-68 · Q-82). 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/pgrow.py -l <목록파일>
    W2M_ROOT=<사본> python3 05_external/tools/pgrow.py -l <목록파일>

제품은 `W2M_ROOT` 가 가리키는 트리에서 읽는다 (없으면 저장소 뿌리). 경로에
공백이 든 코퍼스가 있으므로 `-l` 로 **목록 파일**을 받는다.

## 세는 쪽은 제품을 읽지 않는다

캐시(`w:lastRenderedPageBreak`)를 세는 부분은 `zipfile` + `xml.etree` 로 원문을
직접 읽고 **제품을 import 하지 않는다**. 베끼면 자명하게 같아진다
(`AGENTS.md` §6.5). 제품을 import 하는 것은 **비교 대상 칸**(마지막 쪽 번호와
경계 수)뿐이고 그 칸은 이름에 `제품` 을 달았다.

## 묶는 규칙 — Q-82 카드 §2 (측정 전에 글자로 적힌 것이다)

    같은 `w:tr` 의 서로 다른 칸     하나로 묶는다 (넘김 하나가 지나간 칸마다 적힌다)
    한 칸 안에 두 개 이상          각각 센다 (그 칸 자신이 두 쪽에 걸친다)
    서로 다른 `w:tr`               각각 센다
    표 밖                          각각 센다

그래서 한 행이 내는 수는 **그 행의 칸 가운데 가장 많이 적은 칸의 수**다
(`칸 안 n 번째` 끼리 묶는 것과 같은 값이다). 가장 안쪽 행에 속하게 한다 —
중첩 표의 칸에 든 캐시는 **그 안쪽 행**의 것이다.

    묶음 = 표밖 + Σ_행 max_칸(그 칸의 캐시 수)
    행하나 = 표밖 + 캐시가 든 행 수        ← F-68 표가 쓴 셈(한 행에 하나)

**두 셈을 함께 찍는다.** 둘은 `칸2+` 가 0 이면 같고, 0 이 아니면 `묶음` 이 더
크다 — F-68 의 표에 그 칸이 없어서 Q-82 가 먼저 재는 칸이다.

## 양방향으로 센다 (§6.6)

    제품이 많다 / 제품이 적다      `제품캐시경계` − `묶음` 의 두 방향
    우리가 많다 / 우리가 적다      `제품1` − `<Pages>` 의 두 방향

`<Pages>`(`docProps/app.xml`)는 **오라클이 아니다** — 저장한 Word 가 적은 값이고
낡을 수 있다 (F-68 에 `6d3479dd…` 가 1 로 낡은 예가 있다). 그래서 0 을
요구하지 않고 **차이의 두 방향을 그대로 찍는다**.

## 칸 뜻

    캐시        `w:lastRenderedPageBreak` 전체
    표밖·표안    표(`w:tbl`) 안에 있는가
    상자        `w:txbxContent` 안에 있는 캐시 — 제품은 상자 블록을 본문으로
                펼치므로(D-53) 행 묶음이 갈릴 수 있는 자리다. 0 이면 갈리지 않는다
    행          캐시가 든 (가장 안쪽) 행 수
    행2+·행최대   한 행의 캐시 수 분포
    칸2+·칸최대   한 칸의 캐시 수 분포      ← **먼저 재야 하는 칸**
    제품0·제품1   `pages0`·`pages1` 의 마지막 쪽 번호
    제품닿음      제품 경계 가운데 **캐시 원천을 하나라도 든** 것의 수.
                `묶음` 과 **바로 견주는 칸**이고 G1 이 이것을 본다
    제품캐시      그 가운데 원천이 **캐시뿐**인 것. 하나가 쪽을 정확히 1 민다
    제품섞임      캐시와 선언(절 · `w:br` · `pageBreakBefore`)이 **한 자리에서
                접힌** 경계. `제품닿음 − 제품캐시` 다 — 제품이 독립 셈보다
                **적게** 세는 쪽의 까닭이고 F-68 이 묻는 방향이 아니다
    제품선언      캐시 원천이 없는 경계 수

## G1 이 보는 방향 — **제품이 많은 쪽**이 F-68 이다

`제품닿음 > 묶음` 인 문서가 0 이어야 한다. 반대 방향(`제품닿음 < 묶음`)은
머리 자리에서 같은 원천 글자(`page_marks[0]`)가 **집합으로 접히는** 것과
`제품섞임` 에서 나오고 F-68 의 결함이 아니다 — 두 방향을 모두 찍는다 (§6.6).
"""
from __future__ import annotations

import collections
import os
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                       # noqa: E402
from word2md.dla import pipeline                                # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
APP = "{http://schemas.openxmlformats.org/officeDocument/2006/" \
      "extended-properties}"


def paths(argv):
    """경로 목록과 `--dump` 자리. `-l` 은 목록 파일(공백 든 경로 때문)."""
    out, rest, dump = [], list(argv), None
    while rest:
        one = rest.pop(0)
        if one == "-l":
            with open(rest.pop(0), encoding="utf-8") as handle:
                out.extend(x.rstrip("\n") for x in handle if x.strip())
        elif one == "--dump":
            dump = rest.pop(0)
        else:
            out.append(one)
    return ([x for x in out if not os.path.basename(x).startswith("~$")],
            dump)


def _walk(node, row, cell, box, where, state):
    """캐시를 (가장 안쪽 행, 가장 안쪽 칸)에 담는다. 표가 아니면 둘 다 `None`."""
    for kid in node:
        tag = kid.tag
        if tag == W + "lastRenderedPageBreak":
            state["캐시"] += 1
            if box:
                state["상자"] += 1
            if cell is None:
                state["표밖"] += 1
            else:
                state["칸"][cell] += 1
                state["행칸"].setdefault(row, set()).add(cell)
            continue
        if tag == W + "tbl":
            mine = state["표번호"]
            state["표번호"] += 1
            index = 0
            for sub in kid:
                if sub.tag != W + "tr":
                    _walk(sub, row, cell, box, where, state)
                    continue
                nrow = "%s/t%d/r%d" % (where, mine, index)
                index += 1
                order = 0
                for part in sub:
                    if part.tag == W + "tc":
                        ncell = "%s/c%d" % (nrow, order)
                        order += 1
                        _walk(part, nrow, ncell, box, ncell, state)
                    else:
                        # `w:trPr` 등. 행에는 속하지만 칸이 아니다
                        _walk(part, nrow, nrow + "/x", box, nrow, state)
            continue
        _walk(kid, row, cell, box or tag == W + "txbxContent", where, state)


def census(path):
    """원문 셈. 제품을 읽지 않는다. 읽히지 않으면 `None`."""
    try:
        with zipfile.ZipFile(path) as zf:
            try:
                xml = zf.read("word/document.xml")
            except KeyError:
                return None
            pages = None
            try:
                app = ET.fromstring(zf.read("docProps/app.xml"))
            except KeyError:
                app = None
            if app is not None:
                node = app.find(APP + "Pages")
                text = (node.text or "").strip() if node is not None else ""
                if text.lstrip("-").isdigit():
                    pages = int(text)
    except (zipfile.BadZipFile, OSError):
        return None
    body = ET.fromstring(xml).find(W + "body")
    state = {"캐시": 0, "표밖": 0, "상자": 0, "표번호": 0,
             "칸": collections.Counter(), "행칸": {}}
    if body is not None:
        _walk(body, None, None, False, "", state)

    per_row = {r: sum(state["칸"][c] for c in cells)
               for r, cells in state["행칸"].items()}
    per_row_max = {r: max(state["칸"][c] for c in cells)
                   for r, cells in state["행칸"].items()}
    out = {
        "캐시": state["캐시"],
        "표밖": state["표밖"],
        "표안": state["캐시"] - state["표밖"],
        "상자": state["상자"],
        "행": len(state["행칸"]),
        "행2+": sum(1 for n in per_row.values() if n >= 2),
        "행최대": max(per_row.values(), default=0),
        "칸2+": sum(1 for n in state["칸"].values() if n >= 2),
        "칸최대": max(state["칸"].values(), default=0),
        "묶음": state["표밖"] + sum(per_row_max.values()),
        "행하나": state["표밖"] + len(state["행칸"]),
        "Pages": pages,
    }
    return out


def _cached_only(bound) -> bool:
    """경계의 원천이 **캐시뿐인가**. 그 경계는 쪽을 정확히 1 민다.

    `sectPr` 이 섞인 머리 경계는 절 종류가 쪽을 미는 폭을 정하므로
    (`oddPage` 는 2) 캐시 몫으로 세지 않는다.
    """
    src = tuple(bound.sources)
    if not src:
        return False
    if any(s.startswith("sectPr") for s in src):
        return False
    return all(s.startswith("page_marks[") for s in src)


def _touches_cache(bound) -> bool:
    """원천에 캐시가 **하나라도** 들었는가."""
    return any(s.startswith("page_marks[") for s in bound.sources)


def product(path, dump=None, name=""):
    """제품 쪽 칸. 여기서만 제품을 import 한다.

    `dump` 이 열려 있으면 **쪽을 여는 값**을 한 줄씩 적는다 (G3 용).

        H <문서>|<경로>|<page>|<원천…>     머리 경계 (`inside == 0`)
        L <문서>|<경로>|<page>|<span0>|<span1>|<source>

    `page` 와 `span0` 이 **쪽을 여는 번호**이고 `span1` 만 이 과업에서
    움직여야 한다 — 그래서 셋을 **따로** 적는다.
    """
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    marks0 = tuple(getattr(labels, "pages0", ()) or ())
    marks1 = tuple(getattr(labels, "pages1", ()) or ())
    bounds0 = tuple(getattr(labels, "bounds0", ()) or ())
    cached = sum(1 for b in bounds0 if _cached_only(b))
    touch = sum(1 for b in bounds0 if _touches_cache(b))
    if dump is not None:
        for b in bounds0:
            if b.inside == 0:
                dump.write("H %s|%s|%d|%s\n"
                           % (name, b.block, b.page, "+".join(b.sources)))
        for m in marks0:
            dump.write("L %s|%s|%d|%d|%d|%s\n"
                       % (name, m.path, m.page, m.span[0], m.span[1],
                          m.source))
    return {
        "제품0": max((m.page for m in marks0), default=0),
        "제품1": max((m.page for m in marks1), default=0),
        "제품닿음": touch,
        "제품캐시": cached,
        "제품섞임": touch - cached,
        "제품선언": len(bounds0) - touch,
    }


COLS = ("캐시", "표밖", "표안", "상자", "행", "행2+", "행최대",
        "칸2+", "칸최대", "묶음", "행하나",
        "제품0", "제품1", "제품닿음", "제품캐시", "제품섞임", "제품선언",
        "Pages")


def main(argv) -> int:
    found, where = paths(argv)
    if not found:
        print("목록이 비었다 — `-l <목록파일>` 을 준다")
        return 1
    print("# PG-ROW — 행으로 묶은 독립 셈 (F-68 · Q-82 카드 §2)")
    print("제품 트리: %s" % os.path.join(ROOT, "03_src"))
    print()
    head = "%-42s" % "문서" + "".join("%8s" % c for c in COLS) + "  어긋남"
    print(head)
    print("-" * len(head))
    rows, broken = [], []
    dump = open(where, "w", encoding="utf-8") if where else None
    for path in found:
        got = census(path)
        if got is None:
            broken.append(path)
            continue
        name = unicodedata.normalize("NFC", os.path.basename(path))
        got.update(product(path, dump, name))
        got["문서"] = name
        gap = got["제품닿음"] - got["묶음"]
        got["어긋남"] = gap
        rows.append(got)
        if got["캐시"] or gap:
            print("%-42s" % name[:42]
                  + "".join("%8s" % ("-" if got[c] is None else got[c])
                            for c in COLS)
                  + "  %+d" % gap)
    print()
    print("## 분모")
    print("   준 경로 %d · 읽힌 문서 %d · 읽히지 않은 문서 %d"
          % (len(found), len(rows), len(broken)))
    print()
    print("## 먼저 재야 하는 칸 — **한 칸 안에 캐시가 2개 이상인 칸**")
    print("   칸2+ 합 %d · 그런 칸이 있는 문서 %d · 한 칸 최대 %d"
          % (sum(r["칸2+"] for r in rows),
             sum(1 for r in rows if r["칸2+"]),
             max((r["칸최대"] for r in rows), default=0)))
    print("   두 셈의 차 (묶음 − 행하나) 합 %d · 갈리는 문서 %d"
          % (sum(r["묶음"] - r["행하나"] for r in rows),
             sum(1 for r in rows if r["묶음"] != r["행하나"])))
    print()
    print("## 상자 안 캐시 (행 묶음이 갈릴 수 있는 자리)")
    print("   상자 합 %d · 그런 문서 %d"
          % (sum(r["상자"] for r in rows),
             sum(1 for r in rows if r["상자"])))
    print()
    print("## G1 — 제품의 캐시 경계(`제품닿음`) vs 행으로 묶은 독립 셈"
          " (**양방향**)")
    more = [r for r in rows if r["어긋남"] > 0]
    less = [r for r in rows if r["어긋남"] < 0]
    print("   제품이 **많다**  문서 %d · 합 %+d · 최대 %+d"
          % (len(more), sum(r["어긋남"] for r in more),
             max((r["어긋남"] for r in more), default=0)))
    print("   제품이 **적다**  문서 %d · 합 %+d · 최대 %+d"
          % (len(less), sum(r["어긋남"] for r in less),
             min((r["어긋남"] for r in less), default=0)))
    print("   어긋남 0 인 문서 %d" % sum(1 for r in rows if not r["어긋남"]))
    print("   제품섞임 합 %d (적은 쪽의 까닭 하나)"
          % sum(r["제품섞임"] for r in rows))
    print()
    print("## G2 — 우리 쪽 수 vs `<Pages>` (**양방향** · 오라클이 아니다)")
    for tag in ("제품0", "제품1"):
        have = [r for r in rows if r["Pages"] is not None and r["Pages"] > 0]
        up = [r for r in have if r[tag] > r["Pages"]]
        down = [r for r in have if r[tag] < r["Pages"]]
        same = [r for r in have if r[tag] == r["Pages"]]
        print("   %s — 분모 %d · 우리가 **많다** %d (합 %+d · 최대 %+d) · "
              "우리가 **적다** %d (합 %+d · 최대 %+d) · 같다 %d"
              % (tag, len(have), len(up),
                 sum(r[tag] - r["Pages"] for r in up),
                 max((r[tag] - r["Pages"] for r in up), default=0),
                 len(down), sum(r[tag] - r["Pages"] for r in down),
                 min((r[tag] - r["Pages"] for r in down), default=0),
                 len(same)))
        print("      |차| 합 %d"
              % sum(abs(r[tag] - r["Pages"]) for r in have))
    print()
    print("## 합계")
    for col in COLS:
        if col == "Pages":
            continue
        print("   %-8s %d" % (col, sum(r[col] for r in rows)))
    if dump is not None:
        dump.close()
    if broken:
        print()
        print("## 읽히지 않은 문서")
        for path in broken:
            print("   %s" % unicodedata.normalize("NFC",
                                                  os.path.basename(path)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
