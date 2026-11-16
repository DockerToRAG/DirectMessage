# -*- coding: utf-8 -*-
"""캡션 귀속(D7a)을 정답지로 채점한다.

## 기대값을 정답지에서 유도한다

캡션 목록을 손으로 적으면 정답지에 맞춘 하드코딩이 된다 (AGENTS.md §6.5).
정답지가 캡션을 **두 모양으로만** 내놓으므로 그 모양을 읽는다.

    *그림 1-1. 하우징 외형도*          ← 기울임 한 줄, **바로 위가 이미지**
    **표 1. 보어별 기본 사양**         ← 굵게 한 줄, **바로 아래가 GFM 표**

두 관문(위가 이미지 · 아래가 표)이 꼭 필요하다. 실측으로 걸러낸 것:

    L1_naive_spec:149  *공급 전압이 3.13 V 미만으로…*   ← 인용 안의 강조. 위가 `>` 줄
    L2_complex:197     **중첩 표 6-1** (표 6 · 정기 점검)  ← 줄 전체가 굵지 않다

앞의 것은 캡션이 아닌 본문 강조이고, 뒤의 것은 정답지가 **중첩 표를 가리키려고
새로 쓴 참조 라벨**이라 원본 문단이 없다. 관문을 빼면 둘 다 "놓친 캡션"으로
집계되어 수치가 거짓이 된다.

## 종류만 보지 않고 **대상까지** 대조한다

라벨의 `kind` 만 맞추면 캡션이 **어느** 표·그림에 붙었는지는 확인되지 않는다.
정답지에서 대상의 성질을 하나씩 더 유도한다.

    그림  정답지 이미지 경로의 확장자   ==  귀속 대상 문단의 `Drawing.target` 확장자
    표    정답지 표의 데이터 행 수      ==  귀속 대상 표의 행 수

확장자는 픽스처가 `.png`/`.jpg` 를 번갈아 쓰기 때문에 실제로 가른다 —
`L1_spec02` 의 한 셀 두 그림이 `fig_b.jpg`·`fig_c.png` 다. 행 수는 앞뒤가 모두
표인 자리를 가른다 — `L2_complex body[76]` 의 앞은 3행, 뒤는 1×1 포장이다.

행 수를 `len(table.rows)` 로 세는 것은 **대상 표 11개에 `vMerge` 가 없기**
때문이다 (실측: `R_eff` 와 행 수가 11개 전부 같다). 열 수는 대조하지 않는다 —
정답지가 `gridSpan` 을 전개하므로 IR 과 애초에 다르다 (`04_check/tables.py`).

## 캡션 하나가 대상 여럿이면 채점에서 뺀다

`L1_naive_spec` 의 `**표 4 및 표 5. 저온 및 고온 특성**` 아래에는 **표가 둘**
있다. 간선이 하나인 지금 모델로는 어느 쪽을 골라도 맞다고도 틀렸다고도 할 수
없으므로 `다중대상` 으로 따로 세고 일치·틀림 어디에도 넣지 않는다.

그 자리를 보려면 **빈 줄을 경계로** 읽어야 한다. 전에는 빈 줄을 통째로
걷어내고 `|` 로 시작하는 줄을 이어 세어, 3 행 + 3 행이 **6 행 한 표**로
합쳐졌다. 그 상태에서는 어느 표를 가리켜도 행 수가 어긋나 `틀림` 이 된다 —
다중 대상이라는 사실 자체가 보이지 않았다.

D7a 는 이 자리에 라벨을 내지 않으므로(선언이 없다) 수치는 그대로 20/20 이다.
**드러나는 것은 D7b 가 들어온 뒤**다.

## 합격 조건

    선언 캡션 수 == 라벨 수        선언을 하나도 흘리지 않았다
    일치 == 라벨 수 (틀림·오탐 0)   낸 라벨이 전부 정답지의 캡션이고 대상도 맞다
    선언이 있는 케이스의 놓침 0

`선언 캡션 수` 는 제품 코드의 상수에서 끌어오지 않고 여기서 문서를 직접 세어
구한다 (`w:name` 이 `caption` 인 문단). 문서의 사실이지 제품의 기대값이 아니다.

`L1_naive_spec` 은 **선언이 0** 이라 놓침이 그대로 남는다. 그 10개는 캡션
스타일 없는 평문 문단이고 D7b(패턴 귀속)의 대상이다 — 정답지가 있으므로
D7b 는 채점 가능하다. `sample.docx` 는 정답지가 없으므로 채점하지 않고 라벨만
출력한다.

사용법:

    PYTHONPATH=03_src python3 04_check/captions.py
"""

