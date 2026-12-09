# -*- coding: utf-8 -*-
"""Q-83 — 제목 추론의 **관문**이 무엇을 버리는지 전수로 센다 (측정 전용).

## 무엇을 재는가

`dla/headings.py` 의 `label()` 과 `is_candidate()` 가 세우는 관문을 **제품이
세우는 순서 그대로** 돌려 자리마다 **첫 관문 하나**를 적는다. 순서가 수를
바꾼다 — 앞선 관문에 걸린 자리는 뒤의 관문에 닿지 않는다.

    label()        목차 구역(`site.path in blocked`)  → 선언 제목
    is_candidate() 윤곽 9 → 빈 문단 → numPr → 표 안 → 다른 역할 → 길다

`글상자` 는 관문이 아니다 — `_outside_box` 가 **모집단에서 먼저 뺀다**.
그래서 이 도구의 분모에는 상자 문단이 들어 있지 않고, 상자 칸은 0 이 아니라
**없다**.

## 어느 방향을 재는가 (AGENTS.md §6.6)

**두 방향을 같은 표에 둔다.**

| 방향 | 이 도구가 내는 칸 |
|---|---|
| **얻는 쪽** | 관문을 열 때 **새로 제목이 되는 자리** (§2 M2-2 · §3 M3-4) |
| **잃는 쪽** | 그 자리의 **연달아 붙은 묶음** (§4 M4-1…M4-3) — 한 자리에서 셋 이상 연달아 생기면 라벨 목록이다 (D-72 선례) |

한 갈래가 0 이어도 **칸을 비우지 않는다.**

**이 도구가 재지 않는 것**: "그 자리가 **진짜** 제목인가". 오라클이 없다
(카드 §0). 그래서 사람 판정 칸이 하나도 없다.

## 목차 필드 구간은 **제품 없이** 읽는다

`item.field` 는 제품의 답이다. 그것이 놓친 구간이 있는지 보려면 독립된 눈이
필요하므로 `zipfile` + `xml.etree` 로 `word/document.xml` 을 직접 읽는다.
**정규식으로 태그를 집지 않는다** (F-69 — `<w:t[^>]*>` 는 `w:tblPr`·`w:tc`
까지 걸린다).

두 눈금을 **둘 다** 낸다.

    be   `fldChar begin` … `end` 사이 (필드 전체)
    se   `fldChar separate` … `end` 사이 (결과 구역 — 제품이 쓰는 눈금)

`be ⊇ se` 이므로 "어떤 목차 필드에도 들지 않는다" 를 **`be` 로** 판정한다 —
그쪽이 자리 수를 **적게** 낸다 (보수적).

### 제품 경로와의 이음

독립 쪽은 `w:body` **직속 `w:p`** 만 색인하고, 제품 쪽은 경로가
`body[N]` 꼴인 본문 문단만 같은 순서로 세운다. 이은 뒤 **글자가 같은지**
확인해 찍는다 (`이음 확인`) — 색인이 어긋났으면 그 칸이 먼저 깨진다.
표 칸·`sdt` 안·파트의 자리는 **이을 수 없으므로 따로 센다** (`조인 밖`).

## 제품은 **사본**에서 읽는다

`--src` 로 겨눈다. `argparse` **보다 먼저** `sys.argv` 를 훑는다 — 뒤에서
넣으면 작업 트리가 앞에 온다. 결과 파일에는 사본의 **자리가 아니라 묶음
해시**(`--tree`)를 적는다. 자리는 표준오류로만 찍는다.

사용법:

    python3 -I 05_external/tools/q83_gates.py --paths <목록 파일> \\
        --out 05_external/results/Q83_gates.md \\
        --jsonl 05_external/results/Q83_gates.jsonl \\
        [--src <03_src 사본>] [--tree <묶음 해시>]

경로는 **목록 파일**에서 읽는다 — 코퍼스에 공백 든 파일명이 있다.
끝값은 언제나 0 이다 — 측정 도구이고 판정하지 않는다.
"""

from __future__ import annotations

import argparse
import collections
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

import q81_shape as _s2                                          # noqa: E402

