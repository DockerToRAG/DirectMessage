# -*- coding: utf-8 -*-
"""PG-WIDE — **범위가 넓은 걸친 블록**과 그 안의 행 단위 쪽 재료. 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/pgwide.py -l <목록파일>
    W2M_ROOT=<사본> python3 05_external/tools/pgwide.py -l <목록파일>

제품은 `W2M_ROOT` 가 가리키는 트리에서 읽는다. 경로에 공백이 든 코퍼스가
있으므로 `-l` 로 **목록 파일**을 받는다.

## 묻는 것 둘 (사용자 지시 2026-12-09 · 카드 §9-1)

    ① 범위가 10쪽을 넘는 블록이 몇 개인가 — **분모는 걸친 블록 전체**다
    ② 그 블록이 **표인가**, 그 표 안에 **행 단위** 쪽 재료가 있는가

②가 묻는 것은 "쪽 경계가 표의 **어느 행 사이**인지 알 재료가 있는가" 다.
재료가 없으면 55쪽에 걸친 표에서 어느 행이 몇 쪽인지 말할 방법이 없다.

## 폭의 정의 — **두 수를 같이 적는다**

쪽 라벨의 `span=(a, b)` 에서 **폭 = b − a** 이고 **덮는 쪽 = b − a + 1** 이다.
"10쪽을 넘는" 은 **덮는 쪽 > 10**, 곧 **폭 ≥ 10** 이다. 헷갈리지 않도록 표에
두 경계(`폭 ≥ 9` = 덮는 쪽 ≥ 10 · `폭 ≥ 10` = 덮는 쪽 > 10)를 함께 찍는다.

## 분모 둘을 가려 찍는다

    걸친 블록 전체        `span[1] > span[0]`
    범위 표식이 나간 것    위 가운데 `page > previous` 인 것 (`[Page_a-b]`)

분기는 `materialize._carry_pages` 를 **다시 구현한다** — 제품 분기를 읽어
오면 분기를 바꿀 때 측정도 같이 바뀐다 (AGENTS.md §6.5).

## 재료 셋 — 세 갈래로 **모두** 센다 (§6.6)

    L  `Paragraph.page_marks`         셀 안 문단의 `w:lastRenderedPageBreak`
    B  `Break(kind="page")`           셀 안의 `w:br w:type="page"`
    K  실효 `pageBreakBefore`          문단 선언 > 스타일 사슬

`K` 의 끔 값을 **글자로 적는다** (`"0" · "false" · "off"`) — 제품 상수를 읽으면
그 상수를 바꾼 변이를 못 잡는다. `L·B·K` 가 **0 인 표의 수를 함께** 찍고,
10쪽을 넘는 블록 가운데 **표가 아닌 것**도 따로 센다.

## 경계가 **행 사이**에 오는지도 가린다 — 이것이 안건의 핵이다

쪽 경계를 "어느 행 사이" 로 옮기려면 경계가 행의 **머리**에 앉아야 한다.
`page_marks` 는 **문단 글자 기준 offset** 을 들고 있으므로 그것으로 가른다.

    머리행   그 행 어느 칸의 **첫 문단**에 offset `0` 인 재료가 있다
             → 그 행이 쪽 머리에서 시작한다 = 경계가 **행 사이**다
    안행     그 밖의 재료가 있는 행 → 경계가 행 **안**에 있다. 그 행 하나가
             쪽을 넘어가므로 "어느 행 사이" 로 옮길 수 없다

**둘 다 재료 수가 아니라 행 수다.** 한 쪽 넘김을 여러 칸이 각자 적으므로
재료 수는 경계 수의 상한일 뿐이다 — 행 수로 세면 그 겹침에 흔들리지 않는다.

그 겹침을 `겹침` 칸으로 **직접 센다**: 한 행에서 offset `0` 재료를 적은 칸이
`c` 개면 겹친 재료는 `c − 1` 이다. 제품은 재료 하나를 경계 하나로 세므로
(`dla/pages.py` 의 `before = seen_text or …` — 앞 칸에 글자가 있으면 뒤 칸의
offset `0` 도 **블록 안 경계**가 된다) 이 값이 0 이 아니면 그만큼 쪽을 **과다**로
셀 수 있다.

`행2+`(재료가 둘 이상인 행)와 `행최대`(한 행의 최대 재료)도 함께 찍는다.

## "재료가 있는가" 는 자명하게 참이다 — 묻는 값은 **어디에 앉는가** 다

`span` 자체가 블록 안의 재료에서 나온다 (`dla/pages.py` 가 재료 하나를 경계
하나로 센다). 그래서 `L` 과 `폭` 이 거의 같은 것은 **구조적**이고 발견이
아니다. 안건이 물어야 하는 값은 그 재료가 **행 머리에 앉는가**다.

## 원천 칸이 말하는 것 — **여는 쪽의 근거다. 범위의 근거가 아니다**

쪽 라벨의 `source` 를 칸으로 둔다. 그것은 그 블록이 **쪽을 여는 근거**의
원천이고 `span` 의 근거가 **아니다** — `estimated` 인 라벨이 `L` 을 가득
들고 있는 자리가 있다 (그 줄의 `L` 칸이 말한다). 범위의 근거는 `L` 칸이
**직접** 말하므로 원천 칸으로 갈음하지 않는다. 원천을 함께 찍는 이유는
"재료 0개" 를 만났을 때 **왜 0 인지**를 묻기 위함이다.
"""
from __future__ import annotations

