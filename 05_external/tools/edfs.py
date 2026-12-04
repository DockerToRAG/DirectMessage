# -*- coding: utf-8 -*-
"""E-DFS 공용 — 구성 정의 · 스택 · 경로. **측정 전용이다.**

E-2 의 38 구성이 전부 이 모듈을 쓴다. 구성마다 도구를 따로 만들지
않는다 (계획 §6).

## 구성 (계획 §2)

    F1 비교 사다리   C0 현행 재현 · C1 선언 · C2 선언→번호
                    C3 선언→번호→서식 · C4 번호→서식(선언 무시)
                    C5 선언(일관·정보추가 문서만)→번호→서식
                    C6 번호→선언→서식
    F2 미정 처리     A 같음으로 본다 · B 아래로 본다 · C 위로 본다
    F3 퇴화 절       off 그대로 · on 내용 없는 연속 "같음" 을 하나로

    M0 × (C1…C6) × (A,B,C) × (off,on) = 36  +  C0 × (off,on) = 2  →  38

## 사다리의 판정 방식 (계획 §2 F1)

단계를 차례로 본다. 두 제목이 **둘 다** 그 단계의 근거를 가지면 거기서
결정하고 멈춘다. 한쪽에만 있으면 다음 단계로 넘어간다. 모든 단계를
지나도 결정되지 않으면 **미정**이다.

## 컨테이너는 **절을 닫는 범위**다

E-1 이 확인한 제품 동작이다. 셀 컨테이너 안에서 계층을 만들고, 그
스택이 비면 **그 자리의 본문 흐름 최상위**가 부모다. `w:sdt` 는 본문
흐름의 투명한 포장이다 (D-56).

## 고정 수치·가중치·낱말 목록을 쓰지 않는다 (계획 §1.4)

비교는 전부 **대소 관계**다. 서식 단계의 σ2 비교도 `h1_decl.dominates`
의 부분 순서를 그대로 쓴다.
"""

from __future__ import annotations

import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

import h1_decl as H1                                        # noqa: E402

ROOT_NAME = "(문서)"
# 본문 흐름의 컨테이너. `ir1/tree.py:_FLOW` 와 **같은 꼴을 글자로 적는다**
# — 제품 상수를 읽으면 그것이 바뀔 때 기대도 같이 움직인다 (AGENTS §6.5)
_FLOW = re.compile(r"^body(\[\d+\]sdt)*$")
_LAST = re.compile(r"\[\d+\]$")

ABOVE, SAME, BELOW, UNDECIDED = "위", "같음", "아래", "미정"


def container(path):
    """경로가 놓인 컨테이너. 마지막 `[N]` 을 뗀다."""
    return _LAST.sub("", path)


# ── 블록 ─────────────────────────────────────────────────────────────
class Block(object):
    """E-0 표의 한 줄. 사다리가 보는 근거만 담는다."""

    __slots__ = ("path", "place", "head0", "level0", "head1", "level1",
                 "decl", "decl_src", "abstract", "ilvl", "num_src",
                 "holes", "depth", "size", "bold", "chars", "band",
                 "preview")

    def __init__(self, cell, at):
        def pick(name):
            return cell[at[name]] if at.get(name) is not None else ""

        def num(name):
            got = pick(name)
            return int(got) if got.strip().lstrip("-").isdigit() else None

        self.path = pick("블록")
        self.place = pick("위치")
        self.head0 = pick("현행제목") == "1"
        self.level0 = num("현행수준")
        self.head1 = pick("M1제목") == "1"
        self.level1 = num("M1수준")
        self.decl = num("선언수준")
        self.decl_src = pick("선언출처")
        self.abstract = pick("abstractNumId")
        self.ilvl = num("ilvl")
        self.num_src = pick("번호출처")
        self.holes = num("자리표시")
        self.depth = num("세그먼트깊이")
        self.size = num("크기")
        self.bold = num("굵음")
        self.chars = num("글자수") or 0
        self.band = pick("문서분류")
        # 80자 미리보기. **제목을 글자로 짝지을 때만** 쓴다 — 제목은 짧고
        # 문서 안에서 거의 고유하다. 비제목 블록 짝짓기에는 쓰지 않는다
        self.preview = pick("글자")

    @property
    def sigma2(self):
        """σ2 = (크기, 굵음). 크기 미상은 `None` 으로 둔다."""
        return (self.size, self.bold)


def read_table(path):
    """`{문서 해시: ([Block], 파일 이름)}`. 줄 순서를 그대로 둔다."""
    import gzip
    rows = collections.defaultdict(list)
    names = {}
    with gzip.open(path, "rt", encoding="utf-8") as box:
        head = box.readline().rstrip("\n").split("\t")
        at = {name: i for i, name in enumerate(head)}
        width = len(head)
        for line in box:
            cell = line.rstrip("\n").split("\t")
            if len(cell) < width:
                cell += [""] * (width - len(cell))
            ident = cell[at["문서"]]
            names.setdefault(ident, cell[at["파일이름"]])
            rows[ident].append(Block(cell, at))
    return {k: (v, names[k]) for k, v in rows.items()}