# ── 관문 순서 — **제품이 세우는 순서다** (headings.py:183–204 · :260) ────
# 이름은 `q81_shape.GATES` 의 것을 그대로 쓴다. 불리언을 그 도구의
# `gates_of` 가 계산하므로 **같은 함수**이고 다른 것은 순서뿐이다
PRODUCT_ORDER = ("목차", "윤곽 9", "빈 문단", "numPr", "표 안",
                 "다른 역할", "길다")
SIGNALS = _s2.SIGNALS

TOP = re.compile(r"^body\[\d+\]$")

# 사다리 모집단 — Q-81 §10 의 ㉮ 절대 자르기(단계 1·2)를 그대로 쓴다.
# **사다리를 정책으로 되살리지 않는다** (D-110). 626 의 분모를 맞추려면
# 같은 모집단이어야 하므로 꼴만 빌린다
GANADA = "가나다라마바사아자차카타파하"
RUNG1 = re.compile(r"^\s*\d+\.\s+\S")
RUNG2 = re.compile(r"^\s*[%s]\.\s+\S" % GANADA)

SWEEP = (1.0, 1.25, 1.5, 2.0, 3.0)
OPEN_NAMES = (("목차(style 몫 열기)",)
              + tuple("길다 k=%g" % k for k in SWEEP))
RATIO_BINS = ((1.0, 1.25), (1.25, 1.5), (1.5, 2.0), (2.0, 3.0),
              (3.0, float("inf")))
MEDIAN_BINS = ((0, 0), (1, 10), (11, 20), (21, 40), (41, 80),
               (81, 10 ** 9))

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def rung_of(text):
    """사다리 단계 1·2 만. 그 밖은 `None` (`㉮ 절대 자르기`)."""
    if RUNG1.match(text):
        return 1
    if RUNG2.match(text):
        return 2
    return None


def is_toc_instr(code):
    """필드 지시가 목차인가. **첫 낱말**이 `TOC` 일 때다 (ECMA-376 식별자)."""
    parts = (code or "").strip().split()
    return bool(parts) and parts[0].upper() == "TOC"


class XmlRead(object):
    """독립 읽기의 결과. 제품을 **부르지 않는다**."""

    def __init__(self):
        self.be = set()              # begin..end 안의 본문 직속 문단 색인
        self.se = set()              # separate..end 안의 것
        self.texts = {}              # 색인 → 글자 (상자 글자는 뺀다)
        self.count = 0               # 본문 직속 `w:p` 수
        self.fields = 0              # 목차 필드 선언 수


def read_toc_fields(path):
    """`word/document.xml` 을 직접 읽어 목차 필드 구간을 낸다.

    `xml.etree` 로만 읽는다 (F-69). `w:fldSimple` 은 자기 하위 전체가
    결과 구역이다.
    """
    got = XmlRead()
    with zipfile.ZipFile(path) as zf:
        try:
            data = zf.read("word/document.xml")
        except KeyError:
            return got
    root = ET.fromstring(data)
    body = root.find(W + "body")
    if body is None:
        return got

    stack = []                       # 필드 테두리. 가장 안쪽이 끝
    state = {"top": None, "box": 0}

    def mark():
        top = state["top"]
        if top is None:
            return
        if any(f["toc"] for f in stack):
            got.be.add(top)
        if any(f["toc"] and f["part"] == "result" for f in stack):
            got.se.add(top)

    def visit(node, body_level):
        for child in node:
            tag = child.tag
            if body_level:
                # 본문 직속 자식이 바뀌면 **자리를 놓는다** — 놓지 않으면
                # 뒤따르는 `w:tbl`·`w:sdt` 의 글자가 앞 문단에 붙는다
                # (실측: 30문서에서 이음 어긋남 19건)
                if tag == W + "p":
                    state["top"] = got.count
                    got.texts[got.count] = []
                    got.count += 1
                else:
                    state["top"] = None
            if tag == W + "fldChar":
                kind = child.get(W + "fldCharType")
                if kind == "begin":
                    stack.append({"instr": "", "toc": False,
                                  "part": "instr"})
                elif kind == "separate":
                    if stack:
                        stack[-1]["part"] = "result"
                elif kind == "end":
                    if stack:
                        stack.pop()
                mark()
                continue
            if tag == W + "instrText":
                if stack:
                    stack[-1]["instr"] += (child.text or "")
                    was = stack[-1]["toc"]
                    stack[-1]["toc"] = is_toc_instr(stack[-1]["instr"])
                    if stack[-1]["toc"] and not was:
                        got.fields += 1
                mark()
                continue
            if tag == W + "fldSimple":
                code = child.get(W + "instr") or ""
                toc = is_toc_instr(code)
                if toc:
                    got.fields += 1
                stack.append({"instr": code, "toc": toc, "part": "result"})
                mark()
                visit(child, False)
                stack.pop()
                continue
            if tag == W + "t":
                if state["top"] is not None and not state["box"]:
                    got.texts[state["top"]].append(child.text or "")
                continue
            if tag == W + "txbxContent":
                state["box"] += 1
                visit(child, False)
                state["box"] -= 1
                continue
            mark()
            visit(child, False)

    visit(body, True)
    got.texts = {k: "".join(v) for k, v in got.texts.items()}
    return got