import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                                  # noqa: E402
from word2md.dla import pipeline                                # noqa: E402

BLOCK = re.compile(r"^body\[(\d+)\]$")

# on/off 의 "끔". **글자로 적는다** (`dla/pages.py` 와 같은 뜻이고 그 상수를
# 읽지 않는다)
OFF = ("0", "false", "off")

# 폭 구간. 경계를 글자로 적는다 — `10 이상` 이 카드가 묻는 칸이다
BANDS = (("1", 1, 1), ("2–4", 2, 4), ("5–9", 5, 9),
         ("10–29", 10, 29), ("30 이상", 30, 10 ** 9))


def paths(argv):
    out, rest = [], list(argv)
    while rest:
        one = rest.pop(0)
        if one == "-l":
            with open(rest.pop(0), encoding="utf-8") as handle:
                out.extend(x.rstrip("\n") for x in handle if x.strip())
        else:
            out.append(one)
    return [x for x in out if not os.path.basename(x).startswith("~$")]


def band(width):
    for name, low, high in BANDS:
        if low <= width <= high:
            return name
    return "0"


def paragraphs(block):
    """블록 안의 문단을 문서 순서로. 셀과 `Sdt` 안까지 내려간다."""
    if isinstance(block, ir0.Paragraph):
        yield block
    elif isinstance(block, ir0.Table):
        for row in block.rows:
            for cell in row.cells:
                for kid in cell.blocks:
                    for one in paragraphs(kid):
                        yield one
    elif isinstance(block, ir0.Sdt):
        for kid in block.blocks:
            for one in paragraphs(kid):
                yield one


def tables_in(block):
    """블록 안의 표. 맨 앞이 가장 바깥이다."""
    if isinstance(block, ir0.Table):
        yield block
        for row in block.rows:
            for cell in row.cells:
                for kid in cell.blocks:
                    for one in tables_in(kid):
                        yield one
    elif isinstance(block, ir0.Sdt):
        for kid in block.blocks:
            for one in tables_in(kid):
                yield one


def breaks(para):
    """`w:br w:type="page"`. 하이퍼링크 안까지 센다."""
    out = 0
    for item in para.inlines:
        if isinstance(item, ir0.Break) and item.kind == "page":
            out += 1
        elif isinstance(item, ir0.Hyperlink):
            out += sum(1 for kid in item.children
                       if isinstance(kid, ir0.Break) and kid.kind == "page")
    return out


def before(para):
    """실효 `pageBreakBefore` — 문단 선언이 스타일을 이긴다."""
    prop = para.props.get("pPr/pageBreakBefore")
    if prop is not None:
        return 0 if prop.val in OFF else 1
    return 1 if getattr(para.style, "page_break_before", None) else 0