from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                          # noqa: E402
from word2md.dla import captions, walk                  # noqa: E402

_ITALIC = re.compile(r"^\*([^*].*?)\*$")
_BOLD = re.compile(r"^\*\*(.+?)\*\*$")
_IMAGE = re.compile(r"^!\[(.*?)\]\((.*?)\)$")
_SEPARATOR = re.compile(r"^\|[\s:|-]*-{3,}[\s:|-]*\|?$")


def _norm(text: str) -> str:
    return "".join(text.split()).replace("**", "").replace("*", "")


def _blocks(lines, start, step):
    """`start` 에서 `step` 방향으로 **빈 줄을 경계로** 덩어리를 끊어 낸다."""
    out, here = [], []
    index = start
    while 0 <= index < len(lines):
        line = lines[index]
        if line:
            here.append(line)
        elif here:
            out.append(here)
            here = []
        index += step
    if here:
        out.append(here)
    return out


def _rows(block) -> int:
    """GFM 표 덩어리의 데이터 행 수. 표가 아니면 0."""
    if not block or not block[0].startswith("|"):
        return 0
    return sum(1 for line in block
               if line.startswith("|") and not _SEPARATOR.match(line))


def _gold(path: str):
    """정답지의 캡션 → (종류, 대상의 성질, 대상 수).

    **빈 줄이 경계다.** 전에는 빈 줄을 통째로 걷어내고 `|` 로 시작하는 줄을
    이어 세었는데, 그러면 캡션 아래의 **표 둘이 한 표로 합쳐진다.** 실측
    `L1_naive_spec` 의 `표 4 및 표 5. 저온 및 고온 특성` 이 3 행 + 3 행을
    6 행으로 세었다. 그 자리를 가리킨 라벨은 어느 표를 골라도 `틀림` 이 된다.

    `대상 수` 가 2 이상이면 **캡션 하나가 표 여럿을 가리킨다.** 지금 모델은
    간선을 하나만 내므로 그 자리는 채점에서 뺀다 — 맞다고도 틀렸다고도 할 수
    없다. 숫자가 우연히 맞는 것을 일치로 세지 않기 위함이다.
    """
    with open(path, "r", encoding="utf-8") as handle:
        lines = [line.strip() for line in handle]

    found = {}
    for index, line in enumerate(lines):
        if not line:
            continue
        match = _ITALIC.match(line)
        if match:
            above = _blocks(lines, index - 1, -1)
            image = _IMAGE.match(above[0][0]) if above else None
            if image:                       # 위가 이미지일 때만 그림 캡션이다
                found[_norm(match.group(1))] = (
                    "figure", os.path.splitext(image.group(2))[1], 1)
            continue
        match = _BOLD.match(line)
        if match:
            below = _blocks(lines, index + 1, 1)
            rows = _rows(below[0]) if below else 0
            if rows:                        # 아래가 표일 때만 표 캡션이다
                count = 1
                for block in below[1:]:
                    if not _rows(block):
                        break
                    count += 1
                found[_norm(match.group(1))] = ("table", rows, count)
    return found


def _target_mark(path: str, paragraphs, tables):
    """귀속 대상에서 정답지와 견줄 성질을 뽑는다. 못 찾으면 `None`."""
    site = tables.get(path)
    if site is not None:
        return len(site.table.rows)
    site = paragraphs.get(path)
    if site is not None:
        for item in site.para.inlines:
            if isinstance(item, ir0.Drawing):
                return os.path.splitext(item.target)[1]
    return None


def _declared(sites) -> int:
    """`w:name` 이 `caption` 인 문단 수. 문서의 사실이다."""
    return sum(1 for site in sites if site.para.style.key == "caption")