def flat(text):
    """공백을 전부 지운 글자 — 이음 확인에만 쓴다."""
    return "".join((text or "").split())


def tail_number(text):
    """줄 끝이 **번호**인가. 목차 항목의 꼴이다 — `제목<탭>12`.

    **꼴 신호이고 판정이 아니다.** 이 칸은 "그 자리가 제목인가" 를 묻지
    않는다 (카드 §0). 묻는 것은 "관문을 열면 들어오는 자리가 목차 항목의
    꼴인가" 이고, 그것이 §6.6 의 **잃는 쪽** 대리 지표다.

    낱말 목록도 고정 수치도 쓰지 않는다 — 끝 글자가 숫자인지와 탭이
    있는지뿐이다.
    """
    body = (text or "").rstrip()
    return bool(body) and body[-1].isdigit()


class Tally(object):
    """모든 문서를 합친 셈. 칸을 비우지 않는다 (§6.6)."""

    def __init__(self):
        self.docs = 0
        self.unread = []
        # §1
        self.universe = 0
        self.first_all = collections.Counter()
        self.indep_all = collections.Counter()
        self.ladder = 0                       # 사다리 자리 (단계 1·2)
        self.ladder_new = 0                   # 그 가운데 지금 제목 아닌 것
        self.ladder_first = collections.Counter()
        self.ladder_q81 = collections.Counter()
        self.ladder_pass = 0
        self.selfcheck_bad = 0
        self.selfcheck_n = 0
        # 이음
        self.join_n = 0
        self.join_same = 0
        self.join_diff = 0
        self.join_miss = 0
        self.offjoin = collections.Counter()
        self.xml_fields = 0
        self.prod_fields = 0
        # §2
        self.toc_split = collections.Counter()
        self.toc_split_ladder = collections.Counter()
        self.m22 = []                         # 전수 M2-2 자리
        self.m22_ladder = []                  # 사다리 모집단 M2-2 자리
        self.m22_se = 0
        self.cross = collections.Counter()
        self.cross_head = collections.Counter()
        self.missed = []
        # §3
        self.long_ratio = collections.Counter()
        self.long_ratio_ladder = collections.Counter()
        self.long_sig = collections.Counter()
        self.long_sig_ladder = collections.Counter()
        self.long_n = 0
        self.long_n_ladder = 0
        self.median_bin = collections.Counter()
        self.median_zero = 0
        self.sweep_pass = collections.Counter()
        self.sweep_head = collections.Counter()
        self.sweep_sig = collections.defaultdict(collections.Counter)
        self.sweep_doc = collections.defaultdict(collections.Counter)
        # §4
        self.run_len = collections.defaultdict(collections.Counter)
        self.run_big = collections.defaultdict(
            lambda: {"묶음": 0, "제목": 0, "최대": 0})
        self.rows = []


def runs_of(indexes):
    """연달아 붙은 묶음의 길이 열. `indexes` 는 모집단 안 색인이다."""
    out = []
    for index in sorted(indexes):
        if out and index == out[-1][-1] + 1:
            out[-1].append(index)
        else:
            out.append([index])
    return [len(group) for group in out]


def bin_ratio(ratio):
    for low, high in RATIO_BINS:
        if low <= ratio < high:
            return "%g–%g" % (low, high) if high != float("inf") \
                else "%g 이상" % low
    return "1 이하"


def bin_median(value):
    for low, high in MEDIAN_BINS:
        if low <= value <= high:
            if low == high:
                return "%d" % low
            if high >= 10 ** 9:
                return "%d 이상" % low
            return "%d–%d" % (low, high)
    return "?"


