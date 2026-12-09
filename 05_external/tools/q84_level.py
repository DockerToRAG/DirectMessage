# -*- coding: utf-8 -*-
"""Q-84 — 우리가 내는 제목의 **수준**이 맞는가를 전수로 센다 (측정 전용).

## 무엇을 재는가

`dla/headings.py` 의 `label()` 이 수준을 주는 길은 하나다.

    tier  = declared_tier(site)   또는   inferred_tier(site)
    base  = min(tier)             그 문서의 모든 제목에 대해
    level = tier - base + 1

그래서 묻는 것이 다섯이다.

| | 묻는 것 |
|---|---|
| M1 | `base` 가 문서마다 얼마이고 **누가** 그것을 정하는가 |
| M2 | **같은 선언**이 문서에 따라 **다른 `level`** 을 받는가 |
| M3 | **추론 제목이 선언 제목의 눈금을 끌어내리는가** (`inferred=False` 와 견준다) |
| M4 | **수준 건너뜀** — 앞 제목보다 2 이상 깊어지는 자리 |
| M5 | **오라클** — `\\o` 로 모은 목차 캐시의 `toc N` 과 우리 `level` |

**묻지 않는 것**: "그 수준이 **사람 눈에** 맞는가". 오라클이 없다 (카드 §0).
그래서 사람 판정 칸이 하나도 없다 — 다섯 측정 전부 기계로 판정된다.

## 어느 방향을 재는가 (AGENTS.md §6.6)

이 도구는 **글자의 출력 횟수를 세지 않는다** — 묻는 것은 **값**(수준)이다.
그러므로 이 수를 손실·중복의 근거로 쓸 수 없다. 값에 대해서는 **세 갈래를
같은 표에** 둔다.

| 갈래 | 어디 |
|---|---|
| **우리가 얕다** (`level < toc N`) | M5-a |
| **우리가 깊다** (`level > toc N`) | M5-a |
| **같다** | M5-a |
| **우리는 제목이 아니다** · **못 이었다** | M5-a 의 따로 칸 (어느 쪽에도 넣지 않는다) |

**한 갈래가 0 이어도 칸을 비우지 않는다.** M5-b(상대 관계)도 같은 꼴로
`우리도 깊다 / 우리는 같다 / 우리는 얕다` 셋을 다 찍는다.

## 자기 확인 칸

| 칸 | 참값 | 틀리면 |
|---|---|---|
| 문서 안에서 `tier − level + 1` 이 모두 같은가 | 같다 | 내 `tier` 셈이 제품과 다르다 |
| `min(level) == 1` 인가 | 그렇다 | **측정 도구를 먼저 의심한다** (F-38) |
| 독립 XML 색인과 제품 경로의 **글자**가 같은가 | 같다 | 이음이 어긋났다 |

## 제품을 import 하는 자리와 하지 않는 자리 (카드 §7)

- **한다**: `parse.parse` · `pipeline.run` · `headings.label`(`inferred=False`
  를 쓰려면 필요하다) · `headings.declared_tier`·`inferred_tier`·
  `is_candidate`. **재는 대상 자신**이다
- **하지 않는다**: 목차 필드 선언(`\\o`/`\\t`) · `toc N` · `_Toc` 책갈피.
  `zipfile` + `xml.etree` 로 원문을 읽는다 (`q65_cache`·`q79_toclevel` 를
  쓴다 — 그 둘도 제품을 import 하지 않는다. 새로 짜면 Q-76 이 고친 세 까닭을
  다시 틀리게 된다)
- **태그를 정규식으로 집지 않는다** (F-69 — `<w:t[^>]*>` 는 `w:tblPr` 까지
  걸린다)
- **문서별 집계의 열쇠는 경로다** (F-70 — `basename` 으로 묶으면 중복 이름이
  서로를 덮는다)

## 제품은 **사본**에서 읽는다

`--src` 로 겨눈다. `argparse` **보다 먼저** `sys.argv` 를 훑는다 — 뒤에서
넣으면 작업 트리가 앞에 온다. 결과 파일에는 사본의 **자리가 아니라 묶음
해시**(`--tree`)를 적는다. 자리는 표준오류로만 찍는다.

사용법:

    python3 -I 05_external/tools/q84_level.py --paths <목록 파일> \\
        --out 05_external/results/Q84_level.md \\
        --jsonl 05_external/results/Q84_level.jsonl \\
        [--src <03_src 사본>] [--tree <묶음 해시>]

경로는 **목록 파일**에서 읽는다 — 코퍼스에 공백 든 파일명이 있다.
끝값은 언제나 0 이다 — 측정 도구이고 판정하지 않는다.
"""

from __future__ import annotations

import argparse
import collections
import io
import itertools
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def _src_from_argv(argv):
    """`--src` 를 **argparse 보다 먼저** 읽는다 (측정 규약)."""
    for index, item in enumerate(argv):
        if item == "--src" and index + 1 < len(argv):
            return argv[index + 1]
        if item.startswith("--src="):
            return item.split("=", 1)[1]
    return os.path.join(ROOT, "03_src")


SRC = os.path.abspath(_src_from_argv(sys.argv[1:]))
sys.path.insert(0, SRC)
sys.path.insert(0, HERE)            # `-I` 는 스크립트 자리를 넣지 않는다

from word2md import parse                                        # noqa: E402
from word2md.dla import headings as _headings                    # noqa: E402
from word2md.dla import pipeline as _pipeline                    # noqa: E402
from word2md.dla import walk as _walk                            # noqa: E402

import q79_toclevel as _toclevel                                 # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TOP = re.compile(r"^body\[\d+\]$")