def material(para):
    return (len(para.page_marks), breaks(para), before(para))


def row_material(table):
    """행마다 `(L, B, K, 머리, 안, 겹침)`. 중첩 표의 문단도 그 행에 속한다.

    `머리`·`안` 은 둘 다 **0/1** 이다 — 그 행이 쪽 머리에서 시작하는가, 그 행
    **안**에 경계가 있는가. 가름은 **칸의 첫 문단 · offset 0** 이다 (머리말).
    `겹침` 은 그 행에서 같은 넘김을 **되풀이해 적은 칸의 수**(`c − 1`)다.
    """
    out = []
    for row in table.rows:
        got = [0, 0, 0]
        head, inner, cells = 0, 0, 0
        for cell in row.cells:
            first = True
            for kid in cell.blocks:
                for para in paragraphs(kid):
                    counts = material(para)
                    for index, value in enumerate(counts):
                        got[index] += value
                    zero = sum(1 for off in para.page_marks if off == 0)
                    if first and zero:
                        head = 1
                        cells += 1
                        inner += sum(counts) - zero
                    else:
                        inner += sum(counts)
                    first = False
        out.append((got[0], got[1], got[2], head, 1 if inner else 0,
                    max(0, cells - 1)))
    return out


def run(path):
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    out, previous = [], 0
    for label in labels.pages1:
        found = BLOCK.match(label.path)
        wide = label.span[1] > label.span[0]
        if wide and found:
            index = int(found.group(1))
            block = doc.body[index] if index < len(doc.body) else None
            out.append((label, label.page > previous, block))
        previous = max(previous, label.page)
    return out


