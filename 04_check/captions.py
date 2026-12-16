# -*- coding: utf-8 -*-
"""캡션 귀속(D7a)을 정답지로 채점한다.

## 기대값을 정답지에서 유도한다

캡션 목록을 손으로 적으면 정답지에 맞춘 하드코딩이 된다 (AGENTS.md §6.5).
정답지가 캡션을 **두 모양으로만** 내놓으므로 그 모양을 읽는다.

    *그림 1-1. 하우징 외형도*          ← 기울임 한 줄, **바로 위가 이미지**
    **표 1. 보어별 기본 사양**         ← 굵게 한 줄, **바로 아래가 GFM 표**

그림 캡션은 바로 위가 **글자 문단 한 줄이고 그 위가 이미지**일 때도 읽는다
(D-166 · Q4) — 떠 있는 그림이 첫 글자보다 앞에 놓인 대상 문단은 그림 줄 ·
글자 줄로 나뉘어 나가므로 글자 줄이 그림과 캡션 사이에 낀다. 바로 위가 글자
문단이 아니면 열지 않는다 (`_split_figure`).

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

## 합격 조건

    선언 캡션 수 == 라벨 수        선언을 하나도 흘리지 않았다
    일치 == 라벨 수 (틀림·오탐 0)   낸 라벨이 전부 정답지의 캡션이고 대상도 맞다
    선언이 있는 케이스의 놓침 0

`선언 캡션 수` 는 제품 코드의 상수에서 끌어오지 않고 여기서 문서를 직접 세어
구한다 (`w:name` 이 `caption` 인 문단). 문서의 사실이지 제품의 기대값이 아니다.

## 캡션 하나가 대상 여럿이면 채점에서 뺀다

`L1_naive_spec` 의 `**표 4 및 표 5. 저온 및 고온 특성**` 아래에는 **표가 둘**
있다. 간선이 하나인 지금 모델로는 어느 쪽을 골라도 맞다고도 틀렸다고도 할 수
없으므로 `다중대상` 으로 따로 세고 일치·틀림 어디에도 넣지 않는다. 그 자리를
보려면 `_gold` 가 **빈 줄을 경계로** 읽어야 한다 (아래).

## 두 채널을 **따로** 채점한다

D7a 는 선언이고 D7b 는 추론이다. 한 표에 합치면 추론의 오류가 선언의 수치에
섞인다. 그래서 표를 두 벌 내고 합격 조건도 따로 둔다.

| | D7a 선언 | D7b 패턴 |
|---|---|---|
| 합격 | 선언 수 == 라벨 수 · 틀림·오탐 0 · 놓침 0 | **오탐 0** |
| 보고 | — | P/R · `caption_of` 정확도 |

**D7b 의 수치는 전부 학습 집합 정확도다.** 규칙을 만들 때 본 바로 그 문서로
재고 있으므로, 일반화 성능이 아니다. 숨기지 말고 그렇게 적는다.

D7b 가 간선을 만들지 못한 자리(`미귀속`)는 **틀림이 아니다.** 캡션이라는 판정은
맞고 대상만 비운 것이다 — 명세가 "앞뒤 양쪽이 후보이거나 후보가 없으면 잇지
않는다" 로 정했다. 그래서 P/R 에는 들어가고 `caption_of` 정확도에서는 빠진다.

`sample.docx` 는 정답지가 없으므로 채점하지 않고 라벨만 출력한다.

## 합성 증인 — **F-78** (표로 나가는 퇴화 표의 캡션)

캡션을 표 앞뒤로 가르는 것은 **표로 나가는 표**다 — `data` 이거나, 퇴화
표인데 풀지 않는 것(`unwrap` 이 없다 · D-91). 가르는 조건이 `data` 에만
묶여 있으면 선이 있어 표로 나가는 퇴화 표의 캡션이 **어느 갈래에서도
나가지 않는다** — D-92 가 "표로 나가는가" 를 `unwrap` 으로 읽기로 정했는데
그 한 자리가 빠졌던 것이다. 바뀐 자리가 상시 집합 밖의 문서에만
있었으므로 합성한다 (`05_external/DEFECTS.md` F-78).

    선이 있는 1행 × 3열 표 · 그 **아래**에 선언된 캡션
    → `**표 9. 선이 있는 한 행 표**` 가 표 **위에 한 번** 나간다

캡션을 표 아래에 둔 까닭: M2′ 가 옮긴 **배치된 순서**로 가르는지도 함께
본다. 원문 경로 순서로 가르면 캡션이 표 뒤로 간다.

## 합성 증인 — **D-153** (캡션이 제목 선언보다 우선한다)

제목 라벨이 붙은 문단(선언 · 추론)이 캡션 꼴이고, D7b 짝짓기로 짝이 있고,
그 짝을 다른 캡션이 다투지 않을 때만 캡션이다. 정답지 네 문서에는 그런
자리가 없으므로 합성한다. 기댓값은 `D153` 에 글자로 적었다.

사용법:

    PYTHONPATH=03_src python3 04_check/captions.py
"""