# `headings.py` 의 근거 이름 → 카드 §1 의 번호. **이름을 적는다** —
# `return 1` 유무로 추론하는 꼴의 함정을 피하는 것과 같은 이유다
EVIDENCE_NO = {
    "문단outlineLvl": "① 문단outlineLvl",
    "스타일outlineLvl": "② 스타일outlineLvl",
    "w:name": "③ w:name heading N",
    "Title": "④ Title",
    "번호세그먼트": "⑤ 번호세그먼트",
    "번호없음": "⑥ 번호없음",
}
EVIDENCE_ORDER = tuple(EVIDENCE_NO[k] for k in
                       ("문단outlineLvl", "스타일outlineLvl", "w:name",
                        "Title", "번호세그먼트", "번호없음"))
BASE_BINS = ("-1", "0", "1", "2 이상")
SKIP_BINS = ("+2", "+3", "+4 이상")

# 캐시 항목의 갈래. **한 갈래가 0 이어도 칸을 비우지 않는다** (§6.6)
TELL_ORDER = ("오라클이 선다",
              "⑤ 수준이 없다 (`toc N` 이 아니다)",
              "못 이었다 — 앵커가 없거나 여럿",
              "못 이었다 — 책갈피가 없다",
              "못 이었다 — 이음 글자가 다르다",
              "못 이었다 — 본문 직속 밖",
              "못 이었다 — 글상자 안")


def evi(name):
    return EVIDENCE_NO.get(name, "(알 수 없다) " + str(name))


def base_bin(value):
    if value <= -1:
        return "-1"
    if value == 0:
        return "0"
    if value == 1:
        return "1"
    return "2 이상"


def skip_bin(width):
    if width == 2:
        return "+2"
    if width == 3:
        return "+3"
    return "+4 이상"


def flat(text):
    """공백을 전부 지운 글자 — 이음 확인에만 쓴다."""
    return "".join((text or "").split())


# ── 독립 읽기: 본문 직속 문단 색인 · 그 안의 책갈피 ──────────────────

class XmlRead(object):
    """제품을 **부르지 않는** 읽기 결과."""

    def __init__(self):
        self.count = 0           # 본문 직속 `w:p` 수
        self.texts = {}          # 색인 → 글자 (글상자 글자는 뺀다)
        self.marks = {}          # 책갈피 이름 → 색인 (본문 직속 문단)
        self.off = {}            # 책갈피 이름 → 못 이은 까닭
        self.dup = 0             # 같은 이름이 두 자리에서 열린 수


def read_bookmarks(path):
    """`word/document.xml` 을 직접 읽어 **책갈피 → 본문 직속 문단 색인**.

    `xml.etree` 로만 읽는다 (F-69). 문단 **밖**에서 열린 책갈피는 **다음
    문단**에 붙인다 (D-65 의 규약과 같다). 표 칸·`sdt`·글상자 안에서 열린
    것은 본문 직속 경로로 이을 수 없으므로 **까닭과 함께 따로 센다.**
    """
    got = XmlRead()
    with zipfile.ZipFile(path) as archive:
        if "word/document.xml" not in archive.namelist():
            return got
        root = ET.fromstring(archive.read("word/document.xml"))
    body = root.find(W + "body")
    if body is None:
        return got

    state = {"top": None, "box": 0, "deep": 0}
    pending = []                 # 문단 밖에서 열린 이름

    def put(name, seat, why):
        if name in got.marks or name in got.off:
            got.dup += 1
            return
        if seat is None:
            got.off[name] = why
        else:
            got.marks[name] = seat

    def visit(node, body_level):
        for child in node:
            tag = child.tag
            if body_level:
                # 본문 직속 자식이 바뀌면 **자리를 놓는다** — 놓지 않으면
                # 뒤따르는 `w:tbl`·`w:sdt` 의 글자가 앞 문단에 붙는다
                # (Q-83 이 겪은 도구 결함)
                if tag == W + "p":
                    state["top"] = got.count
                    got.texts[got.count] = []
                    while pending:
                        put(pending.pop(0), got.count, "")
                    got.count += 1
                else:
                    state["top"] = None
            if tag == W + "bookmarkStart":
                name = child.get(W + "name") or ""
                if name:
                    if state["box"]:
                        put(name, None, "글상자 안")
                    elif body_level:
                        pending.append(name)        # 문단 밖 → 다음 문단
                    elif state["top"] is not None and not state["deep"]:
                        put(name, state["top"], "")
                    else:
                        put(name, None, "본문 직속 밖")
                continue
            if tag == W + "t":
                if state["top"] is not None and not state["box"] \
                        and not state["deep"]:
                    got.texts[state["top"]].append(child.text or "")
                continue
            if tag == W + "txbxContent":
                state["box"] += 1
                visit(child, False)
                state["box"] -= 1
                continue
            if tag in (W + "tbl", W + "sdt") and body_level:
                # 본문 직속 표·`sdt` 안쪽은 `body[N]` 경로로 이을 수 없다
                state["deep"] += 1
                visit(child, False)
                state["deep"] -= 1
                continue
            visit(child, False)

    visit(body, True)
    got.texts = {k: "".join(v) for k, v in got.texts.items()}
    return got


# ── 셈 ────────────────────────────────────────────────────────────────

class Tally(object):
    """모든 문서를 합친 셈. **칸을 비우지 않는다** (§6.6)."""

    def __init__(self):
        self.docs = 0
        self.unread = []
        # 자기 확인
        self.base_inconsistent = []
        self.minlevel_bad = []
        self.join_n = 0
        self.join_same = 0
        self.join_diff = 0
        self.join_miss = 0
        # 모집단
        self.docs_with_head = 0
        self.docs_no_head = 0
        self.sites_head = 0
        # M1
        self.base_dist = collections.Counter()
        self.base_nonzero_docs = 0
        self.base_evi_sites = collections.Counter()
        self.base_evi_docs = collections.Counter()
        # M2
        self.cell = collections.defaultdict(collections.Counter)
        # M3
        self.m3_docs = []
        self.m3_nodeclared = 0
        # M4
        self.docs_ge2 = 0
        self.skip_docs = 0
        self.skip_sites = 0
        self.skip_bin = collections.Counter()
        self.skip_max = 0
        self.skip_evi = collections.Counter()
        self.skip_per_doc = collections.Counter()
        self.first_not1 = []
        # M5
        self.o_docs = []
        self.rows = []


