# -*- coding: utf-8 -*-
"""제목 라벨을 정답지로 채점한다.

## 왜 경로를 따로 끄는가

실측: 정답지 네 문서의 제목 61개가 **전부 선언 경로를 가진다** (미선언 0).
그래서 추론 경로는 **맞출 대상이 0건**이고, 그대로는 채점할 수 없다.

선언 경로를 끄면 같은 정답지가 추론 경로의 정답지가 된다. 문서가 수준을
선언하지 않았을 때 서식과 글자만으로 어디까지 되찾는지를 재는 것이고,
`sample.docx` 처럼 정답지가 없는 실문서에서 기대할 수 있는 상한이다.

## 증인 — **U-2 규칙 ①** (점수와 달리 실패를 만든다)

채점은 정답지 네 문서로만 하므로 **표 안의 판정을 덮지 못한다** — 그 네
문서에 해체 대상 표의 셀에서 추론으로 올라온 제목이 0건이다. 그래서
기댓값을 **글자로 적은** 합성 증인을 둔다 (AGENTS.md §6.5).

증인이 묻는 것 셋.

    ① 표 안 · 선언 없음    굵은 짧은 문단   → **제목이 아니다** (규칙 ①)
    ② 표 안 · 선언 있음    `heading 2`     → **제목이다** (선언은 남는다)
    ③ 표 밖 · 선언 없음    같은 굵은 문단   → **제목이다**

③ 이 변이를 잡는다 — 추론 경로를 통째로 지우면 ③ 이 깨지고, 표 안의
예외를 되살리면 ① 이 깨진다. 둘을 한 문서에 담아 **표라는 조건** 하나만
다르게 뒀다.

사용법:

    PYTHONPATH=03_src python3 04_check/headings.py
"""

from __future__ import annotations

import glob
import os
import re
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                    # noqa: E402
from word2md.dla import headings, pipeline, stats, walk      # noqa: E402

_HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*$")

# ── 증인의 기댓값. **글자로 적는다** ─────────────────────────────────
#
# `(경로, 수준, 출처)` — 제목이 되는 자리 전부다. 표 안의 굵은 문단
# (`body[3].r0c0[0]`)이 **여기 없다**는 것이 규칙 ① 이다
# 수준은 **상대값**이다 (`tier - base + 1`). 추론이 올린 `body[2]` 가
# 최상위를 들고 있고 선언된 `heading 2` 는 그 한 칸 아래이므로 h2 다 —
# 표 안의 추론 제목이 사라져도 `base` 는 움직이지 않는다 (같은 눈금이었다)
WITNESS = (
    ("body[2]", 1, "inferred"),
    ("body[3].r0c1[0]", 2, "declared"),
)
# 표 안에서 추론으로 올라오면 안 되는 자리
BLOCKED = "body[3].r0c0[0]"


def _norm(text: str) -> str:
    return "".join(text.split()).replace("**", "").replace("*", "")


def _gold(path: str):
    found = {}
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            match = _HEAD.match(line)
            if match:
                found[_norm(match.group(2))] = len(match.group(1))
    return found


def _score(gold, labels):
    """일치 · 수준틀림 · 놓침 · 오탐."""
    got = {}
    for item in labels:
        got.setdefault(_norm(item.text), item.level)
    hit = sum(1 for k, v in gold.items() if got.get(k) == v)
    wrong = sum(1 for k, v in gold.items() if k in got and got[k] != v)
    missed = sum(1 for k in gold if k not in got)
    extra = sum(1 for k in got if k not in gold)
    return hit, wrong, missed, extra


TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
         '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
         'content-types"><Default Extension="xml" ContentType='
         '"application/xml"/><Override PartName="/word/document.xml" '
         'ContentType="application/vnd.openxmlformats-officedocument.'
         'wordprocessingml.document.main+xml"/></Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
        '2006/relationships"><Relationship Id="rId1" Type="http://schemas.'
        'openxmlformats.org/officeDocument/2006/relationships/'
        'officeDocument" Target="word/document.xml"/></Relationships>')
STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
          'wordprocessingml/2006/main">'
          '<w:style w:styleId="Heading2"><w:name w:val="heading 2"/>'
          '</w:style></w:styles>')