from __future__ import annotations

import atexit
import glob
import os
import re
import shutil
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, materialize, parse             # noqa: E402
from word2md.__main__ import convert                    # noqa: E402
from word2md.dla import captions, walk                  # noqa: E402
from word2md.dla import tables as dtables               # noqa: E402
from word2md.dla import pipeline                        # noqa: E402


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리(`w2m_*`)에 쓰면 검사 모음 두 벌을 함께 돌릴 때
    서로의 파일을 덮어 거짓 빨간불이 난다 (Q-59a C1)."""
    where = tempfile.mkdtemp(prefix="w2m_captions_")
    atexit.register(shutil.rmtree, where, True)
    return where


_ITALIC = re.compile(r"^\*([^*].*?)\*$")
_BOLD = re.compile(r"^\*\*(.+?)\*\*$")
_IMAGE = re.compile(r"^!\[(.*?)\]\((.*?)\)$")
_SEPARATOR = re.compile(r"^\|[\s:|-]*-{3,}[\s:|-]*\|?$")


def _norm(text: str) -> str:
    return "".join(text.split()).replace("**", "").replace("*", "")


# 정답지 글의 막음 — 본문 글자의 `$` · `*` · `_` 는 E 가 `\` 로 막는다 (D-170).
# 글자 `\` 는 바로 뒤가 ASCII 문장부호일 때 `\\` 로 막는다 (D-170 보탬 ①).
# CommonMark 의 역슬래시 이스케이프대로 그 글자로 읽는다
_ESCAPED = re.compile(r"\\([$*_\\])")


def _gold_text(text: str) -> str:
    """정답지 캡션 글 → 견줄 열쇠. 막음을 글자로 읽고 `_norm` 한다."""
    return _norm(_ESCAPED.sub(r"\1", text))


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


# 글자 문단이 아닌 줄의 머리 — 제목 · 표 · 인용 · 그림 · 목록 · 울타리 ·
# 수식 블록 · 쪽 표지 · 각주 정의
_BLOCK_MARK = re.compile(r"^(?:#|\||>|!\[|[-*+]\s|\d+[.)]\s|```|~~~|\$\$|"
                         r"\[Page_|\[\^)")


def _split_figure(above):
    """기울임 줄 위가 **글자 문단 한 줄 · 그 위가 이미지**인가 (D-166 · Q4).

    `above` 는 `_blocks` 가 위로 끊어 낸 덩어리 열이다. 바로 위 덩어리가 한
    줄이고 블록 표지로 시작하지 않으며 그 자신이 캡션 꼴(줄 전체 기울임 ·
    굵게)도 아닐 때만 그 위 덩어리를 본다. 맞으면 이미지 줄의 `_IMAGE`
    매치이고 아니면 `None` 이다.
    """
    if len(above) < 2 or len(above[0]) != 1:
        return None
    text = above[0][0]
    if _BLOCK_MARK.match(text) or _ITALIC.match(text) or _BOLD.match(text):
        return None
    return _IMAGE.match(above[1][0])


def _gold(path: str):
    """정답지의 캡션 → (종류, 대상의 성질, 대상 수).

    **빈 줄이 경계다.** 전에는 빈 줄을 통째로 걷어내고 `|` 로 시작하는 줄을
    이어 세었는데, 그러면 캡션 아래의 **표 둘이 한 표로 합쳐진다.** 실측
    `L1_naive_spec` 의 `표 4 및 표 5. 저온 및 고온 특성` 이 3 행 + 3 행을
    6 행으로 세어, 3 행 표를 가리킨 라벨이 `틀림` 으로 집계됐다.

    `대상 수` 가 2 이상이면 **캡션 하나가 표 여럿을 가리킨다.** 지금 모델은
    간선을 하나만 내므로 그 자리는 `caption_of` 정확도에서 뺀다 — 맞다고도
    틀렸다고도 할 수 없다. 숫자가 우연히 맞는 것을 일치로 세지 않기 위함이다.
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
            top = above[0][0] if above else ""
            # 위가 이미지(또는 D-166 의 나뉜 대상)일 때만 그림 캡션이다
            image = _IMAGE.match(top) or _split_figure(above)
            if image:
                found[_gold_text(match.group(1))] = (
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
                found[_gold_text(match.group(1))] = ("table", rows, count)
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


def _scope(gold, sites):
    """D7b 가 **닿을 수 있는** 정답지 캡션.

    역할이 선언된 문단은 D7a 의 몫이고 D7b 는 애초에 건드리지 않는다. 그것을
    D7b 의 `놓침` 으로 세면 재현율이 거짓이 된다 — 실측으로 `10/30 = 0.333`
    이 나왔는데, 나머지 20 은 D7a 가 이미 20/20 으로 맞힌 것이다.

    분모를 **문서의 사실**로 정한다. 우리 출력이 아니라 `style` 선언이
    가르므로 순환이 아니다.
    """
    by_text = {}
    for site in sites:
        by_text.setdefault(_norm(site.text.strip()), site)
    return {key for key in gold
            if key in by_text and not captions._declared(by_text[key])}


def _declared(sites) -> int:
    """`w:name` 이 `caption` 인 문단 수. 문서의 사실이다."""
    return sum(1 for site in sites if site.para.style.key == "caption")


def _labels(sites, tsites, source: str):
    if source == "declared":
        return captions.attribute(sites, tsites)
    # D7b 는 `table/grid` 안인지 알아야 한다 (`D1 ≺ D7b`). 파이프라인을 돌리지
    # 않고 채점하므로 여기서 D1 을 직접 부른다.
    return captions.pattern(sites, tsites, dtables.classify(tsites),
                            captions.attribute(sites, tsites))


def _check(case: str, docx: str, gold=None, source: str = "declared"):
    doc = parse.parse(docx)
    sites = walk.paragraphs(doc)
    tsites = walk.tables(doc)
    labels = _labels(sites, tsites, source)
    paragraphs = {site.path: site for site in sites}
    tables = {site.path: site for site in tsites}

    if gold is None:
        print("── %s — 정답지 없음, 채점하지 않는다 (라벨 %d개)"
              % (case, len(labels)))
        for item in labels:
            print("   %-20s → %-20s %-7s %-24s %s"
                  % (item.path, item.target or "-", item.kind or "-",
                     item.evidence, item.text))
        return None

    reach = _scope(gold, sites) if source == "pattern" else set(gold)

    hit = wrong = extra = loose = many = 0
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
        if not item.target:
            # 간선을 만들지 않은 자리. **틀림이 아니다** — 캡션 판정은 맞고
            # 대상만 비웠다 (명세: 후보가 둘이거나 없으면 잇지 않는다).
            loose += 1
            detail.append(("미귀속", item, "간선 없음", "정답=%s" % want[0]))
            continue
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
    missed = [key for key in reach if key not in seen]

    declared = _declared(sites)
    print("%-17s %4d %6d %5d %5d %5d %5d %5d %5d %5d"
          % (case, declared, len(reach), len(labels), hit, loose, many,
             wrong, len(missed), extra))
    for name, item, what, note in detail:
        print("   %s %-18s %-9s %s %s  %s"
              % (name, item.path, what, note, item.evidence, item.text))
    for key in sorted(missed):
        print("   놓침 %-9s %s" % (gold[key][0], key))
    return (declared, len(reach), len(labels), hit, loose, many, wrong,
            len(missed), extra)


# `정답지` 열은 **그 채널이 닿을 수 있는** 캡션 수다. D7a 는 전부, D7b 는
# 역할 선언이 없는 것만 (`_scope`).
_HEAD = ("케이스", "선언", "정답지", "라벨", "일치", "미귀속", "다중",
         "틀림", "놓침", "오탐")


def _run(source: str):
    print("%-17s %4s %6s %5s %5s %5s %5s %5s %5s %5s" % _HEAD)
    rows = []
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        docx = os.path.join(ROOT, "00_test", case + ".docx")
        if os.path.exists(docx):
            rows.append(_check(case, docx, _gold(golden), source))
    total = [sum(row[i] for row in rows) for i in range(9)]
    print("%-17s %4d %6d %5d %5d %5d %5d %5d %5d %5d" % ("합계", *total))

    extra = os.path.join(ROOT, "00_test", "sample", "sample.docx")
    if os.path.exists(extra):
        print()
        _check("sample", extra, None, source)
    return rows, total


def _levels(nodes):
    """레벨마다 (경로 → 블록 색인). 셀 안의 캡션까지 보려면 재귀해야 한다."""
    blocks = materialize._blocks(nodes)
    yield {root.path: index for index, (root, _) in enumerate(blocks)}
    for _, kids in blocks:
        if kids:
            yield from _levels(kids)


def _gold_side(path: str):
    """정답지에서 각 캡션이 대상의 **위**인가 아래인가.

    `_gold` 와 같은 줄을 읽지만 묻는 것이 다르다 — `_gold` 는 "무엇을
    가리키나", 이쪽은 "어디에 있나" 다.
    """
    with open(path, "r", encoding="utf-8") as handle:
        lines = [line.strip() for line in handle]

    found = {}
    for index, line in enumerate(lines):
        if not line:
            continue
        bold = _BOLD.match(line)
        if bold:
            below = _blocks(lines, index + 1, 1)
            above = _blocks(lines, index - 1, -1)
            if below and below[0][0].startswith("|"):
                found[_gold_text(bold.group(1))] = "above"
            elif above and above[0][0].startswith("|"):
                found[_gold_text(bold.group(1))] = "below"
            continue
        italic = _ITALIC.match(line)
        if italic:
            above = _blocks(lines, index - 1, -1)
            if above and (above[0][0].startswith("![")
                          or _split_figure(above)):
                found[_gold_text(italic.group(1))] = "below"
    return found


def _placement():
    """M2′ 배치를 정답지와 대조한다. **자리**를 본다.

    귀속(`caption_of`)이 맞아도 자리가 틀리면 출력이 틀린다. 정답지는 표
    캡션을 표 **위**에, 그림 캡션을 그림 **아래**에 두므로 그 쪽을 그대로
    대조한다 — 우리 규칙을 되읽는 것이 아니라 정답지를 읽는다.

    **블록 단위로 본다.** 표는 셀을 데리고 있으므로 노드 색인으로 보면 캡션과
    표 사이에 셀이 끼어 "떨어짐" 이 된다.
    """
    print("%-20s %6s %6s %6s" % ("케이스", "일치", "어긋남", "불가"))
    good = bad = skip = 0
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        docx = os.path.join(ROOT, "00_test", case + ".docx")
        if not os.path.exists(docx):
            continue
        gold = _gold_side(golden)
        doc = parse.parse(docx)
        out = pipeline.run(doc)
        labels = out.captions
        nodes = materialize.apply(out.refined, out.tables,
                                  walk.tables(doc)).nodes
        maps = list(_levels(nodes))
        hit = miss = none = 0
        for item in labels:
            if not item.target:
                continue
            want = gold.get(_norm(item.text))
            if want is None:
                none += 1
                continue
            index = next((m for m in maps
                          if item.path in m and item.target in m), None)
            if index is None:
                none += 1
                continue
            if index[item.path] + 1 == index[item.target]:
                side = "above"
            elif index[item.target] + 1 == index[item.path]:
                side = "below"
            else:
                side = "떨어짐"
            if side == want:
                hit += 1
            else:
                miss += 1
                print("   어긋남 %-22s %-7s 결과=%-7s 정답지=%s"
                      % (item.path, item.kind, side, want))
        print("%-20s %6d %6d %6d" % (case[:20], hit, miss, none))
        good += hit
        bad += miss
        skip += none
    print("%-20s %6d %6d %6d" % ("합계", good, bad, skip))
    return good, bad, skip


# ── F-78 증인의 기댓값. **글자로 적는다** ────────────────────────────
#
# 쪽 표식을 뺀 뒤의 **빈 줄 아닌 줄** 전부다 — 출력에 머리글은 없다 (D-151)
F78 = (
    "머리 문단이다.",
    "**표 9. 선이 있는 한 행 표**",
    "|  |  |  |",
    "| --- | --- | --- |",
    "| 하나 | 둘 | 셋 |",
    "끝 문단.",
)

_W_TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
            'content-types"><Default Extension="xml" ContentType='
            '"application/xml"/><Override PartName="/word/document.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.'
            'wordprocessingml.document.main+xml"/></Types>')