# ── 사다리의 단계 ────────────────────────────────────────────────────
def _cmp(left, right):
    """`left` 와 `right` 를 견준다. 작을수록 **위**다."""
    if left < right:
        return ABOVE
    if left > right:
        return BELOW
    return SAME


def step_current(one, two, band):
    """C0 — 현행 `label` 의 수준."""
    if one.level0 is None or two.level0 is None:
        return None
    return _cmp(one.level0, two.level0)


def step_declared(one, two, band):
    """선언 — 실효 `outlineLvl` · "heading N" 이름 · Title.

    값 9 는 E-0 이 이미 없음으로 바꿔 두었다 (D-63 (a) ①).
    """
    if one.decl is None or two.decl is None:
        return None
    return _cmp(one.decl, two.decl)


def step_declared_trusted(one, two, band):
    """C5 의 선언 — H-1 에서 **일관·정보추가**인 문서에서만 믿는다."""
    if band not in ("일관", "정보추가"):
        return None
    return step_declared(one, two, band)


def step_number(one, two, band):
    """번호 — 같은 `abstractNum` 이면 `ilvl`, 아니면 십진 깊이."""
    if (one.abstract and two.abstract
            and one.abstract == two.abstract
            and one.ilvl is not None and two.ilvl is not None):
        return _cmp(one.ilvl, two.ilvl)
    left = _depth(one)
    right = _depth(two)
    if left is None or right is None:
        return None
    return _cmp(left, right)


def _depth(one):
    """십진 번호의 깊이 — 자동 `lvlText` 의 자리표시 수, 또는 글자의 세그먼트."""
    if one.holes:
        return one.holes
    if one.depth:
        return one.depth
    return None


def step_format(one, two, band):
    """서식 — σ2 의 부분 순서. 크기 미상은 비교에서 뺀다."""
    return _format(one, two, pair_unknown=False)


def step_format_pair(one, two, band):
    """C1 변형 — **둘 다 미상이면 "크기 같음"** 으로 본다.

    미정의 주된 원인이 크기 미상이다 (E-2 의 상위 네 조합 중 셋). 그런데
    **둘 다 미상인 것**은 "크기를 비교할 수 없다" 가 아니라 "둘이 같은
    기본 크기를 쓴다" 로 읽을 수도 있다 — `docDefaults` 가 그 크기를
    준다.

    **미상과 명시 크기는 지금처럼 비교 불가로 둔다** (사용자 결정
    2026-12-04). 한쪽만 미상이면 그 둘의 대소를 말할 근거가 없다.
    """
    return _format(one, two, pair_unknown=True)


def _format(one, two, pair_unknown):
    left, right = one.sigma2, two.sigma2
    blind = (left[0] is None, right[0] is None)
    if all(blind):
        if not pair_unknown:
            return None
        # 크기를 뺀 나머지(굵음)로 견준다. 그것도 같으면 "같음" 이다
        return _cmp_bold(left[1], right[1])
    if any(blind):
        return None
    if left == right:
        return SAME
    if H1.dominates(left, right):
        return ABOVE
    if H1.dominates(right, left):
        return BELOW
    return None


def _cmp_bold(left, right):
    """굵음만으로 견준다. **굵은 쪽이 위다.**

    `h1_decl.dominates` 의 σ2 순서와 같은 방향이다 — 크기가 같을 때
    굵음이 위를 가린다. 둘 다 `None` 이면 선언이 없으므로 같음이다.
    """
    if bool(left) == bool(right):
        return SAME
    return ABOVE if left else BELOW


LADDERS = {
    "C0": (step_current,),
    "C1": (step_declared,),
    "C2": (step_declared, step_number),
    "C3": (step_declared, step_number, step_format),
    "C4": (step_number, step_format),
    "C5": (step_declared_trusted, step_number, step_format),
    "C6": (step_number, step_declared, step_format),
    # C1 변형 — **둘 다 미상이면 크기 같음** (사용자 결정 2026-12-04).
    # C3·C5 의 서식 단계만 바꾼 쌍이고 다른 단계는 그대로다
    "C3u": (step_declared, step_number, step_format_pair),
    "C5u": (step_declared_trusted, step_number, step_format_pair),
}
CONFIGS = tuple(sorted(LADDERS))
UNDECIDED_RULES = ("A", "B", "C")
DEGENERATE = ("off", "on")


def rel(one, two, ladder, band):
    """`(판정, 결정한 단계 이름)`. 결정되지 않으면 `(미정, "")`."""
    for step in ladder:
        got = step(one, two, band)
        if got is not None:
            return got, step.__name__
    return UNDECIDED, ""