def main(argv=()) -> int:
    found = paths(argv)
    if not found:
        print("경로가 없다")
        return 1
    print("제품 트리 %s" % os.path.join(ROOT, "03_src"))
    print()
    print("## 10쪽을 넘는 블록 (폭 ≥ 10). 재료 L·B·K 와 그 행 분포")
    print("%-34s %-10s %5s %4s %-5s %5s %5s %5s %6s %7s %5s %6s %6s %6s %5s %-10s"
          % ("문서", "경로", "범위", "폭", "종류", "행", "L", "B", "K",
             "재료행", "행2+", "행최대", "머리행", "안행", "겹침",
             "원천"))
    print("-" * 152)
    bands = {"걸친 블록 전체": collections.Counter(),
             "범위 표식이 나간 것": collections.Counter()}
    kind = collections.Counter()
    zero = collections.Counter()
    rows_bucket = collections.Counter()
    docs = collections.Counter()
    broken = []
    for path in found:
        try:
            got = run(path)
        except Exception as oops:                      # noqa: BLE001
            broken.append((path, type(oops).__name__))
            continue
        docs["읽음"] += 1
        for label, marked, block in got:
            width = label.span[1] - label.span[0]
            bands["걸친 블록 전체"][band(width)] += 1
            if marked:
                bands["범위 표식이 나간 것"][band(width)] += 1
            if width < 10:
                continue
            tables = list(tables_in(block)) if block is not None else []
            what = ("표" if tables else
                    "문단" if isinstance(block, ir0.Paragraph) else
                    "없음" if block is None else type(block).__name__)
            kind[what] += 1
            kind["표 · 표식 나감" if tables and marked else
                 "표 · 표식 없음" if tables else
                 "표 아님 · 표식 나감" if marked else "표 아님 · 표식 없음"] += 1
            if tables:
                each = row_material(tables[0])
                total = [sum(x[i] for x in each) for i in range(3)]
                hit = sum(1 for x in each if sum(x[:3]))
                count = len(each)
                many = sum(1 for x in each if sum(x[:3]) > 1)
                most = max([sum(x[:3]) for x in each] + [0])
                heads = sum(x[3] for x in each)
                inner = sum(x[4] for x in each)
                dup = sum(x[5] for x in each)
            else:
                total = list(material(block)) if block is not None else [0, 0, 0]
                each, hit, count = [], 0, 0
                many, most = 0, sum(total)
                heads, inner, dup = 0, sum(total), 0
            if what == "표":
                zero["재료 0개" if not sum(total) else
                     "재료 1개" if sum(total) == 1 else "재료 2개 이상"] += 1
                rows_bucket["재료 있는 행 0" if not hit else
                            "재료 있는 행 1" if hit == 1 else
                            "재료 있는 행 2 이상"] += 1
                rows_bucket["경계가 행 안에 든 표 (행2+ ≥ 1)"
                            if many else
                            "경계가 모두 행 사이 (행2+ = 0)"] += 1
                rows_bucket["안행 0 — 경계가 전부 행 머리" if not inner else
                            "안행 ≥ 1 — 행 안에 든 경계가 있다"] += 1
                rows_bucket["겹침 0 — 한 넘김을 한 칸만 적었다" if not dup else
                            "겹침 ≥ 1 — 여러 칸이 같은 넘김을 적었다"] += 1
            else:
                zero["표 아님 — 재료 0개" if not sum(total)
                     else "표 아님 — 재료 1개 이상"] += 1
            kind["원천 %s" % label.source] += 1
            print("%-34s %-10s %5s %4d %-5s %5s %5d %5d %6d %7s %5s %6d %6s %6d %5s %-10s"
                  % (os.path.basename(path)[:34], label.path,
                     "%d-%d" % label.span, width, what,
                     count if tables else "—", total[0], total[1], total[2],
                     ("%d/%d" % (hit, count)) if tables else "—",
                     many if tables else "—", most,
                     heads if tables else "—", inner,
                     dup if tables else "—", label.source))
    print("-" * 152)
    print("문서 %d개 (주어진 %d · 읽기 실패 %d)"
          % (docs["읽음"], len(found), len(broken)))
    print()
    print("## ① 폭 분포 — **분모를 둘로 가려 찍는다**")
    for name in ("걸친 블록 전체", "범위 표식이 나간 것"):
        whole = sum(bands[name].values())
        print("  %s — 합 %d" % (name, whole))
        for key, _low, _high in BANDS:
            print("     폭 %-8s %5d / %d" % (key, bands[name][key], whole))
        ten = sum(n for key, n in bands[name].items()
                  if key in ("10–29", "30 이상"))
        nine = ten + bands[name]["5–9"]
        print("     폭 ≥ 10 (덮는 쪽 > 10)   %5d / %d" % (ten, whole))
        print("     폭 ≥ 5  (참고)           %5d / %d" % (nine, whole))
    print()
    print("## ② 폭 ≥ 10 블록의 종류와 재료")
    whole = sum(n for key, n in kind.items() if key in ("표", "문단", "없음"))
    for key in sorted(kind):
        print("  %-22s %5d / %d" % (key, kind[key], whole))
    print("  — 재료 합 (표만, 분모 %d)" % kind["표"])
    for key in ("재료 0개", "재료 1개", "재료 2개 이상"):
        print("     %-14s %5d / %d" % (key, zero[key], kind["표"]))
    for key in ("표 아님 — 재료 0개", "표 아님 — 재료 1개 이상"):
        print("     %-20s %5d / %d"
              % (key, zero[key], whole - kind["표"]))
    print("  — 재료가 있는 **행** 수 (표만, 분모 %d)" % kind["표"])
    for key in ("재료 있는 행 0", "재료 있는 행 1", "재료 있는 행 2 이상"):
        print("     %-18s %5d / %d" % (key, rows_bucket[key], kind["표"]))
    print("  — 경계가 **행 사이**에 오는가 (표만, 분모 %d)" % kind["표"])
    for key in ("경계가 모두 행 사이 (행2+ = 0)",
                "경계가 행 안에 든 표 (행2+ ≥ 1)",
                "안행 0 — 경계가 전부 행 머리",
                "안행 ≥ 1 — 행 안에 든 경계가 있다",
                "겹침 0 — 한 넘김을 한 칸만 적었다",
                "겹침 ≥ 1 — 여러 칸이 같은 넘김을 적었다"):
        print("     %-36s %5d / %d" % (key, rows_bucket[key], kind["표"]))
    for path, why in broken:
        print("  읽기 실패 %s — %s" % (os.path.basename(path), why))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