_W_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
           '2006/relationships"><Relationship Id="rId1" Type="http://schemas.'
           'openxmlformats.org/officeDocument/2006/relationships/'
           'officeDocument" Target="word/document.xml"/></Relationships>')
_W_STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
             'wordprocessingml/2006/main">'
             '<w:style w:styleId="Caption"><w:name w:val="caption"/>'
             '</w:style></w:styles>')
_W_HEAD = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/'
           'wordprocessingml/2006/main"><w:body>')
_W_TAIL = "</w:body></w:document>"
# 선을 표 속성에 직접 둔다 — 퇴화 표가 풀리지 않을 근거다 (D-91 (나))
_W_LINE = '<w:%s w:val="single" w:sz="4" w:space="0" w:color="auto"/>'


def _w_para(body: str, style: str = "") -> str:
    pr = '<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style if style else ""
    return ('<w:p>' + pr + '<w:r><w:t xml:space="preserve">%s</w:t>'
            '</w:r></w:p>' % body)


def _w_cell(body: str) -> str:
    return "<w:tc>" + _w_para(body) + "</w:tc>"


def _f78_doc() -> str:
    """F-78 증인 — 선이 있어 **표로 나가는** 1행 퇴화 표와 그 아래의 캡션."""
    borders = ("<w:tblBorders>"
               + "".join(_W_LINE % side for side in (
                   "top", "left", "bottom", "right", "insideH", "insideV"))
               + "</w:tblBorders>")
    grid = "<w:tblGrid>" + '<w:gridCol w:w="2000"/>' * 3 + "</w:tblGrid>"
    body = "".join((
        _w_para("머리 문단이다."),
        "<w:tbl><w:tblPr>" + borders + "</w:tblPr>" + grid
        + "<w:tr>" + _w_cell("하나") + _w_cell("둘") + _w_cell("셋")
        + "</w:tr></w:tbl>",
        _w_para("표 9. 선이 있는 한 행 표", style="Caption"),
        _w_para("끝 문단."),
    ))
    where = _scratch()
    path = os.path.join(where, "f78.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", _W_TYPES)
        zf.writestr("_rels/.rels", _W_RELS)
        zf.writestr("word/styles.xml", _W_STYLES)
        zf.writestr("word/document.xml", _W_HEAD + body + _W_TAIL)
    return path