def _check(case: str, docx: str, gold=None):
    doc = parse.parse(docx)
    sites = walk.paragraphs(doc)
    tsites = walk.tables(doc)
    labels = captions.attribute(sites, tsites)
    paragraphs = {site.path: site for site in sites}
    tables = {site.path: site for site in tsites}

    if gold is None:
        print("── %s — 정답지 없음, 채점하지 않는다 (라벨 %d개)"
              % (case, len(labels)))
        for item in labels:
            print("   %-20s → %-20s %-7s %-14s %s"
                  % (item.path, item.target or "-", item.kind or "-",
                     item.evidence, item.text))
        return None

    hit = wrong = extra = many = 0
    detail = []
    seen = set()
    for item in labels:
        key = _norm(item.text)
        want = gold.get(key)
        if want is None:
            extra += 1
            detail.append(("오탐", item, "정답지에 없는 캡션", ""))
            continue
        seen.add(key)
        if want[2] > 1:
            # 캡션 하나가 대상 여럿을 가리킨다. 간선이 하나인 지금 모델로는
            # 맞다고도 틀렸다고도 할 수 없다. **행 수가 우연히 맞는 것을
            # 일치로 세지 않는다.**
            many += 1
            detail.append(("다중대상", item, "대상 %d개" % want[2], "채점 제외"))
            continue
        mark = _target_mark(item.target, paragraphs, tables)
        if item.kind != want[0]:
            wrong += 1
            detail.append(("틀림", item, "종류", "정답=%s" % want[0]))
        elif mark != want[1]:
            wrong += 1
            detail.append(("틀림", item, "대상", "정답=%r 대상=%r"
                           % (want[1], mark)))
        else:
            hit += 1
    missed = [key for key in gold if key not in seen]

    declared = _declared(sites)
    print("%-17s %4d %6d %5d %5d %5d %5d %5d %5d"
          % (case, declared, len(gold), len(labels), hit, many, wrong,
             len(missed), extra))
    for name, item, what, note in detail:
        print("   %s %-18s %-9s %s %s  %s"
              % (name, item.path, what, note, item.evidence, item.text))
    for key in missed:
        print("   놓침 %-9s %s" % (gold[key][0], key))
    return (declared, len(gold), len(labels), hit, many, wrong,
            len(missed), extra)


def main() -> int:
    print("%-17s %4s %6s %5s %5s %5s %5s %5s %5s"
          % ("케이스", "선언", "정답지", "라벨", "일치", "다중", "틀림",
             "놓침", "오탐"))
    rows = []
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        docx = os.path.join(ROOT, "00_test", case + ".docx")
        if os.path.exists(docx):
            rows.append(_check(case, docx, _gold(golden)))

    total = [sum(row[i] for row in rows) for i in range(8)]
    print("%-17s %4d %6d %5d %5d %5d %5d %5d %5d" % ("합계", *total))
    print()

    extra = os.path.join(ROOT, "00_test", "sample", "sample.docx")
    if os.path.exists(extra):
        _check("sample", extra)
        print()

    kept = all(row[0] == row[2] for row in rows)
    # 다중대상은 **틀림이 아니다.** 일치와 함께 "흘리지 않은" 쪽에 센다.
    clean = total[5] == 0 and total[7] == 0 and total[3] + total[4] == total[2]
    recall = all(row[6] == 0 for row in rows if row[0])
    print("선언을 흘리지 않았다: %s" % ("예" if kept else "**아니다**"))
    print("낸 라벨이 전부 맞다 (틀림·오탐 0): %s"
          % ("예" if clean else "**아니다**"))
    print("선언이 있는 케이스의 놓침 0: %s" % ("예" if recall else "**아니다**"))
    print("다중대상 %d건 — 캡션 하나가 대상 여럿. 채점에서 뺐다" % total[4])
    print("정답지 캡션 %d개 중 %d개 귀속 — 남은 %d개는 선언이 없다 (D7b 대상)"
          % (total[1], total[3] + total[4], total[6]))
    return 0 if kept and clean and recall else 1


if __name__ == "__main__":
    raise SystemExit(main())