def one_doc(path, key, tally):
    """문서 하나를 재고 `tally` 에 더한다."""
    doc = parse.parse(path)
    labels = _pipeline.run(doc, order=("D0", "D1", "D3"))
    stat = labels.stats
    toc_at = {item.path: item for item in labels.tocs}
    blocked = frozenset(item.path for item in labels.tocs
                        if item.field >= 0 or item.style is not None)
    head_at = frozenset(item.path for item in labels.headings)

    sites = _walk.paragraphs(doc) + _walk.parts(doc)
    uni = _pipeline._outside_box(sites)        # `label()` 이 도는 자리
    tally.universe += len(uni)

    xml = read_toc_fields(path)
    tally.xml_fields += xml.fields
    tally.prod_fields += len({item.field for item in labels.tocs
                              if item.field >= 0})

    # ── 제품 경로 ↔ 독립 색인 이음 ────────────────────────────────
    tops = [s for s in uni if TOP.match(s.path) and s.container == "body"]
    top_index = {}
    for order, site in enumerate(tops):
        top_index[site.path] = order
        mine = xml.texts.get(order)
        tally.join_n += 1
        if mine is None:
            tally.join_miss += 1
        elif flat(mine) == flat(site.text):
            tally.join_same += 1
        else:
            tally.join_diff += 1

    median = stat.median_len or 0
    tally.median_bin[bin_median(median)] += 1
    if not median:
        tally.median_zero += 1

    new_head = {k: [] for k in SWEEP}
    toc_open = []

    for index, site in enumerate(uni):
        text = site.text.strip()
        gates = _s2.gates_of(site, stat, blocked)
        signals = _s2.signals_of(site, stat)
        nsig = sum(1 for s in SIGNALS if signals[s])
        declared = _headings.declared_tier(site) is not None
        for gate in PRODUCT_ORDER:
            if gates[gate]:
                tally.indep_all[gate] += 1

        # 제품 순서 attribution. `목차` 뒤에 **선언 제목**이 온다
        first = ""
        if gates["목차"]:
            first = "목차"
        elif declared:
            first = "선언 제목"
        else:
            first = next((g for g in PRODUCT_ORDER[1:] if gates[g]), "")
        if not first:
            first = "제목 (추론)" if nsig else "신호 0"
        tally.first_all[first] += 1

        # 자기 확인 — 내 attribution 과 제품 라벨이 같은가
        tally.selfcheck_n += 1
        mine_head = first in ("선언 제목", "제목 (추론)")
        if mine_head != (site.path in head_at):
            tally.selfcheck_bad += 1

        # ── 관문과 독립 읽기를 **두 방향으로** 맞춘다 (§6.6) ─────────
        order = top_index.get(site.path)
        if order is not None:
            item = toc_at.get(site.path)
            field = bool(item is not None and item.field >= 0)
            style = bool(item is not None and item.style is not None)
            indep = order in xml.be
            if field:
                kind = "제품 field ∧ 독립 안" if indep \
                    else "제품 field ∧ 독립 밖"
            elif style:
                kind = "제품 style 만 ∧ 독립 안" if indep \
                    else "제품 style 만 ∧ 독립 밖"
            elif indep:
                kind = "제품 안 막음 ∧ 독립 안"
            else:
                kind = "둘 다 아니다"
            tally.cross[kind] += 1
            if site.path in head_at:
                tally.cross_head[kind] += 1
            if kind == "제품 안 막음 ∧ 독립 안" and len(tally.missed) < 20:
                tally.missed.append({"doc": key, "path": site.path,
                                     "head": site.path in head_at,
                                     "text": text[:60]})

        rung = rung_of(site.text) if site.container == "body" else None
        in_ladder = rung is not None and site.path not in head_at
        if rung is not None:
            tally.ladder += 1
        if in_ladder:
            tally.ladder_new += 1
            tally.ladder_first[first] += 1
            tally.ladder_q81[
                next((g for g in _s2.GATES if gates[g]), "지남")] += 1
            if not any(gates.values()):
                tally.ladder_pass += 1

        # ── §2 G-목차 ────────────────────────────────────────────
        if first == "목차":
            item = toc_at.get(site.path)
            field = bool(item is not None and item.field >= 0)
            style = bool(item is not None and item.style is not None)
            kind = ("둘 다" if field and style else
                    "field 만" if field else
                    "style 만" if style else "둘 다 아님")
            tally.toc_split[kind] += 1
            if in_ladder:
                tally.toc_split_ladder[kind] += 1
            if kind == "style 만":
                order = top_index.get(site.path)
                if order is None:
                    tally.offjoin[site.container] += 1
                elif order in xml.be:
                    pass                      # 독립 눈으로도 필드 안이다
                else:
                    if order in xml.se:
                        tally.m22_se += 1
                    other = [g for g in PRODUCT_ORDER[1:] if gates[g]]
                    row = {"doc": key, "path": site.path,
                           "toc_n": item.style, "declared": declared,
                           "nsig": nsig, "other_gates": other,
                           "len": len(text), "median": median,
                           "ladder": in_ladder,
                           "tail_num": tail_number(site.text),
                           "tab": "\t" in site.text,
                           "text": text[:80]}
                    tally.m22.append(row)
                    if in_ladder:
                        tally.m22_ladder.append(row)
                    if declared or (not other and nsig):
                        toc_open.append(index)

        # ── §3 G-길다 ────────────────────────────────────────────
        if first == "길다":
            ratio = len(text) / float(median) if median else 0.0
            tally.long_n += 1
            tally.long_ratio[bin_ratio(ratio)] += 1
            tally.long_sig[nsig] += 1
            if in_ladder:
                tally.long_n_ladder += 1
                tally.long_ratio_ladder[bin_ratio(ratio)] += 1
                tally.long_sig_ladder[nsig] += 1
            for k in SWEEP:
                if len(text) <= median * k:
                    tally.sweep_pass[k] += 1
                    if nsig:
                        tally.sweep_head[k] += 1
                        tally.sweep_sig[k][nsig] += 1
                        tally.sweep_doc[k][key] += 1
                        new_head[k].append(index)

    # ── §4 반대 방향 — 연달아 붙은 묶음 ──────────────────────────
    groups = dict([("목차(style 몫 열기)", toc_open)]
                  + [("길다 k=%g" % k, new_head[k]) for k in SWEEP])
    for name in OPEN_NAMES:
        for length in runs_of(groups[name]):
            tally.run_len[name][length] += 1
            if length >= 3:
                tally.run_big[name]["묶음"] += 1
                tally.run_big[name]["제목"] += length
                tally.run_big[name]["최대"] = max(
                    tally.run_big[name]["최대"], length)