def check_f78() -> int:
    """F-78 — 표로 나가는 퇴화 표의 캡션이 표 **위에 한 번** 나간다."""
    markdown, _ = convert(_f78_doc())
    got = tuple(line for line in markdown.split("\n")
                if line.strip() and not line.startswith("[Page_"))
    print()
    print("══ 합성 증인 — F-78 (표로 나가는 퇴화 표의 캡션) ══")
    for line in got:
        print("   %s" % line)
    ok = got == F78
    if not ok:
        print()
        print("실패 — 줄이 %s 다 (기대 %s)" % (list(got), list(F78)))
    print()
    print("F-78 증인 일치: %s" % ("예" if ok else "**아니다**"))
    return 0 if ok else 1


# ── D-153 증인의 기댓값. **글자로 적는다** ───────────────────────────
#
# `(경로, 태그, 캡션의 대상)` — 제목 라벨이 붙은 캡션 꼴 문단과 꼴 아닌 선언
# 제목 하나, 다툼에 쓴 선언 캡션 하나다. 제목은 대상이 빈 글자다.
D153 = (
    ("body[5]", "caption", "body[4]"),    # (가) 선언 + 꼴 + 그림 바로 앞
    ("body[7]", "caption", "body[8]"),    # (나) 선언 + 꼴 + 표 바로 뒤
    ("body[10]", "caption", "body[11]"),  # (다) 추론 + 대문자 꼴 + 그림
    ("body[13]", "caption", "body[14]"),  # (라) 선언 + 키릴 대문자 꼴 + 표
    ("body[16]", "heading", ""),          # (마) 꼴인데 짝이 없다
    ("body[19]", "heading", ""),          # (바) 꼴 아닌 선언 · 그림 바로 뒤
    ("body[21]", "heading", ""),          # (사) 짝을 이미 캡션인 것이 다툰다
    ("body[23]", "caption", "body[22]"),  #      그 캡션 (D7a 선언)
    ("body[25]", "heading", ""),          # (아) 짝을 같은 규칙의 후보가 다툰다
    ("body[27]", "heading", ""),          # (자) 그 후보
)
_W_STYLES_D153 = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                  '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
                  'wordprocessingml/2006/main">'
                  '<w:style w:styleId="Heading2"><w:name w:val="heading 2"/>'
                  '</w:style>'
                  '<w:style w:styleId="Caption"><w:name w:val="caption"/>'
                  '</w:style></w:styles>')
