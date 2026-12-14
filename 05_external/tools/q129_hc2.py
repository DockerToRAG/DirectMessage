# -*- coding: utf-8 -*-
"""Q-129 — HC-2-0: 꼴(class) 단위 제목 판정을 계산해 HC-1 판정과 맞댄다 (D-159). 측정 전용.

    python3 -I -B 05_external/tools/q129_hc2.py --src <사본의 03_src> \\
        --tree <묶음 해시> <경로 목록 파일> <결과 .txt> [--review <검토 폴더>]

제품의 판정을 바꾸지 않는다. 사본 제품이 낸 신호와 등급(HC-1 — `labels.grades`)
을 읽고 HC-2 지시문(`02_docs/plan/HC2_지시문.md`) 2절의 규칙을 이 도구 안에서
계산해 맞댄다. 목록의 상대 경로는 저장소 뿌리에서 연다. 문서 차례는 NFC 경로의
차례다. `--review` 를 주면 그 폴더(이미 있어야 한다 — 만들거나 지우지 않는다)에
사람 확인 목록 넷을 쓴다 — `_HC2_㉮.md` · `_HC2_㉯.md` · `_HC2_㉰.md` ·
`_HC2_약함.md`(약함이 바뀌는 셋).

## 제품은 `git archive` 사본으로 읽는다

멈춤 장치는 `q127_classes.py` 의 것이다. 그 파일을 자리로 적재하면 그 모듈이
import 보다 먼저 `sys.argv` 의 `--src` · `--tree` 를 꺼내 ㉠ 저장소 안 ㉡ 다시 센
묶음 해시가 다름 ㉢ `word2md` 가 사본 밖 ㉣ 사본의 C4 정의가 다름 가운데 하나면
멈춘다. 이 도구가 하나를 더 본다 — ㉤ 결과를 쓰기 전에 적재된 `word2md.*`
모듈의 파일이 모두 사본 안이다(`captions` 는 판정 도중에 import 된다). 결과
머리에는 다시 센 묶음 해시만 적고 사본의 자리는 적지 않는다.

## 구성원 · 꼴 키

구성원은 Q-127 과 같은 집합이다 — `labels.grades` 가운데 `container` 가 `body`
이고 선언이 아니며 글자가 있는 문단. Q-127 의 꼴(변형 A)은 `q127.group` 으로
다시 센다. HC-2 의 꼴 키 = (문서, 번호 모양, σ) 이고 번호 모양은 `q127._shape`
에 **목록 판정의 눈**을 준 값이다(F-114 — `numId` 빈 값 · `0` 은 `auto` 가
아니다). σ 는 Q-127 변형 A 그대로다(실효 크기 · 전체 굵음 · 가운데 · 대문자
또는 밑줄 · 앞 간격 서열).

## 문단 단위로 남는 것 (지시문 2-2) — 꼴 통계에 넣지 않는다

    E  문단 반대 증거 E1~E8 · X2 (사본 신호) → 아님. E1 은 판정 범위 밖의
       자리라 구성원에 걸리지 않아야 한다 — 걸리면 같이 센다
    A  A4a · A4b · A5 · A6 (사본 신호) → 사본 등급 그대로(HC-1 규칙). A5 는
       같은 글자의 선언 제목이 문서에 있으면 걸지 않는다(F-111). 같은 글자 =
       `labels.headings` 의 선언 라벨 글자와 문단의 `text.strip()` 이 같다.
       A5 가 빠지고 다른 A 가 없으면 꼴로 간다
    T  문서 제목 앞(D-144 ③ — 사본 `headings.grade` 와 같은 눈) → 아님

차례는 E · A · T 다 — 반대 증거가 걸린 A 문단은 사본에서도 아님이다.

## 꼴 판정 (지시문 2-3) — 꼴마다 한 번

꼴 통계는 위 셋을 뺀 구성원(꼴 판정 구성원)으로 낸다. 과반 = 절반을 넘음
(동률은 넘지 않음).

    서식 증거   σ 의 굵음 · 가운데 · 대문자 또는 밑줄 · 앞 간격 서열 0, 또는
               구성원 과반이 B7 · 구성원 과반이 B8 (B3 는 세지 않는다)
    후보       auto 가 아니고 (가) σ 의 크기 > 본문 최빈 크기 이거나
               (나) 번호 모양이 dot · head 이고 서식 증거가 있다
    반대 증거   구성원 과반이 X1(본문 중위보다 길다) · 구성원 과반이 C3 없음
               (문장으로 끝난다)
    등급       후보 ∧ 반대 증거 없음 → 구성원 과반이 D1 이거나 이웃 구성원 쌍의
               과반이 D3 이면 확정 · 아니면 약함 / 그 밖 → 아님

D1 · D3 는 후보 집합에서 한 번 센다(2-3 의 6). 후보 집합 = 선언 제목(사본
`labels.headings` 의 선언 라벨) ∪ 사본 등급이 확정 · 약함인 A 문단 ∪ 후보 꼴
(2-3 의 2 — 반대 증거로 막힌 꼴도 든다 · ㈑)의 꼴 판정 구성원. D1 은 사본
`headings.grade` 의 셈(본문 흐름 · 눈금 · 표)을 이 후보 집합에 건 것이다.
이웃 구성원 쌍 = 꼴 판정 구성원을 문서 차례로 늘어놓은 이웃 둘이고, 쌍이 D3 =
두 문단의 `headings._SEGMENT` 번호가 같은 깊이 · 앞 마디 같음 · 마지막 마디
1 차이이거나 앞 번호가 뒤 번호의 진접두다(Q-122 표의 D3 관계). 도구는 자기
D 셈을 HC-1 후보 집합에 걸어 사본의 D1 · D3 와 문단마다 같은지 보고 다르면
멈춘다.

## 정의가 갈리는 자리 — 두 값을 적는다 (본 값 / 다른 값)

    ㈎ B7 · B8 과반 — 따로(과반이 B7 · 과반이 B8) / 합(B7 ∨ B8 인 구성원이 과반)
    ㈏ A 문단을 꼴 통계에 — 넣지 않음(2-2 의 제목 "꼴 판정 밖" · 카드의 "꼴로
       간다") / 넣음(2-3 첫 줄의 글자 — 통계에서 빼는 것은 2-2 의 3 뿐). 넣어도
       A 문단의 등급은 문단 단위다
    ㈐ D3 — 이웃 구성원 쌍 / 구성원 과반이 문단 D3(사본의 셈을 후보 집합에 건 것)
    ㈑ D 의 후보 집합에 드는 꼴 — 2-3 의 2 로 정한 후보 꼴(2-3 의 6 의 글자 —
       반대 증거로 막힌 꼴도 든다) / 반대 증거가 없는 후보 꼴만
    ㈒ 문서 제목 앞 구성원 — 꼴 통계에서 뺀다 / 넣는다 (등급은 둘 다 아님)

규칙마다의 몫(보고 ④)은 규칙 하나를 끈 계산과 본 값의 차이로도 적는다 —
길다 · 문장 끝 · F-111 · B7/B8 과반 · F-114(번호 모양을 X3 의 눈으로).

## 비교 · 표본

HC-1 = 사본의 `Grade.grade`. 수준은 사본 `headings.label` 에 등급을 넘겨 낸다 —
HC-1 등급으로 다시 부른 값이 사본 `labels.headings` 와 같은지 보고 다르면 멈춘다.
무작위 표본은 `random.Random(20261214)` 하나를 묶음 차례(㉮ ㉯ ㉰ 약함→확정
약함→아님 아님→약함)로 쓰고 뽑은 것을 문서 차례로 적는다(`hc0_report.py` 와
같다).
"""