def one_doc(path, tally):
    """문서 하나를 재고 `tally` 에 더한다. 열쇠는 **경로**다 (F-70)."""
    doc = parse.parse(path)
    labels = _pipeline.run(doc, order=("D0", "D1", "D3"))
    stat = labels.stats
    blocked = frozenset(item.path for item in labels.tocs
                        if item.field >= 0 or item.style is not None)

    sites = _walk.paragraphs(doc) + _walk.parts(doc)
    uni = _pipeline._outside_box(sites)        # `label()` 이 도는 자리
    at = {site.path: site for site in uni}

    both = labels.headings                    # 제품이 실제로 내는 것
    only = _headings.label(uni, stat, inferred=False, blocked=blocked)

    tally.docs += 1
    if not both:
        tally.docs_no_head += 1
    else:
        tally.docs_with_head += 1
    tally.sites_head += len(both)

    # ── tier 를 되찾는다. 제품 함수를 그대로 쓴다 ────────────────
    def tier_of(site, source):
        if source == "declared":
            got = _headings.declared_tier(site)
            return got
        return _headings.inferred_tier(site)

    rows = []
    for lab in both:
        site = at.get(lab.path)
        if site is None:
            continue
        got = tier_of(site, lab.source)
        rows.append({"label": lab, "tier": got[0], "evi": got[1]})

    base_both = None
    if rows:
        seen = {row["tier"] - row["label"].level + 1 for row in rows}
        if len(seen) != 1:
            tally.base_inconsistent.append(path)
        base_both = min(row["tier"] for row in rows)
        if min(row["label"].level for row in rows) != 1:
            tally.minlevel_bad.append(path)

    # ── M1 ───────────────────────────────────────────────────────
    if base_both is not None:
        tally.base_dist[base_bin(base_both)] += 1
        if base_both != 0:
            tally.base_nonzero_docs += 1
        doc_evi = set()
        for row in rows:
            if row["tier"] == base_both:
                tally.base_evi_sites[evi(row["evi"])] += 1
                doc_evi.add(evi(row["evi"]))
        for name in sorted(doc_evi):
            tally.base_evi_docs[name] += 1

    # ── M2 ───────────────────────────────────────────────────────
    for row in rows:
        tally.cell[(row["tier"], evi(row["evi"]))][row["label"].level] += 1

    # ── M3 ───────────────────────────────────────────────────────
    m3 = None
    if rows:
        if not only:
            tally.m3_nodeclared += 1
        else:
            base_only = None
            for lab in only:
                site = at.get(lab.path)
                if site is None:
                    continue
                got = _headings.declared_tier(site)
                value = got[0] - lab.level + 1
                base_only = value if base_only is None \
                    else min(base_only, value)
            if base_only is not None and base_both < base_only:
                pullers = [row for row in rows
                           if row["tier"] == base_both
                           and row["label"].source == "inferred"]
                m3 = {
                    "docx": path,
                    "base_both": base_both,
                    "base_only": base_only,
                    "shift": base_only - base_both,
                    "declared_sites": len(only),
                    "puller_evi": collections.Counter(
                        evi(row["evi"]) for row in pullers),
                    "pullers": len(pullers),
                    "has_title": any(row["evi"] == "Title" for row in rows),
                }
                tally.m3_docs.append(m3)

    # ── M4 ───────────────────────────────────────────────────────
    if len(rows) >= 2:
        tally.docs_ge2 += 1
    if rows:
        if rows[0]["label"].level != 1:
            tally.first_not1.append((path, rows[0]["label"].level))
        count = 0
        for prev, cur in zip(rows, rows[1:]):
            width = cur["label"].level - prev["label"].level
            if width >= 2:
                count += 1
                tally.skip_sites += 1
                tally.skip_bin[skip_bin(width)] += 1
                tally.skip_max = max(tally.skip_max, width)
                tally.skip_evi[evi(cur["evi"])] += 1
        tally.skip_per_doc[count] += 1
        if count:
            tally.skip_docs += 1

    # ── M5 — 오라클 ──────────────────────────────────────────────
    oracle = m5_doc(path, uni, rows, tally)
    return {"docx": path, "heads": len(rows), "base": base_both,
            "m3": None if m3 is None else m3["shift"], "oracle": oracle}