# 본문 크기(`sz` 22)와 중위 길이를 정하는 긴 문단. 추론 제목(다)이 길이
# 관문을 지나려면 긴 문단이 짧은 문단보다 많아야 한다
_W_LONG = ("이 문단은 본문이다. 본문 크기와 중위 길이의 바탕이 되도록 충분히 "
           "길게 적었고 캡션이나 제목의 신호는 주지 않았다.")


def _w_sized(body: str, size: int) -> str:
    return ('<w:p><w:r><w:rPr><w:sz w:val="%d"/></w:rPr>' % size
            + '<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % body)


def _w_image() -> str:
    """그림 문단 — `w:drawing` 안의 `wp:inline` 하나. 관계는 없어도 된다."""
    return ('<w:p><w:r><w:drawing><wp:inline xmlns:wp="http://schemas.'
            'openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
            '<wp:extent cx="9525" cy="9525"/><wp:docPr id="1" name="그림 1"/>'
            "</wp:inline></w:drawing></w:r></w:p>")


def _w_table(*texts: str) -> str:
    return ("<w:tbl><w:tr>" + _w_cell(texts[0]) + _w_cell(texts[1])
            + "</w:tr><w:tr>" + _w_cell(texts[2]) + _w_cell(texts[3])
            + "</w:tr></w:tbl>")


def _d153_doc() -> str:
    """D-153 증인 문서. 경로는 `D153` 의 주석과 같다."""
    long = _w_sized(_W_LONG, 22)
    body = "".join((
        long, long, long, long,                                 # body[0..3]
        _w_image(),                                             # body[4]
        _w_para("Figure 1. 선언 그림 캡션", style="Heading2"),     # body[5]
        long,                                                   # body[6]
        _w_para("Table 2. 선언 표 캡션", style="Heading2"),        # body[7]
        _w_table("가", "나", "다", "라"),                         # body[8]
        long,                                                   # body[9]
        _w_sized("FIGURE 3. 추론 그림 캡션", 32),                  # body[10]
        _w_image(),                                             # body[11]
        long,                                                   # body[12]
        _w_para("ТАБЛИЦА 4. Кириллица", style="Heading2"),       # body[13]
        _w_table("마", "바", "사", "아"),                         # body[14]
        long,                                                   # body[15]
        _w_para("Table 5. 짝 없는 표 제목", style="Heading2"),     # body[16]
        long,                                                   # body[17]
        _w_image(),                                             # body[18]
        _w_para("개요", style="Heading2"),                       # body[19]
        long,                                                   # body[20]
        _w_para("Table 6. 다투는 제목", style="Heading2"),         # body[21]
        _w_table("자", "차", "카", "타"),                         # body[22]
        _w_para("표 7. 이미 캡션", style="Caption"),               # body[23]
        long,                                                   # body[24]
        _w_para("Table 8. 앞 제목", style="Heading2"),            # body[25]
        _w_table("파", "하", "거", "너"),                         # body[26]
        _w_para("Table 9. 뒤 제목", style="Heading2"),            # body[27]
        long,                                                   # body[28]
    ))
    where = _scratch()
    path = os.path.join(where, "d153.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", _W_TYPES)
        zf.writestr("_rels/.rels", _W_RELS)
        zf.writestr("word/styles.xml", _W_STYLES_D153)
        zf.writestr("word/document.xml", _W_HEAD + body + _W_TAIL)
    return path


def check_d153() -> int:
    """D-153 — 캡션 꼴 · 짝 · 다툼 없음일 때만 제목이 캡션이 된다."""
    nodes = {node.path: node
             for node in pipeline.run(parse.parse(_d153_doc())).refined}
    got = tuple((path, nodes[path].tag, nodes[path].target)
                if path in nodes else (path, "-", "")
                for path, _, _ in D153)
    print()
    print("══ 합성 증인 — D-153 (캡션이 제목 선언보다 우선한다) ══")
    for row in got:
        print("   %-10s %-8s %s" % (row[0], row[1], row[2] or "-"))
    ok = got == D153
    if not ok:
        print()
        print("실패 — %s 다 (기대 %s)" % (list(got), list(D153)))
    print()
    print("D-153 증인 일치: %s" % ("예" if ok else "**아니다**"))
    return 0 if ok else 1


def main() -> int:
    print("══ D7a — 스타일 선언 ══")
    rows, total = _run("declared")
    kept = all(row[0] == row[2] for row in rows)
    clean = total[6] == 0 and total[8] == 0 and total[3] + total[5] == total[2]
    recall = all(row[7] == 0 for row in rows if row[0])
    print()
    print("선언을 흘리지 않았다: %s" % ("예" if kept else "**아니다**"))
    print("낸 라벨이 전부 맞다 (틀림·오탐 0): %s"
          % ("예" if clean else "**아니다**"))
    print("선언이 있는 케이스의 놓침 0: %s" % ("예" if recall else "**아니다**"))

    print()
    print("══ D7b — 글자 패턴 (**추론**) ══")
    _, btot = _run("pattern")
    gold, labels = btot[1], btot[2]
    hit, loose, many, wrong = btot[3], btot[4], btot[5], btot[6]
    false = btot[8]
    found = hit + loose + many + wrong
    edges = hit + wrong
    print()
    print("캡션 판정   P = %d/%d = %.3f   R = %d/%d = %.3f"
          % (found, labels, found / labels if labels else 1.0,
             found, gold, found / gold if gold else 1.0))
    print("            R 의 분모는 **역할 선언이 없는** 정답지 캡션 수다 —")
    print("            선언이 있는 것은 D7a 의 몫이고 D7b 는 건드리지 않는다")
    print("caption_of  정확도 = %d/%d = %.3f   (채점 가능한 간선 %d건 기준."
          "  다중대상 %d건 제외)"
          % (hit, edges, hit / edges if edges else 1.0, edges, many))
    print("미귀속 %d건 — 간선을 만들지 않은 자리. 진단이 보고한다" % loose)
    print("다중대상 %d건 — 캡션 하나가 대상 여럿. 채점에서 뺐다" % many)
    print("**학습 집합 정확도다.** 규칙을 만들 때 본 문서로 잰 값이고")
    print("일반화 성능이 아니다. 정답지가 있는 문서가 이것뿐이다.")
    print()
    print("tuned_on — 어느 픽스처를 보고 만든 규칙인가")
    for rule, where in sorted(captions.TUNED_ON.items()):
        print("   %-20s %s" % (rule, " · ".join(where)))

    tight = false == 0 and wrong == 0
    print()
    print("D7b 오탐·틀림 0: %s" % ("예" if tight else "**아니다**"))

    print()
    print("══ M2′ 배치 — 정답지의 **자리**와 대조 ══")
    good, miss, none = _placement()
    print()
    print("M2′ 배치 어긋남 0: %s" % ("예" if miss == 0 else "**아니다**"))
    # **증인을 조건식 뒤에 두지 않는다.** `and` 의 앞이 거짓이면 증인을
    # 부르지도 않는다 — 정답지 채점과 따로 부르고 따로 센다
    witness = check_f78()
    d153 = check_d153()
    return 0 if (kept and clean and recall and tight and miss == 0
                 and not witness and not d153) else 1


if __name__ == "__main__":
    raise SystemExit(main())