def read_paths(path):
    """목록 파일에서 경로를 읽는다 — 공백 든 파일명이 있다."""
    with open(path, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle
                if line.strip() and not line.startswith("#")]


def table(add, head, rows):
    add("| " + " | ".join(head) + " |")
    add("|" + "|".join(["---"] * len(head)) + "|")
    for row in rows:
        add("| " + " | ".join(str(c) for c in row) + " |")
    add("")


def write_report(tally, args, out):
    lines = []

    def add(text=""):
        lines.append(text)

    add("# Q-83 — 제목 관문 전수 측정")
    add()
    add("제품 사본의 묶음 해시: `%s`" % (args.tree or "(적지 않았다)"))
    add("읽은 문서 **%d** · 읽지 못한 것 **%d**"
        % (tally.docs, len(tally.unread)))
    add()
    add("**분모**: %s" % (args.note or args.paths))
    add()
    add("**이 도구가 재는 방향**: 얻는 쪽(§2·§3)과 잃는 쪽(§4)을 같은 표에 "
        "둔다 (AGENTS.md §6.6). **진짜 제목인지는 묻지 않는다** (카드 §0)")
    add()

    add("## 0. 이음 확인 — 독립 읽기와 제품 경로가 맞는가")
    add()
    table(add, ["칸", "수"], [
        ["이은 본문 직속 문단", tally.join_n],
        ["글자가 같다", tally.join_same],
        ["글자가 다르다", tally.join_diff],
        ["독립 쪽에 그 색인이 없다", tally.join_miss],
        ["독립이 센 목차 필드 선언", tally.xml_fields],
        ["제품이 센 목차 필드 `ident`", tally.prod_fields],
    ])
    add("자기 확인 — 내 attribution 이 세운 제목과 제품 `D3` 라벨이 "
        "**다른 자리 %d / %d**" % (tally.selfcheck_bad, tally.selfcheck_n))
    add()

    add("## 1. 관문별 자리 — **제품 순서** (headings.py:183–204 · :260)")
    add()
    add("### 1-가. 전수 자리 (`_outside_box` · `label()` 이 도는 자리)")
    add()
    rows = []
    for key in PRODUCT_ORDER:
        rows.append([key, tally.first_all.get(key, 0),
                     tally.indep_all.get(key, 0)])
    for key in ("선언 제목", "제목 (추론)", "신호 0"):
        rows.append([key, tally.first_all.get(key, 0), "—"])
    rows.append(["**합**", sum(tally.first_all.values()), "—"])
    rows.append(["글상자 (모집단에서 미리 뺀다)", "없다", "없다"])
    table(add, ["관문 / 끝자리", "첫 관문으로 걸린 자리", "홀로 평가했을 때"],
          rows)
    add("분모 = 전수 자리 **%d**" % tally.universe)
    add()

    add("### 1-나. 사다리 모집단 — Q-81 §10 의 `㉮ 절대`(단계 1·2)")
    add()
    add("**사다리를 정책으로 되살리지 않는다** (D-110). `626` 의 분모를 "
        "맞추려면 같은 모집단이어야 하므로 **꼴만** 빌렸다.")
    add()
    add("사다리 자리(단계 1·2) **%d** · 그 가운데 지금 제목이 아닌 것 "
        "**%d** · 관문을 하나도 안 받는 것 **%d**"
        % (tally.ladder, tally.ladder_new, tally.ladder_pass))
    add()
    rows = []
    for key in list(PRODUCT_ORDER) + ["선언 제목", "제목 (추론)", "신호 0"]:
        rows.append([key, tally.ladder_first.get(key, 0)])
    blocked_sum = sum(tally.ladder_first.get(g, 0) for g in PRODUCT_ORDER)
    rows.append(["**관문 합**", blocked_sum])
    rows.append(["**모집단 합**", sum(tally.ladder_first.values())])
    table(add, ["관문 / 끝자리 (제품 순서)", "자리"], rows)
    add("Q-81 도구의 순서(`q81_shape.GATES`)로 같은 불리언을 다시 세면:")
    add()
    table(add, ["관문 (Q-81 순서)", "자리"],
          [[g, tally.ladder_q81.get(g, 0)] for g in
           list(_s2.GATES) + ["지남"]])

    add("## 2. G-목차 — `field` 몫과 `style` 몫")
    add()
    kinds = ["field 만", "style 만", "둘 다", "둘 다 아님"]
    table(add, ["갈래", "전수 자리", "사다리 모집단"],
          [[k, tally.toc_split.get(k, 0),
            tally.toc_split_ladder.get(k, 0)] for k in kinds]
          + [["**합**", sum(tally.toc_split.values()),
              sum(tally.toc_split_ladder.values())]])
    add("### 관문과 독립 읽기를 **두 방향으로** 맞춘다 (§6.6)")
    add()
    add("본문 직속 문단 **%d** 을 네 갈래로 가른다. `둘 다 아니다` 는 "
        "분모를 남기려고 둔다." % tally.join_n)
    add()
    table(add, ["갈래", "자리", "그 가운데 지금 제목"],
          [[k, tally.cross.get(k, 0), tally.cross_head.get(k, 0)] for k in
           ("제품 field ∧ 독립 안", "제품 field ∧ 독립 밖",
            "제품 style 만 ∧ 독립 안", "제품 style 만 ∧ 독립 밖",
            "제품 안 막음 ∧ 독립 안", "둘 다 아니다")])
    if tally.missed:
        add("`제품 안 막음 ∧ 독립 안` 의 보기 (20개까지):")
        add()
        table(add, ["문서", "경로", "지금 제목", "글자"],
              [[r["doc"][:12], r["path"], "예" if r["head"] else "아니오",
                r["text"].replace("|", "\\|")] for r in tally.missed])
    add("### M2-2 — `style` 몫 가운데 **어떤 목차 필드 구간에도 들지 않는** 자리")
    add()
    docs_all = collections.Counter(r["doc"] for r in tally.m22)
    docs_lad = collections.Counter(r["doc"] for r in tally.m22_ladder)
    top_all = docs_all.most_common(1)[0][1] if docs_all else 0
    top_lad = docs_lad.most_common(1)[0][1] if docs_lad else 0
    table(add, ["눈금", "자리", "문서", "상위 1문서", "상위 1문서를 뺀 뒤"], [
        ["전수", len(tally.m22), len(docs_all), top_all,
         len(tally.m22) - top_all],
        ["사다리 모집단", len(tally.m22_ladder), len(docs_lad), top_lad,
         len(tally.m22_ladder) - top_lad],
    ])
    add("그 가운데 **결과 구역(`se`)으로는 들어가는** 자리 **%d** — "
        "`be` 로 판정했으므로 0 이어야 한다" % tally.m22_se)
    add()
    add("이을 수 없어 뺀 자리 (`조인 밖`): %s"
        % (", ".join("%s %d" % (k, v)
                     for k, v in sorted(tally.offjoin.items())) or "없다"))
    add()
    add("### M2-3 — 문서당 자리 수 (전수 · 상위 10)")
    add()
    table(add, ["문서", "자리"], docs_all.most_common(10) or [["없다", 0]])
    add("### M2-4 — `toc N` 수준의 분포 (전수)")
    add()
    levels = collections.Counter(r["toc_n"] for r in tally.m22)
    table(add, ["toc N", "자리"],
          sorted(levels.items()) or [["없다", 0]])
    add("선언(`heading N` 등)이 함께 있는 자리 **%d** · 다른 관문이 함께 "
        "서는 자리 **%d** · 신호가 하나도 없는 자리 **%d**"
        % (sum(1 for r in tally.m22 if r["declared"]),
           sum(1 for r in tally.m22 if r["other_gates"]),
           sum(1 for r in tally.m22 if not r["nsig"] and not r["declared"])))
    add()
    add("### M2-2 의 꼴 — **잃는 쪽** (§6.6 · 꼴이고 판정이 아니다)")
    add()

    def shape_key(row):
        if row["tail_num"]:
            return "끝이 숫자 ∧ 탭 있다" if row["tab"] \
                else "끝이 숫자 ∧ 탭 없다"
        return "끝이 숫자가 아니다"

    opened = [r for r in tally.m22
              if r["declared"] or (not r["other_gates"] and r["nsig"])]
    left = collections.Counter(shape_key(r) for r in tally.m22)
    right = collections.Counter(shape_key(r) for r in opened)
    table(add, ["꼴", "M2-2 자리 (%d)" % len(tally.m22),
                "열면 제목이 되는 자리 (%d)" % len(opened)],
          [[k, left.get(k, 0), right.get(k, 0)] for k in
           ("끝이 숫자 ∧ 탭 있다", "끝이 숫자 ∧ 탭 없다",
            "끝이 숫자가 아니다")])
    add("### M2-5 — 글자 20개 (전수 · 문서 순서)")
    add()
    table(add, ["문서", "경로", "toc N", "신호", "글자"],
          [[r["doc"][:12], r["path"], r["toc_n"], r["nsig"],
            r["text"].replace("|", "\\|")] for r in tally.m22[:20]]
          or [["없다", "", "", "", ""]])

    add("## 3. G-길다 — `median_len` 하나가 신호 여럿을 이기는가")
    add()
    add("분모: 길다로 **첫 관문이 걸린** 자리 — 전수 **%d** · 사다리 모집단 "
        "**%d**" % (tally.long_n, tally.long_n_ladder))
    add()
    add("### M3-1 — `len(text) / median_len`")
    add()
    names = [("%g–%g" % (a, b) if b != float("inf") else "%g 이상" % a)
             for a, b in RATIO_BINS]
    table(add, ["칸", "전수", "사다리 모집단"],
          [[n, tally.long_ratio.get(n, 0),
            tally.long_ratio_ladder.get(n, 0)] for n in names])
    add("### M3-2 — 문서별 `median_len`")
    add()
    order = [bin_median(a) if a == b else
             ("%d 이상" % a if b >= 10 ** 9 else "%d–%d" % (a, b))
             for a, b in MEDIAN_BINS]
    table(add, ["median_len", "문서"],
          [[n, tally.median_bin.get(n, 0)] for n in order])
    add("### M3-5 — `median_len == 0` 인 문서 **%d** (관문이 아예 안 선다)"
        % tally.median_zero)
    add()
    add("### M3-3 — 동시에 서는 인정 신호의 개수")
    add()
    table(add, ["신호 수", "전수", "사다리 모집단"],
          [[n, tally.long_sig.get(n, 0), tally.long_sig_ladder.get(n, 0)]
           for n in range(6)]
          + [["**3 이상**",
              sum(v for n, v in tally.long_sig.items() if n >= 3),
              sum(v for n, v in tally.long_sig_ladder.items() if n >= 3)]])
    add("### M3-4 — 임계값 스윕 `median_len × k`")
    add()
    rows = []
    for k in SWEEP:
        docs = tally.sweep_doc[k]
        top = docs.most_common(1)[0][1] if docs else 0
        rows.append([
            "%g" % k, tally.sweep_pass.get(k, 0), tally.sweep_head.get(k, 0),
            len(docs), top, tally.sweep_head.get(k, 0) - top,
            " / ".join("%d:%d" % (n, tally.sweep_sig[k].get(n, 0))
                       for n in range(1, 6)),
            sum(v for n, v in tally.sweep_sig[k].items() if n >= 3),
        ])
    table(add, ["k", "관문 통과", "제목이 되는 자리", "문서", "상위 1문서",
                "상위 1문서를 뺀 뒤", "신호 수:자리", "신호 3 이상"], rows)

    add("## 4. 반대 방향 — 연달아 붙은 묶음 (§6.6 · D-72 선례)")
    add()
    rows = []
    # **칸을 비우지 않는다** (§6.6) — 0 인 갈래도 줄을 낸다
    for name in OPEN_NAMES:
        counter = tally.run_len[name]
        big = tally.run_big[name]
        total = sum(n * v for n, v in counter.items())
        rows.append([
            name, total,
            " / ".join("%d:%d" % (n, counter[n]) for n in sorted(counter)),
            big["묶음"], big["제목"], big["최대"],
            ("%.1f%%" % (100.0 * big["제목"] / total)) if total else "—",
        ])
    table(add, ["열었을 때", "새 제목", "묶음 길이:수", "연달아 3 이상 묶음",
                "그 묶음이 낸 제목", "최대 길이", "이득 가운데 비율"],
          rows or [["없다", 0, "", 0, 0, 0, "—"]])
    add("### M4-3 — 새 제목이 문서에 몰리는 정도 (상위 5)")
    add()
    rows = []
    for k in SWEEP:
        docs = tally.sweep_doc[k]
        rows.append(["길다 k=%g" % k,
                     " / ".join("%s:%d" % (d[:8], n)
                                for d, n in docs.most_common(5)) or "없다"])
    docs = collections.Counter(
        r["doc"] for r in tally.m22
        if r["declared"] or (not r["other_gates"] and r["nsig"]))
    rows.append(["목차(style 몫 열기)",
                 " / ".join("%s:%d" % (d[:8], n)
                            for d, n in docs.most_common(5)) or "없다"])
    table(add, ["열었을 때", "문서:새 제목 (상위 5)"], rows)

    if tally.unread:
        add("## 읽지 못한 문서")
        add()
        for key, why in tally.unread:
            add("- `%s` — %s" % (key, why))
        add()

    with open(out, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--jsonl", default=None)
    ap.add_argument("--src", default=None)
    ap.add_argument("--tree", default="", help="git rev-parse <커밋>:03_src")
    ap.add_argument("--note", default="", help="분모를 가리는 한 줄")
    args = ap.parse_args(argv)

    sys.stderr.write("제품 자리: %s\n" % SRC)
    sys.stderr.write("word2md.parse: %s\n" % parse.__file__)

    tally = Tally()
    for path in read_paths(args.paths):
        key = os.path.splitext(os.path.basename(path))[0]
        try:
            one_doc(path, key, tally)
        except Exception as exc:                 # 측정은 멈추지 않는다
            tally.unread.append((key, "%s: %s" % (type(exc).__name__, exc)))
            continue
        tally.docs += 1

    write_report(tally, args, args.out)
    if args.jsonl:
        with open(args.jsonl, "w", encoding="utf-8") as handle:
            for row in tally.m22:
                handle.write(json.dumps(dict(row, kind="M2-2"),
                                        ensure_ascii=False,
                                        sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