from __future__ import annotations

import collections
import dataclasses
import importlib.util
import io
import os
import random
import sys
import traceback
from typing import Optional

TOOLS = os.path.dirname(os.path.realpath(__file__))
USAGE = ("사용법: q129_hc2.py --src <사본의 03_src> --tree <묶음 해시> "
         "<경로 목록 파일> <결과 .txt> [--review <검토 폴더>]")
if "--src" not in sys.argv or "--tree" not in sys.argv:
    raise SystemExit(USAGE)


def _load(name: str):
    """도구 폴더의 모듈을 파일 자리로 적재한다 — `sys.path` 에 폴더를 넣지 않는다."""
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(TOOLS, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# 적재하면 멈춤 장치 ㉠~㉣ 이 돌고 사본의 word2md 가 import 된다
q127 = _load("q127_classes")
ROOT, SRC, TREE, ARGV = q127.ROOT, q127.SRC, q127.TREE, q127.ARGV

from word2md import parse  # noqa: E402
from word2md.dla import headings, numbers, pipeline, stats, walk  # noqa: E402

CONFIRMED, WEAK, NONE = headings.CONFIRMED, headings.WEAK, ""
GRADES = (CONFIRMED, WEAK, NONE)
NAME = {CONFIRMED: "확정", WEAK: "약함", NONE: "아님"}
# 문단 반대 증거 (2-2 의 3). X1 · X3 은 꼴 단위로 옮겼으므로 넣지 않는다
AGAINST = ("E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "X2")
A_NAMES = ("A4a", "A4b", "A5", "A6")
SEED = 20261214
SAMPLE = 30
KEEP = 60
REVIEW_KEEP = 100
# (이름, 제목, HC-1, HC-2) — 보고 ② 의 묶음과 표본 차례
BUCKETS = (("㉮", "㉮ 아님 → 확정", NONE, CONFIRMED),
           ("㉯", "㉯ 확정 → 약함", CONFIRMED, WEAK),
           ("㉰", "㉰ 확정 → 아님", CONFIRMED, NONE),
           ("약함→확정", "약함 → 확정", WEAK, CONFIRMED),
           ("약함→아님", "약함 → 아님", WEAK, NONE),
           ("아님→약함", "아님 → 약함", NONE, WEAK))
REVIEW = (("_HC2_㉮.md", ("㉮",)), ("_HC2_㉯.md", ("㉯",)),
          ("_HC2_㉰.md", ("㉰",)),
          ("_HC2_약함.md", ("약함→확정", "약함→아님", "아님→약함")))
# 보고 ③ — 카드가 이름을 부른 네 문서
SHOW = ("05_external/data/bizdocbench/files/legal_021.docx",
        "00_test/sample/sample.docx",
        "05_external/data/docx-corpus/files/"
        "2711f7c963873a0daf9662c74788935278dd1e571ef8525c83fba0602e215fdc.docx",
        "05_external/data/au_gov/dgs_annual_2024-25.docx")
# 보고 ⑤ — 지시문 5절 표의 꼴 (문서, 번호 모양, σ 조건, "이 초안" 칸 인용).
# σ 조건: `b` 전체 굵음 · `big` 크기 > 본문 최빈
_LEGAL = SHOW[0]
_CORPUS = "05_external/data/docx-corpus/files/"
NAMED = (
    (_LEGAL, "dot:2", (), "모두 아님(과반이 길다)"),
    (_LEGAL, "dot:3", (), "모두 아님(과반이 길다)"),
    (_LEGAL, "head:article", (), "확정 11(C4 확장 · 뒤 본문 · 번호 이어짐)"),
    (_CORPUS + "5e6f5744c54d9f34d80e8ddc8e81405e3ca2cea0beb87be490cdaf18857be2"
     "14.docx", "dot:1", (), "모두 아님"),
    (SHOW[3], "dot:2", (), "아님(F-111 로 A5 가 빠지면 서식 증거가 없다)"),
    (_CORPUS + "03cd29dc2f67a29e0fb011b58e6c07ab377c3b677a38fa29710e735a3bb435"
     "75.docx", "head:제N조", (), "확정 22 — `keepNext` 가 과반이면(2-3 의 1)"),
    (SHOW[2], "dot:1", ("b",), "모두 아님(③)"),
    (_CORPUS + "a2545f5af0c0970fa1ce2204e0b01d70c6c70ee4fc4dc1192dae7e54518921"
     "72.docx", "none", ("b", "big"), "확정 231(나머지 2 는 문단 반대 증거로 아님)"),
)


@dataclasses.dataclass(frozen=True)
class Opts:
    """계산 하나의 선택. 기본값이 본 값이다."""

    b78: str = "apart"       # apart 따로 · union 합 · off 빼기
    a_stats: bool = False    # ㈏
    d3: str = "pairs"        # ㈐ pairs 이웃 쌍 · members 문단 D3
    cand: str = "step2"      # ㈑ step2 후보 꼴 · final 반대 증거 없는 후보 꼴
    t_stats: bool = False    # ㈒
    long: bool = True
    sentence: bool = True
    f111: bool = True
    plain: bool = True       # F-114 — 번호 모양을 목록 판정의 눈으로


MAIN = Opts()
FORKS = (
    ("㈎ B7 · B8 과반을 합으로 (B7 ∨ B8 인 구성원이 과반)", Opts(b78="union")),
    ("㈏ A 문단을 꼴 통계에 넣는다", Opts(a_stats=True)),
    ("㈐ D3 = 구성원 과반이 문단 D3", Opts(d3="members")),
    ("㈑ 반대 증거로 막힌 꼴을 D 의 후보 집합에서 뺀다", Opts(cand="final")),
    ("㈒ 문서 제목 앞 구성원을 꼴 통계에 넣는다", Opts(t_stats=True)),
)
SHARES = (
    ("꼴 반대 증거 '길다' 끔", Opts(long=False)),
    ("꼴 반대 증거 '문장 끝' 끔", Opts(sentence=False)),
    ("F-111 끔 (A5 를 사본 신호 그대로)", Opts(f111=False)),
    ("B7 · B8 과반을 서식 증거에서 뺀다", Opts(b78="off")),
    ("F-114 끔 (numId 빈 값 · 0 도 auto)", Opts(plain=False)),
)

Member = collections.namedtuple(
    "Member", "path text grade tag level signals shape plain sig tier nums "
              "dup before")


@dataclasses.dataclass
class Doc:
    """문서 하나 — 계산에 드는 값과 계산 결과."""

    rel: str
    body_size: Optional[int]
    median: int
    members: list
    declared: int
    empty: int
    held: list          # [(경로, 눈금)] 선언 제목 · 판정 범위 차례
    where: dict         # 경로 → (`_order` 키, 번호) — 후보 집합 차례용
    rank: dict          # 경로 → 판정 범위 차례
    flow: list          # [(종류, 경로, 글자 있음)] 본문 흐름 차례
    checked: int = 0    # D 셈 확인에 쓴 후보 수
    grades: dict = dataclasses.field(default_factory=dict)   # 계산 → 등급 열
    detail: list = dataclasses.field(default_factory=list)   # 본 값의 까닭
    keys: list = dataclasses.field(default_factory=list)     # 본 값의 꼴 키
    verdicts: dict = dataclasses.field(default_factory=dict)  # 본 값의 꼴
    level2: dict = dataclasses.field(default_factory=dict)   # 본 값의 수준


def _numbers(text: str):
    found = headings._SEGMENT.match(text)
    return tuple(int(x) for x in found.group(1).split(".")) if found else None


def measure(rel: str) -> Doc:
    """문서 하나 — 사본의 판정을 읽고 본 값과 다른 값의 계산을 모두 돈다."""
    doc = parse.parse(rel)
    labels = pipeline.run(doc)
    stat = labels.stats
    sites = walk.paragraphs(doc) + walk.parts(doc)
    tsites = walk.tables(doc)
    scope = pipeline._outside_box(sites)
    blocked = frozenset(item.path for item in labels.tocs
                        if item.field >= 0 or item.style is not None)
    if headings.label(scope, stat, blocked=blocked,
                      graded=labels.grades) != labels.headings:
        raise SystemExit("수준 확인 실패 — 사본 등급으로 다시 부른 라벨이 "
                         "다르다: " + rel)
    title = headings._title(tuple(scope), blocked)
    before, ahead = set(), bool(title)
    for site in scope:
        if site.path == title:
            ahead = False
        if ahead:
            before.add(site.path)
    by_path = {site.path: site for site in scope}
    level1 = {item.path: item.level for item in labels.headings}
    tag1 = {node.path: node.tag for node in labels.refined}
    declared_paths = {item.path for item in labels.headings
                      if item.source == "declared"}
    declared_text = {item.text for item in labels.headings
                     if item.source == "declared"}
    out = Doc(rel=q127.nfc(rel), body_size=stat.body_size,
              median=stat.median_len, members=[], declared=0, empty=0,
              held=[], where={}, rank={}, flow=[])
    copy_signals = {}
    for index, item in enumerate(labels.grades):
        site = by_path[item.path]
        out.rank[item.path] = index
        out.where[item.path] = (headings._order(item.path),
                                _numbers(site.text))
        copy_signals[item.path] = item.signals
        if item.path in declared_paths:
            got = headings.declared_tier(site)
            out.held.append((item.path,
                             got[0] if got is not None else headings._TOP))
        if site.container != "body":
            continue
        if item.declared:
            out.declared += 1
            continue
        text = site.text.strip()
        if not text:
            out.empty += 1
            continue
        para, signals = site.para, item.signals
        got = numbers.effective(para)
        size = stats.para_size(para)
        if size is None:
            size = stat.body_size
        out.members.append(Member(
            path=item.path, text=text, grade=item.grade,
            tag=tag1.get(item.path, ""), level=level1.get(item.path),
            signals=signals,
            shape=q127._shape(got, text, signals, False),
            plain=q127._shape(got, text, signals, True),
            sig=(size, stats.para_bold(para), "B6" in signals,
                 "B4" in signals, stat.space_tier(stats.space_before(para))),
            tier=headings.inferred_tier(site)[0], nums=_numbers(site.text),
            dup="A5" in signals and text in declared_text,
            before=item.path in before))
    entries = ([(headings._order(site.path), "p", site.path,
                 bool(site.text.strip()))
                for site in sites if site.container == "body"]
               + [(headings._order(one.path), "t", one.path, True)
                  for one in tsites if not one.nested])
    out.flow = [entry[1:] for entry in sorted(entries, key=lambda e: e[0])]
    _check(out, copy_signals)
    for name, opts in (("본 값", MAIN),) + FORKS + SHARES:
        grades, keys, verdicts, detail = judge(out, opts)
        out.grades[name] = grades
        if name == "본 값":
            out.keys, out.verdicts, out.detail = keys, verdicts, detail
    new = {one.path: grade
           for one, grade in zip(out.members, out.grades["본 값"])}
    graded = tuple(dataclasses.replace(item, grade=new.get(item.path,
                                                           item.grade))
                   for item in labels.grades)
    out.level2 = {item.path: item.level for item in headings.label(
        scope, stat, blocked=blocked, graded=graded)}
    return out


# ── D — 사본 `headings.grade` 의 셈을 후보 집합에 건다 ───────────────────

def d1(doc: Doc, tier: dict) -> set:
    """후보 뒤에 눈금이 같거나 위인 후보가 오기 전 글자 있는 비후보 문단이나 표."""
    out = set()
    for pos, (kind, path, _) in enumerate(doc.flow):
        if kind != "p" or path not in tier:
            continue
        for after, other, text in doc.flow[pos + 1:]:
            if after == "t":
                out.add(path)
                break
            if other in tier:
                if tier[other] <= tier[path]:
                    break
                continue
            if text:
                out.add(path)
                break
    return out


def _near(parts, others) -> bool:
    for other in others:
        if other is not None and len(other) == len(parts):
            return (other[:-1] == parts[:-1]
                    and abs(other[-1] - parts[-1]) == 1)
    return False


def d3(doc: Doc, tier: dict) -> set:
    """같은 깊이의 가장 가까운 앞 · 뒤 후보와 번호가 이어지거나 앞 후보가 접두."""
    ordered = sorted(sorted(tier, key=doc.rank.get),
                     key=lambda path: doc.where[path][0])
    nums = [doc.where[path][1] for path in ordered]
    out = set()
    for pos, path in enumerate(ordered):
        parts = nums[pos]
        if parts is None:
            continue
        linked = (_near(parts, reversed(nums[:pos]))
                  or _near(parts, nums[pos + 1:]))
        if not linked and pos > 0:
            prev = nums[pos - 1]
            linked = (prev is not None and len(prev) < len(parts)
                      and parts[:len(prev)] == prev)
        if linked:
            out.add(path)
    return out


def _linked(a, b) -> bool:
    """이웃 구성원 쌍의 D3 — Q-122 표의 D3 관계를 두 문단에 건다."""
    if a is None or b is None:
        return False
    if len(a) == len(b):
        return a[:-1] == b[:-1] and abs(a[-1] - b[-1]) == 1
    return len(a) < len(b) and b[:len(a)] == a


def _check(doc: Doc, copy_signals: dict) -> None:
    """도구의 D1 · D3 를 HC-1 후보 집합에 걸면 사본의 D1 · D3 와 같은가."""
    tier = dict(doc.held)
    tier.update({one.path: one.tier for one in doc.members
                 if one.grade in (CONFIRMED, WEAK)})
    tier = {path: tier[path] for path in sorted(tier, key=doc.rank.get)}
    got1, got3 = d1(doc, tier), d3(doc, tier)
    for path in tier:
        want = copy_signals[path]
        if ((path in got1) != ("D1" in want)
                or (path in got3) != ("D3" in want)):
            raise SystemExit("D 셈 확인 실패 — 사본의 D1 · D3 와 다르다: "
                             "%s %s" % (doc.rel, path))
    doc.checked = len(tier)


# ── 꼴 판정 ────────────────────────────────────────────────────────────

def _kind(one: Member, opts: Opts) -> str:
    """문단 단위 갈래 — E · A · T, 꼴로 가면 빈 값."""
    if any(name in one.signals for name in AGAINST):
        return "E"
    if any(name in one.signals for name in A_NAMES
           if not (name == "A5" and opts.f111 and one.dup)):
        return "A"
    if one.before:
        return "T"
    return ""


def _major(count: int, whole: int) -> bool:
    return 2 * count > whole


@dataclasses.dataclass
class Verdict:
    family: str
    n: int
    own: tuple          # σ 에서 온 서식 증거
    extra: tuple        # 구성원 과반에서 온 서식 증거 (B7 · B8)
    big: bool
    cand: bool
    long: int
    sentence: int
    against: bool
    d1: int = 0
    d3: int = 0
    pairs: int = 0
    grade: str = NONE


def judge(doc: Doc, opts: Opts):
    """등급 열(구성원 차례) · 꼴 키 열 · 꼴 → `Verdict` · 문단마다 (까닭, 갈래)."""
    members = doc.members
    kinds = [_kind(one, opts) for one in members]
    keys = [(one.plain if opts.plain else one.shape, one.sig)
            for one in members]
    inside = [kind == "" or (kind == "A" and opts.a_stats)
              or (kind == "T" and opts.t_stats) for kind in kinds]
    classes = {}
    for index, key in enumerate(keys):
        classes.setdefault(key, []).append(index)
    verdicts, stat_of = {}, {}
    for key, indexes in classes.items():
        part = [members[i] for i in indexes if inside[i]]
        if not part:
            continue
        stat_of[key] = [i for i in indexes if inside[i]]
        n = len(part)
        size, bold, center, marked, space = key[1]
        own = tuple(name for name, on in (("b", bold), ("c", center),
                                          ("u", marked), ("sp0", space == 0))
                    if on)
        b7 = sum(1 for one in part if "B7" in one.signals)
        b8 = sum(1 for one in part if "B8" in one.signals)
        either = sum(1 for one in part
                     if "B7" in one.signals or "B8" in one.signals)
        extra = ()
        if opts.b78 == "apart":
            extra = tuple(name for name, count in (("B7", b7), ("B8", b8))
                          if _major(count, n))
        elif opts.b78 == "union" and _major(either, n):
            extra = ("B7∨B8",)
        family = key[0].split(":")[0]
        big = (size is not None and doc.body_size is not None
               and size > doc.body_size)
        cand = family != "auto" and (big or (family in ("dot", "head")
                                             and bool(own + extra)))
        long = sum(1 for one in part if "X1" in one.signals)
        sentence = sum(1 for one in part if "C3" not in one.signals)
        against = ((opts.long and _major(long, n))
                   or (opts.sentence and _major(sentence, n)))
        verdicts[key] = Verdict(family=family, n=n, own=own, extra=extra,
                                big=big, cand=cand, long=long,
                                sentence=sentence, against=against)
    # 후보 집합 — 선언 제목 · 사본 등급이 확정 · 약함인 A 문단 · 후보 꼴
    tier = dict(doc.held)
    for index, one in enumerate(members):
        verdict = verdicts.get(keys[index])
        if kinds[index] == "A":
            if one.grade in (CONFIRMED, WEAK):
                tier[one.path] = one.tier
        elif (kinds[index] == "" and verdict.cand
              and (opts.cand == "step2" or not verdict.against)):
            tier[one.path] = one.tier
    tier = {path: tier[path] for path in sorted(tier, key=doc.rank.get)}
    has1 = d1(doc, tier)
    has3 = d3(doc, tier) if opts.d3 == "members" else set()
    for key, verdict in verdicts.items():
        part = [members[i] for i in stat_of[key]]
        verdict.d1 = sum(1 for one in part if one.path in has1)
        if opts.d3 == "members":
            verdict.d3 = sum(1 for one in part if one.path in has3)
            verdict.pairs = verdict.n
        else:
            verdict.d3 = sum(1 for a, b in zip(part, part[1:])
                             if _linked(a.nums, b.nums))
            verdict.pairs = verdict.n - 1
        if verdict.cand and not verdict.against:
            verdict.grade = (CONFIRMED if (_major(verdict.d1, verdict.n)
                                           or _major(verdict.d3,
                                                     verdict.pairs))
                             else WEAK)
    grades, detail = [], []
    for index, one in enumerate(members):
        kind = kinds[index]
        if kind == "A":
            grades.append(one.grade)
        elif kind in ("E", "T"):
            grades.append(NONE)
        else:
            grades.append(verdicts[keys[index]].grade)
        detail.append(_reason(one, kind, verdicts.get(keys[index]), opts))
    return grades, keys, verdicts, detail


def _route(verdict: Verdict) -> str:
    route = []
    if verdict.big:
        route.append("(가)")
    if verdict.family in ("dot", "head") and verdict.own + verdict.extra:
        route.append("(나)")
    return "".join(route)


def _reason(one: Member, kind: str, verdict: Optional[Verdict], opts: Opts):
    """(까닭 글자, 갈래) — 갈래는 묶음마다 세는 짧은 이름이다."""
    if kind == "E":
        names = ",".join(n for n in one.signals if n in AGAINST)
        return "문단 반대 증거 " + names, "문단 반대 증거"
    if kind == "A":
        names = ",".join(n for n in one.signals if n in A_NAMES
                         and not (n == "A5" and opts.f111 and one.dup))
        return "문단 단위 %s — 사본 등급" % names, "A 문단"
    if kind == "T":
        return "문서 제목 앞 (D-144 ③)", "문서 제목 앞"
    lead = "A5 빠짐(F-111) · " if opts.f111 and one.dup else ""
    if verdict.family == "auto":
        return lead + "auto — 후보 아님", "auto"
    if not verdict.cand:
        why = ("크기 > 본문 아님 · 서식 증거 없음"
               if verdict.family in ("dot", "head") else "크기 > 본문 아님")
        return lead + "후보 아님 (%s)" % why, "후보 아님 — " + why
    head = "후보%s %s" % (_route(verdict), "·".join(
        (("크기>본문",) if verdict.big else ()) + verdict.own + verdict.extra))
    counts = " · 길다 %d/%d · 문장 끝 %d/%d" % (verdict.long, verdict.n,
                                             verdict.sentence, verdict.n)
    if verdict.against:
        which = " · ".join(name for name, on in (
            ("길다", opts.long and _major(verdict.long, verdict.n)),
            ("문장 끝", opts.sentence and _major(verdict.sentence, verdict.n)))
            if on)
        return lead + head + counts + " → 아님", "반대 증거 — " + which
    d = " · D1 %d/%d · D3 %s %d/%d" % (
        verdict.d1, verdict.n, "쌍" if opts.d3 == "pairs" else "문단",
        verdict.d3, verdict.pairs)
    why = " · ".join(name for name, on in (
        ("D1", _major(verdict.d1, verdict.n)),
        ("D3", _major(verdict.d3, verdict.pairs))) if on) or "D 과반 없음"
    return (lead + head + counts + d + " → " + NAME[verdict.grade],
            "후보%s · %s" % (_route(verdict), why))


# ── 글자 ───────────────────────────────────────────────────────────────

_table, _show, _key_text = q127._table, q127._show, q127._key_text


def _short(rel: str) -> str:
    return os.path.basename(rel)[:-len(".docx")][:28]


def _rows(docs, name="본 값"):
    """(문서, 구성원 차례, 구성원, HC-1, HC-2) — 문서 차례 · 구성원 차례."""
    for doc in docs:
        for index, (one, grade) in enumerate(zip(doc.members,
                                                 doc.grades[name])):
            yield doc, index, one, one.grade, grade


def _before(one: Member) -> str:
    text = NAME[one.grade]
    if one.level is not None:
        text += " h%d" % one.level
    return "%s (%s)" % (text, one.tag or "-")


def _after(doc: Doc, one: Member, grade: str) -> str:
    text = NAME[grade]
    level = doc.level2.get(one.path)
    if grade == CONFIRMED and level is not None:
        text += " h%d" % level
    return text


def _bucket(docs, before, after, name="본 값"):
    return [row for row in _rows(docs, name)
            if row[3] == before and row[4] == after]


def _where(rows) -> int:
    return len({row[0].rel for row in rows})


def _count_text(counter) -> str:
    return " · ".join("%s %d" % (key, value) for key, value in sorted(
        counter.items(), key=lambda kv: (-kv[1], kv[0])))


def _sample_rows(rows, keep: int):
    return [(n, _short(doc.rel), one.path, _show(one.text, keep),
             _key_text((doc.rel,) + doc.keys[index]),
             doc.detail[index][0],
             "%s → %s" % (_before(one), _after(doc, one, grade)))
            for n, (doc, index, one, _, grade) in enumerate(rows, 1)]


SAMPLE_HEAD = ("#", "문서", "경로", "글자", "꼴 키", "꼴 판정의 까닭", "전 → 후")


def render(docs, skipped, total, counts):
    out = []
    members = list(_rows(docs))
    out.append("# Q-129 — HC-2-0: 꼴(class) 단위 제목 판정 측정 (D-159 · HC-2 "
               "지시문 2절 · 측정 전용) · 묶음 해시 %s" % TREE)
    out.append("")
    out.append("만든 명령: `python3 -I -B 05_external/tools/q129_hc2.py --src "
               "<git archive 사본의 03_src> --tree %s <경로 목록> "
               "05_external/results/HC2_0_report.txt --review "
               "08_output/external` — 경로 목록은 `find 05_external/data "
               "00_test -name '*.docx' ! -name '~$*' | LC_ALL=C sort`"
               % TREE[:8])
    out.append("")
    out.append("경로 %d · 변환 %d · 건너뜀 %d — %s"
               % (total, len(docs), len(skipped),
                  " · ".join("%s (%s)" % item for item in skipped) or "없음"))
    out.append("판정 범위(본문 흐름 · 표 칸 밖 · 글상자 밖 · 파트 밖)의 선언 %d "
               "· 글자 없음 %d 는 꼴 밖이다. **구성원 %d** — Q-127 과 같은 집합. "
               "`q127.group` 으로 다시 센 Q-127 변형 A 꼴 %d · 번호 모양을 목록 "
               "판정의 눈으로 낸 꼴(HC-2 의 꼴 키) %d"
               % (sum(d.declared for d in docs), sum(d.empty for d in docs),
                  len(members), counts[0], counts[1]))
    out.append("D 셈 확인 — 도구의 D1 · D3 를 HC-1 후보 집합에 걸면 사본 "
               "`labels.grades` 의 D1 · D3 와 문단마다 같다: 후보 %d문단 · "
               "어긋남 0 (어긋나면 멈춘다). 수준 확인 — 사본 등급으로 "
               "`headings.label` 을 다시 부르면 사본 `labels.headings` 와 "
               "같다: %d문서 · 어긋남 0 (어긋나면 멈춘다)"
               % (sum(d.checked for d in docs), len(docs)))
    out.append("등급 — HC-1 %s · HC-2 %s (구성원 %d)"
               % (_grades_text(row[3] for row in members),
                  _grades_text(row[4] for row in members), len(members)))
    out.append("꼴 키의 글자는 Q-127 과 같다 — 번호 모양 · sz 실효 크기(반 "
               "포인트) · b 전체 굵음 · c 가운데 · u 대문자 또는 밑줄 · sp 앞 "
               "간격 서열(0 이 최상위 · `-` 는 없음). 까닭의 글자 — (가) 크기 > "
               "본문 최빈 · (나) dot · head + 서식 증거 · `길다 a/n` 은 꼴 판정 "
               "구성원 n 가운데 본문 중위보다 긴 것 a · `문장 끝` 같은 꼴 · "
               "`D1 a/n` · `D3 쌍 a/m` 은 이웃 구성원 쌍 m 가운데 번호가 "
               "이어지는 쌍 a. HC-1 = 사본 `labels.grades` 의 등급 · HC-2 = "
               "지시문 2절 본 값")
    out.append("")
    out.extend(_split(docs))
    out.extend(_changes(docs, members))
    for rel in SHOW:
        out.extend(_listing(docs, rel))
    out.extend(_shares(docs))
    out.extend(_forks(docs))
    out.extend(_named(docs))
    return out


def _grades_text(grades) -> str:
    count = collections.Counter(grades)
    return " · ".join("%s %d" % (NAME[g], count.get(g, 0)) for g in GRADES)


def _split(docs):
    """① — HC-2 등급이 꼴 안에서 갈리는 꼴과 그 까닭."""
    out = ["## ① 갈리는 꼴 — HC-2 등급이 꼴 안에서 둘 이상", ""]
    found, inner = [], 0
    for doc in docs:
        classes = {}
        for index, key in enumerate(doc.keys):
            classes.setdefault(key, []).append(index)
        for key, indexes in classes.items():
            grades = {doc.grades["본 값"][i] for i in indexes}
            judged = {doc.grades["본 값"][i] for i in indexes
                      if doc.detail[i][1] not in ("문단 반대 증거", "A 문단",
                                                  "문서 제목 앞")}
            inner += len(judged) > 1
            if len(grades) < 2:
                continue
            verdict = doc.verdicts.get(key)
            own = verdict.grade if verdict is not None else None
            odd = [i for i in indexes if doc.grades["본 값"][i] != own]
            cause = sorted({doc.detail[i][1] for i in odd})
            found.append((doc, key, indexes, " + ".join(cause), len(odd)))
    causes = collections.Counter(item[3] for item in found)

    def row(name, part):
        return (name, len(part), sum(len(item[2]) for item in part),
                sum(item[4] for item in part), _where(part))

    rows = [row("갈리는 꼴 (구성원 전부를 본다)", found)]
    for cause, _ in sorted(causes.items(), key=lambda kv: (-kv[1], kv[0])):
        rows.append(row("  꼴 등급과 다른 구성원의 갈래 — " + cause,
                        [item for item in found if item[3] == cause]))
    rows.append(("꼴 판정 구성원끼리 갈리는 꼴 (규칙상 0)", inner, "", "", ""))
    out.extend(_table(("값", "꼴", "그 꼴의 구성원", "꼴 등급과 다른 구성원",
                       "문서"), rows))
    out.append("")
    out.append("갈래: 문단 반대 증거(2-2 의 3) · A 문단(2-2 의 2 — 사본 등급) · "
               "문서 제목 앞(D-144 ③). 아래는 갈리는 꼴 전부 — 구성원 수 차례")
    out.append("")
    found.sort(key=lambda item: (-len(item[2]), item[0].rel,
                                 _key_text((item[0].rel,) + item[1])))
    out.extend(_table(
        ("#", "문서", "꼴 키", "구성원", "HC-2 등급", "꼴 등급",
         "꼴 등급과 다른 구성원 · 갈래"),
        [(n, _short(doc.rel), _key_text((doc.rel,) + key), len(indexes),
          _grades_text(doc.grades["본 값"][i] for i in indexes),
          NAME[doc.verdicts[key].grade] if key in doc.verdicts else "-",
          "%d · %s" % (odd, cause))
         for n, (doc, key, indexes, cause, odd) in enumerate(found, 1)]))
    out.append("")
    return out


def _changes(docs, members):
    """② — HC-1 대비 바뀌는 것 · 묶음마다 무작위 30."""
    out = ["## ② HC-1 대비 바뀌는 것 (구성원 %d — 선언 문단은 그대로)"
           % len(members), ""]
    rows = []
    for before in GRADES:
        mine = [row for row in members if row[3] == before]
        rows.append(["HC-1 " + NAME[before]]
                    + ["%d (%d문서)" % (len(part), _where(part)) for part in (
                        [row for row in mine if row[4] == after]
                        for after in GRADES)] + [len(mine)])
    out.extend(_table(("행 HC-1 · 열 HC-2", "확정", "약함", "아님", "합"),
                      rows))
    out.append("")
    out.extend(_table(("묶음 (HC-1 → HC-2)", "문단", "문서", "꼴 판정의 갈래"), [
        (title, len(part), _where(part),
         _count_text(collections.Counter(doc.detail[i][1]
                                         for doc, i, _, _, _ in part)) or "-")
        for title, part in ((title, _bucket(docs, before, after))
                            for _, title, before, after in BUCKETS)]))
    out.append("")
    weak = _bucket(docs, CONFIRMED, WEAK)
    out.append("㉯ 의 HC-1 관계 신호(사본 `labels.grades`): %s — HC-2 의 꼴 등급은 "
               "D2(같은 서식 서명 둘 이상)를 쓰지 않는다(지시문 2-3 의 4)"
               % _count_text(collections.Counter(
                   "+".join(n for n in ("D1", "D2", "D3") if n in one.signals)
                   for _, _, one, _, _ in weak)))
    out.append("")
    rng = random.Random(SEED)
    for _, title, before, after in BUCKETS:
        part = _bucket(docs, before, after)
        position = {id(row[2]): n for n, row in enumerate(part)}
        picked = sorted(rng.sample(part, min(SAMPLE, len(part))),
                        key=lambda row: position[id(row[2])])
        out.append("### %s — 문단 %d · 문서 %d · 무작위 %d (씨앗 %d)"
                   % (title, len(part), _where(part), len(picked), SEED))
        out.append("")
        if picked:
            out.extend(_table(SAMPLE_HEAD, _sample_rows(picked, KEEP)))
            out.append("")
    return out


def _listing(docs, rel):
    """③ — 한 문서의 전후 제목 목록 (구성원 가운데 전이나 후가 확정 · 약함)."""
    out = ["## ③ %s" % rel, ""]
    doc = next((one for one in docs if one.rel == rel), None)
    if doc is None:
        return out + ["(변환하지 못했거나 목록에 없다)", ""]
    rows = [row for row in _rows([doc]) if row[3] != NONE or row[4] != NONE]
    out.append("선언 제목 %d — 그대로 · 이 목록에 넣지 않는다. 구성원 %d · "
               "HC-1 %s → HC-2 %s · 바뀐 문단 %d"
               % (len(doc.held), len(doc.members),
                  _grades_text(one.grade for one in doc.members),
                  _grades_text(doc.grades["본 값"]),
                  sum(1 for row in rows if row[3] != row[4])))
    out.append("")
    out.extend(_table(
        ("경로", "글자", "전 (HC-1)", "후 (HC-2)", "바뀜", "꼴 키",
         "꼴 판정의 까닭"),
        [(one.path, _show(one.text, KEEP), _before(one),
          _after(doc, one, grade), "바뀜" if one.grade != grade else "",
          _key_text((doc.rel,) + doc.keys[index]), doc.detail[index][0])
         for doc, index, one, _, grade in rows]))
    out.append("")
    return out


def _differ(docs, name):
    """계산 `name` 이 본 값과 다른 문단 — (문서, 차례, 구성원, 본 값, 그 값)."""
    return [(doc, index, one, main, other)
            for doc in docs
            for index, (one, main, other) in enumerate(zip(
                doc.members, doc.grades["본 값"], doc.grades[name]))
            if main != other]


def _differ_row(docs, name):
    part = _differ(docs, name)
    moves = collections.Counter("%s→%s" % (NAME[a], NAME[b])
                                for _, _, _, a, b in part)
    classes = len({(doc.rel,) + doc.keys[i] for doc, i, _, _, _ in part})
    buckets = ["%d" % len(_bucket(docs, before, after, name))
               for _, _, before, after in BUCKETS]
    return [name, len(part), _where(part), classes,
            _count_text(moves) or "-"] + buckets


DIFFER_HEAD = ("계산", "본 값과 등급이 다른 문단", "문서", "꼴(본 값 키)",
               "본 값 → 그 값") + tuple(name for name, _, _, _ in BUCKETS)


def _shares(docs):
    """④ — 규칙마다의 몫."""
    out = ["## ④ 규칙마다의 몫", ""]
    verdicts = [(doc, key, verdict) for doc in docs
                for key, verdict in doc.verdicts.items()]
    cand = [item for item in verdicts if item[2].cand]

    def count(items):
        return (len(items), sum(item[2].n for item in items),
                len({item[0].rel for item in items}))

    def long(item):
        return _major(item[2].long, item[2].n)

    def sentence(item):
        return _major(item[2].sentence, item[2].n)

    out.append("### 꼴 반대 증거 — 후보 꼴 %d (꼴 판정 구성원 %d) 가운데"
               % (len(cand), sum(item[2].n for item in cand)))
    out.append("")
    out.extend(_table(("반대 증거", "꼴", "꼴 판정 구성원", "문서"), [
        (what,) + count([item for item in cand if test(item)])
        for what, test in (
            ("길다 (과반이 본문 중위보다 길다)", long),
            ("문장 끝 (과반이 문장으로 끝난다)", sentence),
            ("둘 다", lambda item: long(item) and sentence(item)),
            ("길다만", lambda item: long(item) and not sentence(item)),
            ("문장 끝만", lambda item: sentence(item) and not long(item)),
            ("없음 (확정 · 약함)",
             lambda item: not long(item) and not sentence(item)))]))
    out.append("")
    out.append("### 꼴의 서식 증거를 B7 · B8 과반에서만 얻은 꼴 (σ 에 b · c · u "
               "· sp0 없음)")
    out.append("")
    only = [item for item in verdicts if item[2].extra and not item[2].own]
    made = [item for item in only if item[2].cand and not item[2].big]
    out.extend(_table(("값", "꼴", "꼴 판정 구성원", "문서"), [
        ("B7 · B8 과반에서만", ) + count(only),
        ("  B7 과반만", ) + count([i for i in only if i[2].extra == ("B7",)]),
        ("  B8 과반만", ) + count([i for i in only if i[2].extra == ("B8",)]),
        ("  B7 · B8 둘 다 과반", ) + count(
            [i for i in only if i[2].extra == ("B7", "B8")]),
        ("그 가운데 그 증거로 후보가 된 꼴 — dot · head 이고 크기 ≤ 본문", )
        + count(made),
        ("그 가운데 확정 · 약함", ) + count(
            [i for i in only if i[2].grade != NONE])]))
    out.append("")
    if made:
        out.append("B7 · B8 과반으로 후보가 된 꼴 (꼴 판정의 까닭은 첫 구성원)")
        out.append("")
        out.extend(_table(("문서", "꼴 키", "꼴 판정 구성원", "HC-2 꼴 등급",
                           "꼴 판정의 까닭"),
                          [(_short(doc.rel), _key_text((doc.rel,) + key),
                            verdict.n, NAME[verdict.grade],
                            doc.detail[doc.keys.index(key)][0])
                           for doc, key, verdict in made]))
        out.append("")
    out.append("### F-111 — A5 를 뺀 문단")
    out.append("")
    dup = [row for row in _rows(docs) if row[2].dup]
    went = [row for row in dup if row[0].detail[row[1]][1]
            not in ("문단 반대 증거", "A 문단", "문서 제목 앞")]
    out.extend(_table(("값", "문단", "문서", "HC-1 → HC-2"), [
        ("A5 가 걸렸고 같은 글자의 선언 제목이 있는 구성원", len(dup),
         _where(dup), _count_text(collections.Counter(
             "%s→%s" % (NAME[r[3]], NAME[r[4]]) for r in dup))),
        ("  그 가운데 다른 A · 문단 반대 증거가 없어 꼴로 간 문단", len(went),
         _where(went), _count_text(collections.Counter(
             "%s→%s" % (NAME[r[3]], NAME[r[4]]) for r in went)))]))
    out.append("")
    out.append("### F-114 — 번호 모양이 목록 판정의 눈과 X3 의 눈에서 다른 "
               "구성원 (numId 빈 값 · 0)")
    out.append("")
    moved = [row for row in _rows(docs) if row[2].shape != row[2].plain]
    out.extend(_table(("값", "문단", "문서", "목록 판정 눈의 번호 모양",
                       "HC-1 → HC-2"), [
        ("auto 가 아니게 된 구성원", len(moved), _where(moved),
         _count_text(collections.Counter(r[2].plain.split(":")[0]
                                         for r in moved)) or "-",
         _count_text(collections.Counter(
             "%s→%s" % (NAME[r[3]], NAME[r[4]]) for r in moved)) or "-")]))
    out.append("")
    out.append("### 규칙 하나를 끈 계산 — 본 값과의 차이 (묶음 칸은 그 계산의 "
               "HC-1 대비 문단 수)")
    out.append("")
    out.extend(_table(DIFFER_HEAD, [_differ_row(docs, name) for name in
                                    ("본 값",) + tuple(n for n, _ in SHARES)]))
    out.append("")
    return out


def _forks(docs):
    out = ["## 정의가 갈리는 자리 — 다른 값의 계산과 본 값의 차이", ""]
    out.extend(_table(DIFFER_HEAD, [_differ_row(docs, name)
                                    for name, _ in FORKS]))
    out.append("")
    for name, _ in FORKS:
        part = _differ(docs, name)
        if not part:
            continue
        out.append("### %s — 본 값과 등급이 다른 문단 %d" % (name, len(part)))
        out.append("")
        out.extend(_table(
            ("#", "문서", "경로", "글자", "꼴 키", "HC-1", "본 값", "그 값"),
            [(n, _short(doc.rel), one.path, _show(one.text, KEEP),
              _key_text((doc.rel,) + doc.keys[index]), NAME[one.grade],
              NAME[main], NAME[other])
             for n, (doc, index, one, main, other) in enumerate(part, 1)]))
        out.append("")
    return out


def _named(docs):
    """⑤ — 지시문 5절 표의 꼴."""
    out = ["## ⑤ 지시문 5절 표의 꼴 — 본 값", ""]
    rows = []
    for rel, shape, need, quote in NAMED:
        doc = next((one for one in docs if one.rel == rel), None)
        if doc is None:
            rows.append((_short(rel), shape, "(문서 없음)", "", "", "", "",
                         quote))
            continue
        classes = {}
        for index, key in enumerate(doc.keys):
            if key[0] != shape:
                continue
            verdict = doc.verdicts.get(key)
            if "b" in need and not key[1][1]:
                continue
            if "big" in need and not (verdict is not None and verdict.big):
                continue
            classes.setdefault(key, []).append(index)
        if not classes:
            rows.append((_short(rel), shape, "(꼴 없음)", "", "", "", "",
                         quote))
        for key, indexes in classes.items():
            first = indexes[0]
            rows.append((
                _short(rel), _key_text((rel,) + key), len(indexes),
                _grades_text(doc.members[i].grade for i in indexes),
                _grades_text(doc.grades["본 값"][i] for i in indexes),
                doc.detail[first][0] if key in doc.verdicts else "-",
                _count_text(collections.Counter(doc.detail[i][1]
                                                for i in indexes)),
                quote))
    out.extend(_table(("문서", "꼴 키", "구성원", "HC-1", "HC-2",
                       "꼴 판정의 까닭 (첫 구성원)", "구성원의 갈래",
                       "지시문 5절 '이 초안' 칸 (인용)"), rows))
    out.append("")
    return out


def review(docs, folder):
    """사람 확인 목록 넷 — 묶음마다 전부. 약함이 바뀌는 셋은 한 파일에."""
    for filename, names in REVIEW:
        lines = []
        if len(names) > 1:
            lines.extend(["# 약함이 바뀌는 셋 (HC-1 → HC-2) — 사본 03_src %s…"
                          % TREE[:8], ""])
        for name, title, before, after in BUCKETS:
            if name not in names:
                continue
            part = _bucket(docs, before, after)
            lines.append("%s %s (HC-1 → HC-2) — 문단 %d · 문서 %d%s"
                         % ("##" if len(names) > 1 else "#", title, len(part),
                            _where(part), "" if len(names) > 1
                            else " — 사본 03_src %s…" % TREE[:8]))
            lines.append("")
            lines.append("HC-1 = 사본의 `labels.grades` 등급 · HC-2 = 지시문 "
                         "2절 본 값(`q129_hc2.py`). 전의 `hN` · 괄호는 사본의 "
                         "수준 · 태그, 후의 `hN` 은 HC-2 등급을 사본 "
                         "`headings.label` 에 넘겨 낸 수준이다")
            lines.append("")
            lines.extend(_table(SAMPLE_HEAD, _sample_rows(part, REVIEW_KEEP))
                         if part else ["(없음)"])
            lines.append("")
        with io.open(os.path.join(folder, filename), "w", encoding="utf-8",
                     newline="\n") as handle:
            handle.write("\n".join(lines))


def _class_counts(docs):
    """Q-127 의 `group` 으로 센 꼴 수 — (변형 A, 변형 A · 목록 판정의 눈)."""
    adapted = [q127.Doc(rel=doc.rel, median=doc.median, members=[
        q127.Member(path=one.path, text=one.text, grade=one.grade,
                    tag=one.tag, shape=one.shape, plain=one.plain,
                    sig=one.sig, short=None, sentence=None, ratio=None,
                    empty=False, num_id=None, added="")
        for one in doc.members], declared=doc.declared, declared_added=0)
        for doc in docs]
    return (len(q127.group(adapted, "A")),
            len(q127.group(adapted, "A", plain=True)))


def main() -> int:
    args, folder = list(ARGV), None
    if "--review" in args:
        at = args.index("--review")
        if at + 1 >= len(args):
            raise SystemExit(USAGE)
        folder = os.path.realpath(args[at + 1])
        del args[at:at + 2]
        if not os.path.isdir(folder):
            raise SystemExit("검토 폴더가 없다 — 만들지 않는다: " + folder)
    if len(args) != 3:
        raise SystemExit(USAGE)
    listfile, target = os.path.realpath(args[1]), os.path.realpath(args[2])
    with io.open(listfile, encoding="utf-8") as handle:
        paths = [line.rstrip("\n") for line in handle if line.strip()]
    os.chdir(ROOT)
    docs, skipped = [], []
    for count, rel in enumerate(sorted(paths, key=q127.nfc), 1):
        try:
            docs.append(measure(rel))
        except SystemExit:
            raise
        except Exception as exc:  # noqa: BLE001 — 변환 실패는 건너뛰고 센다
            traceback.print_exc(file=sys.stderr)
            why = str(exc).replace(ROOT + os.sep, "")[:80]
            skipped.append((q127.nfc(rel), "%s: %s" % (type(exc).__name__,
                                                       why)))
        if count % 50 == 0:
            sys.stderr.write("%d/%d\n" % (count, len(paths)))
    # ㉤ — 적재된 word2md 모듈이 모두 사본 안인가
    for name, module in sorted(sys.modules.items()):
        if name == "word2md" or name.startswith("word2md."):
            where = getattr(module, "__file__", None)
            if where and not os.path.realpath(where).startswith(SRC + os.sep):
                raise SystemExit("사본 밖의 모듈: %s %s" % (name, where))
    lines = render(docs, skipped, len(paths), _class_counts(docs))
    with io.open(target, "w", encoding="utf-8", newline="\n") as out:
        out.write("\n".join(lines) + "\n")
    if folder is not None:
        review(docs, folder)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
