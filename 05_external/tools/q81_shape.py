# -*- coding: utf-8 -*-
"""Q-81 · 제목 추론의 **번호꼴**을 꼴마다 센다 — 관문과 신호를 갈라서.

## 무엇을 재는가

`dla/headings.py` 의 `_SEGMENT` 는 번호꼴을 **십진 하나**로 본다. 넓힐 꼴을
고르려면 꼴마다 **그 자리가 정말 제목인가**를 재야 한다. 채택 기준은 측정
**전에** `05_external/Q81_CRITERION.md` 에 적었고 이 도구는 그 문서의 §1~§5 를
그대로 셈한다.

## 제품을 **부른다** — 관문과 신호를 베끼지 않는다

`pipeline.run(doc, order=("D0","DN","D1","D3"))` 을 돌려 `D0` 통계 · 목차 라벨 ·
제품이 실제로 낸 제목 집합을 받는다. 관문과 신호는 `headings` 모듈의 함수를
**그대로 부른다** (`declared_tier` · `blocked_by_outline` · `_OTHER_ROLES` ·
`_SEGMENT` · `stats.para_size` · `stats.para_bold` · `stats.space_before`).

제품은 첫 관문에서 멈추므로 어느 관문이 막았는지 알 수 없다 — 그래서 관문을
**독립으로** 평가하고 두 갈래로 찍는다 (기준 §1-3).

    (ㄱ) 관문별 독립 셈    한 자리가 여러 관문에 들면 여러 번 센다
    (ㄴ) 우선순위 귀속 셈  첫 관문에만 센다. 합이 |P| 다

## 꼴은 **글자**에서 가른다 — 선언이 아니다

이 과업의 과녁은 `numPr` 이 **없는** 문단이다 (워드가 번호를 그리는 자리는
관문 `numPr` 이 막는다). 그러므로 꼴은 문단의 글자 앞머리에서 읽는다. 꼴 표와
그 순서는 기준 §2 가 가지고 **여기서 늘리지 않는다.**

글자집합은 ECMA-376 `ST_NumberFormat` 이 쓰는 것이다 — `ganada` ·
`lowerLetter`·`upperLetter` · `lowerRoman`·`upperRoman` ·
`decimalEnclosedCircle`. 코퍼스에서 고른 낱말 목록이 아니다.

## 판정은 프록시다 — 사람이 읽은 정답이 아니다

신호 셋(`R` 이웃 되풀이 · `C` 아래에 내용 · `S` 짧다)과 세 갈래 판정은 기준
§3 이 가진다. 고정 수치가 없다 — 두 문단 맞비교와 문서 내 서열뿐이다. 판정이
프록시이므로 자리마다의 글자를 `--jsonl` 로 함께 내보내 눈으로 볼 수 있게
둔다.

## 네 수를 같은 표에 (AGENTS.md §6.6)

꼴마다 `자리 수 · 제목으로 보이는 것 · 아닌 것 · 가를 수 없는 것` 을 **같은
표에** 찍는다. 한 갈래가 0 이어도 칸을 비우지 않는다. 이 도구가 세는 것은
**자리의 수**이고 글자의 출력 횟수가 아니므로 `0번/1번/2번 이상` 축은 쓰지
않는다 (쓸 수 있는 칸이 없다).

## 제품은 **사본**에서 읽는다

`--src` 로 겨눈다. 주지 않으면 이 파일 위치에서 유도한 `ROOT/03_src` 다.
`argparse` **보다 먼저** `sys.argv` 를 훑는다 — 뒤에서 넣으면 작업 트리가
`sys.path` 앞에 온다.

사용법:

    python3 -I 05_external/tools/q81_shape.py --paths <목록 파일> \\
        --out 05_external/results/Q81_shape.md \\
        --jsonl 05_external/results/Q81_sites.jsonl [--src <03_src 경로>]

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

from word2md import parse                                        # noqa: E402
from word2md.dla import headings as _headings                    # noqa: E402
from word2md.dla import pipeline as _pipeline                    # noqa: E402
from word2md.dla import stats as _stats                          # noqa: E402
from word2md.dla import walk as _walk                            # noqa: E402

# ── 꼴 표 — 기준 §2. **첫 일치가 이긴다.** 여기서 늘리지 않는다 ──────────
GANADA = "가나다라마바사아자차카타파하"          # ECMA-376 `ganada`
ROMAN = "ivxlcdmIVXLCDM"                        # `lowerRoman`·`upperRoman`
CIRCLED = "①-⑳"                       # `decimalEnclosedCircle` ①…⑳

SHAPES = (
    ("괄호쌍-숫자", re.compile(r"^\s*\(\s*\d+\s*\)\s*\S")),
    ("괄호쌍-한글", re.compile(r"^\s*\(\s*[%s]\s*\)\s*\S" % GANADA)),
    ("괄호쌍-글자", re.compile(r"^\s*\(\s*[A-Za-z]\s*\)\s*\S")),
    ("닫는괄호-숫자", re.compile(r"^\s*\d+\)\s*\S")),
    ("십진", re.compile(r"^\s*\d+(?:\.\d+)*\.?\s+\S")),
    ("한글-점", re.compile(r"^\s*[%s]\.\s+\S" % GANADA)),
    ("한글-닫는괄호", re.compile(r"^\s*[%s]\)\s*\S" % GANADA)),
    ("로마-점", re.compile(r"^\s*[%s]{2,}\.\s+\S" % ROMAN)),
    ("로마-닫는괄호", re.compile(r"^\s*[%s]{2,}\)\s*\S" % ROMAN)),
    ("글자-점", re.compile(r"^\s*[A-Za-z]\.\s+\S")),
    ("글자-닫는괄호", re.compile(r"^\s*[A-Za-z]\)\s*\S")),
    ("원문자", re.compile(r"^\s*[%s]\s*\S" % CIRCLED)),
)
NONE_SHAPE = "번호없음"
SHAPE_ORDER = tuple(name for name, _ in SHAPES) + (NONE_SHAPE,)

# 십진의 깊이를 읽는다 (기준 §3-2 의 `R` 이 깊이를 본다)
_DEPTH = re.compile(r"^\s*(\d+(?:\.\d+)*)")

# 관문 — 기준 §1-2. 이름 순서가 기준 §1-3 (ㄴ) 의 **우선순위**다
GATES = ("글상자", "표 안", "목차", "numPr", "윤곽 9", "다른 역할",
         "길다", "빈 문단", "선언")
SIGNALS = ("keepNext", "굵게", "큼", "간격최상위", "십진세그먼트")


def shape_of(text):
    """꼴 이름과 깊이. 기준 §2 의 순서로 **첫 일치**를 쓴다."""
    for name, pattern in SHAPES:
        if pattern.match(text):
            if name == "십진":
                found = _DEPTH.match(text)
                depth = len(found.group(1).split(".")) if found else 1
                return name, depth
            return name, 1
    return NONE_SHAPE, 1


def gates_of(site, stat, blocked):
    """관문 아홉을 **독립으로** 평가한다. 제품 함수를 부른다."""
    para = site.para
    text = site.text.strip()
    return {
        "글상자": getattr(para, "origin", "") == "textbox",
        "표 안": bool(site.in_table),
        "목차": site.path in blocked,
        "numPr": para.numbering is not None,
        "윤곽 9": _headings.blocked_by_outline(site),
        "다른 역할": para.style.key in _headings._OTHER_ROLES,
        "길다": bool(stat.median_len) and len(text) > stat.median_len,
        "빈 문단": not text,
        "선언": _headings.declared_tier(site) is not None,
    }


def signals_of(site, stat):
    """인정 신호 다섯. 제품 함수를 부른다."""
    para = site.para
    size = _stats.para_size(para)
    return {
        "keepNext": bool(para.style.keep_next),
        "굵게": bool(_stats.para_bold(para)),
        "큼": bool(size is not None and stat.body_size is not None
                   and size > stat.body_size),
        "간격최상위": stat.space_tier(_stats.space_before(para)) == 0,
        "십진세그먼트": bool(_headings._SEGMENT.match(site.text)),
    }


def quartile(values):
    """1사분위 — `정렬[len//4]`. 기준 §3-2 의 `S` 가 쓰는 눈금."""
    if not values:
        return 0
    ordered = sorted(values)
    return ordered[len(ordered) // 4]


class DocResult(object):
    """한 문서의 셈. 모아 찍기 위한 그릇이다."""

    def __init__(self):
        self.rows = []                      # T 자리의 기록
        self.gate_indep = collections.Counter()
        self.gate_first = collections.Counter()
        # (꼴, 칸) → 자리. 칸은 `전체` · `이미 제목` · 관문 이름 · `기타`
        self.census = collections.Counter()
        self.p_total = 0
        self.v2 = []                         # 글상자만 막은 신호 있는 자리
        self.circled_text = collections.Counter()
        self.circled_drawn = 0
        self.has_decimal_heading = False
        self.has_declared_heading = False


def one_doc(path):
    """문서 하나를 재고 `DocResult` 를 낸다."""
    doc = parse.parse(path)
    labels = _pipeline.run(doc, order=("D0", "DN", "D1", "D3"))
    stat = labels.stats
    out = DocResult()

    blocked = frozenset(item.path for item in labels.tocs
                        if item.field >= 0 or item.style is not None)
    heading_path = {item.path: item for item in labels.headings}
    for item in labels.headings:
        if item.evidence == "번호세그먼트":
            out.has_decimal_heading = True
        if item.source == "declared":
            out.has_declared_heading = True

    sites = _walk.paragraphs(doc) + _walk.parts(doc)
    pool = _pipeline._body(sites)
    box_free = _pipeline._outside_box(sites)
    body = tuple(s for s in box_free
                 if s.container == "body" and s.text.strip())
    at = {s.path: i for i, s in enumerate(body)}
    bshape = [shape_of(s.text) for s in body]
    blen = [len(s.text.strip()) for s in body]
    q1 = quartile(blen)

    # 워드가 그린 원문자 (V3) — `DN` 의 글자를 본다
    circled = re.compile("[%s]" % CIRCLED)
    for item in labels.numbers:
        if circled.search(item.text or ""):
            out.circled_drawn += 1

    for site in pool:
        text = site.text.strip()
        gates = gates_of(site, stat, blocked)
        signals = signals_of(site, stat)
        name, depth = shape_of(site.text)
        if name == "원문자":
            out.circled_text["numPr" if gates["numPr"] else "글자만"] += 1

        in_out = site.path in heading_path
        in_p = (not in_out) and (signals["큼"] or name != NONE_SHAPE)
        out.census[(name, "전체")] += 1
        if in_out:
            out.census[(name, "이미 제목")] += 1
        if not in_p:
            continue
        out.p_total += 1
        for gate in GATES:
            if gates[gate]:
                out.gate_indep[gate] += 1
        first = next((g for g in GATES if gates[g]), "기타")
        out.gate_first[first] += 1
        out.census[(name, first)] += 1

        # V2 — 글상자**만** 막았고 신호가 서는 자리
        if gates["글상자"] and any(signals.values()) and not any(
                gates[g] for g in GATES if g != "글상자"):
            out.v2.append({"path": site.path, "shape": name,
                           "origin": getattr(site.para, "origin", ""),
                           "signals": [s for s in SIGNALS if signals[s]],
                           "text": text[:80]})

        if first != "기타" or any(signals.values()):
            continue

        # ── 과녁 T. 판정 신호 셋 (기준 §3-2) ─────────────────────────
        index = at.get(site.path)
        if index is None:                    # 있을 수 없다 — 셈을 남긴다
            out.rows.append({"path": site.path, "shape": name,
                             "verdict": "열밖", "text": text[:120]})
            continue
        here = (name, depth)
        prev = bshape[index - 1] if index > 0 else None
        nxt = bshape[index + 1] if index + 1 < len(bshape) else None
        repeat = (prev == here) or (nxt == here)
        content = bool(nxt is not None and nxt[0] == NONE_SHAPE
                       and blen[index + 1] > blen[index])
        short = blen[index] <= q1
        if content and short and not repeat:
            verdict = "제목"
        elif repeat and not content:
            verdict = "아님"
        else:
            verdict = "가를수없음"

        # V4 — 바로 앞의 제품 제목
        up_level, up_evidence = None, None
        for back in range(index - 1, -1, -1):
            found = heading_path.get(body[back].path)
            if found is not None:
                up_level, up_evidence = found.level, found.evidence
                break

        out.rows.append({
            "path": site.path, "shape": name, "depth": depth,
            "verdict": verdict, "R": repeat, "C": content, "S": short,
            "len": blen[index], "q1": q1,
            "up_level": up_level, "up_evidence": up_evidence,
            "text": text[:120],
        })
    return out


def read_paths(path):
    """목록 파일에서 경로를 읽는다 — 공백 든 파일명이 있다."""
    with open(path, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle
                if line.strip() and not line.startswith("#")]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--jsonl", default=None)
    ap.add_argument("--src", default=None)
    ap.add_argument("--tree", default="", help="git rev-parse <커밋>:03_src")
    ap.add_argument("--note", default="", help="분모를 가리는 한 줄")
    args = ap.parse_args(argv)

    paths = read_paths(args.paths)
    rows, errors = [], []
    gate_indep = collections.Counter()
    gate_first = collections.Counter()
    census = collections.Counter()
    p_total = 0
    v2 = []
    circled_text = collections.Counter()
    circled_drawn = 0
    doc_of = {}
    shape_docs = collections.defaultdict(set)
    decimal_docs, declared_docs = set(), set()

    for path in paths:
        key = os.path.relpath(path, ROOT)
        try:
            got = one_doc(path)
        except BaseException as exc:                        # noqa: BLE001
            errors.append((key, type(exc).__name__))
            continue
        gate_indep.update(got.gate_indep)
        gate_first.update(got.gate_first)
        census.update(got.census)
        p_total += got.p_total
        circled_text.update(got.circled_text)
        circled_drawn += got.circled_drawn
        for item in got.v2:
            item["doc"] = key
            v2.append(item)
        for row in got.rows:
            row["doc"] = key
            rows.append(row)
            shape_docs[row["shape"]].add(key)
        if got.has_decimal_heading:
            decimal_docs.add(key)
        if got.has_declared_heading:
            declared_docs.add(key)
        doc_of[key] = True

    # ── 집계 ────────────────────────────────────────────────────────
    by_shape = collections.defaultdict(collections.Counter)
    for row in rows:
        by_shape[row["shape"]][row["verdict"]] += 1

    lines = []
    add = lines.append
    add("# Q-81 번호꼴 측정 — 꼴마다 네 수")
    add("")
    add("기준: `05_external/Q81_CRITERION.md` (측정 전에 적었다).")
    add("제품 사본의 묶음 해시: `%s`" % (args.tree or "(안 적음)"))
    add("문서 %d개 가운데 읽은 것 **%d** · 읽지 못한 것 **%d**"
        % (len(paths), len(paths) - len(errors), len(errors)))
    if args.note:
        add("")
        add("**분모**: %s" % args.note)
    add("")
    add("## 1. 제안 규칙이 더 잡는 자리 `P` = **%d**" % p_total)
    add("")
    add("### (ㄱ) 관문별 독립 셈 — 한 자리가 여러 관문에 들면 여러 번 센다")
    add("")
    add("| 관문 | 자리 |")
    add("|---|---:|")
    for gate in GATES:
        add("| %s | %d |" % (gate, gate_indep[gate]))
    add("")
    add("### (ㄴ) 우선순위 귀속 셈 — 첫 관문에만. 합이 `|P|` 다")
    add("")
    add("| 관문 | 자리 |")
    add("|---|---:|")
    total_first = 0
    for gate in GATES + ("기타",):
        add("| %s | %d |" % (gate, gate_first[gate]))
        total_first += gate_first[gate]
    add("| **합** | **%d** |" % total_first)
    add("")
    add("`기타` 가 과녁 `T` 다 — 관문 아홉을 다 지났고 신호 다섯이 다 거짓이다.")
    add("")
    add("### (ㄷ) 꼴마다 **자리가 어디로 갔는가** — 모집단 전체")
    add("")
    add("`전체` 는 `pipeline._body` 의 자리 수다. `이미 제목` 은 제품이 제목으로")
    add("낸 것이고, 관문 칸은 `P` 의 (ㄴ) 귀속이다. `그 밖` 은 제목도 아니고")
    add("`P` 도 아닌 자리다 (꼴이 `번호없음` 이고 크지도 않다).")
    add("")
    columns = ("전체", "이미 제목") + GATES + ("기타", "그 밖")
    add("| 꼴 | " + " | ".join(columns) + " |")
    add("|---|" + "---:|" * len(columns))
    for shape in SHAPE_ORDER:
        total = census[(shape, "전체")]
        if not total:
            continue
        rest = total - census[(shape, "이미 제목")] - sum(
            census[(shape, gate)] for gate in GATES + ("기타",))
        cells = [census[(shape, name)] for name in columns[:-1]]
        add("| %s | %s | %d |"
            % (shape, " | ".join("%d" % value for value in cells), rest))
    add("")
    add("## 2. 꼴마다 네 수 (과녁 `T` = **%d**)" % len(rows))
    add("")
    add("| 꼴 | 자리 수 | 제목으로 보이는 것 | 아닌 것 | 가를 수 없는 것 "
        "| 문서 수 | 판정률 | 제목 비율 |")
    add("|---|---:|---:|---:|---:|---:|---:|---:|")
    verdicts = ("제목", "아님", "가를수없음", "열밖")
    for shape in SHAPE_ORDER:
        counter = by_shape.get(shape, collections.Counter())
        total = sum(counter[v] for v in verdicts)
        yes, no, grey = counter["제목"], counter["아님"], counter["가를수없음"]
        decided = yes + no
        rate_d = ("%.1f%%" % (100.0 * decided / total)) if total else "-"
        rate_y = ("%.1f%%" % (100.0 * yes / decided)) if decided else "-"
        add("| %s | %d | %d | %d | %d | %d | %s | %s |"
            % (shape, total, yes, no, grey, len(shape_docs.get(shape, ())),
               rate_d, rate_y))
    add("")
    add("`열밖` 판정이 있으면 셈이 깨진 것이다: %d"
        % sum(by_shape[s]["열밖"] for s in by_shape))
    add("")
    add("## 3. 채택선 A1…A4 (기준 §4)")
    add("")
    add("| 꼴 | A1 자리≥30 | A2 문서≥5 | A3 판정률≥50% | A4 제목비율≥80% "
        "| 결론 |")
    add("|---|---|---|---|---|---|")
    for shape in SHAPE_ORDER:
        counter = by_shape.get(shape, collections.Counter())
        total = sum(counter[v] for v in verdicts)
        if not total:
            continue
        yes, no = counter["제목"], counter["아님"]
        decided = yes + no
        docs = len(shape_docs.get(shape, ()))
        a1 = total >= 30
        a2 = docs >= 5
        a3 = bool(total) and decided * 2 >= total
        a4 = bool(decided) and yes * 10 >= decided * 8
        if a1 and a2 and a3 and a4:
            verdict = "**채택**"
        elif not a3 or not a4:
            verdict = "기각"
        else:
            verdict = "보류 (자리 모자람)"
        add("| %s | %s | %s | %s | %s | %s |"
            % (shape, "충족" if a1 else "미달", "충족" if a2 else "미달",
               "충족" if a3 else "미달", "충족" if a4 else "미달", verdict))
    add("")
    add("## 4. V2 — 글상자**만** 막은, 신호가 서는 자리 (기준 §5)")
    add("")
    add("자리 **%d**" % len(v2))
    add("")
    add("| origin | 자리 |")
    add("|---|---:|")
    origins = collections.Counter(item["origin"] for item in v2)
    for key in sorted(origins):
        add("| %s | %d |" % (key or "(빈 값)", origins[key]))
    add("")
    add("| 꼴 | 자리 |")
    add("|---|---:|")
    v2shape = collections.Counter(item["shape"] for item in v2)
    for shape in SHAPE_ORDER:
        if v2shape[shape]:
            add("| %s | %d |" % (shape, v2shape[shape]))
    add("")
    add("| 선 신호 | 자리 |")
    add("|---|---:|")
    v2sig = collections.Counter()
    for item in v2:
        for sig in item["signals"]:
            v2sig[sig] += 1
    for sig in SIGNALS:
        add("| %s | %d |" % (sig, v2sig[sig]))
    add("")
    add("## 5. V3 — 원문자 ①…⑳")
    add("")
    add("| 어디서 | 자리 |")
    add("|---|---:|")
    add("| 워드가 그린다 (`numPr` · `DN` 글자) | %d |" % circled_drawn)
    add("| 글자 앞머리가 원문자이고 `numPr` 도 있다 | %d |"
        % circled_text["numPr"])
    add("| 글자 앞머리가 원문자인데 `numPr` 이 없다 | %d |"
        % circled_text["글자만"])
    add("")
    add("## 6. V4 — 제목으로 보이는 자리의 **바로 앞 제품 제목**")
    add("")
    add("| 꼴 | 앞 제목 없음 | 앞 제목 있음 | 앞 제목 수준 분포 "
        "| 앞 제목 근거 분포 |")
    add("|---|---:|---:|---|---|")
    for shape in SHAPE_ORDER:
        picked = [r for r in rows
                  if r["shape"] == shape and r["verdict"] == "제목"]
        if not picked:
            continue
        none = sum(1 for r in picked if r["up_level"] is None)
        level = collections.Counter(r["up_level"] for r in picked
                                    if r["up_level"] is not None)
        evid = collections.Counter(r["up_evidence"] for r in picked
                                   if r["up_evidence"] is not None)
        add("| %s | %d | %d | %s | %s |"
            % (shape, none, len(picked) - none,
               " ".join("%s:%d" % (k, level[k]) for k in sorted(level)),
               " ".join("%s:%d" % (k, evid[k]) for k in sorted(evid))))
    add("")
    add("제품이 **십진 추론 제목**을 가진 문서 %d · **선언 제목**을 가진 문서 %d"
        % (len(decimal_docs), len(declared_docs)))
    add("")
    add("## 7. 꼴마다 표본 글자 (판정별 앞 4개 · 문서 순서)")
    add("")
    for shape in SHAPE_ORDER:
        picked = [r for r in rows if r["shape"] == shape]
        if not picked:
            continue
        add("### %s" % shape)
        add("")
        for verdict in ("제목", "아님", "가를수없음"):
            sample = [r for r in picked if r["verdict"] == verdict][:4]
            add("- **%s** (%d)" % (verdict,
                                   sum(1 for r in picked
                                       if r["verdict"] == verdict)))
            for row in sample:
                add("  - `%s` %s — R=%s C=%s S=%s len=%d q1=%d"
                    % (row["doc"], json.dumps(row["text"],
                                              ensure_ascii=False),
                       row["R"], row["C"], row["S"], row["len"], row["q1"]))
            if not sample:
                add("  - (없다)")
        add("")
    if errors:
        add("## 8. 읽지 못한 문서")
        add("")
        for key, kind in errors:
            add("- `%s` — %s" % (key, kind))
        add("")

    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    if args.jsonl:
        with open(args.jsonl, "w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False,
                                        sort_keys=True) + "\n")
            for item in v2:
                item = dict(item)
                item["verdict"] = "V2"
                handle.write(json.dumps(item, ensure_ascii=False,
                                        sort_keys=True) + "\n")
    print("P=%d T=%d 문서=%d 오류=%d"
          % (p_total, len(rows), len(doc_of), len(errors)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