HEAD = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/'
        'wordprocessingml/2006/main"><w:body>')
TAIL = "</w:body></w:document>"

# 본문 중위 길이를 올리는 긴 문단. `is_candidate` 의 길이 관문이
# `len(text) > stat.median_len` 이므로 짧은 증인이 통과할 바탕이 필요하다
LONG = ("이 문단은 본문이다. 길이 관문의 바탕이 되는 중위 길이를 올리려고 "
        "충분히 길게 적었고 제목 신호는 하나도 주지 않았다.")


def _para(body: str, style: str = "", bold: bool = False) -> str:
    pr = "<w:pPr>"
    if style:
        pr += '<w:pStyle w:val="%s"/>' % style
    pr += "</w:pPr>"
    rpr = "<w:rPr><w:b/></w:rPr>" if bold else ""
    return ("<w:p>" + pr + "<w:r>" + rpr
            + '<w:t xml:space="preserve">%s</w:t>' % body
            + "</w:r></w:p>")


def _cell(body: str) -> str:
    return "<w:tc>" + body + "</w:tc>"


def _witness_doc() -> str:
    """증인 문서. **표라는 조건 하나만** 다른 굵은 문단 둘을 담는다.

    표는 **1 행**이므로 `degenerate_row` 로 풀린다 — 규칙 ① 이 말하는
    "풀려 나온 블록" 이 바로 그 칸이다.
    """
    body = "".join((
        _para(LONG),                                   # body[0]
        _para(LONG),                                   # body[1]
        _para("표 밖 굵은 문단", bold=True),             # body[2]  ③
        "<w:tbl><w:tr>"                                # body[3]
        + _cell(_para("표 안 굵은 문단", bold=True))      #   r0c0  ①
        + _cell(_para("표 안 선언 제목", style="Heading2"))  # r0c1  ②
        + "</w:tr></w:tbl>",
    ))
    where = os.path.join(tempfile.gettempdir(), "w2m_headings")
    os.makedirs(where, exist_ok=True)
    path = os.path.join(where, "u2_rule1.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/styles.xml", STYLES)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
    return path


def check_witness(bad: list) -> None:
    """규칙 ① — 표에서 풀려 나온 블록은 **선언된 제목만** 제목이 된다."""
    doc = parse.parse(_witness_doc())
    labels = pipeline.run(doc)
    got = tuple((item.path, item.level, item.source)
                for item in labels.headings)
    print()
    print("## 증인 — U-2 규칙 ① (표 안은 선언만)")
    for row in got:
        print("   %-20s h%d  %s" % row)
    if not got:
        print("   (제목 없음)")
    if got != WITNESS:
        bad.append("증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(WITNESS)))
    if BLOCKED in [one[0] for one in got]:
        bad.append("증인 ① — 표 안의 굵은 문단이 추론으로 제목이 됐다: %s"
                   % BLOCKED)


def main() -> int:
    rows = []
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        docx = os.path.join(ROOT, "00_test", case + ".docx")
        if not os.path.exists(docx):
            continue
        gold = _gold(golden)
        doc = parse.parse(docx)
        sites = walk.paragraphs(doc)
        stat = stats.measure(sites, doc.default_size)
        modes = (
            ("선언만", dict(declared=True, inferred=False)),
            ("추론만", dict(declared=False, inferred=True)),
            ("둘 다", dict(declared=True, inferred=True)),
        )
        for name, flags in modes:
            rows.append((case, name, len(gold),
                         *_score(gold, headings.label(sites, stat, **flags))))

    width = "%-17s %-6s %5s %5s %5s %5s %5s"
    print(width % ("케이스", "모드", "정답", "일치", "틀림", "놓침", "오탐"))
    for row in rows:
        print(width % row)

    print()
    for name in ("선언만", "추론만", "둘 다"):
        part = [r for r in rows if r[1] == name]
        print(width % ("합계", name, *(sum(r[i] for r in part)
                                       for i in range(2, 7))))

    bad = []
    check_witness(bad)
    if bad:
        print()
        for line in bad:
            print("실패 — %s" % line)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
