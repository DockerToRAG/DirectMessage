# -*- coding: utf-8 -*-
"""Q-81 §10 · 한국 공문서 **항목 사다리**를 등장 순서로 센다.

## 무엇을 재는가

가설은 「행정업무의 운영 및 혁신에 관한 규정 시행규칙」의 항목 구분 체계다.

    1.  →  가.  →  1)  →  가)  →  (1)  →  (가)  →  ①  →  ㉮

§2(`q81_shape.py`)가 물은 것은 **"그 꼴이 제목으로 보이는가"** 였고 거기서
채택선을 통과한 꼴이 0 이었다. 이 도구가 묻는 것은 다른 질문이다 —
**"그 문서가 이 사다리를 쓰는가"**. 그래서 판정이 **글자 모양이 아니라 등장
순서**다.

기준은 측정 **전에** `05_external/Q81_LADDER_CRITERION.md` 에 적었고 이 도구는
그 문서의 §1~§5 를 그대로 셈한다. 꼴 표와 조작적 정의를 **여기서 늘리지
않는다.**

## 중첩의 정의 — 첫 등장 순서뿐이다

**들여쓰기(`w:ind`)를 쓰지 않는다** (F-38 계열 · 전에 기각됐다). 문서에 나타난
단계마다 `first(k)` 를 재고, 둘 다 나타난 쌍 `(j, k)`, `j < k` 에 대해

    first(k) < first(j)   →  **어긋남**

중첩 구조에서는 겉이 안보다 먼저 나오기 때문이다 — 첫 `가.` 는 어떤 `1.`
아래에 있으므로 첫 `1.` 보다 뒤다.

## 제품을 **부른다**

`pipeline.run(doc, order=("D0","DN","D1","D3","D7","D7b","DB"))` 으로 통계 ·
제목 라벨(`D3`) · 블록 라벨(`DB`) · 자동 번호 글자(`DN`) 를 받는다. 관문과
인정 신호, 그리고 §2 의 프록시(`R`·`C`·`S`)는 **§2 도구를 import 해서 그대로
쓴다** — 베끼면 두 측정이 조용히 갈린다.

**프록시의 꼴 동일성만 넓혔다**: §2 의 꼴 표에는 사다리 8단계의 `㉮` 칸이
없어서 그 자리가 `번호없음` 으로 보인다. 그래서 사다리 자리의 동일성은
`("단계", k)` 로 두고 나머지는 §2 의 `shape_of` 를 쓴다. 넓힌 효과가 닿는
자리(= §2 표에 없는 단계의 자리)의 수를 **출력에 찍는다.**

## 양방향으로 센다 (AGENTS.md §6.6)

측정 3 은 제목과 목록을 **각각 늘어난 수와 줄어든 수로** 센다. 한 갈래가 0
이어도 칸을 비우지 않는다. 늘어나는 쪽은 **관문을 지나는 자리와 막히는 자리**를
따로 적는다 — 표 안 · `numPr` · 길다 · 목차 구역에 막히는 자리는 신호를 넓혀도
제목이 되지 않는다.

## 제품은 **사본**에서 읽는다

`--src` 로 겨눈다. `argparse` 보다 **먼저** `sys.argv` 를 훑는다.

사용법:

    python3 -I 05_external/tools/q81_ladder.py --paths <목록 파일> \\
        --out 05_external/results/Q81_ladder.md \\
        --jsonl 05_external/results/Q81_ladder.jsonl [--src <03_src 경로>]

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
sys.path.insert(0, HERE)            # `-I` 는 스크립트 자리를 넣지 않는다

from word2md import parse                                        # noqa: E402
from word2md.dla import pipeline as _pipeline                    # noqa: E402
from word2md.dla import stats as _stats                          # noqa: E402
from word2md.dla import walk as _walk                            # noqa: E402

import q81_shape as _s2                                          # noqa: E402

# ── 사다리 — 기준 §1. 여기서 늘리지 않는다 ───────────────────────────────
GANADA = "가나다라마바사아자차카타파하"      # ECMA-376 `ganada`
CIRCLED_NUM = "①-⑳"               # ①…⑳
CIRCLED_GANADA = "㉮-㉻"            # ㉮…㉻ (CIRCLED HANGUL KIYEOK A …)
CIRCLED_JAMO = "㉠-㉭"              # ㉠…㉭ (자모 순 — 사다리 밖)

RUNGS = (
    (1, "1.", re.compile(r"^\s*\d+\.\s+\S")),
    (2, "가.", re.compile(r"^\s*[%s]\.\s+\S" % GANADA)),
    (3, "1)", re.compile(r"^\s*\d+\)\s*\S")),
    (4, "가)", re.compile(r"^\s*[%s]\)\s*\S" % GANADA)),
    (5, "(1)", re.compile(r"^\s*\(\s*\d+\s*\)\s*\S")),
    (6, "(가)", re.compile(r"^\s*\(\s*[%s]\s*\)\s*\S" % GANADA)),
    (7, "①", re.compile(r"^\s*[%s]\s*\S" % CIRCLED_NUM)),
    (8, "㉮", re.compile(r"^\s*[%s]\s*\S" % CIRCLED_GANADA)),
)
RUNG_NAME = {k: name for k, name, _ in RUNGS}

# 사다리 밖 — 맥락으로만 센다 (기준 §1)
MULTI_DECIMAL = re.compile(r"^\s*\d+(?:\.\d+)+\.?\s+\S")
JAMO_CIRCLE = re.compile(r"^\s*[%s]\s*\S" % CIRCLED_JAMO)

# 한국어 판정 — Unicode 블록. 문서 안에서 **가장 많은 갈래**를 쓴다 (기준 §4-4)
SCRIPTS = (
    ("한글", re.compile(r"[가-힣ᄀ-ᇿ㄰-㆏]")),
    ("라틴", re.compile(r"[A-Za-zÀ-ɏ]")),
    ("키릴", re.compile(r"[Ѐ-ӿ]")),
    ("한자", re.compile(r"[㐀-䶿一-鿿]")),
    ("가나", re.compile(r"[぀-ヿ]")),
)


def rung_of(text):
    """사다리 단계. 없으면 `None`. **첫 일치가 이긴다** (기준 §1 의 순서)."""
    for level, _, pattern in RUNGS:
        if pattern.match(text):
            return level
    return None


def script_of(text):
    """으뜸 문자 갈래. 동점이면 `가를수없음`, 글자가 없으면 `없음`."""
    count = [(name, len(pattern.findall(text))) for name, pattern in SCRIPTS]
    best = max(value for _, value in count)
    if best == 0:
        return "없음"
    top = [name for name, value in count if value == best]
    return top[0] if len(top) == 1 else "가를수없음"


class Doc(object):
    """한 문서의 셈."""

    def __init__(self, key):
        self.key = key
        self.rung_first = {}             # 단계 → 첫 등장 색인 (글자)
        self.rung_count = collections.Counter()
        self.rung_first_aux = {}         # 글자 + 워드가 그린 것
        self.rung_count_aux = collections.Counter()
        self.cell_count = collections.Counter()
        self.drawn_count = collections.Counter()
        self.multi_decimal = 0
        self.jamo_circle = 0
        self.script = "없음"
        self.verdict = ""
        self.verdict_aux = ""
        self.bad_pairs = []
        self.rows = []                   # 측정 3 의 자리 기록


def classify(first_at):
    """문서 갈래와 어긋난 쌍. 기준 §3-2·§3-3."""
    rungs = sorted(first_at)
    if len(rungs) < 2:
        return "말할수없다", []
    bad = []
    for i, low in enumerate(rungs):
        for high in rungs[i + 1:]:
            if first_at[high] < first_at[low]:
                bad.append((low, high))
    if bad:
        return "어긋난다", bad
    gapless = rungs == list(range(1, len(rungs) + 1))
    return ("따른다" if gapless else "부분만쓴다"), []


def one_doc(path, key):
    """문서 하나를 재고 `Doc` 을 낸다."""
    doc = parse.parse(path)
    labels = _pipeline.run(doc, order=("D0", "DN", "D1", "D3", "D7",
                                       "D7b", "DB"))
    stat = labels.stats
    got = Doc(key)

    blocked = frozenset(item.path for item in labels.tocs
                        if item.field >= 0 or item.style is not None)
    heading_at = {item.path: item for item in labels.headings}
    list_at = frozenset(item.path for item in labels.blocks
                        if item.kind == "list_item")
    drawn_text = {item.path: (item.text or "") for item in labels.numbers}

    sites = _walk.paragraphs(doc) + _walk.parts(doc)
    box_free = _pipeline._outside_box(sites)
    body = tuple(s for s in box_free
                 if s.container == "body" and s.text.strip())
    cells = tuple(s for s in _pipeline._body(sites)
                  if s.container == "cell" and s.text.strip())

    # ── 단계 셈 ────────────────────────────────────────────────────
    for index, site in enumerate(body):
        level = rung_of(site.text)
        if level is not None:
            got.rung_count[level] += 1
            got.rung_first.setdefault(level, index)
        if MULTI_DECIMAL.match(site.text):
            got.multi_decimal += 1
        if JAMO_CIRCLE.match(site.text):
            got.jamo_circle += 1
        # 보조 — 워드가 그린 번호의 꼴도 단계로 매긴다
        aux = level
        if aux is None and site.para.numbering is not None:
            aux = rung_of(drawn_text.get(site.path, "") + " 글")
        if aux is not None:
            got.rung_count_aux[aux] += 1
            got.rung_first_aux.setdefault(aux, index)
            if level is None:
                got.drawn_count[aux] += 1
    for site in cells:
        level = rung_of(site.text)
        if level is not None:
            got.cell_count[level] += 1

    got.script = script_of("".join(s.text for s in body))
    got.verdict, got.bad_pairs = classify(got.rung_first)
    got.verdict_aux, _ = classify(got.rung_first_aux)

    # ── 측정 3 — 제목/목록의 변화 ─────────────────────────────────
    present = sorted(got.rung_first)
    top_two = set(present[:2])                  # ㉯ 문서 상대 자르기
    compress = {level: i + 1 for i, level in enumerate(present)}
    ident = []
    length = []
    for site in body:
        level = rung_of(site.text)
        ident.append(("단계", level) if level is not None
                     else _s2.shape_of(site.text))
        length.append(len(site.text.strip()))
    q1 = _s2.quartile(length)

    for index, site in enumerate(body):
        level = rung_of(site.text)
        if level is None:
            continue
        gates = _s2.gates_of(site, stat, blocked)
        passes = not any(gates.values())
        here = ident[index]
        prev = ident[index - 1] if index > 0 else None
        nxt = ident[index + 1] if index + 1 < len(ident) else None
        repeat = (prev == here) or (nxt == here)
        content = bool(nxt is not None and nxt[0] == _s2.NONE_SHAPE
                       and length[index + 1] > length[index])
        short = length[index] <= q1
        if content and short and not repeat:
            proxy = "제목"
        elif repeat and not content:
            proxy = "아님"
        else:
            proxy = "가를수없음"
        got.rows.append({
            "doc": key, "path": site.path, "rung": level,
            "abs_head": level <= 2,            # ㉮ 절대 자르기
            "rel_head": level in top_two,      # ㉯ 문서 상대 자르기
            "now_head": site.path in heading_at,
            "now_list": site.path in list_at,
            "gate_pass": passes,
            "gate": next((g for g in _s2.GATES if gates[g]), ""),
            "depth_abs": level,
            "depth_zip": compress[level],
            "proxy": proxy,
            "s2_shape": _s2.shape_of(site.text)[0],
            "text": site.text.strip()[:120],
        })
    return got


def read_paths(path):
    """목록 파일에서 경로를 읽는다 — 공백 든 파일명이 있다."""
    with open(path, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle
                if line.strip() and not line.startswith("#")]


VERDICTS = ("따른다", "부분만쓴다", "어긋난다", "말할수없다")


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--jsonl", default=None)
    ap.add_argument("--src", default=None)
    ap.add_argument("--tree", default="", help="git rev-parse <커밋>:03_src")
    ap.add_argument("--note", default="", help="분모를 가리는 한 줄")
    args = ap.parse_args(argv)

    docs, errors = [], []
    for path in read_paths(args.paths):
        key = os.path.relpath(path, ROOT)
        try:
            docs.append(one_doc(path, key))
        except BaseException as exc:                        # noqa: BLE001
            errors.append((key, type(exc).__name__))
    rows = [row for doc in docs for row in doc.rows]

    lines = []
    add = lines.append
    add("# Q-81 §10 — 한국 공문서 항목 사다리 측정")
    add("")
    add("기준: `05_external/Q81_LADDER_CRITERION.md` (측정 전에 적었다).")
    add("제품 사본의 묶음 해시: `%s`" % (args.tree or "(안 적음)"))
    add("읽은 문서 **%d** · 읽지 못한 것 **%d**" % (len(docs), len(errors)))
    if args.note:
        add("")
        add("**분모**: %s" % args.note)
    add("")

    # ── 1. 문서 갈래 ──────────────────────────────────────────────
    add("## 1. 문서 갈래 (기준 §3-3)")
    add("")
    main_c = collections.Counter(doc.verdict for doc in docs)
    aux_c = collections.Counter(doc.verdict_aux for doc in docs)
    add("| 갈래 | 주 판정 (글자) | 보조 판정 (글자+워드) |")
    add("|---|---:|---:|")
    for name in VERDICTS:
        add("| %s | %d | %d |" % (name, main_c[name], aux_c[name]))
    add("| **합** | **%d** | **%d** |"
        % (sum(main_c[v] for v in VERDICTS), sum(aux_c[v] for v in VERDICTS)))
    add("")
    testable = sum(main_c[v] for v in ("따른다", "부분만쓴다", "어긋난다"))
    follow = main_c["따른다"] + main_c["부분만쓴다"]
    add("사다리를 **말할 수 있는** 문서(단계 ≥ 2) **%d** · 그 가운데 어긋나는 "
        "문서 **%d** (%s)" % (testable, main_c["어긋난다"],
                             ("%.1f%%" % (100.0 * main_c["어긋난다"] / testable))
                             if testable else "-"))
    add("")
    add("### 어긋난 쌍 — 쌍마다")
    add("")
    bad = collections.Counter()
    for doc in docs:
        for low, high in doc.bad_pairs:
            bad[(low, high)] += 1
    if bad:
        add("| 위 단계 | 아래 단계 | 그 쌍이 깨진 문서 수 |")
        add("|---|---|---:|")
        for (low, high), value in sorted(bad.items(),
                                         key=lambda kv: (-kv[1], kv[0])):
            add("| %d `%s` | %d `%s` | %d |"
                % (low, RUNG_NAME[low], high, RUNG_NAME[high], value))
    else:
        add("어긋난 쌍 **0** — 깨진 쌍이 없다.")
    add("")
    add("### 단계 집합마다 문서 수 (어긋나지 않은 문서)")
    add("")
    sets = collections.Counter(
        tuple(sorted(doc.rung_first)) for doc in docs
        if doc.verdict in ("따른다", "부분만쓴다"))
    add("| 쓰는 단계 | 문서 수 |")
    add("|---|---:|")
    for key, value in sorted(sets.items(), key=lambda kv: (-kv[1], kv[0])):
        add("| %s | %d |"
            % (" ".join("%d`%s`" % (k, RUNG_NAME[k]) for k in key), value))
    add("")

    # ── 2. 단계마다 자리 수 ────────────────────────────────────────
    add("## 2. 단계마다 자리 수 (기준 §4-2 · 8단계 전부)")
    add("")
    add("| 단계 | 꼴 | 본문 글자 | 그 꼴이 난 문서 | 표 칸 안 (맥락) "
        "| 워드가 그린 것 (맥락) |")
    add("|---:|---|---:|---:|---:|---:|")
    for level, name, _ in RUNGS:
        body = sum(doc.rung_count[level] for doc in docs)
        ndoc = sum(1 for doc in docs if doc.rung_count[level])
        cell = sum(doc.cell_count[level] for doc in docs)
        drawn = sum(doc.drawn_count[level] for doc in docs)
        add("| %d | `%s` | %d | %d | %d | %d |"
            % (level, name, body, ndoc, cell, drawn))
    add("")
    add("사다리 **밖**으로 따로 센 것 — 마디 둘 이상 십진 **%d** (%d문서) · "
        "자모 원문자 `㉠` **%d** (%d문서)"
        % (sum(doc.multi_decimal for doc in docs),
           sum(1 for doc in docs if doc.multi_decimal),
           sum(doc.jamo_circle for doc in docs),
           sum(1 for doc in docs if doc.jamo_circle)))
    add("")

    # ── 3. 제목/목록의 변화 ───────────────────────────────────────
    add("## 3. 제목·목록 수의 변화 — **양방향** (기준 §4-3)")
    add("")
    add("지금 값은 제품의 `D3`(제목)과 `DB`(`kind == \"list_item\"`)다. 사다리가")
    add("제목이라 말하는 단계는 두 벌로 잰다 — **㉮ 절대**(단계 1·2) ·")
    add("**㉯ 문서 상대**(그 문서에 나타난 단계 가운데 가장 얕은 둘).")
    add("")
    follow_doc = frozenset(doc.key for doc in docs
                           if doc.verdict in ("따른다", "부분만쓴다"))
    add("**둘째 묶음은 사다리를 따르는 문서만** 본다 — 사다리를 쓰지 않는")
    add("문서에 그 규칙을 켜는 것은 가설이 주장하는 바가 아니다. 이 칸은")
    add("기준 §5 의 조건이 아니고 **더한 정보**다.")
    add("")
    add("| 분모 | 자르기 | 제목 늘어난 자리 | (관문 지남 / 막힘) "
        "| 제목 줄어든 자리 | 목록 늘어난 자리 | 목록 줄어든 자리 |")
    add("|---|---|---:|---|---:|---:|---:|")
    for scope, picked in (("모든 문서", rows),
                          ("따르는 문서만",
                           [r for r in rows if r["doc"] in follow_doc])):
        for label, key in (("㉮ 절대 (1·2)", "abs_head"),
                           ("㉯ 문서 상대 (얕은 둘)", "rel_head")):
            head_up = [r for r in picked if r[key] and not r["now_head"]]
            head_dn = [r for r in picked if not r[key] and r["now_head"]]
            list_up = [r for r in picked if not r[key] and not r["now_list"]]
            list_dn = [r for r in picked if r[key] and r["now_list"]]
            add("| %s | %s | %d | %d / %d | %d | %d | %d |"
                % (scope, label, len(head_up),
                   sum(1 for r in head_up if r["gate_pass"]),
                   sum(1 for r in head_up if not r["gate_pass"]),
                   len(head_dn), len(list_up), len(list_dn)))
    add("")
    add("사다리 자리 합 **%d** — 지금 제목인 것 **%d** · 지금 목록인 것 **%d** "
        "· 둘 다 아닌 것 **%d**"
        % (len(rows), sum(1 for r in rows if r["now_head"]),
           sum(1 for r in rows if r["now_list"]),
           sum(1 for r in rows if not r["now_head"] and not r["now_list"])))
    add("")
    add("### 늘어나는 제목을 막는 관문 (㉮ 절대 자르기)")
    add("")
    gate_c = collections.Counter(
        r["gate"] for r in rows
        if r["abs_head"] and not r["now_head"] and not r["gate_pass"])
    add("| 관문 | 자리 |")
    add("|---|---:|")
    for gate in _s2.GATES:
        add("| %s | %d |" % (gate, gate_c[gate]))
    add("")
    add("### 깊이 — 압축과 절대의 차이 (기준 §3-4)")
    add("")
    diff = [r for r in rows if r["depth_abs"] != r["depth_zip"]]
    add("사다리 자리 **%d** 가운데 두 방식이 **다른 자리 %d** (%s). "
        "절대 깊이의 최대 **%d** · 압축 깊이의 최대 **%d**"
        % (len(rows), len(diff),
           ("%.1f%%" % (100.0 * len(diff) / len(rows))) if rows else "-",
           max([r["depth_abs"] for r in rows] or [0]),
           max([r["depth_zip"] for r in rows] or [0])))
    add("")

    # ── 4. 한국어 문서 ────────────────────────────────────────────
    add("## 4. 한국어 문서 (기준 §4-4)")
    add("")
    script = collections.Counter(doc.script for doc in docs)
    add("| 으뜸 문자 갈래 | 문서 수 |")
    add("|---|---:|")
    for name in [n for n, _ in SCRIPTS] + ["가를수없음", "없음"]:
        add("| %s | %d |" % (name, script[name]))
    add("")
    loose = sum(1 for doc in docs if doc.script == "한글")
    add("㉠ 으뜸 갈래가 한글인 문서 **%d** / %d" % (loose, len(docs)))
    add("")
    add("### 사다리 갈래 × 으뜸 문자 갈래")
    add("")
    cross = collections.Counter((doc.verdict, doc.script) for doc in docs)
    names = [n for n, _ in SCRIPTS] + ["가를수없음", "없음"]
    add("| 갈래 | " + " | ".join(names) + " |")
    add("|---|" + "---:|" * len(names))
    for verdict in VERDICTS:
        add("| %s | %s |"
            % (verdict, " | ".join("%d" % cross[(verdict, n)]
                                   for n in names)))
    add("")

    # ── 5. L1…L4 ─────────────────────────────────────────────────
    add("## 5. 채택선 L1…L4 (기준 §5)")
    add("")
    l1 = testable and main_c["어긋난다"] * 10 <= testable
    l2 = follow >= 5
    deep = sum(1 for doc in docs
               if doc.verdict in ("따른다", "부분만쓴다")
               and len(doc.rung_first) >= 2)
    l3 = follow and deep * 2 > follow
    head_rows = [r for r in rows if r["abs_head"]]
    no_rows = [r for r in head_rows if r["proxy"] == "아님"]
    l4 = bool(head_rows) and len(no_rows) * 2 <= len(head_rows)
    add("| | 조건 | 값 | 충족 |")
    add("|---|---|---|---|")
    add("| L1 | 어긋나는 문서 ≤ 10%% | %d / %d | %s |"
        % (main_c["어긋난다"], testable, "충족" if l1 else "미달"))
    add("| L2 | 따르는 문서 ≥ 5 | %d | %s |"
        % (follow, "충족" if l2 else "미달"))
    add("| L3 | 단계 둘 이상이 과반 | %d / %d | %s |"
        % (deep, follow, "충족" if l3 else "미달"))
    add("| L4 | 제목이라 말하는 자리의 프록시 `아님` 이 과반 이하 | %d / %d "
        "| %s |" % (len(no_rows), len(head_rows), "충족" if l4 else "미달"))
    add("")
    add("`L4` 의 프록시 분포 (㉮ 절대 자르기 · 단계 1·2 자리)")
    add("")
    proxy_c = collections.Counter(r["proxy"] for r in head_rows)
    follow_head = [r for r in head_rows if r["doc"] in follow_doc]
    proxy_f = collections.Counter(r["proxy"] for r in follow_head)
    add("| 프록시 판정 | 모든 문서 | 따르는 문서만 (기준 밖 · 더한 정보) |")
    add("|---|---:|---:|")
    for name in ("제목", "아님", "가를수없음"):
        add("| %s | %d | %d |" % (name, proxy_c[name], proxy_f[name]))
    add("| **합** | **%d** | **%d** |" % (len(head_rows), len(follow_head)))
    add("")
    add("**프록시의 어느 쪽을 믿는가**: §2 에서 `아님` 표본을 손으로 읽어")
    add("보니 읽기와 맞았고(`가. 사 업 명 : …` 꼴의 항목표 라벨), 느슨하게")
    add("틀린 쪽은 `제목` 이었다(법령문의 `(1) In this Act —` 77자리). 그래서")
    add("`L4` 는 **`아님` 쪽을 반증에 쓴다.**")
    add("")
    widened = sum(1 for r in rows if r["s2_shape"] == _s2.NONE_SHAPE)
    add("프록시의 꼴 동일성을 넓힌 효과가 닿는 자리 (§2 꼴 표에 칸이 없는 "
        "단계) **%d**" % widened)
    add("")

    # ── 6. 표본 ──────────────────────────────────────────────────
    add("## 6. 단계마다 표본 글자 (앞 4개 · 문서 순서)")
    add("")
    for level, name, _ in RUNGS:
        picked = [r for r in rows if r["rung"] == level]
        add("- **%d `%s`** (%d자리)" % (level, name, len(picked)))
        for row in picked[:4]:
            add("  - `%s` %s — 지금제목=%s 지금목록=%s 관문=%s 프록시=%s"
                % (os.path.basename(row["doc"])[:28],
                   json.dumps(row["text"][:70], ensure_ascii=False),
                   row["now_head"], row["now_list"],
                   row["gate"] or "지남", row["proxy"]))
        if not picked:
            add("  - (없다)")
    add("")
    if errors:
        add("## 7. 읽지 못한 문서")
        add("")
        for key, kind in errors:
            add("- `%s` — %s" % (key, kind))
        add("")

    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    if args.jsonl:
        with open(args.jsonl, "w", encoding="utf-8") as handle:
            for doc in docs:
                handle.write(json.dumps({
                    "kind": "doc", "doc": doc.key, "verdict": doc.verdict,
                    "verdict_aux": doc.verdict_aux, "script": doc.script,
                    "rungs": sorted(doc.rung_first),
                    "rungs_aux": sorted(doc.rung_first_aux),
                    "bad_pairs": doc.bad_pairs,
                    "counts": {str(k): v for k, v in
                               sorted(doc.rung_count.items())},
                }, ensure_ascii=False, sort_keys=True) + "\n")
            for row in rows:
                row = dict(row)
                row["kind"] = "site"
                handle.write(json.dumps(row, ensure_ascii=False,
                                        sort_keys=True) + "\n")
    print("문서=%d 오류=%d 사다리자리=%d 말할수있는문서=%d 어긋남=%d"
          % (len(docs), len(errors), len(rows), testable, main_c["어긋난다"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