def why_none(name, one, two, band):
    """그 단계가 결정하지 못한 **이유**. 계획 §3 E5 의 "근거 조합" 이다.

    `step_*` 은 `None` 하나로 끝나므로 이유가 사라진다. 그런데 "둘 다
    근거가 없다" 와 "한쪽에만 있다" 와 "서식이 비교 불가다" 는 서로
    다른 사정이고, 어느 쪽이 많은지가 F2 선택의 근거가 된다.
    """
    if name in ("step_declared", "step_declared_trusted"):
        if name.endswith("trusted") and band not in ("일관", "정보추가"):
            return "선언 불신 문서"
        left, right = one.decl is not None, two.decl is not None
        if not left and not right:
            return "선언 둘 다 없음"
        return "선언 한쪽만"
    if name == "step_number":
        left, right = _depth(one) is not None, _depth(two) is not None
        if one.abstract and two.abstract and one.abstract != two.abstract:
            if not left and not right:
                return "번호 다른 abstract · 깊이 둘 다 없음"
            return "번호 다른 abstract · 깊이 한쪽만"
        if not left and not right:
            return "번호 둘 다 없음"
        return "번호 한쪽만"
    if name == "step_format":
        left, right = one.size is None, two.size is None
        if left and right:
            return "크기 둘 다 미상"
        if left or right:
            return "크기 한쪽 미상"
        return "σ2 비교 불가"
    return name


def rel_full(one, two, ladder, band):
    """사다리의 **모든** 단계 답. `(판정, 결정 단계, [(단계, 답)…])`.

    E5 의 **단계 불일치**(결정한 단계 뒤의 단계가 다른 답을 냈을 쌍)와
    **미정의 근거 조합**을 세려면 뒤 단계도 평가해야 한다.
    """
    seen = []
    verdict, chosen = UNDECIDED, ""
    for step in ladder:
        got = step(one, two, band)
        seen.append((step.__name__, got))
        if got is not None and not chosen:
            verdict, chosen = got, step.__name__
    return verdict, chosen, seen


# ── 스택 ─────────────────────────────────────────────────────────────
def _resolve(got, rule):
    """판정을 `(닫는가, 멈추는가)` 로. 계획 §1.1·§2 F2 그대로다.

        위 · 같음     닫고 **계속** 본다
        아래          닫지 않고 멈춘다 — 그 제목의 자식이다
        미정 A        "같음으로 보고 **한 칸만** 닫은 뒤 멈춘다"
        미정 B        "아래로 본다" — 닫지 않고 멈춘다
        미정 C        "위로 보고 결정되는 단계를 만날 때까지 계속 닫는다"
    """
    if got == UNDECIDED:
        if rule == "A":
            return True, True
        if rule == "B":
            return False, True
        return True, False
    if got in (ABOVE, SAME):
        return True, False
    return False, True


def parents(blocks, ladder, rule, band, heads):
    """`{블록 경로: 부모 경로}` — **제목이 아닌 블록까지 전부**.

    본문 흐름에 스택 하나, 컨테이너(셀·글상자)마다 스택 하나다.
    컨테이너 스택이 비면 **그 자리의 본문 흐름 최상위**가 부모다
    (E-1 이 확인한 제품 동작).

    제목이 아닌 블록은 스택을 건드리지 않고 최상위만 적는다. 그래서
    `chains` 가 부모 사전 하나로 모든 사슬을 만들 수 있다 — 셀 안
    제목의 부모가 바깥 절이므로 사슬이 **저절로 이어진다.**
    """
    flow = []
    boxes = collections.defaultdict(list)
    out = {}
    why = collections.Counter()
    for one in blocks:
        here = container(one.path)
        in_flow = bool(_FLOW.match(here))
        stack = flow if in_flow else boxes[here]
        if one.path not in heads:
            if stack:
                out[one.path] = stack[-1].path
            elif not in_flow and flow:
                out[one.path] = flow[-1].path
            else:
                out[one.path] = ROOT_NAME
            continue
        while stack:
            got, step = rel(one, stack[-1], ladder, band)
            why[step or UNDECIDED] += 1
            close, stop = _resolve(got, rule)
            if close:
                stack.pop()
            if stop:
                break
        if stack:
            out[one.path] = stack[-1].path
        elif in_flow:
            out[one.path] = ROOT_NAME
        else:
            out[one.path] = flow[-1].path if flow else ROOT_NAME
        stack.append(one)
    return out, why


def chains(blocks, parent_of, heads):
    """`{블록 경로: 조상 제목 사슬}` — 부모 사전 **하나로만** 만든다.

    블록의 사슬은 부모를 따라 올라간 것이고, 자기 자신은 들지 않는다.
    셀 안 제목의 부모가 바깥 절이므로 셀 블록의 사슬에 **바깥 제목도
    들어간다** — 제품이 그렇게 놓는다 (E-1).
    """
    memo = {ROOT_NAME: ()}

    def up(path):
        if path in memo:
            return memo[path]
        memo[path] = ()                 # 고리를 끊는다
        above = parent_of.get(path, ROOT_NAME)
        got = up(above) + ((above,) if above != ROOT_NAME else ())
        memo[path] = got
        return got

    return {one.path: up(one.path) for one in blocks}