def m5_doc(path, uni, rows, tally):
    """`\\o` 선언이 있는 문서에서 캐시 `toc N` 과 우리 `level` 을 견준다."""
    try:
        cache, meta = _toclevel.rows_of(path)
    except Exception as exc:                            # noqa: BLE001
        return {"why": "캐시를 읽지 못했다: %s" % type(exc).__name__}
    if meta["span_o"] is None:
        return {"why": "`\\o` 선언이 없다"}

    xml = read_bookmarks(path)
    tops = [s for s in uni if TOP.match(s.path) and s.container == "body"]
    level_at = {row["label"].path: row for row in rows}

    # 이음 확인 — 독립 색인과 제품 경로의 글자가 같은가
    join_ok = {}
    for order, site in enumerate(tops):
        mine = xml.texts.get(order)
        tally.join_n += 1
        if mine is None:
            tally.join_miss += 1
        elif flat(mine) == flat(site.text):
            tally.join_same += 1
            join_ok[order] = site.path
        else:
            tally.join_diff += 1

    seats = []
    tell = collections.Counter()
    for item in cache:
        anchor = item["anchor"]
        lvl5 = item["lvl5"]
        if not lvl5:
            tell["⑤ 수준이 없다 (`toc N` 이 아니다)"] += 1
            continue
        if not anchor:
            tell["못 이었다 — 앵커가 없거나 여럿"] += 1
            continue
        if anchor in xml.off:
            tell["못 이었다 — %s" % xml.off[anchor]] += 1
            continue
        if anchor not in xml.marks:
            tell["못 이었다 — 책갈피가 없다"] += 1
            continue
        order = xml.marks[anchor]
        if order not in join_ok:
            tell["못 이었다 — 이음 글자가 다르다"] += 1
            continue
        tell["오라클이 선다"] += 1
        row = level_at.get(join_ok[order])
        seats.append({
            "docx": path, "order": item["order"], "anchor": anchor,
            "toc_n": lvl5, "sig5": item["sig5"],
            "block": join_ok[order],
            "title": item["title"],
            "level": None if row is None else row["label"].level,
            "evi": None if row is None else evi(row["evi"]),
            "tier": None if row is None else row["tier"],
        })

    # **오라클이 스스로 어긋나는 자리.** 한 문서에 목차 필드가 둘 이상이면
    # 같은 블록이 두 목차에서 **다른 `toc N`** 을 받는다 — 그 자리에서는
    # `toc N` 이 계층을 말하지 못한다 (Q-79 가 `\\t` 에 대해 적은 한계가
    # 수로 드러나는 자리다)
    by_block = collections.defaultdict(set)
    for seat in seats:
        by_block[seat["block"]].add(seat["toc_n"])
    clash_blocks = sorted(k for k, v in by_block.items() if len(v) > 1)
    clash_seats = sum(1 for seat in seats
                      if seat["block"] in set(clash_blocks))

    got = {
        "docx": path,
        "shape": "`\\o` 만" if not meta["tpairs"] else "`\\o` + `\\t`",
        "cache": len(cache),
        "tell": tell,
        "seats": seats,
        "clash_blocks": len(clash_blocks),
        "clash_seats": clash_seats,
    }
    tally.o_docs.append(got)
    return {"why": "", "seats": len(seats), "shape": got["shape"]}


# ── M5 합산 ───────────────────────────────────────────────────────────

def m5_sum(o_docs, shapes):
    """M5-a·M5-b 를 **세 갈래로** 센다. 한 갈래가 0 이어도 찍는다."""
    seats = [seat for one in o_docs if one["shape"] in shapes
             for seat in one["seats"]]
    a = collections.Counter({"같다": 0, "우리가 얕다": 0, "우리가 깊다": 0,
                             "우리는 제목이 아니다": 0})
    raw = collections.Counter({"같다": 0, "우리가 얕다": 0, "우리가 깊다": 0,
                               "우리는 제목이 아니다": 0})
    pairs_tbl = collections.Counter({"우리도 깊다": 0, "우리는 같다": 0,
                                     "우리는 얕다": 0})
    near_tbl = collections.Counter({"우리도 깊다": 0, "우리는 같다": 0,
                                    "우리는 얕다": 0})
    tie_tbl = collections.Counter({"우리도 같다": 0, "우리는 다르다": 0})
    cross = collections.Counter()
    for seat in seats:
        if seat["level"] is None:
            a["우리는 제목이 아니다"] += 1
            raw["우리는 제목이 아니다"] += 1
            continue
        if seat["level"] == seat["toc_n"]:
            a["같다"] += 1
        elif seat["level"] < seat["toc_n"]:
            a["우리가 얕다"] += 1
        else:
            a["우리가 깊다"] += 1
        # **`base` 정규화 전의 눈금.** `tier + 1` 은 `base == 0` 일 때의
        # `level` 이고, `\\o` 가 모은 `toc N` 은 윤곽 수준 + 1 이다.
        # 이 칸이 깨끗하고 위 칸이 더러우면 **`base` 만** 문제다
        bare = seat["tier"] + 1
        if bare == seat["toc_n"]:
            raw["같다"] += 1
        elif bare < seat["toc_n"]:
            raw["우리가 얕다"] += 1
        else:
            raw["우리가 깊다"] += 1
        cross[(seat["toc_n"], seat["level"])] += 1

    pair_skip = 0
    for one in o_docs:
        if one["shape"] not in shapes:
            continue
        usable = [s for s in one["seats"] if s["level"] is not None]
        pair_skip += len(one["seats"]) - len(usable)
        for left, right in itertools.combinations(usable, 2):
            if left["toc_n"] == right["toc_n"]:
                tie_tbl["우리도 같다" if left["level"] == right["level"]
                        else "우리는 다르다"] += 1
                continue
            shallow, deep = (left, right) if left["toc_n"] < right["toc_n"] \
                else (right, left)
            if shallow["level"] < deep["level"]:
                pairs_tbl["우리도 깊다"] += 1
            elif shallow["level"] == deep["level"]:
                pairs_tbl["우리는 같다"] += 1
            else:
                pairs_tbl["우리는 얕다"] += 1
        for left, right in zip(usable, usable[1:]):
            if left["toc_n"] == right["toc_n"]:
                continue
            shallow, deep = (left, right) if left["toc_n"] < right["toc_n"] \
                else (right, left)
            if shallow["level"] < deep["level"]:
                near_tbl["우리도 깊다"] += 1
            elif shallow["level"] == deep["level"]:
                near_tbl["우리는 같다"] += 1
            else:
                near_tbl["우리는 얕다"] += 1
    return {"seats": len(seats), "a": a, "raw": raw, "pairs": pairs_tbl,
            "near": near_tbl, "tie": tie_tbl, "cross": cross,
            "pair_skip": pair_skip}


# ── 보고 ──────────────────────────────────────────────────────────────

def pct(part, whole):
    return "—" if not whole else "%.2f%%" % (100.0 * part / whole)


def table(lines, head, rows):
    lines.append("| " + " | ".join(head) + " |")
    lines.append("|" + "|".join(["---"] * len(head)) + "|")
    for row in rows:
        lines.append("| " + " | ".join(str(x) for x in row) + " |")
    lines.append("")


def report(tally, tree, paths_file):
    out = []
    out.append("# Q-84 — 제목 **수준** 전수 측정")
    out.append("")
    out.append("제품 사본의 묶음 해시: `%s`" % (tree or "(적지 않았다)"))
    out.append("읽은 문서 **%d** · 읽지 못한 것 **%d**"
               % (tally.docs, len(tally.unread)))
    out.append("")
    out.append("**분모**: 겨눈 목록 `%s` (md5 가 같은 사본을 하나로 줄인 "
               "것이다 · F-65)" % paths_file)
    out.append("")
    out.append("**이 도구가 재는 방향**: 값(수준)이다 — 글자의 출력 횟수를 "
               "세지 않는다. 값에 대해서는 **얕다·깊다·같다** 셋을 같은 표에 "
               "둔다 (AGENTS.md §6.6). **사람 눈에 맞는가는 묻지 않는다** "
               "(카드 §0)")
    out.append("")
    for line in tally.unread:
        out.append("- 읽지 못했다 — %s" % line)
    if tally.unread:
        out.append("")

    # ── §0 자기 확인 ────────────────────────────────────────────
    out.append("## 0. 자기 확인 — 틀리면 **측정 도구를 먼저 의심한다** (F-38)")
    out.append("")
    table(out, ["칸", "참값", "실측"], [
        ["문서 안 `tier − level + 1` 이 모두 같은가",
         "어긋난 문서 0", "**%d**" % len(tally.base_inconsistent)],
        ["`min(level) == 1` 인가 (M4-5 자기 확인)",
         "어긋난 문서 0", "**%d**" % len(tally.minlevel_bad)],
    ])
    for one in tally.base_inconsistent[:10]:
        out.append("- `tier − level + 1` 어긋남 — %s" % one)
    for one in tally.minlevel_bad[:10]:
        out.append("- `min(level) != 1` — %s" % one)
    out.append("")
    out.append("### 이음 확인 (M5 가 쓰는 문서만)")
    out.append("")
    table(out, ["칸", "수"], [
        ["이은 본문 직속 문단", tally.join_n],
        ["글자가 같다", tally.join_same],
        ["글자가 다르다", tally.join_diff],
        ["독립 쪽에 그 색인이 없다", tally.join_miss],
    ])

    # ── §1 M1 ──────────────────────────────────────────────────
    out.append("## 1. M1 — `base` 와 눈금의 흔들림")
    out.append("")
    out.append("분모 = 제목이 하나 이상인 문서 **%d** "
               "(제목이 0개인 문서 **%d** · 읽은 문서 **%d** · 제목 자리 "
               "**%d**)"
               % (tally.docs_with_head, tally.docs_no_head, tally.docs,
                  tally.sites_head))
    out.append("")
    out.append("### M1-1 · 문서별 `base` 분포")
    out.append("")
    table(out, ["`base`", "문서", "비율"],
          [[name, tally.base_dist.get(name, 0),
            pct(tally.base_dist.get(name, 0), tally.docs_with_head)]
           for name in BASE_BINS]
          + [["**합**", sum(tally.base_dist.values()), ""]])
    out.append("### M1-2 · `base ≠ 0` 인 문서")
    out.append("")
    table(out, ["칸", "수", "비율"], [
        ["`base ≠ 0` 문서", "**%d**" % tally.base_nonzero_docs,
         pct(tally.base_nonzero_docs, tally.docs_with_head)],
        ["`base == 0` 문서",
         tally.docs_with_head - tally.base_nonzero_docs,
         pct(tally.docs_with_head - tally.base_nonzero_docs,
             tally.docs_with_head)],
    ])
    out.append("### M1-3 · `base` 를 정한 자리(`tier == base`)의 근거")
    out.append("")
    out.append("한 문서에 근거가 둘 이상일 수 있으므로 문서 수의 합은 분모를 "
               "넘을 수 있다.")
    out.append("")
    table(out, ["근거", "자리", "문서"],
          [[name, tally.base_evi_sites.get(name, 0),
            tally.base_evi_docs.get(name, 0)] for name in EVIDENCE_ORDER]
          + [["**합**", sum(tally.base_evi_sites.values()), ""]])

    # ── §2 M2 ──────────────────────────────────────────────────
    out.append("## 2. M2 — 같은 선언이 **여러 수준**을 받는가")
    out.append("")
    many = {key: val for key, val in tally.cell.items() if len(val) > 1}
    out.append("`(tier, 근거)` 칸 **%d** · 그 가운데 **여러 `level`** 을 받은 "
               "칸 **%d** · 그 칸의 자리 **%d** / 제목 자리 **%d** (%s)"
               % (len(tally.cell), len(many),
                  sum(sum(v.values()) for v in many.values()),
                  tally.sites_head,
                  pct(sum(sum(v.values()) for v in many.values()),
                      tally.sites_head)))
    out.append("")
    out.append("### M2-1 · `(tier, 근거)` → `level` 분포 (칸 전부)")
    out.append("")
    table(out, ["tier", "근거", "받은 `level` (수)", "다른 `level` 수", "자리"],
          [[key[0], key[1],
            " · ".join("%d:%d" % (lvl, tally.cell[key][lvl])
                       for lvl in sorted(tally.cell[key])),
            len(tally.cell[key]), sum(tally.cell[key].values())]
           for key in sorted(tally.cell, key=lambda k: (k[1], k[0]))])
    out.append("### M2-2 · `heading N`(③) 이 받은 `level`")
    out.append("")
    name3 = EVIDENCE_NO["w:name"]
    rows3 = [[key[0] + 1, " · ".join("%d:%d" % (lvl, tally.cell[key][lvl])
                                     for lvl in sorted(tally.cell[key])),
              len(tally.cell[key]), sum(tally.cell[key].values())]
             for key in sorted(tally.cell) if key[1] == name3]
    table(out, ["`heading N` 의 N", "받은 `level` (수)", "다른 `level` 수",
                "자리"], rows3)

    # ── §3 M3 ──────────────────────────────────────────────────
    out.append("## 3. M3 — **추론이 선언의 눈금을 끌어내리는가**")
    out.append("")
    m3 = sorted(tally.m3_docs, key=lambda x: (-x["declared_sites"],
                                              x["docx"]))
    sites = sum(one["declared_sites"] for one in m3)
    top = m3[0]["declared_sites"] if m3 else 0
    out.append("분모 = 제목이 하나 이상인 문서 **%d** · 그 가운데 선언 제목이 "
               "0개여서 견줄 수 없는 문서 **%d**"
               % (tally.docs_with_head, tally.m3_nodeclared))
    out.append("")
    table(out, ["칸", "값"], [
        ["**M3-1** `base_둘다 < base_선언만` 인 문서", "**%d**" % len(m3)],
        ["— 상위 1문서를 뺀 뒤", "**%d**" % max(0, len(m3) - 1)],
        ["**M3-2** 밀린 선언 제목 자리", "**%d**" % sites],
        ["— 상위 1문서를 뺀 뒤", "**%d**" % (sites - top)],
    ])
    out.append("### M3-3 · 끌어내린 추론 제목의 근거")
    out.append("")
    evi3 = collections.Counter()
    for one in m3:
        evi3.update(one["puller_evi"])
    table(out, ["근거", "자리"],
          [[name, evi3.get(name, 0)] for name in EVIDENCE_ORDER]
          + [["**합**", sum(evi3.values())]])
    out.append("### M3-4 · 그 문서에 `Title`(④)이 함께 있는가")
    out.append("")
    table(out, ["칸", "문서"], [
        ["`Title` 이 있다", len([1 for one in m3 if one["has_title"]])],
        ["`Title` 이 없다", len([1 for one in m3 if not one["has_title"]])],
    ])
    out.append("### M3 에 든 문서 전부")
    out.append("")
    table(out, ["문서", "`base_둘다`", "`base_선언만`", "밀린 칸",
                "선언 제목 자리", "끌어내린 자리", "근거", "`Title`"],
          [[one["docx"], one["base_both"], one["base_only"], one["shift"],
            one["declared_sites"], one["pullers"],
            " · ".join("%s×%d" % (k, v)
                       for k, v in sorted(one["puller_evi"].items())),
            "있다" if one["has_title"] else "없다"] for one in m3])

    # ── §4 M4 ──────────────────────────────────────────────────
    out.append("## 4. M4 — 수준 건너뜀 (오라클이 필요 없다)")
    out.append("")
    out.append("분모 셋을 **모두** 적는다 — 어느 것으로 재도 보이게 한다.")
    out.append("")
    table(out, ["칸", "값"], [
        ["읽은 문서", tally.docs],
        ["제목이 하나 이상인 문서", tally.docs_with_head],
        ["제목이 **둘 이상**인 문서 (건너뜀이 생길 수 있는 자리)",
         tally.docs_ge2],
        ["**M4-1** 건너뜀 자리 (앞 제목보다 2 이상 깊다)",
         "**%d**" % tally.skip_sites],
        ["**M4-2** 건너뜀이 하나 이상인 문서", "**%d**" % tally.skip_docs],
        ["— / 읽은 문서", pct(tally.skip_docs, tally.docs)],
        ["— / 제목 ≥1 문서", pct(tally.skip_docs, tally.docs_with_head)],
        ["— / 제목 ≥2 문서", pct(tally.skip_docs, tally.docs_ge2)],
        ["**M4-3** 건너뜀 폭의 최대", "**%d**" % tally.skip_max],
    ])
    out.append("### M4-3 · 건너뜀 폭의 분포")
    out.append("")
    table(out, ["폭", "자리"],
          [[name, tally.skip_bin.get(name, 0)] for name in SKIP_BINS]
          + [["**합**", sum(tally.skip_bin.values())]])
    out.append("### M4-4 · 건너뜀 자리(깊어진 쪽)의 근거")
    out.append("")
    table(out, ["근거", "자리"],
          [[name, tally.skip_evi.get(name, 0)] for name in EVIDENCE_ORDER]
          + [["**합**", sum(tally.skip_evi.values())]])
    out.append("### M4-1 · 문서별 건너뜀 횟수")
    out.append("")
    table(out, ["건너뜀 횟수", "문서"],
          [[key, tally.skip_per_doc[key]]
           for key in sorted(tally.skip_per_doc)])
    out.append("### M4-5 · 두 읽기를 **둘 다** 적는다")
    out.append("")
    out.append("카드 표는 \"첫 제목이 `level 1` 이 아닌 문서\" 로, 카드 본문은 "
               "\"최솟값 자리는 반드시 `1`\" 로 적혀 있다. **다른 것을 묻는 "
               "두 문장**이므로 둘 다 낸다 — 선을 고치지 않는다.")
    out.append("")
    table(out, ["읽기", "값", "뜻"], [
        ["(가) `min(level) != 1` 인 문서 (자기 확인)",
         "**%d**" % len(tally.minlevel_bad),
         "`base` 정의상 **0 이어야 한다**"],
        ["(나) **문서 순서상 첫** 제목의 `level != 1` 인 문서",
         "**%d**" % len(tally.first_not1),
         "0 이 아닐 수 있다 — 문서가 깊은 수준에서 시작한다"],
    ])
    first = collections.Counter(lvl for _p, lvl in tally.first_not1)
    table(out, ["첫 제목의 `level`", "문서"],
          [[key, first[key]] for key in sorted(first)]
          + [["**합**", sum(first.values())]])

    # ── §5 M5 ──────────────────────────────────────────────────
    out.append("## 5. M5 — 오라클: `\\o` 로 모은 목차 캐시의 `toc N`")
    out.append("")
    out.append("`\\o` 는 **윤곽 수준**으로 모으므로 `toc N` 이 계층의 N 이다. "
               "`\\t` 는 목차의 **보임 수준**이라 계층 오라클이 아니다 "
               "(Q-79 가 확정했다). 그래서 분모를 **`\\o` 선언이 있는 문서**로 "
               "좁힌다.")
    out.append("")
    shape_docs = collections.Counter(one["shape"] for one in tally.o_docs)
    out.append("### M5-0 · **먼저 분모를 적는다**")
    out.append("")
    tell = collections.Counter()
    for one in tally.o_docs:
        tell.update(one["tell"])
    table(out, ["칸", "값"], [
        ["`\\o` 선언이 있는 문서", "**%d**" % len(tally.o_docs)],
        ["— `\\o` 만", shape_docs.get("`\\o` 만", 0)],
        ["— `\\o` + `\\t`", shape_docs.get("`\\o` + `\\t`", 0)],
        ["그 문서의 캐시 항목",
         sum(one["cache"] for one in tally.o_docs)],
        ["**오라클이 스스로 어긋난 블록** (한 블록이 `toc N` 을 둘 이상 받았다)",
         "**%d**" % sum(one["clash_blocks"] for one in tally.o_docs)],
        ["— 그 블록이 받은 자리",
         sum(one["clash_seats"] for one in tally.o_docs)],
    ])
    out.append("문서별 — 오라클이 스스로 어긋난 자리")
    out.append("")
    table(out, ["문서", "선언 꼴", "캐시 항목", "오라클이 서는 자리",
                "스스로 어긋난 블록", "그 자리"],
          [[one["docx"], one["shape"], one["cache"], len(one["seats"]),
            one["clash_blocks"], one["clash_seats"]]
           for one in sorted(tally.o_docs, key=lambda x: x["docx"])])
    table(out, ["캐시 항목의 갈래", "항목"],
          [[key, tell.get(key, 0)] for key in TELL_ORDER]
          + [["— `못 이었다` 소계",
              sum(val for key, val in tell.items()
                  if key.startswith("못 이었다"))]]
          + [["**합**", sum(tell.values())]])
    other = sorted(key for key in tell if key not in TELL_ORDER)
    for key in other:
        out.append("- 목록 밖 갈래 **%s** %d" % (key, tell[key]))
    if other:
        out.append("")
    for shapes, name in ((("`\\o` 만", "`\\o` + `\\t`"), "`\\o` 선언 전부"),
                         (("`\\o` 만",), "`\\o` 만")):
        got = m5_sum(tally.o_docs, shapes)
        out.append("### 분모 = %s — **오라클이 서는 자리 %d**"
                   % (name, got["seats"]))
        out.append("")
        total = got["seats"]
        wrong_wide = total - got["a"]["같다"]
        heads = total - got["a"]["우리는 제목이 아니다"]
        wrong_narrow = heads - got["a"]["같다"]
        out.append("#### M5-a · **절대값** (세 갈래를 같은 표에 둔다)")
        out.append("")
        table(out, ["갈래", "자리", "/ 오라클이 서는 자리"],
              [[key, got["a"][key], pct(got["a"][key], total)]
               for key in ("같다", "우리가 얕다", "우리가 깊다",
                           "우리는 제목이 아니다")]
              + [["**합**", total, ""]])
        table(out, ["어긋남의 두 셈", "값", "분모", "비율"], [
            ["넓은 셈 (제목 아님까지 어긋남)", wrong_wide, total,
             pct(wrong_wide, total)],
            ["좁은 셈 (제목으로 낸 자리만)", wrong_narrow, heads,
             pct(wrong_narrow, heads)],
        ])
        out.append("`toc N` → 우리 `level` 교차표")
        out.append("")
        table(out, ["`toc N`", "우리 `level`", "자리"],
              [[key[0], key[1], got["cross"][key]]
               for key in sorted(got["cross"])])
        out.append("#### M5-a′ (덧붙임) · **`base` 정규화 전**의 눈금 "
                   "`tier + 1` 로 다시 잰다")
        out.append("")
        out.append("카드의 세 칸(M5-0·M5-a·M5-b) **밖**이고 **기준 판정에 "
                   "쓰지 않는다.** 카드 §5 의 2×2 표(`base` 만 문제인가 · "
                   "계층 판정 자체인가)를 **추론 없이** 가르기 위한 칸이다 — "
                   "`tier + 1` 은 `base == 0` 일 때 받을 `level` 이다.")
        out.append("")
        table(out, ["갈래", "자리", "/ 오라클이 서는 자리"],
              [[key, got["raw"][key], pct(got["raw"][key], total)]
               for key in ("같다", "우리가 얕다", "우리가 깊다",
                           "우리는 제목이 아니다")]
              + [["**합**", total, ""]])
        out.append("#### M5-b · **상대 관계** (눈금 옮김에 영향받지 않는다)")
        out.append("")
        out.append("오라클이 **더 깊다**고 말하는 두 자리에서 우리도 더 깊은가. "
                   "쌍을 세울 수 없는 자리 **%d** (우리가 제목으로 내지 "
                   "않았다)." % got["pair_skip"])
        out.append("")
        pairs_total = sum(got["pairs"].values())
        table(out, ["갈래", "쌍 (모든 쌍)", "비율", "쌍 (이웃 쌍)"],
              [[key, got["pairs"][key], pct(got["pairs"][key], pairs_total),
                got["near"][key]]
               for key in ("우리도 깊다", "우리는 같다", "우리는 얕다")]
              + [["**합**", pairs_total, "", sum(got["near"].values())]])
        out.append("오라클이 **같다**고 말하는 쌍 (따로 센다 — 위 분모에 "
                   "넣지 않는다)")
        out.append("")
        table(out, ["갈래", "쌍"],
              [[key, got["tie"][key]]
               for key in ("우리도 같다", "우리는 다르다")]
              + [["**합**", sum(got["tie"].values())]])
        out.append("#### 어긋남의 두 셈 — M5-b")
        out.append("")
        bwrong = got["pairs"]["우리는 같다"] + got["pairs"]["우리는 얕다"]
        table(out, ["칸", "값", "분모", "비율"], [
            ["M5-b 어긋남 (같다 + 얕다)", bwrong, pairs_total,
             pct(bwrong, pairs_total)],
            ["— 뒤집힌 것만 (얕다)", got["pairs"]["우리는 얕다"],
             pairs_total, pct(got["pairs"]["우리는 얕다"], pairs_total)],
        ])
    # ── §6 M3 × M5 교차 ─────────────────────────────────────────
    out.append("## 6. M3 × M5 교차 — **오라클이 M3 문서에서 무엇을 말하는가**")
    out.append("")
    out.append("카드의 다섯 측정 **밖**이고 **기준 판정에 쓰지 않는다.** M3 이 "
               "잡은 문서에 오라클이 서면, 두 눈금 가운데 **어느 쪽이 맞는지**를 "
               "기계로 물을 수 있다 — `지금 눈금`(`base_둘다`)과 "
               "`선언만 눈금`(`base_선언만`)을 같은 자리에 둘 다 대어 본다.")
    out.append("")
    o_at = {one["docx"]: one for one in tally.o_docs}
    cross_rows = []
    wide = {"지금 같다": 0, "지금 어긋남": 0, "선언만 같다": 0,
            "선언만 어긋남": 0, "제목 아님": 0}
    for one in sorted(tally.m3_docs, key=lambda x: x["docx"]):
        oracle = o_at.get(one["docx"])
        if oracle is None or not oracle["seats"]:
            continue
        now_same = now_diff = alt_same = alt_diff = nohead = 0
        for seat in oracle["seats"]:
            if seat["level"] is None:
                nohead += 1
                continue
            if seat["level"] == seat["toc_n"]:
                now_same += 1
            else:
                now_diff += 1
            if seat["tier"] - one["base_only"] + 1 == seat["toc_n"]:
                alt_same += 1
            else:
                alt_diff += 1
        cross_rows.append([one["docx"], oracle["shape"],
                           one["base_both"], one["base_only"],
                           now_same, now_diff, alt_same, alt_diff, nohead])
        wide["지금 같다"] += now_same
        wide["지금 어긋남"] += now_diff
        wide["선언만 같다"] += alt_same
        wide["선언만 어긋남"] += alt_diff
        wide["제목 아님"] += nohead
    out.append("M3 문서 **%d** · `\\o` 오라클 문서 **%d** · **둘 다에 든 "
               "문서 %d**" % (len(tally.m3_docs), len(tally.o_docs),
                              len(cross_rows)))
    out.append("")
    table(out, ["문서", "선언 꼴", "`base_둘다`", "`base_선언만`",
                "지금 같다", "지금 어긋남", "선언만 같다", "선언만 어긋남",
                "제목 아님"], cross_rows)
    table(out, ["눈금", "같다", "어긋남"], [
        ["지금 눈금 (`base_둘다`)", wide["지금 같다"], wide["지금 어긋남"]],
        ["선언만 눈금 (`base_선언만`)", wide["선언만 같다"],
         wide["선언만 어긋남"]],
        ["— 우리가 제목으로 내지 않은 자리 (어느 쪽에도 넣지 않는다)",
         wide["제목 아님"], wide["제목 아님"]],
    ])
    out.append("**M3 문서 가운데 오라클이 서지 않는 것이 %d** 이다 — 위 표는 "
               "그 %d문서에 대해 **아무 말도 하지 않는다.**"
               % (len(tally.m3_docs) - len(cross_rows),
                  len(tally.m3_docs) - len(cross_rows)))
    out.append("")
    out.append("### 오라클이 선 자리 전부 (`\\o` 선언 문서)")
    out.append("")
    table(out, ["문서", "선언 꼴", "항목순", "앵커", "`toc N`", "블록",
                "우리 `level`", "우리 `tier`", "우리 근거", "제목 글자"],
          [[one["docx"], one["shape"], seat["order"], seat["anchor"],
            seat["toc_n"], seat["block"],
            "(제목 아님)" if seat["level"] is None else seat["level"],
            "—" if seat["tier"] is None else seat["tier"],
            seat["evi"] or "—",
            seat["title"].replace("|", "/")[:40]]
           for one in tally.o_docs for seat in one["seats"]])
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="q84_level")
    ap.add_argument("--paths", required=True)
    ap.add_argument("--out", default="")
    ap.add_argument("--jsonl", default="")
    ap.add_argument("--src", default="")
    ap.add_argument("--tree", default="")
    args = ap.parse_args(argv)

    sys.stderr.write("제품을 읽는 자리: %s\n" % parse.__file__)

    with io.open(args.paths, encoding="utf-8") as handle:
        paths = [x.rstrip("\n") for x in handle if x.strip()]

    tally = Tally()
    rows = []
    for path in paths:
        try:
            rows.append(one_doc(path, tally))
        except Exception as exc:                        # noqa: BLE001
            tally.unread.append("%s — %s: %s"
                                % (path, type(exc).__name__, exc))
    text = report(tally, args.tree, args.paths)
    if args.out:
        with io.open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)
    if args.jsonl:
        with io.open(args.jsonl, "w", encoding="utf-8",
                     newline="\n") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False,
                                        sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
