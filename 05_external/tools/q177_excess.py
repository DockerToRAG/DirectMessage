# -*- coding: utf-8 -*-
"""Q-177 — 쪽: 높이 추정기의 과대 추정 — 규모와 원인. 측정 전용 (F-159).

    python3 -I -B 05_external/tools/q177_excess.py --src <사본의 03_src> \\
        --tree <묶음 해시> -l <경로 목록 파일> --lo <LibreOffice 쪽 수 표> \\
        --word <Word 실측 표> --q170 <Q-170 문서별 표> \\
        [--detail <문서>:<블록 번호>] [--tsv <문서별 표를 쓸 자리>] \\
        [--gaps <틈 표를 쓸 자리>] > <결과 .txt>

제품 · 검사기 · 정답지 · 기록 문서를 바꾸지 않는다. 바로잡기는 **이 도구 안의
메모리 계산**이다 — 사본에서 올린 `word2md.dla.heights` 의 함수 몇을 이 도구가
쓴 함수로 잠시 바꿔 끼우고, 셈이 끝나면 되돌린다. 파일은 건드리지 않는다.
결과는 표준출력에 쓰고 끝값은 0 이다. 끝값 1 은 아래 "스스로 멈춘다" 의
자리뿐이다.

## 원문 글자를 찍지 않는다

찍는 것은 경로 · 블록 경로 · 행 번호 · 칸 자리 · 쪽 수 · 높이(twip) · 높이 비 ·
글자 수 · 줄 수 · 선언의 갈래와 값뿐이다. 문서 이름은 `q140_jumps.short` 를
따른다(받은 코퍼스는 해시 앞 16 글자). 출력이 표지 밖에서 바뀐 줄은 줄의
꼴과 수만 적는다.

## 사본을 읽는다 — 스스로 멈춘다

`q140_jumps.py` 를 불러 쓴다(고치지 않는다). 그 모듈이 `--src` 가 저장소 밖의
사본인지 · 다시 센 묶음 해시가 `--tree` 로 시작하는지 · `word2md` 가 사본에서
왔는지 확인하고, 아니면 멈춘다. 묶음 해시 · `word2md.__file__` · 사본의 자리는
표준오류로 찍고 결과 파일에는 묶음 해시만 적는다. 변환이 실패한 문서가
있거나 아래 자체 점검이 하나라도 어긋나도 멈춘다.

`q170_margin.py` 는 불러 쓰지 못한다 — 기준 묶음 해시를 글자로 적어 두어 이
사본에서 import 하는 순간 멈춘다. 그래서 그 도구의 셈(신호 복제 · 단위 · 틈 ·
채우기 · 끼우기 · 여유 규칙 · 기준 표 읽기 · 양방향 셈)을 여기 옮겨 적었다.
옮기며 바꾼 것은 신호 복제 둘뿐이다 — Q-170 의 기준 뒤에 제품의 P₀ 가 바뀐
두 자리를 따랐다: 문서 첫 블록의 `pageBreakBefore` 는 세지 않는다(F-158 ·
Q-171) · 표 칸 안 문단의 `w:br type="page"` 는 세지 않는다(F-160 · Q-176).
제품과 같은지는 자체 점검 ② 가 문서마다 본다.

## 낱말 — `q170_margin.py` 와 같다

    경계 · 캐시 경계 · 단위 · 틈 · 한 쪽 구간 · 구역 (가)(나)(다)
                그 도구 머리말 그대로다. 경계 원천은 `Boundary.sources` 의
                조각으로만 가른다 (D-88). 단위는 최상위 블록이고, 안에 캐시
                경계가 있는 최상위 표만 행으로 가른다
    곁 틈       앞뒤 P₀ 경계가 모두 캐시 경계인 틈 가운데 한 쪽 구간이 아닌 것
                — 한쪽 끝이 단위 안(문단 · 행 가운데)이다. 그 틈의 단위는 두 쪽
                시작 사이에 통째로 들므로 역시 쪽 하나 안이다. F-159 의 예
                (`342a9a30` body[254])가 이 꼴이라 카드의 한 쪽 구간과 함께 잰다
    r           단위 높이 ÷ 그 단위가 속한 절의 쪽 높이의 합 (쪽 · 분수로 센다)
    넘는 몫     r > 1 인 틈의 r − 1

## 오라클 — 캐시가 쪽을 다 덮는 문서 (카드)

    P₀ 쪽 수    제품 `Labels.pages0` 의 가장 큰 쪽 끝 — 사실과 캐시만(P₁ 의
                추정 경계 · D-156 꼬리를 뺀 것)으로 센 쪽 수
    기준 쪽 수  Word 실측 표(`--word`)에 있으면 그것, 없으면 `Pages`(원문
                `docProps/app.xml` · `q140_jumps.app_pages`)
    오라클 문서 P₀ 쪽 수 = 기준 쪽 수인 문서

오라클 문서의 한 쪽 구간 · 곁 틈은 쪽 하나 안이다 — r 이 1 을 넘으면 넘는 몫이
추정기의 과대다. **약점** — 한 자리의 캐시 빠짐과 다른 자리의 덤 캐시(다단 ·
F-145)가 서로 지워도 쪽 수가 맞고, 낡은 캐시(마지막 조판 뒤에 고친 문서)도
쪽 수만 맞으면 오라클로 든다. 그래서 다단 구역(`Section.columns ≥ 2` 인 절에
블록이 하나라도 든 문서 — `q149_causes.py` 의 B 와 같은 눈)이 있는 문서는 본
표에서 **빼고** 따로 센다. 오라클 밖의 r > 1 에는 캐시 빠짐이 섞여 있어 과대인지
가르지 못한다 — 코퍼스 전체의 셈은 그 말을 붙여 따로 적는다.

## 바로잡기 — 갈래마다 한 입력만 고친다

    (ㄱ) 칸 폭       칸의 폭을 `w:tblGrid/w:gridCol` 합 대신 칸 자신의 선언
                     `w:tcW`(ECMA-376 Part 1 §17.4.72) 로 — `dxa` 면 그 값,
                     `pct` 면 표 폭(`w:tblW` 의 `dxa` 값 · `pct` 면 단 폭의 그 몫
                     · 그 밖은 단 폭)의 그 몫(`pct` 는 50분의 1 퍼센트 ·
                     §17.18.107 ST_TblWidth · `50%` 꼴도 받는다). 그 밖(`auto` ·
                     `nil` · 선언 없음 · 값 0)은 지금처럼 `gridCol`
    (ㄴ) 세로 병합   `w:vMerge`(§17.4.85) 를 여는 칸의 내용 높이를 그 행 하나에
                     싣지 않는다 — 병합된 칸은 덮는 행들(`restart` 와 그 아래
                     같은 격자 자리의 `continue` 칸들)의 자리를 함께 쓴다. 덮는
                     행 높이의 합이 그 내용 높이보다 작으면 모자란 만큼 병합의
                     마지막 행에 더한다
    (ㄷ) 그림        **시험** — 인라인 그림이 쓸 폭보다 넓으면 그 폭에 맞춰 줄인
                     높이(가로세로 비 유지). `wp:extent` 는 그림의 크기이고 줄여
                     그린다는 선언은 없다 — 근거가 없어 3 · 4 에 넣지 않는다
    (ㄹ) 중첩 표     **시험** — 칸 안 표의 격자 합이 칸의 쓸 폭보다 넓으면 격자를
                     그 폭에 맞춰 줄인다(비 유지). 줄인다는 선언이 없다 — 3 · 4
                     에 넣지 않는다
    (ㅁ) 숨김 글자   숨김(§17.3.2.41 `w:vanish`)인 런의 글자를 줄 폭에서 빼고,
                     문단표가 숨김이고 글자 런이 모두 숨김이며 인라인 그림이
                     없는 문단은 높이 0. 숨김은 런 직접 > 글자 스타일 사슬 >
                     문단 스타일 사슬의 `w:rPr` > 문서 기본값 가운데 가장 가까운
                     선언이다(토글 속성의 겹침 규칙 §17.7.3 은 따르지 않는 단순화).
                     삭제 표시 글자(`w:del` 안의 `w:delText` · `w:moveFrom`)는
                     reader 가 처음부터 읽지 않는다(D-81) — 바로잡을 것이 없다
    (ㅂ) 행 높이 선언 **시험** — `w:trHeight` 의 `atLeast`(·`hRule` 없음)을 높이에
                     쓰지 않는다. ECMA-376 은 `atLeast` 를 최솟값으로 정한다 —
                     "그 선언이 넘는 몫을 만드는가" 를 가르는 시험일 뿐이다
    (ㅇ) 쓸 폭 바닥  카드 밖에서 찾은 갈래 — 들여쓰기(`w:ind` · 번호 수준의
                     `w:ind`)가 칸이나 단의 쓸 폭 이상이면 제품은 쓸 폭을 1
                     twip 으로 눌러 글자 폭(twip)만큼 줄을 센다. 줄은 글자 사이
                     에서만 나뉘므로 한 줄에는 글자가 하나 이상 놓인다 — 쓸 폭의
                     바닥을 그 문단에서 가장 넓은 글자의 폭(같은 추정기의 글자
                     폭)으로 둔다
    (ㅈ) 문맥 간격   카드 밖에서 찾은 갈래 — `w:contextualSpacing`(§17.3.1.9)이
                     켜진 문단은 같은 그릇의 바로 앞(뒤) 문단이 같은 문단
                     스타일이면 앞(뒤) 간격을 쓰지 않는다. 문단 직접 선언이 이기고
                     없으면 문단 스타일 사슬 — IR₀ 에 이 값이 없어 원문
                     `word/styles.xml` 을 따로 읽는다(`parse.part` 로 바이트만)
    (ㅊ) 글상자 블록 카드 밖에서 찾은 갈래(Q-149 의 곁 관측) — 글상자에서 펼친
                     블록(`origin == "textbox"` · D-53)의 높이를 0 으로. 상자 안
                     글은 도형 안에 놓이고, 도형이 흐름에서 차지하는 자리는 앵커
                     문단의 그림 틀(`wp:inline` 이면 그 `wp:extent` 를 제품이 이미
                     센다 · `wp:anchor` 면 떠 있어 제품이 0 으로 센다)이다

**고정 수를 쓰는 바로잡기는 없다.** 쓰는 값은 원문의 선언(`tcW` · `tblW` ·
`vMerge` · `wp:extent` · `gridCol` · `vanish` · `contextualSpacing` ·
`trHeight`)과 같은 추정기의 글자 폭뿐이다.

## 고쳐 보기 — 원인 가르기 (카드 잴 것 2)

r > 1 인 한 쪽 구간 · 곁 틈마다 갈래 하나씩만 켠 추정기로 그 틈의 r 을 다시
잰다 — 틈이 걸친 블록만 다시 잰다(자체 점검 ⑪). 단위는 P₀ 만으로 정해지므로
틈의 단위는 그대로다(⑩). r ≤ 1 이 되면 그 갈래가 원인이다. 하나로 안 되면
**혼자서 r 을 줄인 갈래** 사이에서 둘, 셋 … 의 묶음을 차례로 켜서 처음 r ≤ 1
이 되는 가장 작은 묶음을 적는다(같은 크기면 갈래 차례가 앞인 것). 혼자서 r 을
줄이지 못한 갈래는 그 틈의 넘는 몫을 설명하지 않으므로 묶음에 넣지 않는다.
어느 묶음으로도 안 되면 `(ㅅ) 남음` 이다 — 위 어느 입력도 아닌데 높이가 크다
(줄 수 · 글자 폭 · 간격 · 그 밖). 남은 틈은 추정 높이의 구성과 글자 폭의
UAX #11 갈래를 적는다 — 어느 몫이 넘쳤는지는 말하지 않는다.

## 고칠 안 · 여유 규칙 (카드 잴 것 3 · 4)

원인 갈래는 고쳐 보기의 가장 작은 묶음에 든 갈래다(시험 갈래는 뺀다). 갈래
하나씩과 원인 갈래 모두를 켠 추정기로 제품 `refine` 을 다시 돌리고 바뀐 쪽
라벨로 M · E 를 다시 돌려 쪽 수를 읽는다. 여유 규칙은 `q170_margin.py` 의
(가) · (나) · (다)(가) · (다)(나) 그대로이고, 지금 추정기와 원인 갈래 모두를 켠
추정기 위에서 각각 돌린다 — R · 꼬리 채우기 · `(다)` 의 판정을 그 추정기에서
읽는다. Q-170 의 값은 그 결과의 문서별 표(`--q170`)에서 다시 센다.

기준 셋(Pages · LibreOffice · Word 실측)과 양방향 셈은 `q170_margin.py` 와
같다 — 가까워짐 · 그대로 · 거리 같음 · 멀어짐 · 지금 맞는데 깨짐 · 차이 합을
같은 줄에 적고 0 이어도 칸을 비우지 않는다.

## 자체 점검 (머리에 수를 적는다 — 하나라도 어긋나면 멈춘다)

    ① 이 도구의 사슬 출력 = 제품 `convert`
    ② 자리를 붙인 신호 복제에서 자리를 뗀 값 = 제품 `pages._signals`
    ③ 행으로 가르지 않은 단위로 꼬리만 채워 끼운 (쪽 라벨, 경계) = 제품
       `pages1` · `bounds1`
    ④ 행 높이의 합 = 제품의 표 높이, 단위 높이의 합 = 제품 `heights`
    ⑤ 행으로 가른 단위로 꼬리만 채워 끼운 (쪽 라벨, 경계) = 제품 — 넣지 않은
       값 = 지금 제품
    ⑥ 경계 열에서 센 잴 수 있는 캐시–캐시 이웃 쌍 = 틈에서 고른 한 쪽 구간
    ⑦ `q140_jumps` 의 증인 셋
    ⑧ 이 도구의 추정기를 끼우고 갈래를 하나도 켜지 않은 높이 · 단위 · 제품
       `refine` 의 (쪽 라벨, 경계, 판정) = 지금 제품 — 바꿔 끼운 함수가 갈래
       밖에서는 제품과 같다 (카드 관문 "바로잡기 없는 값 = 지금 제품")
    ⑨ 갈래를 켠 추정기에서 제품 `refine` 의 (쪽 라벨, 경계) = 이 도구가 그
       추정기의 단위로 꼬리만 채워 끼운 값 — 3 · 4 의 셈이 같은 추정기를 본다
    ⑩ 갈래를 켜도 단위 열의 자리(블록 · 행 · 머리 · 캐시 · 선언)는 그대로
    ⑪ 틈이 걸친 블록만 다시 잰 r = 문서 전체를 다시 잰 단위의 r (갈래를 켜지
       않았을 때와 갈래 하나씩)
"""

from __future__ import annotations

import bisect
import collections
import contextlib
import dataclasses
import difflib
import fractions
import hashlib
import importlib.util
import itertools
import math
import os
import re
import sys
import unicodedata
from typing import Dict, List, Optional

USAGE = ("사용법: q177_excess.py --src <사본의 03_src> --tree <묶음 해시> "
         "[-l <경로 목록 파일>]... [--lo <표>] [--word <표>] [--q170 <표>] "
         "[--detail <문서>:<블록>] [--tsv <자리>] [--gaps <자리>] "
         "[<.docx 경로>]...")

Fraction = fractions.Fraction


def _take(argv):
    """인자를 import 보다 먼저 꺼낸다 — ({옵션: 값}, 경로 열)."""
    opts = {"--src": None, "--tree": None, "--lo": None, "--word": None,
            "--q170": None, "--tsv": None, "--gaps": None, "--detail": None}
    lists, paths = [], []
    index = 1
    while index < len(argv):
        one = argv[index]
        if (one in opts or one == "-l") and index + 1 < len(argv):
            if one == "-l":
                lists.append(argv[index + 1])
            else:
                opts[one] = argv[index + 1]
            index += 2
            continue
        paths.append(one)
        index += 1
    if not opts["--src"] or not opts["--tree"]:
        raise SystemExit(USAGE)
    for name in lists:
        with open(name, encoding="utf-8") as handle:
            paths.extend(line.rstrip("\n") for line in handle if line.strip())
    return opts, paths


def _load_q140(src: str, tree: str):
    """`q140_jumps` 를 불러온다 — 그 모듈이 사본을 확인하고 `word2md` 를 올린다."""
    here = os.path.dirname(os.path.realpath(__file__))
    spec = importlib.util.spec_from_file_location(
        "q140_jumps", os.path.join(here, "q140_jumps.py"))
    module = importlib.util.module_from_spec(spec)
    saved = sys.argv
    sys.argv = [saved[0], "--src", src, "--tree", tree]
    try:
        spec.loader.exec_module(module)
    finally:
        sys.argv = saved
    return module


OPTS, PATHS = _take(sys.argv)
Q = _load_q140(OPTS["--src"], OPTS["--tree"])

import word2md                                               # noqa: E402
from word2md import emit, ir0, materialize, parse            # noqa: E402
from word2md import grid as wgrid                            # noqa: E402
from word2md.__main__ import convert                         # noqa: E402
from word2md.dla import heights, pages                       # noqa: E402
from word2md.dla import walk as dla_walk                     # noqa: E402

REFS = ("Pages", "LibreOffice", "Word 실측")
# 바로잡기 갈래 — 차례가 고쳐 보기의 묶음 차례다 (머리말)
FIXES = ("ㄱ", "ㄴ", "ㄷ", "ㄹ", "ㅁ", "ㅂ", "ㅇ", "ㅈ", "ㅊ")
FIX_NAMES = {"ㄱ": "(ㄱ) 칸 폭 tcW", "ㄴ": "(ㄴ) 세로 병합",
             "ㄷ": "(ㄷ) 그림", "ㄹ": "(ㄹ) 중첩 표",
             "ㅁ": "(ㅁ) 숨김 글자", "ㅂ": "(ㅂ) 행 높이 선언",
             "ㅇ": "(ㅇ) 쓸 폭 바닥", "ㅈ": "(ㅈ) 문맥 간격",
             "ㅊ": "(ㅊ) 글상자 블록"}
# 3 · 4 에 넣지 않는 갈래 — 근거가 없는 시험 (머리말 (ㄷ) · (ㄹ) · (ㅂ))
TEST_ONLY = ("ㄷ", "ㄹ", "ㅂ")
# 여유 규칙 — Q-170 의 (가) · (나) · (다) (카드 잴 것 4)
RULES = collections.OrderedDict((
    ("(가)", ("max", False)),
    ("(나)", ("med", False)),
    ("(다)(가)", ("max", True)),
    ("(다)(나)", ("med", True)),
))
# 높이 갈래 — (이름, 아래, 위). 아래 < r ≤ 위 (`q170_margin.py` 와 같은 끝)
STEPS = (("1 ~ 1.25쪽", 1, 1.25), ("1.25 ~ 1.5쪽", 1.25, 1.5),
         ("1.5 ~ 2쪽", 1.5, 2), ("2 ~ 3쪽", 2, 3),
         ("3쪽 넘음", 3, float("inf")))
SPREAD = (("0.5 이하", -1, 0.5), ("0.5 ~ 0.75", 0.5, 0.75),
          ("0.75 ~ 1", 0.75, 1)) + STEPS
SINGLE = re.compile(r"^\[Page_(\d+)\]$")
RANGE = re.compile(r"^\[Page_(\d+)-(\d+)\]$")
# on/off 의 "끔" — 글자로 적는다 (제품 상수를 읽지 않는다)
OFF = ("0", "false", "off")


class Mismatch(Exception):
    """자체 점검이 어긋났다."""


# ── P₀ 신호의 복제 — 자리를 붙인다 (`q170_margin.py` 에서 옮김) ──────────


@dataclasses.dataclass
class Entry:
    """P₀ 신호 하나 — 제품 `_signals` 의 (원천, 조각)에 자리를 붙인 것."""

    source: str                   # schema | cached
    evidence: str
    row: Optional[int] = None     # 최상위 표 블록이면 그 표의 행
    first: bool = False           # 캐시 — 묶음의 캐시가 모두 칸의 첫 글자 앞


def signals(doc):
    """제품 `pages._signals` 와 같은 (머리, 안쪽) 신호에 자리를 붙인다.

    `q170_margin.signals` 에서 옮겼고 두 줄을 지금 제품에 맞췄다 — 문서 첫
    블록의 `pageBreakBefore` 는 세지 않고(F-158) · 표 칸 안 문단(`at_row` 가
    있는 문단)의 `w:br type="page"` 는 세지 않는다(F-160). 덧붙인 것은
    `row`(최상위 표의 행)와 `first` 뿐이다 — 표 블록의 `first` 는 그 **최상위
    칸**에서 캐시 앞에 글자가 없다는 뜻이고, 같은 (행, 순서) 묶음의 캐시가
    하나라도 글자 뒤면 거짓이다.
    """
    size = len(doc.body)
    head: Dict[int, List[Entry]] = {i: [] for i in range(size)}
    body: Dict[int, List[Entry]] = {i: [] for i in range(size)}
    for section, following in zip(doc.sections, doc.sections[1:]):
        if section.at < 0 or following.kind in pages.NO_BREAK:
            continue
        nxt = section.at + 1
        if nxt < size:
            head[nxt].append(Entry("schema", "sectPr@%d→%d %s" % (
                section.at, following.at, following.kind)))
    for index, block in enumerate(doc.body):
        if pages._break_before(block) and index:
            head[index].append(Entry("schema", "pageBreakBefore"))
        top = isinstance(block, ir0.Table)
        seen_text = False
        counted: Dict[tuple, Entry] = {}
        nth: Dict[str, int] = {}
        texted = set()            # 글자가 이미 나온 최상위 칸
        found = list(pages._paragraphs(block))
        carried = pages._carried(found)
        for para, at_row, at_cell, seat in found:
            row = int(at_row.split("/")[2][1:]) if top else None
            lane = "/".join(at_cell.split("/")[:4]) if top else None
            places = []
            for off in para.page_marks:
                mid = bool(para.text[:off].strip())
                before = seen_text or mid
                first = (not mid and lane not in texted) if top else not before
                if at_row is not None:
                    order = nth.get(at_cell, 0)
                    nth[at_cell] = order + 1
                    if order == 0 and seat[:2] in carried:
                        continue
                    if (at_row, order) in counted:
                        counted[(at_row, order)].first &= first
                        continue
                    entry = Entry("cached", "", row, first)
                    counted[(at_row, order)] = entry
                else:
                    entry = Entry("cached", "", row, first)
                places.append((before, off, entry))
            count, trailing = ((0, False) if at_row is not None
                               else pages._page_break_in(para))
            opens = trailing and index + 1 < size
            lead = min(pages._lead(para), count - (1 if opens else 0))
            heads = sum(1 for before, _, _ in places if not before)
            fold = (1 <= heads <= lead
                    and not any(e.source == "schema" for e in head[index]))
            for k in range(count):
                if k == count - 1 and opens:
                    head[index + 1].append(Entry("schema", 'br type="page"'))
                elif k == 0 and fold:
                    head[index].append(Entry("schema", 'br type="page"'))
                else:
                    body[index].append(Entry("schema", 'br type="page"', row))
            for before, off, entry in places:
                if before:
                    entry.evidence = "%s[%d]" % (pages.CACHE_EVIDENCE, off)
                    body[index].append(entry)
                else:
                    entry.evidence = "%s[0]" % pages.CACHE_EVIDENCE
                    head[index].append(entry)
            if para.text.strip():
                seen_text = True
                if top:
                    texted.add(lane)
    for index in range(size):
        if not any(e.source == "schema" for e in head[index]):
            continue
        later = index
        while later < size and pages._runless(doc.body[later]):
            later += 1
        if (index < later < size and head[later]
                and all(e.source == "cached" for e in head[later])):
            head[index].extend(head[later])
            head[later] = []
    return head, body


def plain(signal):
    """자리를 뗀 신호 — 제품 `_signals` 의 꼴."""
    return {index: [(e.source, e.evidence) for e in found]
            for index, found in signal.items()}


# ── 단위 · 채우기 · 틈 (`q170_margin.py` 에서 옮김) ────────────────────────


@dataclasses.dataclass
class Unit:
    """추정기가 높이를 쌓는 낱개 — 최상위 블록 또는 가른 표의 행."""

    block: int
    row: Optional[int]        # 가른 표의 행 (가르지 않았으면 None)
    height: int
    limit: int                # 그 블록이 속한 절의 쪽 높이
    table: bool               # 표(또는 표의 행)인가
    head: bool = False        # P₀ 경계가 이 단위 머리에 있다
    cached_head: bool = False  # 그 머리 경계에 캐시가 실렸다
    decl_head: bool = False   # 그 머리 경계에 선언이 실렸다
    cache: int = 0            # 단위 안 캐시 경계 수
    decl: int = 0             # 단위 안 선언 경계 수

    def place(self):
        """자리 — 높이를 뺀 값 (자체 점검 ⑩)."""
        return (self.block, self.row, self.limit, self.table, self.head,
                self.cached_head, self.decl_head, self.cache, self.decl)


def row_heights(table, frame, scale, decl) -> List[int]:
    """행마다의 높이 — 지금 끼운 추정기의 `table_height` 를 한 행짜리 표에.

    갈래 (ㄴ) 은 병합이 덮는 행들을 함께 보아야 하므로 이 도구의 추정기가
    끼워져 있으면 그쪽의 행 높이 열을 쓴다 (`Estimator.rows_of`).
    """
    if ACTIVE.estimator is not None:
        return ACTIVE.estimator.rows_of(table, frame, scale, decl)
    return [heights.table_height(dataclasses.replace(table, rows=(row,)),
                                 frame, scale, decl) for row in table.rows]


def units_of(doc, head, body, tall, box, scale, decl, rows: bool):
    """단위 열. `rows` 가 참이면 안에 캐시 경계가 있는 최상위 표를 행으로 가른다.

    가른 표의 행 높이는 단 수로 나눈 누적의 차다 — 합이 그 블록 높이와 같다
    (자체 점검 ④).
    """
    out: List[Unit] = []
    for index, block in enumerate(doc.body):
        frame = box.get(index, heights.Frame(height=1, width=1))
        is_table = isinstance(block, ir0.Table)
        opened = bool(head[index])
        cached = any(e.source == "cached" for e in head[index])
        declared = any(e.source == "schema" for e in head[index])
        inner_cache = sum(1 for e in body[index] if e.source == "cached")
        inner_decl = len(body[index]) - inner_cache
        if not (rows and is_table and inner_cache):
            out.append(Unit(index, None, tall[index], frame.height, is_table,
                            opened, cached, declared, inner_cache,
                            inner_decl))
            continue
        raw = row_heights(block, frame, scale, decl)
        if sum(raw) != heights.table_height(block, frame, scale, decl):
            raise Mismatch("④ 행 높이의 합 body[%d]" % index)
        first = len(out)
        total = done = 0
        for r, high in enumerate(raw):
            total += high
            upto = -(-total // frame.columns)
            out.append(Unit(index, r, upto - done, frame.height, True))
            done = upto
        if done != tall[index]:
            raise Mismatch("④ 단위 높이의 합 body[%d]" % index)
        out[first].head = opened
        out[first].cached_head = cached
        out[first].decl_head = declared
        for entry in body[index]:
            unit = out[first + entry.row]
            if entry.source != "cached":
                unit.decl += 1
            elif entry.first:
                unit.head = unit.cached_head = True
            else:
                unit.cache += 1
    return out


def fill(units, start: int):
    """추정 경계 — (단위 차례, 머리인가, 원천 조각) 열. 제품 `refine` 의 채우기.

    제품과 다른 줄은 `unit.cache` 를 보는 둘뿐이다 — 꼬리에는 그런 단위가
    없으므로 꼬리에서만 돌리면 제품과 같다 (자체 점검 ③ ⑤ ⑨).
    """
    extra = []
    filled = 0
    for at in range(start, len(units)):
        unit = units[at]
        if unit.head:
            filled = 0
        elif (not unit.cache and filled
              and filled + unit.height > unit.limit):
            extra.append((at, True, "height %d+%d>%d" % (
                filled, unit.height, unit.limit)))
            filled = 0
        if unit.cache:
            filled = 0
            continue
        filled += unit.height
        while filled > unit.limit:
            if not unit.decl:
                extra.append((at, False, "height %d>%d" % (filled,
                                                           unit.limit)))
            filled -= unit.limit
    return extra


def place(units, gap, count: int):
    """틈 하나에 경계 `count` 개 — 높이를 같은 몫으로 나누는 자리."""
    out = []
    if count <= 0:
        return out
    share = gap["height"] / (count + 1)
    total = Fraction(0)
    nth = 1
    for at in range(gap["first"], gap["last"] + 1):
        unit = units[at]
        total += Fraction(unit.height, unit.limit)
        fresh = True
        while nth <= count and total > share * nth:
            out.append((at, fresh and at != gap["first"],
                        "gap %d/%d" % (nth, count + 1)))
            fresh = False
            nth += 1
    return out


def rule_count(kind: str, height: Fraction, ratio: Fraction) -> int:
    """규칙이 높이 `height` 인 틈에 넣는 경계 수 — `ratio` 는 R_max · R_med."""
    if kind.startswith("max"):
        return math.ceil(height / ratio) - 1 if height > ratio else 0
    return max(math.floor(height / ratio + Fraction(1, 2)) - 1, 0)


def assemble(doc, bounds0, body, units, extra):
    """P₀ 경계에 추정 경계를 끼운 (쪽 라벨 열, 경계 열) — `refine` 의 끝부분."""
    opened = {int(b.block[5:-1]): b for b in bounds0 if b.inside == 0}
    inner = collections.defaultdict(list)
    for bound in bounds0:
        if bound.inside:
            inner[int(bound.block[5:-1])].append(bound)
    added = collections.defaultdict(list)
    for at, is_head, text in extra:
        added[at].append((is_head, text))
    merged = []
    at = 0
    while at < len(units):
        index = units[at].block
        path = "body[%d]" % index
        lead = opened.get(index)
        inside = []
        while at < len(units) and units[at].block == index:
            unit = units[at]
            for is_head, text in added.get(at, ()):
                if not is_head:
                    continue
                bound = pages.Boundary(block=path, inside=0, page=0,
                                       source="estimated", sources=(text,))
                if unit.row:
                    inside.append(bound)
                else:
                    lead = bound
            inside.extend(
                bound for bound, entry in zip(inner[index], body[index])
                if unit.row is None or entry.row == unit.row)
            inside.extend(
                pages.Boundary(block=path, inside=0, page=0,
                               source="estimated", sources=(text,))
                for is_head, text in added.get(at, ()) if not is_head)
            at += 1
        if lead is not None:
            merged.append(lead)
        merged.extend(dataclasses.replace(bound, inside=order)
                      for order, bound in enumerate(inside, 1))
    page_no = 1
    renumber = []
    for item in merged:
        page_no = pages._advance(page_no, pages._kind_of(
            [(item.source, piece) for piece in item.sources]))
        renumber.append(dataclasses.replace(item, page=page_no))
    heads = {b.block: b for b in renumber if b.inside == 0}
    last = {}
    for bound in renumber:
        if bound.inside:
            last[bound.block] = bound.page
    labels = []
    page_no = 1
    for index in range(len(doc.body)):
        path = "body[%d]" % index
        if path in heads:
            page_no = heads[path].page
            source = heads[path].source
        elif labels:
            source = labels[-1].source
        else:
            source = "schema"
        end = last.get(path, page_no)
        labels.append(pages.PageLabel(path=path, page=page_no,
                                      span=(page_no, end), source=source))
        page_no = end
    return tuple(labels), tuple(renumber)


def usable(box) -> bool:
    """제품 `refine` 과 같다 — 쪽 기하가 모두 쓸 수 있을 때만 추정한다."""
    return all(frame.usable for frame in box.values()) if box else False


def gaps_of(units, tail_at: int):
    """틈 열 — `q170_margin.gaps_of` 와 같다 (첫 · 끝 단위 · 높이 · 구역 ·
    연 것 · 닫은 것 · 한 쪽 구간인가 · 행 · 통째 표 · 단위 수)."""
    last_cache = max((at for at, unit in enumerate(units)
                      if unit.cache or unit.cached_head), default=-1)
    out = []
    current = None
    for at, unit in enumerate(units):
        if unit.cache or unit.decl:
            current = None
            continue
        if unit.head or current is None or at == tail_at:
            region = ("다" if at >= tail_at else
                      "나" if at >= last_cache else "가")
            start = ("캐시" if unit.cached_head else
                     "선언" if unit.head else
                     "문서 처음" if at == 0 else
                     "꼬리 시작" if at == tail_at else "단위 안 경계")
            current = dict(first=at, last=at, height=Fraction(0),
                           region=region, start=start)
            out.append(current)
        current["last"] = at
        current["height"] += Fraction(unit.height, unit.limit)
    for gap in out:
        nxt = gap["last"] + 1
        if nxt >= len(units):
            close = "문서 끝"
        elif units[nxt].head:
            close = "캐시" if units[nxt].cached_head else "선언"
        elif units[nxt].cache or units[nxt].decl:
            close = "단위 안 경계"
        else:
            close = "꼬리 시작"
        gap["close"] = close
        gap["close_decl"] = (close == "캐시" and units[nxt].decl_head)
        gap["one"] = gap["start"] == "캐시" and close == "캐시"
        members = units[gap["first"]:gap["last"] + 1]
        gap["rows"] = sum(1 for unit in members if unit.row is not None)
        gap["tables"] = sum(1 for unit in members
                            if unit.table and unit.row is None)
        gap["units"] = len(members)
    return out


def boundary_seq(doc, head, body, units):
    """P₀ 경계 열 — (단위 차례, 단위 머리인가, 캐시가 실렸나) 를 문서 차례로."""
    first_unit = {}
    split = set()
    for at, unit in enumerate(units):
        first_unit.setdefault(unit.block, at)
        if unit.row is not None:
            split.add(unit.block)
    seq = []
    for index in range(len(doc.body)):
        base = first_unit[index]
        if head[index]:
            seq.append((base, True, any(e.source == "cached"
                                        for e in head[index])))
        for entry in body[index]:
            if index in split:
                seq.append((base + entry.row, entry.source == "cached"
                            and entry.first, entry.source == "cached"))
            else:
                seq.append((base, False, entry.source == "cached"))
    return seq


def cache_pairs(seq):
    """경계 열의 캐시–캐시 이웃 쌍 — (잴 수 있는 것, 단위 안 끝, 같은 단위)."""
    clean = partial = same = 0
    for one, two in zip(seq, seq[1:]):
        if not (one[2] and two[2]):
            continue
        if not (one[1] and two[1]):
            partial += 1
        elif one[0] == two[0]:
            same += 1
        else:
            clean += 1
    return clean, partial, same


def kind_of_gap(gap) -> str:
    """구간의 내용 갈래 — 표 행만 · 통째 표만 · 표 없음 · 섞임 (Q-170 §4)."""
    if gap["rows"] == gap["units"]:
        return "표 행만"
    if gap["tables"] == gap["units"]:
        return "통째 표만"
    if not gap["rows"] and not gap["tables"]:
        return "표 없음"
    return "섞임"


KINDS = ("표 행만", "통째 표만", "표 없음", "섞임")


# ── 통계 ─────────────────────────────────────────────────────────────────


def median(values):
    ordered = sorted(values)
    size = len(ordered)
    mid = size // 2
    if size % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def quantile(ordered, share: Fraction):
    """선형 보간 사분위 — 가장 작은 값이 0 · 가장 큰 값이 1 인 자리."""
    spot = (len(ordered) - 1) * share
    low = math.floor(spot)
    if low + 1 >= len(ordered):
        return ordered[low]
    return ordered[low] + (spot - low) * (ordered[low + 1] - ordered[low])


def five(values) -> str:
    """최소 · 사분위 1 · 중위 · 사분위 3 · 최대."""
    if not values:
        return "값 없음"
    ordered = sorted(values)
    return "최소 %.3f · 사분위1 %.3f · 중위 %.3f · 사분위3 %.3f · 최대 %.3f" % (
        float(ordered[0]), float(quantile(ordered, Fraction(1, 4))),
        float(median(ordered)), float(quantile(ordered, Fraction(3, 4))),
        float(ordered[-1]))


def spread(values, steps=SPREAD) -> str:
    return " · ".join("%s %d" % (label, sum(1 for v in values
                                             if low < v <= high))
                      for label, low, high in steps)


# ── 이 도구의 추정기 — 바로잡기 갈래를 켤 수 있는 `heights` 의 세 함수 ────
#
# `text_width` · `para_height` · `table_height` 를 제품과 **같은 셈**으로 다시
# 쓰고 갈래마다 한 갈래(`if "ㄱ" in self.fixes` 꼴)만 더했다. 갈래를 하나도 켜지
# 않으면 제품과 같다 — 자체 점검 ⑧ 이 블록마다 본다. 나머지(실효 서식 · 줄
# 높이 · 글자 크기 · 칸 여백 · 블록 합)는 제품 함수를 그대로 부른다.


class _Active:
    """지금 끼운 추정기 — 없으면 `None` (제품 그대로)."""

    estimator = None


ACTIVE = _Active()


def widest(para, scale, skip) -> float:
    """문단에서 가장 넓은 글자의 폭 (twip) — 같은 추정기의 글자 폭 (갈래 ㅇ).

    `skip` 은 세지 않는 런의 `id` 묶음이다(갈래 ㅁ 이 켜졌을 때의 숨김 런).
    """
    best = 0.0
    for item in heights._runs(para.inlines):
        if id(item) in skip:
            continue
        single = heights._size(para, scale, item) / 2 * heights.PT
        for ch in item.text:
            if ch == "\t":
                continue
            best = max(best, single * heights.em_ratio(ch, scale.ambiguous))
    return best


def _pct(text: str) -> Optional[Fraction]:
    """`pct` 폭 값 → 비. `w:w` 는 50분의 1 퍼센트(5000 = 100%)이고 `50%` 꼴의
    글도 받는다 (ST_TblWidth · ST_MeasurementOrPercent)."""
    text = (text or "").strip()
    try:
        if text.endswith("%"):
            return Fraction(text[:-1]) / 100
        return Fraction(int(text), 5000)
    except (ValueError, ZeroDivisionError):
        return None


def table_width(table, box) -> int:
    """표 폭 — `w:tblW` 가 `dxa` 면 그 값 · `pct` 면 단 폭의 그 몫 · 그 밖은
    단 폭 (갈래 ㄱ)."""
    prop = table.props.get("tblPr/tblW")
    if prop is not None:
        kind = prop.get("type") or "dxa"
        if kind == "dxa":
            got = heights._number(prop, "w")
            if got and got > 0:
                return got
        elif kind == "pct":
            share = _pct(prop.get("w"))
            if share and share > 0:
                return max(int(box.width * share), 1)
    return box.width


def cell_width(table, cell, start: int, end: int, box, count: int,
               fixes) -> tuple:
    """칸 폭과 그 출처 — (폭, 출처). 출처는 `gridCol` · `단 폭` · `단 폭/칸 수`
    · `tcW dxa` · `tcW pct` 다. 갈래 ㄱ 이 꺼져 있으면 제품과 같다."""
    grid = [length.value for length in table.grid]
    if "ㄱ" in fixes:
        prop = cell.props.get("tcPr/tcW")
        if prop is not None:
            kind = prop.get("type") or "dxa"
            if kind == "dxa":
                got = heights._number(prop, "w")
                if got and got > 0:
                    return got, "tcW dxa"
            elif kind == "pct":
                share = _pct(prop.get("w"))
                if share and share > 0:
                    return (max(int(table_width(table, box) * share), 1),
                            "tcW pct")
    if grid:
        wide = sum(grid[start:end])
        return (wide, "gridCol") if wide else (box.width, "단 폭")
    return max(box.width // max(count, 1), 1), "단 폭/칸 수"


class Estimator:
    """갈래 묶음 `fixes` 를 켠 추정기. `installed` 가 `heights` 에 끼운다.

    `flags` 는 갈래 ㅁ · ㅈ 의 재료다(`flags_of`) — 한 문서를 셀 동안만 쓰는
    조회표이고 순회하지 않는다.
    """

    def __init__(self, fixes, flags=None):
        self.fixes = frozenset(fixes)
        self.flags = flags or Flags()
        self.skip = (self.flags.hidden_runs if "ㅁ" in self.fixes
                     else frozenset())

    def text_width(self, para, scale) -> float:
        """제품 `text_width` — 갈래 ㅁ 이면 숨김 런을 뺀다."""
        total = 0.0
        for item in heights._runs(para.inlines):
            if id(item) in self.skip:
                continue
            single = heights._size(para, scale, item) / 2 * heights.PT
            for ch in item.text:
                if ch == "\t":
                    continue
                total += single * heights.em_ratio(ch, scale.ambiguous)
        return total

    def pictures(self, para, room: int) -> int:
        """제품 `picture_height` — 갈래 ㄷ 이면 쓸 폭보다 넓은 그림을 줄인다."""
        total = 0
        for item in para.inlines:
            if not isinstance(item, (ir0.Drawing, ir0.Chart)):
                continue
            if item.anchored:
                continue
            high = item.height.value // heights.EMU
            wide = item.width.value // heights.EMU
            if "ㄷ" in self.fixes and wide > room > 0:
                high = high * room // wide
            total += high
        return total

    def para_height(self, para, box, scale, decl, table=None) -> int:
        """제품 `para_height` — 갈래 ㅁ · ㅇ · ㅈ · ㅊ · ㄷ 의 갈래를 더했다."""
        if "ㅊ" in self.fixes and para.origin == "textbox":
            return 0
        if "ㅁ" in self.fixes and id(para) in self.flags.hidden_paras:
            return 0
        form = heights.effective(para, table, decl)
        room = max(box.width - heights._indent(form), 1)
        if "ㅇ" in self.fixes:
            room = max(room, widest(para, scale, self.skip))
        lines = max(1, math.ceil(self.text_width(para, scale) / room))
        before = max(form.before or 0, 0)
        after = max(form.after or 0, 0)
        if "ㅈ" in self.fixes:
            cut_before, cut_after = self.flags.cuts.get(id(para),
                                                        (False, False))
            before = 0 if cut_before else before
            after = 0 if cut_after else after
        gap = before + after
        return (lines * heights.line_height(form, heights._size(para, scale))
                + gap + self.pictures(para, int(room)))

    def nested(self, table, inner):
        """갈래 ㄹ — 칸 안 표의 격자 합이 칸의 쓸 폭보다 넓으면 줄인 표."""
        total = sum(length.value for length in table.grid)
        if "ㄹ" not in self.fixes or total <= inner.width or total <= 0:
            return table
        grid = tuple(dataclasses.replace(
            length, value=length.value * inner.width // total)
            for length in table.grid)
        return dataclasses.replace(table, grid=grid)

    def cell_content(self, table, cell, inner, scale, decl) -> int:
        """칸 내용 높이 — 제품 `block_height` 와 같은 합. 안쪽 표만 갈래 ㄹ."""
        total = 0
        for block in cell.blocks:
            if isinstance(block, ir0.Table):
                total += heights.table_height(self.nested(block, inner),
                                              inner, scale, decl)
            else:
                total += heights.block_height([block], inner, scale, decl,
                                              table)
        return total

    def rows_of(self, table, box, scale, decl) -> List[int]:
        """행마다의 높이 — 제품 `table_height` 의 행 셈. 갈래 ㄱ · ㄴ · ㅂ.

        갈래 ㄴ 이면 `restart` 칸의 내용 높이를 그 행에 싣지 않고, 그 격자
        자리에서 `continue` 가 이어지는 동안의 행들을 한 병합으로 본다. 병합이
        덮는 행 높이의 합이 내용 높이보다 작으면 모자란 만큼을 병합의 마지막
        행에 더한다(그 행이 `exact` 면 더하지 않는다 — 넘치는 내용은 잘린다).
        병합 안의 `continue` 칸은 따로 세지 않는다. 앞에 연 병합이 없는
        `continue` 칸은 보통 칸으로 센다.
        """
        if "ㅊ" in self.fixes and table.origin == "textbox":
            return [0] * len(table.rows)
        out = []
        groups = []               # (덮는 마지막 행, 연 행, 격자 시작, 높이)
        opened = {}               # 격자 시작 → (연 행, 높이, 마지막 행)
        for r, (row, places) in enumerate(zip(table.rows,
                                              wgrid.spans(table))):
            prop = row.props.get("trPr/trHeight")
            told = max(heights._int(prop, "val", 0), 0)
            exact = bool(told) and heights._attr(prop, "hRule") == "exact"
            if "ㅂ" in self.fixes and not exact:
                told = 0
            tallest = 0
            kept = set()
            for start, end, cell in places:
                merge = cell.v_merge if "ㄴ" in self.fixes else ""
                if merge == "continue" and start in opened:
                    first, high, _ = opened[start]
                    opened[start] = (first, high, r)
                    kept.add(start)
                    continue
                if exact and merge != "restart":
                    continue
                wide, _ = cell_width(table, cell, start, end, box,
                                     len(row.cells), self.fixes)
                mar = heights.cell_margins(table, cell, decl)
                inner = dataclasses.replace(
                    box, width=max(wide - mar["left"] - mar["right"], 1))
                high = (self.cell_content(table, cell, inner, scale, decl)
                        + mar["top"] + mar["bottom"])
                if merge == "restart":
                    if start in opened:
                        first, was, last = opened.pop(start)
                        groups.append((last, first, start, was))
                    opened[start] = (r, high, r)
                    kept.add(start)
                    continue
                tallest = max(tallest, high)
            for start in sorted(opened):
                if start not in kept:
                    first, high, last = opened.pop(start)
                    groups.append((last, first, start, high))
            out.append(told if exact else max(told, tallest))
        groups.extend((last, first, start, high)
                      for start, (first, high, last) in sorted(opened.items()))
        for last, first, start, high in sorted(groups):
            short = high - sum(out[first:last + 1])
            rule = table.rows[last].props.get("trPr/trHeight")
            fixed = (heights._int(rule, "val", 0) > 0
                     and heights._attr(rule, "hRule") == "exact")
            if short > 0 and not fixed:
                out[last] += short
        return out

    def table_height(self, table, box, scale, decl) -> int:
        return sum(self.rows_of(table, box, scale, decl))


@contextlib.contextmanager
def installed(fixes, flags=None):
    """`fixes` 를 켠 추정기를 `heights` 에 끼웠다가 되돌린다."""
    estimator = Estimator(fixes, flags)
    saved = {name: getattr(heights, name)
             for name in ("text_width", "para_height", "table_height")}
    heights.text_width = estimator.text_width
    heights.para_height = estimator.para_height
    heights.table_height = estimator.table_height
    ACTIVE.estimator = estimator
    try:
        yield estimator
    finally:
        for name, function in saved.items():
            setattr(heights, name, function)
        ACTIVE.estimator = None


# ── 출력 ─────────────────────────────────────────────────────────────────


def top_page(markdown: str) -> int:
    """출력 표지(두 꼴)가 보인 가장 큰 쪽 — 표지가 없으면 1."""
    marks, _ = Q.markers(markdown)
    return max((last for _, last, _ in marks), default=1)


def emitted(doc, labels, labels1, read) -> str:
    """바꾼 쪽 라벨로 M · E 를 다시 돌린 출력."""
    result = materialize.apply(labels.refined, labels.tables,
                               dla_walk.tables(doc), pages=labels1)
    return emit.render(doc, labels, result, prefix="media",
                       read=read).markdown


def _shape(line: str) -> str:
    """줄의 꼴 — 원문 글자를 찍지 않으려고 꼴만 적는다."""
    text = line.lstrip()
    if re.match(r"([-*+]|\d+[.)])\s", text):
        return "목록"
    if text.startswith("|"):
        return "표"
    if text.startswith(">"):
        return "인용"
    if text.startswith("#"):
        return "제목"
    return "그 밖"


def off_marker(before: str, after: str):
    """표지 줄을 뺀 두 출력의 차이 — (갈래, {줄 꼴: 바뀐 줄 수}).

    `q170_margin.off_marker` 와 같다 — 표지 줄(두 꼴)을 빼고, 이어진 빈 줄을
    하나로 접고, 앞뒤 빈 줄을 뗀 뒤 견준다. 갈래는 `같음` · `빈 줄` · `줄` 이다.
    """
    def keep(text):
        out = []
        for line in text.split("\n"):
            if SINGLE.match(line) or RANGE.match(line):
                continue
            if not line.strip() and (not out or not out[-1].strip()):
                continue
            out.append(line)
        while out and not out[-1].strip():
            out.pop()
        return out
    one, two = keep(before), keep(after)
    if one == two:
        return "같음", {}
    if [x for x in one if x.strip()] == [x for x in two if x.strip()]:
        return "빈 줄", {}
    shapes = collections.Counter()
    matcher = difflib.SequenceMatcher(None, one, two, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        for line in one[i1:i2] + two[j1:j2]:
            if line.strip():
                shapes[_shape(line)] += 1
    return "줄", dict(shapes)


def check(ok: bool, name: str, path: str) -> None:
    if not ok:
        raise Mismatch("%s — %s" % (name, Q.short(path)))


# ── 한 문서 ──────────────────────────────────────────────────────────────


@dataclasses.dataclass
class Doc:
    """한 문서의 재료 — 원문 글자를 담지 않는 셈만 쓴다."""

    path: str
    doc: object
    labels: object
    markdown: str
    read: object
    head: dict
    body: dict
    scale: object
    box: dict
    decl: object
    ok: bool
    tail_at: int
    units: list
    gaps: list
    flags: object
    first_of: dict = dataclasses.field(default_factory=dict)
    memo: dict = dataclasses.field(default_factory=dict)


def prepare(path: str) -> Doc:
    """제품 사슬을 한 번 돌리고 자체 점검 ① ~ ⑥ · ⑧ 을 본다."""
    doc = parse.parse(path)

    def read(target, src=path):
        return parse.part(src, target)

    labels, markdown = Q.chain(doc, read)
    check(convert(path)[0] == markdown, "① convert", path)
    head, body = signals(doc)
    check((plain(head), plain(body)) == pages._signals(doc), "② 신호", path)
    scale = heights.Scale(stat=labels.stats, default_size=doc.default_size)
    tall = heights.heights(doc, scale)
    box = heights.frames(doc)
    decl = heights.declarations(doc)
    ok = usable(box)
    bounds0 = labels.bounds0
    tail = pages._tail_start(bounds0)
    flat = units_of(doc, head, body, tall, box, scale, decl, rows=False)
    flat_at = next((at for at, unit in enumerate(flat) if unit.block >= tail),
                   len(flat))
    now = (labels.pages1, labels.bounds1)
    check(assemble(doc, bounds0, body, flat,
                   fill(flat, flat_at) if ok else []) == now, "③ P₁", path)
    units = units_of(doc, head, body, tall, box, scale, decl, rows=True)
    tail_at = next((at for at, unit in enumerate(units)
                    if unit.block >= tail), len(units))
    check(assemble(doc, bounds0, body, units,
                   fill(units, tail_at) if ok else []) == now,
          "⑤ 넣지 않은 값", path)
    gaps = gaps_of(units, tail_at)
    seq = boundary_seq(doc, head, body, units)
    clean, _, _ = cache_pairs(seq)
    check(clean == sum(1 for gap in gaps if gap["one"]), "⑥ 한 쪽 구간", path)
    keys = [one[0] for one in seq]
    for gap in gaps:
        # 앞뒤가 캐시인 틈 — 틈 바로 앞 P₀ 경계와 바로 뒤 P₀ 경계가 모두 캐시
        # 경계다 (`q170_margin.study` 와 같은 셈)
        before = bisect.bisect_right(keys, gap["first"]) - 1
        after = bisect.bisect_right(keys, gap["last"])
        gap["caches"] = (before >= 0 and seq[before][2]
                         and after < len(seq) and seq[after][2])
    with installed(()):
        check(heights.heights(doc, scale) == tall, "⑧ 끼운 추정기", path)
        check(units_of(doc, head, body, tall, box, scale, decl, rows=True)
              == units, "⑧ 끼운 추정기의 행", path)
        check(pages.refine(doc, bounds0, scale)
              == (labels.pages1, labels.bounds1, labels.verdict),
              "⑧ 끼운 추정기의 refine", path)
    first_of = {}
    for at, unit in enumerate(units):
        first_of.setdefault(unit.block, at)
    return Doc(path, doc, labels, markdown, read, head, body, scale, box,
               decl, ok, tail_at, units, gaps, flags_of(doc, path),
               first_of)


def units_with(item: Doc, fixes):
    """갈래 묶음 `fixes` 를 켠 추정기의 단위 열 — 자리는 그대로(⑩)."""
    with installed(fixes, item.flags):
        tall = heights.heights(item.doc, item.scale)
        units = units_of(item.doc, item.head, item.body, tall, item.box,
                         item.scale, item.decl, rows=True)
    check([unit.place() for unit in units]
          == [unit.place() for unit in item.units], "⑩ 단위 자리",
          item.path)
    return units


def ratio(units, gap) -> Fraction:
    """구간 하나의 r — 단위 높이 ÷ 쪽 높이의 합."""
    return sum((Fraction(unit.height, unit.limit)
                for unit in units[gap["first"]:gap["last"] + 1]), Fraction(0))


# ── 스타일 선언을 원문에서 — 갈래 ㅁ · ㅈ 의 재료 ─────────────────────────
#
# IR₀ 의 스타일 합성(`StyleRef`)에는 숨김(`w:vanish`)과 문맥 간격
# (`w:contextualSpacing`)이 없다. 그래서 원문 `word/styles.xml` 을 따로 읽는다
# (제품의 `parse.part` 로 바이트만 꺼낸다 — 판정을 빌리지 않는다). 사슬은
# `w:basedOn` 이고 가장 가까운 선언이 이긴다. 숨김은 토글 속성이지만(ECMA-376
# §17.7.3) 여기서는 가장 가까운 선언 하나로 읽는다 — 단순화이고 머리말에 적는다.

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


@dataclasses.dataclass(frozen=True)
class Sheet:
    """원문 스타일 선언 — 문단 스타일 (문맥 간격 · 숨김) · 글자 스타일 숨김."""

    para_context: Dict[str, Optional[bool]] = dataclasses.field(
        default_factory=dict)
    para_hidden: Dict[str, Optional[bool]] = dataclasses.field(
        default_factory=dict)
    char_hidden: Dict[str, Optional[bool]] = dataclasses.field(
        default_factory=dict)
    default: str = ""                 # 기본 문단 스타일 id
    hidden: Optional[bool] = None     # 문서 기본값 `w:rPrDefault` 의 숨김


def _flag(node, path: str) -> Optional[bool]:
    """켜고 끄는 원소 하나 — 없으면 None."""
    found = node.find(path)
    if found is None:
        return None
    return found.get(W_NS + "val", "") not in OFF


def _chain(own, based) -> Dict[str, Optional[bool]]:
    """`basedOn` 사슬에서 가장 가까운 선언."""
    out = {}
    for ident in own:
        seen, step, got = set(), ident, None
        while step in own and step not in seen and len(seen) < 16:
            seen.add(step)
            if own[step] is not None:
                got = own[step]
                break
            step = based.get(step, "")
        out[ident] = got
    return out


def sheet_of(path: str) -> Sheet:
    """원문 `word/styles.xml` 의 선언 — 읽을 수 없으면 빈 것."""
    import xml.etree.ElementTree as ET
    data = parse.part(path, "word/styles.xml")
    if not data:
        return Sheet()
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return Sheet()
    context, para_hidden, char_hidden = {}, {}, {}
    para_based, char_based = {}, {}
    default = ""
    for node in root.findall(W_NS + "style"):
        kind = node.get(W_NS + "type")
        ident = node.get(W_NS + "styleId") or ""
        parent = node.find(W_NS + "basedOn")
        parent = parent.get(W_NS + "val") if parent is not None else ""
        if kind == "paragraph":
            if node.get(W_NS + "default") in ("1", "true", "on") \
                    and not default:
                default = ident
            para_based[ident] = parent
            context[ident] = _flag(node, W_NS + "pPr/" + W_NS
                                   + "contextualSpacing")
            para_hidden[ident] = _flag(node, W_NS + "rPr/" + W_NS + "vanish")
        elif kind == "character":
            char_based[ident] = parent
            char_hidden[ident] = _flag(node, W_NS + "rPr/" + W_NS + "vanish")
    hidden = None
    deflt = root.find(W_NS + "docDefaults/" + W_NS + "rPrDefault/" + W_NS
                      + "rPr")
    if deflt is not None:
        hidden = _flag(deflt, W_NS + "vanish")
    return Sheet(_chain(context, para_based), _chain(para_hidden, para_based),
                 _chain(char_hidden, char_based), default, hidden)


@dataclasses.dataclass
class Flags:
    """한 문서의 조회표 — 문단 · 런 객체의 `id` 로 찾는다(순회하지 않는다)."""

    cuts: Dict[int, tuple] = dataclasses.field(default_factory=dict)
    hidden_runs: set = dataclasses.field(default_factory=set)
    hidden_paras: set = dataclasses.field(default_factory=set)


def _paragraph_lists(blocks):
    """그릇마다의 블록 열 — 본문과 칸마다. 블록 `Sdt` 는 그 자리에 편다."""
    def flat(items):
        for block in items:
            if isinstance(block, ir0.Sdt):
                yield from flat(block.blocks)
            else:
                yield block
    seq = list(flat(blocks))
    yield seq
    for block in seq:
        if isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    yield from _paragraph_lists(cell.blocks)


def flags_of(doc, path: str) -> Flags:
    """갈래 ㅁ · ㅈ 의 조회표.

    ㅈ (ECMA-376 §17.3.1.9) — 문단에 문맥 간격이 켜져 있으면(문단 직접
    `w:pPr/w:contextualSpacing` 이 이기고 없으면 문단 스타일 사슬), 같은 그릇의
    바로 앞 문단이 같은 문단 스타일일 때 그 문단의 앞 간격을, 바로 뒤 문단이
    같은 스타일일 때 뒤 간격을 쓰지 않는다. 사이에 표가 있으면 이웃이 아니다.

    ㅁ (ECMA-376 §17.3.2.41) — 런의 숨김은 런 직접 `w:rPr/w:vanish` > 글자
    스타일(`w:rStyle`) 사슬 > 문단 스타일 사슬의 `w:rPr` > 문서 기본값 가운데
    가장 가까운 선언이다. 문단표의 숨김(`w:pPr/w:rPr/w:vanish` > 문단 스타일
    사슬 > 문서 기본값)이 켜지고 글자를 가진 런이 모두 숨김이며 인라인 그림 ·
    차트가 없으면 그 문단은 통째로 보이지 않는다.
    """
    sheet = sheet_of(path)
    out = Flags()

    def key(para):
        ident = para.style.ident
        known = ident in sheet.para_context
        return sheet.default if (para.style.default or not known) else ident

    def chosen(*values):
        return next((value for value in values if value is not None), False)

    def direct(prop):
        return None if prop is None else prop.val not in OFF

    for seq in _paragraph_lists(doc.body):
        for at, block in enumerate(seq):
            if not isinstance(block, ir0.Paragraph):
                continue
            mine = key(block)
            style_hidden = sheet.para_hidden.get(mine)
            for run in heights._runs(block.inlines):
                if chosen(direct(run.props.get("rPr/vanish")),
                          sheet.char_hidden.get(run.style.ident),
                          style_hidden, sheet.hidden):
                    out.hidden_runs.add(id(run))
            mark = chosen(direct(block.props.get("pPr/rPr/vanish")),
                          style_hidden, sheet.hidden)
            if (mark and all(id(run) in out.hidden_runs
                             for run in heights._runs(block.inlines)
                             if run.text.strip())
                    and not any(isinstance(item, (ir0.Drawing, ir0.Chart))
                                and not item.anchored
                                for item in block.inlines)):
                out.hidden_paras.add(id(block))
            context = chosen(direct(block.props.get(
                "pPr/contextualSpacing")), sheet.para_context.get(mine))
            if not context:
                continue
            before = seq[at - 1] if at else None
            after = seq[at + 1] if at + 1 < len(seq) else None
            cut = (isinstance(before, ir0.Paragraph) and key(before) == mine,
                   isinstance(after, ir0.Paragraph) and key(after) == mine)
            if any(cut):
                out.cuts[id(block)] = cut
    return out


# ── 고쳐 보기 (카드 잴 것 2) ─────────────────────────────────────────────


PARTS = ("글자 줄", "빈 문단", "간격", "그림", "표", "그 밖")
EAW = (("W · F", ("W", "F")), ("A", ("A",)), ("Na · N · H", ("Na", "N", "H")))


def composition(item: Doc, gap) -> dict:
    """남은 틈의 추정 높이 구성 (twip) — 최상위 문단은 글자 줄 · 빈 문단 · 간격 ·
    그림으로, 표와 행은 `표`, 블록 `Sdt` 는 `그 밖` 으로 — 와 글자 폭의 UAX #11
    갈래별 몫. 원문 글자를 담지 않는다."""
    out = collections.Counter()
    for at in range(gap["first"], gap["last"] + 1):
        unit = item.units[at]
        block = item.doc.body[unit.block]
        if isinstance(block, ir0.Table):
            out["표"] += unit.height
            continue
        if not isinstance(block, ir0.Paragraph):
            out["그 밖"] += unit.height
            continue
        frame = item.box.get(unit.block, heights.Frame(height=1, width=1))
        got = para_parts(block, frame, item.scale, item.decl, None)
        text = got["height"] - got["gap"] - got["pictures"]
        out["글자 줄" if got["glyphs"] else "빈 문단"] += text
        out["간격"] += got["gap"]
        out["그림"] += got["pictures"]
        for run in heights._runs(block.inlines):
            single = heights._size(block, item.scale, run) / 2 * heights.PT
            for ch in run.text:
                if ch == "\t":
                    continue
                grade = unicodedata.east_asian_width(ch)
                name = next(label for label, grades in EAW
                            if grade in grades)
                out["폭 " + name] += single * heights.em_ratio(
                    ch, item.scale.ambiguous)
    return dict(out)



def block_units(item: Doc, index: int, fixes) -> Dict[int, int]:
    """블록 하나의 단위 높이 — {단위 차례: 높이}. `units_with` 와 같은 셈을 그
    블록에만 한다(자체 점검 ⑪ 이 둘을 견준다). 문서 안에서 (블록, 묶음)마다
    한 번만 잰다 — `item.memo`."""
    key = (index, tuple(fixes))
    if key in item.memo:
        return item.memo[key]
    out = {}
    base = item.first_of[index]
    block = item.doc.body[index]
    frame = item.box.get(index, heights.Frame(height=1, width=1))
    with installed(fixes, item.flags):
        if item.units[base].row is None:
            tall = heights.block_height([block], frame, item.scale, item.decl)
            out[base] = -(-tall // frame.columns)
        else:
            total = done = 0
            for r, high in enumerate(row_heights(block, frame, item.scale,
                                                 item.decl)):
                total += high
                upto = -(-total // frame.columns)
                out[base + r] = upto - done
                done = upto
    item.memo[key] = out
    return out


def part_ratio(item: Doc, gap, fixes) -> Fraction:
    """갈래 묶음 `fixes` 를 켠 추정기로 잰 구간의 r — 구간이 걸친 블록만 잰다."""
    got = {}
    for index in sorted({item.units[at].block
                         for at in range(gap["first"], gap["last"] + 1)}):
        got.update(block_units(item, index, fixes))
    return sum((Fraction(got[at], item.units[at].limit)
                for at in range(gap["first"], gap["last"] + 1)),
               Fraction(0))


def probe(item: Doc, gap):
    """r > 1 인 구간 하나의 고쳐 보기 — (갈래마다 r, 처음 r ≤ 1 이 되는 가장
    작은 묶음 또는 None).

    묶음은 **혼자서 r 을 줄인 갈래** 사이에서만 찾는다 — 혼자서 r 을 줄이지
    못한 갈래는 그 구간의 넘는 몫을 설명하지 않는다. 같은 크기의 묶음은 갈래
    차례(`FIXES`)로 본다.
    """
    single = {fix: part_ratio(item, gap, (fix,)) for fix in FIXES}
    helpful = [fix for fix in FIXES if single[fix] < gap["height"]]
    for size in range(1, len(helpful) + 1):
        for combo in itertools.combinations(helpful, size):
            got = (single[combo[0]] if size == 1
                   else part_ratio(item, gap, combo))
            if got <= 1:
                return single, combo
    return single, None


# ── 고칠 안을 추정기 전체에 (카드 잴 것 3 · 4) ────────────────────────────


def output_of(item: Doc, labels1) -> dict:
    """쪽 라벨 `labels1` 로 낸 출력의 쪽 수와 표지 밖 차이."""
    if labels1 == item.labels.pages1:
        text = item.markdown
    else:
        text = emitted(item.doc, item.labels, labels1, item.read)
    return dict(pages=top_page(text),
                ends=max((mark.span[1] for mark in labels1), default=1),
                changed=text != item.markdown,
                outside=(("같음", {}) if text == item.markdown
                         else off_marker(item.markdown, text)))


def corrected(item: Doc, fixes) -> dict:
    """갈래 묶음을 켠 추정기의 제품 P₁ — 쪽 수 · 출력 · 오라클 셈의 재료.

    제품 `refine` 을 그 추정기로 부르고, 이 도구가 같은 추정기의 단위로 꼬리만
    채워 끼운 값과 견준다 (자체 점검 ⑨).
    """
    units = units_with(item, fixes)
    with installed(fixes, item.flags):
        pages1, bounds1, told = pages.refine(item.doc, item.labels.bounds0,
                                             item.scale)
    mine = assemble(item.doc, item.labels.bounds0, item.body, units,
                    fill(units, item.tail_at) if item.ok else [])
    check(mine == (pages1, bounds1), "⑨ 갈래를 켠 refine", item.path)
    got = output_of(item, pages1)
    got.update(units=units, provenance=told.provenance, pages1=pages1)
    return got


def rule_extra(item: Doc, units, kind: str):
    """여유 규칙 하나가 구역 (가) · (나) 의 틈에 넣는 추정 경계 — 꼬리 채우기를
    더한 열. R 은 같은 추정기의 한 쪽 구간 r 에서 끌어낸다(`q170_margin`)."""
    gaps = item.gaps
    ratios = [ratio(units, gap) for gap in gaps if gap["one"]]
    tail_fill = fill(units, item.tail_at) if item.ok else []
    if not item.ok or not ratios:
        return tail_fill, 0
    told = max(ratios) if kind == "max" else median(ratios)
    if told <= 0:
        return tail_fill, 0
    out = []
    for gap in gaps:
        if gap["region"] not in ("가", "나"):
            continue
        height = ratio(units, gap)
        count = rule_count(kind, height, told)
        if count:
            out.extend(place(units, dict(gap, height=height), count))
    return out + tail_fill, len(out)


def rule_pages(item: Doc, units, provenance: str, rule: str) -> dict:
    """여유 규칙 하나를 넣은 출력의 쪽 수 (Q-170 의 (가) · (나) · (다))."""
    kind, only_low = RULES[rule]
    if only_low and provenance != "cached_low":
        extra, added = (fill(units, item.tail_at) if item.ok else []), 0
    else:
        extra, added = rule_extra(item, units, kind)
    labels1 = assemble(item.doc, item.labels.bounds0, item.body, units,
                       extra)[0]
    got = output_of(item, labels1)
    got["added"] = added
    return got


# ── 한 블록을 끝까지 풀기 (카드 잴 것 2 의 첫 일) ─────────────────────────


def indent_source(para, table, decl) -> str:
    """실효 들여쓰기(왼쪽)를 낸 층 — 제품 `effective` 의 층 차례를 그대로 걷는다."""
    style = [("문단 스타일", para.style.format)]
    tables = [("표 스타일", heights._layer(one.props))
              for one in heights._table_chain(table, decl)]
    middle = (tables + style if table is not None and para.style.default
              else style + tables)
    spaced = ([("문단 직접", heights._layer(para.props))] + middle
              + [("문서 기본값", decl.defaults)])
    number = heights._numbered(para, decl)
    layers = spaced[:1] + ([("번호 수준", number)] if number is not None
                           else []) + spaced[1:]
    return next((name for name, one in layers if one.left is not None),
                "없음")


def para_parts(para, box, scale, decl, table, hidden=frozenset()) -> dict:
    """문단 하나의 높이 재료 — 글자를 담지 않는다."""
    form = heights.effective(para, table, decl)
    indent = heights._indent(form)
    room = max(box.width - indent, 1)
    width = heights.text_width(para, scale)
    glyphs = sum(1 for run in heights._runs(para.inlines)
                 for ch in run.text if ch != "\t")
    lines = max(1, math.ceil(width / room))
    line = heights.line_height(form, heights._size(para, scale))
    return dict(height=heights.para_height(para, box, scale, decl, table),
                indent=indent, source=indent_source(para, table, decl),
                box=box.width, room=room, width=width, glyphs=glyphs,
                lines=lines, line=line,
                gap=max(form.before or 0, 0) + max(form.after or 0, 0),
                pictures=heights.picture_height(para),
                hidden=sum(1 for run in heights._runs(para.inlines)
                           if id(run) in hidden and run.text.strip()))


def cell_parts(table, row, start, end, cell, box, scale, decl,
               hidden=frozenset()) -> dict:
    """칸 하나의 높이 재료 — 폭과 출처 · 여백 · 문단 · 그림 · 중첩 표."""
    wide, source = cell_width(table, cell, start, end, box, len(row.cells),
                              ())
    mar = heights.cell_margins(table, cell, decl)
    inner = dataclasses.replace(
        box, width=max(wide - mar["left"] - mar["right"], 1))
    paras = [para_parts(block, inner, scale, decl, table, hidden)
             for block in cell.blocks if isinstance(block, ir0.Paragraph)]
    nested = [block for block in cell.blocks if isinstance(block, ir0.Table)]
    tcw = cell.props.get("tcPr/tcW")
    return dict(start=start, end=end, width=wide, source=source,
                tcw=("-" if tcw is None else "%s %s" % (
                    tcw.get("type") or "dxa", tcw.get("w") or "-")),
                margins=mar, inner=inner.width,
                height=heights.block_height(cell.blocks, inner, scale, decl,
                                            table) + mar["top"]
                + mar["bottom"],
                paras=paras, nested=len(nested),
                nested_height=sum(heights.table_height(one, inner, scale,
                                                       decl)
                                  for one in nested),
                merge=cell.v_merge or "-",
                sdt=sum(1 for block in cell.blocks
                        if isinstance(block, ir0.Sdt)))


def row_parts(table, r: int, box, scale, decl, hidden=frozenset()) -> dict:
    """행 하나 — 행 높이 선언과 칸마다의 재료, 가장 높은 칸."""
    row = table.rows[r]
    places = wgrid.spans(table)[r]
    prop = row.props.get("trPr/trHeight")
    cells = [cell_parts(table, row, start, end, cell, box, scale, decl,
                        hidden) for start, end, cell in places]
    tallest = max(cells, key=lambda one: one["height"]) if cells else None
    return dict(row=r, told=("-" if prop is None else "%s %s" % (
        prop.get("val") or "-", prop.get("hRule") or "(없음)")),
        cells=cells, tallest=tallest)


# ── 기준 (`q170_margin.py` 에서 옮김) ─────────────────────────────────────


def _digest(name: str) -> str:
    with open(name, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()[:16]


def load_lo(name: str, paths):
    """LibreOffice 표 — ({경로: 쪽 수}, {경로: 표의 우리 쪽}, 줄 수, 짝 없는 줄)."""
    by_key = collections.defaultdict(list)
    for path in paths:
        by_key[os.path.basename(Q._nfc(path))[:16]].append(path)
    with open(name, encoding="utf-8") as handle:
        cells = [line.rstrip("\n").split("\t") for line in handle
                 if line.strip()]
    doc, ours, value = (cells[0].index(key) for key in ("doc", "ours",
                                                        "libreoffice"))
    out, told = {}, {}
    lost = 0
    for line in cells[1:]:
        found = by_key.get(line[doc], [])
        if len(found) > 1:
            raise SystemExit("LibreOffice 표의 %s 가 목록의 경로 %d 개와 짝이다"
                             % (line[doc], len(found)))
        if not found:
            lost += 1
            continue
        out[found[0]] = int(line[value])
        told[found[0]] = int(line[ours])
    return out, told, len(cells) - 1, lost


def load_word(name: str, paths):
    """Word 실측 표 — ({경로: 쪽 수}, {경로: 표의 우리 쪽}, 줄 수, 정수 아닌 줄,
    짝 없는 줄). `#` 줄과 첫 칸이 `묶음` 인 머리 줄은 건너뛴다."""
    known = {Q._nfc(path): path for path in paths}
    out, told = {}, {}
    total = odd = lost = 0
    with open(name, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip() or line.startswith("#"):
                continue
            cells = line.rstrip("\n").split("\t")
            if cells[0] == "묶음":
                continue
            total += 1
            path = known.get(Q._nfc(cells[1]))
            if path is None:
                lost += 1
                continue
            told[path] = int(cells[2])
            if cells[5].isdigit():
                out[path] = int(cells[5])
            else:
                odd += 1
    return out, told, total, odd, lost


def load_q170(name: str):
    """Q-170 의 문서별 표 — {문서 이름: {열 이름: 값}} (값은 글자 그대로)."""
    with open(name, encoding="utf-8") as handle:
        lines = [line.rstrip("\n").split("\t") for line in handle
                 if line.strip()]
    head = lines[0]
    return {line[0]: dict(zip(head, line)) for line in lines[1:]}


def direction(before: int, after: int, ref: int) -> str:
    """한 문서를 기준에 대해 어느 쪽으로 옮겼는가 (`q170_margin` 과 같다)."""
    was, now = abs(before - ref), abs(after - ref)
    if now < was:
        return "가까워짐"
    if now > was:
        return "멀어짐"
    return "그대로" if after == before else "거리 같음"


def tally(pairs):
    """양방향 셈 — `pairs` 는 (앞, 뒤, 기준) 열. (문서, 방향 셈, 맞음 앞, 맞음
    뒤, 깨짐, ±1 앞, ±1 뒤, 차이 합 앞, 차이 합 뒤, 줄어든 거리, 늘어난 거리)."""
    moves = collections.Counter(direction(*item) for item in pairs)
    shift = [abs(v - r) - abs(b - r) for b, v, r in pairs]
    return (len(pairs), moves,
            sum(1 for b, _, r in pairs if b == r),
            sum(1 for _, v, r in pairs if v == r),
            sum(1 for b, v, r in pairs if b == r and v != r),
            sum(1 for b, _, r in pairs if abs(b - r) <= 1),
            sum(1 for _, v, r in pairs if abs(v - r) <= 1),
            sum(abs(b - r) for b, _, r in pairs),
            sum(abs(v - r) for _, v, r in pairs),
            -sum(d for d in shift if d < 0), sum(d for d in shift if d > 0))


TALLY_HEAD = ("| 문서 | 가까워짐 | 그대로 | 거리 같음 | 멀어짐 | 맞음 앞 → 뒤 | "
              "지금 맞는데 깨짐 | ±1 안 앞 → 뒤 | 차이 절댓값 합 앞 → 뒤 | "
              "줄어든 거리 / 늘어난 거리 |")
TALLY_RULE = "|---:|---:|---:|---:|---:|---|---:|---|---|---|"


def tally_cells(pairs) -> str:
    size, moves, hit0, hit1, broke, near0, near1, sum0, sum1, less, more = (
        tally(pairs))
    return ("%d | %d | %d | %d | %d | %d → %d | %d | %d → %d | %d → %d | "
            "%d / %d" % (size, moves["가까워짐"], moves["그대로"],
                         moves["거리 같음"], moves["멀어짐"], hit0, hit1,
                         broke, near0, near1, sum0, sum1, less, more))


# ── 문서 하나의 셈 — 1차 (규모 · 원인 · 갈래 하나씩) ──────────────────────


def first_pass(item: Doc, refs) -> dict:
    """한 문서의 1차 셈. 원문 글자를 담지 않는다."""
    labels = item.labels
    p0 = max((mark.span[1] for mark in labels.pages0), default=1)
    word = refs["Word 실측"].get(item.path)
    pages_ref = refs["Pages"].get(item.path)
    ref, branch = ((word, "Word 실측") if word is not None else
                   (pages_ref, "Pages") if pages_ref is not None else
                   (None, None))
    ones = [gap for gap in item.gaps if gap["one"]]
    row = dict(path=item.path, name=Q.short(item.path),
               blocks=len(item.doc.body),
               split=len({unit.block for unit in item.units
                          if unit.row is not None}),
               base=top_page(item.markdown), p0=p0, p1=labels.verdict.pages,
               prov=labels.verdict.provenance, ref=ref, branch=branch,
               oracle=ref is not None and p0 == ref,
               multi=any(frame.columns >= 2 for frame in item.box.values()),
               geometry=item.ok,
               cached=pages._has_cache(labels.bounds0),
               ones=[dict(kind=kind_of_gap(gap), r=gap["height"],
                          first=gap["first"], last=gap["last"],
                          blocks=sorted({item.units[at].block for at in
                                         range(gap["first"],
                                               gap["last"] + 1)}))
                     for gap in ones],
               var={}, scale={})
    sides = [gap for gap in item.gaps if gap["caches"] and not gap["one"]]
    row["sides"] = [dict(kind=kind_of_gap(gap), r=gap["height"],
                         first=gap["first"], last=gap["last"],
                         start=gap["start"], close=gap["close"],
                         blocks=sorted({item.units[at].block for at in
                                        range(gap["first"],
                                              gap["last"] + 1)}))
                    for gap in sides]
    for one, gap in (list(zip(row["ones"], ones))
                     + list(zip(row["sides"], sides))):
        if gap["height"] <= 1:
            continue
        check(part_ratio(item, gap, ()) == gap["height"], "⑪ 구간만 다시 잼",
              item.path)
        single, combo = probe(item, gap)
        one["single"], one["combo"] = single, combo
        if combo is None:
            one["parts"] = composition(item, gap)
    for fix in FIXES:
        if fix in TEST_ONLY:
            got = dict(units=units_with(item, (fix,)))
        else:
            got = corrected(item, (fix,))
            row["var"][fix] = dict(
                pages=got["pages"], ends=got["ends"], changed=got["changed"],
                outside=got["outside"], provenance=got["provenance"],
                ones=[ratio(got["units"], gap) for gap in ones],
                sides=[ratio(got["units"], gap) for gap in sides])
        # 바뀐 단위 — (바뀐 몫(쪽), 블록, 행, 앞(쪽), 뒤(쪽), 꼬리인가). 쪽 기하를
        # 쓸 수 없는 문서는 쪽 높이가 1 twip 이라 쪽 수로 셀 수 없다 — 세지 않는다
        row["scale"][fix] = [
            (Fraction(new.height - old.height, old.limit), old.block, old.row,
             Fraction(old.height, old.limit), Fraction(new.height, old.limit),
             at >= item.tail_at)
            for at, (old, new) in enumerate(zip(item.units, got["units"]))
            if new.height != old.height] if item.ok else []
        for one, gap in (list(zip(row["ones"], ones))
                         + list(zip(row["sides"], sides))):
            if "single" in one:
                check(one["single"][fix] == ratio(got["units"], gap),
                      "⑪ 구간만 다시 잼 — 갈래", item.path)
    if OPTS["--detail"] and DETAIL[0] == row["name"]:
        row["detail"] = detail_of(item, DETAIL[1])
    return row


# ── 문서 하나의 셈 — 2차 (원인 갈래를 모두 켠 추정기 · 여유 규칙) ─────────


def second_pass(item: Doc, row: dict, union) -> None:
    """원인으로 선 갈래를 모두 켠 추정기(`union`)의 쪽 수와, 지금 추정기 ·
    그 추정기 위의 여유 규칙 (가) · (나) · (다) 의 쪽 수를 `row` 에 더한다."""
    ones = [gap for gap in item.gaps if gap["one"]]
    sides = [gap for gap in item.gaps if gap["caches"] and not gap["one"]]
    if union:
        got = corrected(item, union)
        units, provenance = got["units"], got["provenance"]
    else:
        got = dict(pages=row["base"], ends=row["p1"], changed=False,
                   outside=("같음", {}), provenance=row["prov"],
                   units=item.units)
        units, provenance = item.units, row["prov"]
    row["union"] = dict(pages=got["pages"], ends=got["ends"],
                        changed=got["changed"], outside=got["outside"],
                        provenance=provenance,
                        ones=[ratio(units, gap) for gap in ones],
                        sides=[ratio(units, gap) for gap in sides])
    row["rules"] = {}
    for rule in RULES:
        now = rule_pages(item, item.units, row["prov"], rule)
        fixed = rule_pages(item, units, provenance, rule)
        row["rules"][rule] = dict(now=now["pages"], now_added=now["added"],
                                  now_outside=now["outside"],
                                  now_changed=now["changed"],
                                  fixed=fixed["pages"],
                                  fixed_added=fixed["added"],
                                  fixed_outside=fixed["outside"],
                                  fixed_changed=fixed["changed"])


def _detail_target():
    """`--detail <문서>:<블록 번호>` → (문서 이름, 블록 번호) 또는 None."""
    text = OPTS["--detail"]
    if not text:
        return None
    name, _, index = text.rpartition(":")
    if not name or not index.isdigit():
        raise SystemExit(USAGE)
    return name, int(index)


DETAIL = _detail_target()


def _r(value) -> str:
    return "%.3f" % float(value)


def detail_of(item: Doc, index: int) -> List[str]:
    """한 블록을 끝까지 푼 줄들 — 원문 글자를 담지 않는다 (카드 잴 것 2)."""
    block = item.doc.body[index]
    frame = item.box.get(index, heights.Frame(height=1, width=1))
    lines = []
    if not isinstance(block, ir0.Table):
        lines.append("body[%d] 은 표가 아니다 — 풀지 않는다" % index)
        return lines
    prop = block.props.get("tblPr/tblW")
    layout = block.props.get("tblPr/tblLayout")
    units = [at for at, unit in enumerate(item.units) if unit.block == index]
    base = sum(item.units[at].height for at in units)
    lines.append(
        "표 — 행 %d · 격자 열 %d (gridCol 합 %d twip) · tblW %s · tblLayout "
        "%s · 단 폭 %d twip · 쪽 높이 %d twip · 단위 %d (%s) · 블록 높이 %d "
        "twip (%s쪽)" % (
            len(block.rows), len(block.grid),
            sum(length.value for length in block.grid),
            "-" if prop is None else "%s %s" % (prop.get("type") or "dxa",
                                                prop.get("w") or "-"),
            "-" if layout is None else (layout.get("type") or "-"),
            frame.width, frame.height, len(units),
            "행으로 가름" if item.units[units[0]].row is not None
            else "통째", base, _r(Fraction(base, frame.height))))
    changed = []
    for fix in FIXES:
        got = block_units(item, index, (fix,))
        moved = [at for at in units if got[at] != item.units[at].height]
        total = sum(got[at] for at in units)
        changed.append("%s 높이가 바뀐 단위 %d · 블록 높이 %s쪽" % (
            FIX_NAMES[fix], len(moved), _r(Fraction(total, frame.height))))
    lines.append("갈래 하나씩 켠 블록 — " + " / ".join(changed))
    lines.append("")
    touching = [gap for gap in item.gaps if gap["caches"]
                and any(item.units[at].block == index
                        for at in range(gap["first"], gap["last"] + 1))]
    lines.append("이 블록에 걸친 앞뒤가 캐시인 틈 %d — 한 쪽 구간 %d · 한쪽 끝이 "
                 "단위 안 %d · r > 1 %d"
                 % (len(touching), sum(1 for gap in touching if gap["one"]),
                    sum(1 for gap in touching if not gap["one"]),
                    sum(1 for gap in touching if gap["height"] > 1)))
    lines.append("")
    lines.append("| 틈 (단위) | 행 | 연 것 → 닫은 것 | r | 바꾼 갈래의 r | 가장 작은 묶음 |")
    lines.append("|---|---|---|---:|---|---|")
    wide = []
    for gap in touching:
        rows = [item.units[at].row for at in range(gap["first"],
                                                    gap["last"] + 1)]
        known = [r for r in rows if r is not None]
        span = ("%d–%d" % (known[0], known[-1]) if known else "-")
        if gap["height"] > 1:
            single, combo = probe(item, gap)
            moved = " · ".join("%s %s" % (FIX_NAMES[fix], _r(single[fix]))
                               for fix in FIXES
                               if single[fix] != gap["height"]) or "-"
            best = (" + ".join(FIX_NAMES[fix] for fix in combo)
                    if combo else "없음 — (ㅅ) 남음")
            wide.append(gap)
        else:
            moved, best = "-", "-"
        lines.append("| %d–%d | %s | %s → %s | %s | %s | %s |" % (
            gap["first"], gap["last"], span, gap["start"], gap["close"],
            _r(gap["height"]), moved, best))
    lines.append("")
    lines.append("r > 1 인 틈의 행 — 행마다 가장 높은 칸 · 그 칸의 폭과 출처 · "
                 "여백 · 문단 · 그림 · 중첩 표 (높이는 twip · `쓸 폭` = 안 폭 − "
                 "들여쓰기, 바닥 1)")
    lines.append("")
    lines.append("| 행 | 행 높이 (쪽) | trHeight | 가장 높은 칸 [격자] | 칸 폭 (출처 · "
                 "tcW) | 여백 좌/우/위/아래 | 안 폭 | 칸 높이 | 문단 수 | 가장 높은 "
                 "문단: 높이 · 들여쓰기 (층) · 쓸 폭 · 글자 폭 · 글자 수 · 줄 × 줄 "
                 "높이 + 간격 | 그림 | 중첩 표 | 병합 |")
    lines.append("|---:|---|---|---|---|---|---:|---:|---:|---|---:|---|---|")
    for gap in wide:
        for at in range(gap["first"], gap["last"] + 1):
            unit = item.units[at]
            if unit.block != index or unit.row is None:
                continue
            parts = row_parts(block, unit.row, frame, item.scale, item.decl,
                              item.flags.hidden_runs)
            cell = parts["tallest"]
            top = max(cell["paras"], key=lambda one: one["height"]) \
                if cell["paras"] else None
            lines.append(
                "| %d | %d (%s) | %s | [%d–%d] | %d (%s · tcW %s) | "
                "%d/%d/%d/%d | %d | %d | %d | %s | %d | %s | %s |" % (
                    unit.row, unit.height, _r(Fraction(unit.height,
                                                       unit.limit)),
                    parts["told"], cell["start"], cell["end"], cell["width"],
                    cell["source"], cell["tcw"], cell["margins"]["left"],
                    cell["margins"]["right"], cell["margins"]["top"],
                    cell["margins"]["bottom"], cell["inner"],
                    cell["height"], len(cell["paras"]),
                    "-" if top is None else
                    "%d · %d (%s) · %d · %d · %d · %d × %d + %d" % (
                        top["height"], top["indent"], top["source"],
                        top["room"], round(top["width"]), top["glyphs"],
                        top["lines"], top["line"], top["gap"]),
                    sum(one["pictures"] for one in cell["paras"]),
                    "%d (%d twip)" % (cell["nested"], cell["nested_height"])
                    if cell["nested"] else "0", cell["merge"]))
    return lines


# ── 글로 적기 ────────────────────────────────────────────────────────────


def _pages_of(value) -> str:
    return "%.3f" % float(value)


def _excess(items) -> Fraction:
    return sum((one["r"] - 1 for one in items if one["r"] > 1), Fraction(0))


def _name_of(combo) -> str:
    return (" + ".join(FIX_NAMES[fix] for fix in combo) if combo
            else "없음 — (ㅅ) 남음")


def scale_table(write, groups) -> None:
    """r 분포 표 — `groups` 는 (이름, [(문서 행, 틈)]) 열."""
    write("| 묶음 | 틈 | 문서 | r 의 다섯 값 | r > 1 | 문서 | 넘는 몫의 합 (쪽) |")
    write("|---|---:|---:|---|---:|---:|---:|")
    for label, part in groups:
        over = [(row, one) for row, one in part if one["r"] > 1]
        write("| %s | %d | %d | %s | %d | %d | %s |" % (
            label, len(part), len({row["path"] for row, _ in part}),
            five([one["r"] for _, one in part]), len(over),
            len({row["path"] for row, _ in over}),
            _pages_of(_excess([one for _, one in part]))))


def kind_groups(label, part):
    """전부 · 기준 갈래 · 내용 갈래로 가른 묶음 열."""
    out = [(label, part)]
    for branch in ("Word 실측", "Pages"):
        out.append(("  기준 %s" % branch,
                    [(row, one) for row, one in part
                     if row["branch"] == branch]))
    for kind in KINDS:
        out.append(("  " + kind, [(row, one) for row, one in part
                                  if one["kind"] == kind]))
    return out


def cause_tables(write, part) -> None:
    """고쳐 보기 표 둘 — 가장 작은 묶음별 · 갈래 하나씩. `part` 는 r > 1 틈."""
    write("| 가장 작은 묶음 | 틈 | 문서 | 넘는 몫 (쪽) | %s |"
          % " | ".join(KINDS))
    write("|---|---:|---:|---:|%s" % ("---:|" * len(KINDS)))
    combos = collections.Counter(one["combo"] for _, one in part)
    order = sorted(combos, key=lambda combo: (combo is None,
                                              len(combo or ()),
                                              [FIXES.index(fix) for fix in
                                               combo or ()]))
    for combo in order:
        here = [(row, one) for row, one in part if one["combo"] == combo]
        write("| %s | %d | %d | %s | %s |" % (
            _name_of(combo), len(here), len({row["path"] for row, _ in here}),
            _pages_of(_excess([one for _, one in here])),
            " | ".join(str(sum(1 for _, one in here if one["kind"] == kind))
                       for kind in KINDS)))
    write("| 합 | %d | %d | %s | %s |" % (
        len(part), len({row["path"] for row, _ in part}),
        _pages_of(_excess([one for _, one in part])),
        " | ".join(str(sum(1 for _, one in part if one["kind"] == kind))
                   for kind in KINDS)))
    write("")
    write("| 갈래 (하나만 켬) | 혼자 r ≤ 1 | 혼자 r 을 줄임 | 줄인 넘는 몫 (쪽) | "
          "혼자 r 을 늘림 | 늘린 r 의 합 (쪽) | 그대로 |")
    write("|---|---:|---:|---:|---:|---:|---:|")
    for fix in FIXES:
        lower = [(row, one) for row, one in part
                 if one["single"][fix] < one["r"]]
        higher = [(row, one) for row, one in part
                  if one["single"][fix] > one["r"]]
        cut = sum((one["r"] - 1 - max(one["single"][fix] - 1, 0)
                   for _, one in lower), Fraction(0))
        grow = sum((one["single"][fix] - one["r"] for _, one in higher),
                   Fraction(0))
        write("| %s%s | %d | %d | %s | %d | %s | %d |" % (
            FIX_NAMES[fix], " (시험)" if fix in TEST_ONLY else "",
            sum(1 for _, one in part if one["single"][fix] <= 1), len(lower),
            _pages_of(cut), len(higher), _pages_of(grow),
            len(part) - len(lower) - len(higher)))


def ref_pairs(rows, refs, ref, after, before=None):
    """(앞, 뒤, 기준) 열 — `after(row)` 가 뒤 쪽 수, 앞은 `before(row)` 이고
    주지 않으면 지금 출력이다."""
    return [(row["base"] if before is None else before(row), after(row),
             refs[ref][row["path"]])
            for row in rows if row["path"] in refs[ref]]


def summary_cells(rows, refs, after, before=None) -> str:
    cells = []
    for ref in REFS:
        _, moves, hit0, hit1, broke, _, _, sum0, sum1, _, _ = tally(
            ref_pairs(rows, refs, ref, after, before))
        cells.append("%d/%d | %d → %d | %d | %d → %d" % (
            moves["가까워짐"], moves["멀어짐"], hit0, hit1, broke, sum0, sum1))
    return " | ".join(cells)


def outside_line(rows, get) -> str:
    kinds = collections.Counter()
    shapes = collections.Counter()
    changed = 0
    for row in rows:
        got = get(row)
        if not got["changed"]:
            continue
        changed += 1
        kind, shape = got["outside"]
        kinds[kind] += 1
        shapes.update(shape)
    return "%d | %d | %d | %d | %s" % (
        changed, kinds["같음"], kinds["빈 줄"], kinds["줄"],
        " · ".join("%s %d" % (key, shapes[key]) for key in sorted(shapes))
        or "-")


def main() -> int:
    if not PATHS:
        raise SystemExit(USAGE)
    sys.stderr.write("사본 03_src 묶음 해시 %s · 자리 %s · word2md.__file__ %r "
                     "· word2md.__path__ %s · heights.__file__ %s\n"
                     % (Q.TREE, Q.SRC, word2md.__file__,
                        list(word2md.__path__), heights.__file__))
    witness = Q.witnesses()
    order = sorted(PATHS, key=lambda path: Q._nfc(path).encode("utf-8"))

    refs = {name: {} for name in REFS}
    reasons = collections.Counter()
    for path in order:
        value, reason = Q.app_pages(path)
        reasons[reason] += 1
        if value is not None:
            refs["Pages"][path] = value
    notes = ["Pages — 값이 있는 문서 %d / %d (app 없음 %d · 원소 없음 %d · 읽을 수 "
             "없음 %d · 정수 아님 %d · 값이 0 인 문서 %d)"
             % (len(refs["Pages"]), len(order), reasons["app 없음"],
                reasons["원소 없음"], reasons["읽을 수 없음"],
                reasons["정수 아님"],
                sum(1 for value in refs["Pages"].values() if not value))]
    lo_told = word_told = {}
    if OPTS["--lo"]:
        refs["LibreOffice"], lo_told, lo_total, lo_lost = load_lo(
            OPTS["--lo"], order)
    if OPTS["--word"]:
        refs["Word 실측"], word_told, word_total, odd, word_lost = load_word(
            OPTS["--word"], order)

    # 1차 — 규모 · 원인 · 갈래 하나씩
    rows = []
    for path in order:
        try:
            rows.append(first_pass(prepare(path), refs))
        except Mismatch as exc:
            raise SystemExit("자체 점검이 어긋났다: %s" % exc)
        except Exception:
            sys.stderr.write("멈춤 — %s 에서 예외\n" % Q.short(path))
            raise
    sys.stderr.write("1차 끝 · 문서 %d\n" % len(rows))
    wide = [(row, one) for row in rows for one in row["ones"] + row["sides"]
            if one["r"] > 1]
    causal = tuple(fix for fix in FIXES if fix not in TEST_ONLY and any(
        one["combo"] and fix in one["combo"] for _, one in wide))
    # 2차 — 원인 갈래를 모두 켠 추정기 · 여유 규칙
    for path, row in zip(order, rows):
        try:
            second_pass(prepare(path), row, causal)
        except Mismatch as exc:
            raise SystemExit("자체 점검이 어긋났다: %s" % exc)
    sys.stderr.write("2차 끝 · 원인 갈래 %s\n" % " ".join(causal))
    base = {row["path"]: row["base"] for row in rows}
    if OPTS["--lo"]:
        notes.append("LibreOffice — 표 %s (지문 %s) · 줄 %d · 목록에 없는 줄 %d · "
                     "표의 `ours` 열이 지금 우리 쪽 수와 다른 줄 %d"
                     % (os.path.basename(OPTS["--lo"]), _digest(OPTS["--lo"]),
                        lo_total, lo_lost, sum(
                            1 for path, value in lo_told.items()
                            if value != base[path])))
    if OPTS["--word"]:
        notes.append("Word 실측 — 표 %s (지문 %s) · 줄 %d · 목록에 없는 줄 %d · "
                     "정수가 아닌 줄 %d · 쓴 문서 %d · 표의 우리 쪽 열이 지금 우리 "
                     "쪽 수와 다른 줄 %d"
                     % (os.path.basename(OPTS["--word"]),
                        _digest(OPTS["--word"]), word_total, word_lost, odd,
                        len(refs["Word 실측"]), sum(
                            1 for path, value in word_told.items()
                            if value != base[path])))
    q170 = load_q170(OPTS["--q170"]) if OPTS["--q170"] else {}

    lines = []
    write = lines.append
    report_head(write, rows, order, witness, notes, q170, causal)
    report_oracle(write, rows)
    report_scale(write, rows)
    report_cause(write, rows)
    report_fix(write, rows, refs, causal)
    report_rules(write, rows, refs, q170, causal)
    if OPTS["--tsv"]:
        write_docs(OPTS["--tsv"], rows, refs, causal)
    if OPTS["--gaps"]:
        write_gaps(OPTS["--gaps"], rows)
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


def _shown(value: str) -> str:
    """명령 줄에 적는 자리 — 절대 경로면 파일 이름만 (D-26)."""
    return os.path.basename(value) if os.path.isabs(value) else value


def report_head(write, rows, order, witness, notes, q170, causal) -> None:
    write("# Q-177 — 쪽: 높이 추정기의 과대 추정 — 규모와 원인 (측정 전용 · "
          "F-159)")
    write("")
    write("03_src 묶음 해시 %s · 도구 05_external/tools/q177_excess.py "
          "(q140_jumps.py 를 불러 쓰고 q170_margin.py 의 셈을 옮겨 적었다) · 문서 "
          "차례는 NFC 경로 차례" % Q.TREE)
    parts = ["--src <사본/03_src>", "--tree %s" % OPTS["--tree"],
             "-l <경로 목록>"]
    for name in ("--lo", "--word", "--q170", "--detail", "--tsv", "--gaps"):
        if OPTS[name]:
            parts.append("%s %s" % (name, _shown(OPTS[name])))
    write("명령 (저장소 뿌리에서): python3 -I -B 05_external/tools/"
          "q177_excess.py %s > 05_external/results/Q177_report.txt"
          % " ".join(parts))
    write("  사본 = 묶음 해시가 위와 같은 커밋의 `git archive <커밋> 03_src` · "
          "경로 목록 = `find 05_external/data 00_test -name '*.docx' ! -name "
          "'~$*' | LC_ALL=C sort`")
    write("목록 — 경로 %d · 지문 %s · 변환 %d · 실패 0 (실패하면 멈춘다)"
          % (len(order), Q._print_of(order), len(rows)))
    write("갈래 — %s (도구 머리말 · 시험 갈래 %s 은 고쳐 보기에만 쓰고 3 · 4 에 "
          "넣지 않는다)" % (" · ".join(FIX_NAMES[fix] for fix in FIXES),
                          " · ".join(FIX_NAMES[fix] for fix in TEST_ONLY)))
    gaps = sum(1 for row in rows for one in row["ones"] + row["sides"]
               if one["r"] > 1)
    extra = 1 if causal else 0
    write("자체 점검 (어긋나면 멈춘다 — 여기까지 왔으면 모두 맞았다) — ① ② ③ ⑤ ⑥ "
          "⑧ 문서 %d / %d (블록 %d) · ④ 행으로 가른 표 %d (문서 %d) · ⑨ (갈래 "
          "묶음, 문서) %d · ⑩ (갈래 묶음, 문서) %d · ⑪ 다시 잰 r > 1 틈 %d"
          % (len(rows), len(order), sum(row["blocks"] for row in rows),
             sum(row["split"] for row in rows),
             sum(1 for row in rows if row["split"]),
             len(rows) * (sum(1 for fix in FIXES if fix not in TEST_ONLY)
                          + extra),
             len(rows) * (len(FIXES) + extra), gaps))
    odd = [row for row in rows if row["p1"] != row["base"]]
    write("지금 출력의 가장 큰 쪽이 P₁ 쪽 수와 다른 문서 %d%s (멈추지 않는다 — "
          "q170_margin 머리말과 같다)" % (len(odd), "".join(
              " · %s (P₁ %d · 출력 %d · %s)" % (
                  row["name"], row["p1"], row["base"], row["prov"])
              for row in odd)))
    write("넣지 않은 값 = 지금 제품 — 자체 점검 ⑤(행으로 가른 단위로 꼬리만 채운 "
          "값) · ⑧(갈래를 켜지 않은 이 도구의 추정기) 가 문서마다 맞았다")
    for line in witness:
        write("⑦ " + line)
    for line in notes:
        write("기준 " + line)
    if q170:
        named = {row["name"]: row for row in rows}
        apart = [name for name in sorted(q170)
                 if name in named and q170[name]["우리"] != str(
                     named[name]["base"])]
        write("Q-170 표 — %s (지문 %s) · 줄 %d · 이 목록에 없는 줄 %d · 지금 우리 쪽 "
              "수가 그 표의 `우리` 와 다른 문서 %d%s"
              % (_shown(OPTS["--q170"]), _digest(OPTS["--q170"]), len(q170),
                 sum(1 for name in q170 if name not in named), len(apart),
                 "".join(" · %s (%s → %d)" % (
                     name, q170[name]["우리"], named[name]["base"])
                         for name in apart)))
    write("")


def _main_oracle(row) -> bool:
    return row["oracle"] and not row["multi"]


def report_oracle(write, rows) -> None:
    write("## 0. 오라클 — P₀ 쪽 수 = 기준 쪽 수")
    write("")
    write("기준은 Word 실측 표에 있으면 그 값, 없으면 `Pages` 다. P₀ 쪽 수는 제품 "
          "`Labels.pages0` 의 가장 큰 쪽 끝(사실과 캐시만)이다.")
    write("")
    write("| 기준 갈래 | 기준이 있는 문서 | P₀ < 기준 | P₀ = 기준 (오라클) | P₀ > 기준 "
          "| 오라클 가운데 캐시 문서 | 그 가운데 한 쪽 구간이 있는 문서 | 오라클 가운데 "
          "다단 구역 문서 |")
    write("|---|---:|---:|---:|---:|---:|---:|---:|")
    for label, keep in (("Word 실측", lambda row: row["branch"] == "Word 실측"),
                        ("Pages", lambda row: row["branch"] == "Pages"),
                        ("합", lambda row: row["branch"] is not None)):
        part = [row for row in rows if keep(row)]
        oracle = [row for row in part if row["oracle"]]
        cached = [row for row in oracle if row["cached"]]
        write("| %s | %d | %d | %d | %d | %d | %d | %d |" % (
            label, len(part), sum(1 for row in part if row["p0"] < row["ref"]),
            len(oracle), sum(1 for row in part if row["p0"] > row["ref"]),
            len(cached), sum(1 for row in cached if row["ones"]),
            sum(1 for row in oracle if row["multi"])))
    write("")
    main = [row for row in rows if _main_oracle(row)]
    write("기준이 없는 문서 %d. 본 표(1 · 2)의 오라클은 다단 구역이 없는 오라클 "
          "문서 %d 이고 그 가운데 한 쪽 구간이 있는 문서가 %d 다 — 카드의 멈춤 조건 "
          "(오라클 문서 열 개 미만)은 이 수로 본다. 다단 구역이 있는 오라클 문서 %d "
          "은 본 표에서 빼고 1-3 에 한 줄로 따로 센다."
          % (sum(1 for row in rows if row["branch"] is None), len(main),
             sum(1 for row in main if row["ones"]),
             sum(1 for row in rows if row["oracle"] and row["multi"])))
    write("")
    write("오라클의 약점 — 쪽 수만 맞는지 본다. 한 자리의 캐시 빠짐과 다른 자리의 덤 "
          "캐시(다단 · F-145 · 같은 넘김을 두 번 센 캐시)가 서로 지워도 쪽 수가 "
          "맞고, 마지막 조판 뒤에 고친 문서의 낡은 캐시도 쪽 수만 맞으면 든다. 그런 "
          "문서의 한 쪽 구간은 쪽 하나가 아닐 수 있다 — r > 1 이 모두 추정기의 "
          "과대라는 것은 그 범위 안의 말이다.")
    write("")
    write("### 0-1. 한 쪽 구간이 있는 오라클 문서 (다단 구역 없음)")
    write("")
    write("| 문서 | 기준 갈래 | 기준 = P₀ | 지금 출력 | 판정 | 한 쪽 구간 | r > 1 | "
          "넘는 몫 (쪽) | 곁 틈 | r > 1 |")
    write("|---|---|---:|---:|---|---:|---:|---:|---:|---:|")
    for row in main:
        if not row["ones"]:
            continue
        write("| %s | %s | %d | %d | %s | %d | %d | %s | %d | %d |" % (
            row["name"], row["branch"], row["ref"], row["base"], row["prov"],
            len(row["ones"]), sum(1 for one in row["ones"] if one["r"] > 1),
            _pages_of(_excess(row["ones"])), len(row["sides"]),
            sum(1 for one in row["sides"] if one["r"] > 1)))
    write("")


def report_scale(write, rows) -> None:
    write("## 1. 규모 — 틈의 높이 비 r")
    write("")
    write("`한 쪽 구간` 은 카드의 정의(Q-170 — 이웃한 두 캐시 경계 사이에 다른 경계가 "
          "없고 두 끝이 모두 단위 머리)다. `곁 틈` 은 앞뒤 P₀ 경계가 모두 캐시 "
          "경계이지만 한쪽 끝이 단위 안(문단 · 행 가운데)인 틈이다 — 그 틈의 단위는 "
          "두 쪽 시작 사이에 통째로 들므로 역시 한 쪽 안이다(F-159 의 예가 이 꼴이다). "
          "`넘는 몫` 은 r > 1 인 틈의 r − 1 의 합이다. 칸은 분포를 보이려는 것이고 "
          "규칙이 아니다.")
    write("")
    main = [row for row in rows if _main_oracle(row)]
    write("### 1-1. 오라클 (다단 구역 없음) — 한 쪽 구간")
    write("")
    part = [(row, one) for row in main for one in row["ones"]]
    scale_table(write, kind_groups("전부", part))
    write("")
    write("r 의 높이 갈래 (전부 %d) — %s" % (len(part), spread(
        [one["r"] for _, one in part])))
    write("")
    write("### 1-2. 오라클 (다단 구역 없음) — 곁 틈")
    write("")
    side = [(row, one) for row in main for one in row["sides"]]
    scale_table(write, kind_groups("전부", side))
    write("")
    write("### 1-3. 따로 센 것 — 다단 구역이 있는 오라클 문서 · 코퍼스 전체")
    write("")
    multi = [row for row in rows if row["oracle"] and row["multi"]]
    rest = [row for row in rows if not row["oracle"]]
    scale_table(write, (
        ("다단 오라클 — 한 쪽 구간", [(row, one) for row in multi
                                for one in row["ones"]]),
        ("다단 오라클 — 곁 틈", [(row, one) for row in multi
                            for one in row["sides"]]),
        ("오라클 밖 — 한 쪽 구간", [(row, one) for row in rest
                              for one in row["ones"]]),
        ("오라클 밖 — 곁 틈", [(row, one) for row in rest
                          for one in row["sides"]]),
        ("코퍼스 전체 — 한 쪽 구간", [(row, one) for row in rows
                                for one in row["ones"]]),
        ("코퍼스 전체 — 곁 틈", [(row, one) for row in rows
                            for one in row["sides"]])))
    write("")
    write("오라클 밖의 r > 1 에는 캐시 빠짐(한 틈이 실제로 쪽 둘 이상)이 섞여 추정기의 "
          "과대인지 가르지 못한다. 코퍼스 전체의 한 쪽 구간은 Q-170 의 1,711 과 견줄 "
          "수 있다 — 그 뒤 P₀ 를 바꾼 과업이 둘이다(Q-171 · Q-176).")
    write("")


def gap_line(row, one) -> str:
    moved = " · ".join("%s %s" % (FIX_NAMES[fix], _r(one["single"][fix]))
                       for fix in FIXES if one["single"][fix] != one["r"])
    return "| %s | %s | %s | %d–%d | %s | %s | %s |" % (
        row["name"], "한 쪽 구간" if one in row["ones"] else "곁 틈",
        one["kind"], one["first"], one["last"], _r(one["r"]), moved or "-",
        _name_of(one["combo"]))


def report_cause(write, rows) -> None:
    write("## 2. 원인 — 고쳐 보기")
    write("")
    write("r > 1 인 틈마다 갈래 하나씩만 켠 추정기로 r 을 다시 잰다. 하나로 r ≤ 1 이 "
          "안 되면 혼자서 r 을 줄인 갈래 사이에서 둘 · 셋 … 의 묶음을 차례로 켜고 처음 "
          "r ≤ 1 이 되는 가장 작은 묶음을 적는다. 어느 묶음으로도 안 되면 `(ㅅ) 남음` "
          "이다. 갈래의 근거는 도구 머리말 `바로잡기` 에 있다.")
    write("")
    for row in rows:
        if "detail" in row:
            write("### 2-1. %s body[%d] — 끝까지 풀기 (오라클 %s · 기준 %s %s · "
                  "P₀ %d · 지금 출력 %d)"
                  % (row["name"], DETAIL[1], "예" if row["oracle"] else "아님",
                     row["branch"] or "-", row["ref"] if row["ref"] else "-",
                     row["p0"], row["base"]))
            write("")
            for line in row["detail"]:
                write(line)
            write("")
    main = [row for row in rows if _main_oracle(row)]
    wide = [(row, one) for row in main for one in row["ones"] + row["sides"]
            if one["r"] > 1]
    write("### 2-2. 오라클 (다단 구역 없음) 의 r > 1 틈 — 한 쪽 구간 %d · 곁 틈 %d"
          % (sum(1 for row, one in wide if one in row["ones"]),
             sum(1 for row, one in wide if one in row["sides"])))
    write("")
    cause_tables(write, wide)
    write("")
    write("| 문서 | 틈 | 내용 | 단위 | r | 혼자 켜서 r 이 바뀐 갈래 | 가장 작은 묶음 |")
    write("|---|---|---|---|---:|---|---|")
    for row, one in wide:
        write(gap_line(row, one))
    write("")
    rest = [one for _, one in wide if one["combo"] is None]
    total = collections.Counter()
    for one in rest:
        total.update(one["parts"])
    height = sum(total[name] for name in PARTS)
    width = sum(total["폭 " + label] for label, _ in EAW)
    write("### 2-3. 남은 틈의 구성 — 2-2 의 `(ㅅ) 남음` %d (넘는 몫 %s쪽)"
          % (len(rest), _pages_of(_excess(rest))))
    write("")
    write("추정 높이 합 %d twip — %s" % (height, " · ".join(
        "%s %d (%.1f%%)" % (name, total[name],
                            100.0 * total[name] / height if height else 0.0)
        for name in PARTS)))
    write("글자 폭 합 %.0f twip 의 UAX #11 갈래 — %s" % (width, " · ".join(
        "%s %.1f%%" % (label, 100.0 * total["폭 " + label] / width
                       if width else 0.0) for label, _ in EAW)))
    write("`글자 줄` 은 글자가 있는 최상위 문단의 줄 수 × 줄 높이, `빈 문단` 은 글자 "
          "없는 문단의 한 줄, `간격` 은 앞뒤 간격이다. 이 표는 어느 입력이 높이를 "
          "내는지 보일 뿐이고 어느 몫이 넘쳤는지는 말하지 않는다.")
    write("")
    every = [(row, one) for row in rows for one in row["ones"] + row["sides"]
             if one["r"] > 1]
    write("### 2-4. 코퍼스 전체의 r > 1 틈 — %d (오라클 밖 %d 은 캐시 빠짐과 가르지 "
          "못한다)" % (len(every), sum(1 for row, _ in every
                                    if not _main_oracle(row))))
    write("")
    cause_tables(write, every)
    write("")
    write("틈마다의 줄은 `--gaps` 표에 있다.")
    write("")
    write("### 2-5. 갈래마다 규모 — 코퍼스 전체의 모든 단위 (양방향)")
    write("")
    flat = [row for row in rows if not row["geometry"]]
    write("쪽 기하(`pgSz`)를 쓸 수 없는 문서 %d 은 뺀다 — 그 문서의 쪽 높이는 1 "
          "twip 으로 놓여(`heights.frames`) 단위 높이를 쪽으로 셀 수 없고, 제품도 "
          "그 문서에서는 추정하지 않는다. `꼬리` 는 제품이 추정하는 자리(D-156 · "
          "캐시 없는 문서는 전부), `캐시 앞` 은 제품이 메우지 않는 자리다 — 쪽 수에 "
          "닿는 것은 꼬리의 몫뿐이다." % len(flat))
    write("")
    write("| 갈래 | 높이가 바뀐 단위 | 문서 | 꼬리의 단위 | 줄어든 높이 합 (쪽) 꼬리 / "
          "캐시 앞 | 늘어난 높이 합 (쪽) 꼬리 / 캐시 앞 | 한 단위에서 가장 크게 줄어든 "
          "몫 (쪽) |")
    write("|---|---:|---:|---:|---|---|---:|")
    for fix in FIXES:
        items = [(row, one) for row in rows for one in row["scale"][fix]]

        def total(sign, tail):
            return _pages_of(sum((abs(one[0]) for _, one in items
                                  if (one[0] < 0) == (sign < 0)
                                  and one[5] == tail), Fraction(0)))
        write("| %s%s | %d | %d | %d | %s / %s | %s / %s | %s |" % (
            FIX_NAMES[fix], " (시험)" if fix in TEST_ONLY else "",
            len(items), len({row["path"] for row, _ in items}),
            sum(1 for _, one in items if one[5]), total(-1, True),
            total(-1, False), total(1, True), total(1, False),
            _pages_of(max((-one[0] for _, one in items if one[0] < 0),
                          default=0))))
    write("")
    write("가장 크게 줄어든 단위 — 갈래마다 셋 (문서 · 블록 · 행 · 앞 → 뒤 쪽 · 자리)")
    write("")
    for fix in FIXES:
        items = sorted(((one[0], row["name"], one) for row in rows
                        for one in row["scale"][fix] if one[0] < 0),
                       key=lambda item: (item[0], item[1], item[2][1],
                                         item[2][2] if item[2][2] is not None
                                         else -1))[:3]
        write("%s — %s" % (FIX_NAMES[fix], " · ".join(
            "%s body[%d]%s %s → %s (%s)" % (
                name, one[1], "" if one[2] is None else " 행 %d" % one[2],
                _pages_of(one[3]), _pages_of(one[4]),
                "꼬리" if one[5] else "캐시 앞")
            for _, name, one in items) or "없음"))
    write("")


def _variants(causal):
    """3 의 갈래 열 — (이름, 행에서 쪽 수를 꺼내는 함수, 행에서 결과를 꺼내는
    함수). `지금` 은 지금 제품이다."""
    out = [("지금 제품", lambda row: row["base"], None)]
    for fix in FIXES:
        if fix in TEST_ONLY:
            continue
        out.append(("%s%s" % (FIX_NAMES[fix], " ★" if fix in causal else ""),
                    (lambda row, fix=fix: row["var"][fix]["pages"]),
                    (lambda row, fix=fix: row["var"][fix])))
    if causal:
        out.append(("원인 갈래 모두 (%s)" % " + ".join(
            FIX_NAMES[fix] for fix in causal),
            lambda row: row["union"]["pages"], lambda row: row["union"]))
    return out


def report_fix(write, rows, refs, causal) -> None:
    write("## 3. 고칠 안의 양방향 효과 — 바로잡기를 추정기 전체에")
    write("")
    write("원인으로 선 갈래 (2-2 · 2-4 의 가장 작은 묶음에 든 갈래 · 시험 갈래는 "
          "뺀다) — %s. ★ 이 그것이고, ★ 없는 갈래도 같은 표에 둔다(양방향)."
          % (" · ".join(FIX_NAMES[fix] for fix in causal) or "없음"))
    write("`앞` 은 지금 출력의 쪽 수다. 바로잡기는 제품의 P₁(`refine`)을 그 "
          "추정기로 다시 돌린 값이고 바뀐 쪽 라벨로 M · E 를 다시 돌려 쪽 수를 "
          "읽는다. 캐시 앞의 틈은 제품이 메우지 않으므로(D-156) 바로잡기가 바꾸는 것은 "
          "꼬리와 캐시 없는 문서뿐이다.")
    write("")
    variants = _variants(causal)
    write("### 3-0. 요약 — 가까워짐/멀어짐 · 맞음 앞 → 뒤 · 깨짐 · 차이 절댓값 합 "
          "앞 → 뒤")
    write("")
    write("| 갈래 | %s |" % " | ".join(
        "%s (%d) 가/멀 | 맞음 | 깨짐 | 차이 합" % (
            ref, sum(1 for row in rows if row["path"] in refs[ref]))
        for ref in REFS))
    write("|---|%s" % ("---|---|---:|---|" * len(REFS)))
    for name, after, _ in variants:
        write("| %s | %s |" % (name, summary_cells(rows, refs, after)))
    write("")
    for number, ref in enumerate(REFS, 1):
        write("### 3-%d. %s" % (number, ref))
        write("")
        write("| 갈래 " + TALLY_HEAD)
        write("|---" + TALLY_RULE)
        for name, after, _ in variants:
            write("| %s | %s |" % (name, tally_cells(
                ref_pairs(rows, refs, ref, after))))
        write("")
    write("### 3-4. 표지 밖 출력 — 바뀌는 것은 쪽 표지 줄뿐이어야 한다")
    write("")
    write("| 갈래 | 출력이 바뀐 문서 | 표지 줄뿐 | 표지 + 빈 줄 | 그 밖의 줄도 | 그 밖 줄의 꼴 |")
    write("|---|---:|---:|---:|---:|---|")
    for name, _, get in variants[1:]:
        write("| %s | %s |" % (name, outside_line(rows, get)))
    write("")
    write("`표지 줄뿐` 은 표지 두 꼴의 줄을 빼고 이어진 빈 줄을 하나로 접으면 같은 "
          "문서다(`q170_margin.off_marker` 와 같다).")
    write("")
    write("### 3-5. 오라클 (다단 구역 없음) 의 r > 1 틈이 남는 수")
    write("")
    main = [row for row in rows if _main_oracle(row)]
    write("| 갈래 | 한 쪽 구간 r > 1 | 문서 | 넘는 몫 (쪽) | 곁 틈 r > 1 | 문서 | 넘는 몫 (쪽) |")
    write("|---|---:|---:|---:|---:|---:|---:|")
    for name, _, get in variants:
        cells = []
        for field in ("ones", "sides"):
            if get is None:
                values = [(row, one["r"]) for row in main
                          for one in row[field]]
            else:
                values = [(row, value) for row in main
                          for value in get(row)[field]]
            over = [(row, value) for row, value in values if value > 1]
            cells.append("%d | %d | %s" % (
                len(over), len({row["path"] for row, _ in over}),
                _pages_of(sum((value - 1 for _, value in over),
                              Fraction(0)))))
        write("| %s | %s |" % (name, " | ".join(cells)))
    write("")
    moved = [row for row in rows if any(
        after(row) != row["base"] for _, after, _ in variants[1:])]
    write("### 3-6. 어느 갈래든 쪽 수를 바꾸는 문서 — 전부 (%d)" % len(moved))
    write("")
    write("| 문서 | 판정 | 오라클 | 우리 | %s | Pages | LibreOffice | Word 실측 |"
          % " | ".join(name for name, _, _ in variants[1:]))
    write("|---|---|---|---:|%s---:|---:|---:|" % ("---:|" * (len(variants) - 1)))
    for row in moved:
        write("| %s | %s | %s | %d | %s | %s |" % (
            row["name"], row["prov"], "예" if row["oracle"] else "-",
            row["base"], " | ".join(str(after(row))
                                    for _, after, _ in variants[1:]),
            " | ".join(str(refs[ref].get(row["path"], "-")) for ref in REFS)))
    write("")


def report_rules(write, rows, refs, q170, causal) -> None:
    write("## 4. F-146 재개 조건 — Q-170 의 여유 규칙을 바로잡은 추정기로")
    write("")
    write("규칙은 `q170_margin.py` 의 (가) · (나) · (다)(가) · (다)(나) 그대로다 — R "
          "은 그 문서의 한 쪽 구간 r 에서 끌어내고 구역 (가) · (나) 의 틈에 경계를 "
          "넣는다. `Q-170` 줄은 그 결과의 문서별 표(`--q170`)에서 다시 센 값이다(앞 = "
          "그 표의 `우리` · 제품 b4748e14). `지금 추정기` · `바로잡은 추정기` 줄의 "
          "앞은 지금 출력이고, 바로잡은 추정기는 원인 갈래 모두(%s)를 켠 것이다 — "
          "그 추정기의 꼬리 채우기 · R · 판정(`(다)` 의 cached_low)을 함께 쓴다."
          % (" + ".join(FIX_NAMES[fix] for fix in causal) or "없음"))
    write("")
    named = {row["name"]: row for row in rows}

    def q170_pairs(ref, rule):
        out = []
        for name, cells in sorted(q170.items()):
            value = cells.get(ref, "-")
            if name not in named or not value.isdigit():
                continue
            out.append((int(cells["우리"]), int(cells[rule]), int(value)))
        return out

    write("| 규칙 | 추정기 | %s |" % " | ".join(
        "%s 가/멀 | 맞음 | 깨짐 | 차이 합" % ref for ref in REFS))
    write("|---|---|%s" % ("---|---|---:|---|" * len(REFS)))
    write("| 규칙 없음 | 바로잡은 추정기 | %s |" % summary_cells(
        rows, refs, lambda row: row["union"]["pages"]))
    for rule in RULES:
        lines = []
        if q170:
            cells = []
            for ref in REFS:
                _, moves, hit0, hit1, broke, _, _, sum0, sum1, _, _ = tally(
                    q170_pairs(ref, rule))
                cells.append("%d/%d | %d → %d | %d | %d → %d" % (
                    moves["가까워짐"], moves["멀어짐"], hit0, hit1, broke,
                    sum0, sum1))
            lines.append(("Q-170 (b4748e14)", " | ".join(cells)))
        lines.append(("지금 추정기", summary_cells(
            rows, refs, lambda row, rule=rule: row["rules"][rule]["now"])))
        lines.append(("바로잡은 추정기", summary_cells(
            rows, refs, lambda row, rule=rule: row["rules"][rule]["fixed"])))
        for name, cells in lines:
            write("| %s | %s | %s |" % (rule, name, cells))
    write("")
    write("### 4-0. 규칙만의 몫 — 앞 = 같은 추정기의 규칙 없음")
    write("")
    write("위 표의 `바로잡은 추정기` 줄은 바로잡기의 몫과 규칙의 몫을 함께 담는다. 이 "
          "표는 앞을 `바로잡은 추정기 · 규칙 없음` 으로 두어 규칙의 몫만 센다 — "
          "`지금 추정기` 줄은 앞이 이미 같은 추정기의 규칙 없음(지금 출력)이라 위 "
          "표와 같다.")
    write("")
    write("| 규칙 | 추정기 | %s |" % " | ".join(
        "%s 가/멀 | 맞음 | 깨짐 | 차이 합" % ref for ref in REFS))
    write("|---|---|%s" % ("---|---|---:|---|" * len(REFS)))
    for rule in RULES:
        write("| %s | 바로잡은 추정기 | %s |" % (rule, summary_cells(
            rows, refs, lambda row, rule=rule: row["rules"][rule]["fixed"],
            lambda row: row["union"]["pages"])))
    write("")
    write("| 규칙 | 추정기 | 꼬리 앞에 넣은 경계 | 쪽 수가 바뀐 문서 | 출력이 바뀐 문서 | "
          "표지 줄뿐 | 표지 + 빈 줄 | 그 밖의 줄도 | 그 밖 줄의 꼴 |")
    write("|---|---|---:|---:|---|---:|---:|---:|---|")
    for rule in RULES:
        for name, field in (("지금 추정기", "now"), ("바로잡은 추정기", "fixed")):
            def get(row, rule=rule, field=field):
                got = row["rules"][rule]
                return dict(changed=got[field + "_changed"],
                            outside=got[field + "_outside"])
            write("| %s | %s | %d | %d | %s |" % (
                rule, name, sum(row["rules"][rule][field + "_added"]
                                for row in rows),
                sum(1 for row in rows if row["rules"][rule][field]
                    != row["base"]), outside_line(rows, get)))
    write("")
    if q170:
        write("지금 추정기의 규칙 쪽 수가 Q-170 표의 같은 열과 다른 문서 — %s"
              % " · ".join("%s %d" % (rule, sum(
                  1 for name, cells in q170.items() if name in named
                  and cells.get(rule, "-") != str(
                      named[name]["rules"][rule]["now"])))
                  for rule in RULES))
        write("")
    moved = [row for row in rows
             if row["union"]["pages"] != row["base"] or any(
                 row["rules"][rule][field] != row["base"]
                 for rule in RULES for field in ("now", "fixed"))]
    write("### 4-1. 규칙이나 바로잡기가 쪽 수를 바꾸는 문서 — 전부 (%d)" % len(moved))
    write("")
    write("| 문서 | 판정 | 오라클 | 우리 | 바로잡음 | %s | Pages | LibreOffice | "
          "Word 실측 |" % " | ".join("%s 지금 | %s 바로잡음" % (rule, rule)
                                    for rule in RULES))
    write("|---|---|---|---:|---:|%s---:|---:|---:|"
          % ("---:|---:|" * len(RULES)))
    for row in moved:
        write("| %s | %s | %s | %d | %d | %s | %s |" % (
            row["name"], row["prov"], "예" if row["oracle"] else "-",
            row["base"], row["union"]["pages"], " | ".join(
                "%d | %d" % (row["rules"][rule]["now"],
                             row["rules"][rule]["fixed"]) for rule in RULES),
            " | ".join(str(refs[ref].get(row["path"], "-")) for ref in REFS)))
    write("")


def write_docs(name: str, rows, refs, causal) -> None:
    """문서별 표 — 모든 문서. 탭으로 가른다."""
    fixes = [fix for fix in FIXES if fix not in TEST_ONLY]
    head = (["문서", "기준 갈래", "기준", "P₀", "오라클", "다단", "판정", "캐시",
             "한 쪽 구간", "r>1", "곁 틈", "r>1", "우리"]
            + [FIX_NAMES[fix] for fix in fixes] + ["원인 갈래 모두"]
            + ["%s 지금" % rule for rule in RULES]
            + ["%s 바로잡음" % rule for rule in RULES] + list(REFS))
    lines = ["\t".join(head)]
    for row in rows:
        lines.append("\t".join(str(cell) for cell in (
            row["name"], row["branch"] or "-",
            "-" if row["ref"] is None else row["ref"], row["p0"],
            "예" if row["oracle"] else "-", "예" if row["multi"] else "-",
            row["prov"], "예" if row["cached"] else "-", len(row["ones"]),
            sum(1 for one in row["ones"] if one["r"] > 1), len(row["sides"]),
            sum(1 for one in row["sides"] if one["r"] > 1), row["base"],
            *(row["var"][fix]["pages"] for fix in fixes),
            row["union"]["pages"],
            *(row["rules"][rule]["now"] for rule in RULES),
            *(row["rules"][rule]["fixed"] for rule in RULES),
            *(refs[ref].get(row["path"], "-") for ref in REFS))))
    with open(name, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")


def write_gaps(name: str, rows) -> None:
    """r > 1 인 틈 — 코퍼스 전체. 탭으로 가른다."""
    head = (["문서", "오라클", "다단", "틈", "내용", "첫 단위", "끝 단위", "블록",
             "r"] + [FIX_NAMES[fix] for fix in FIXES] + ["가장 작은 묶음"])
    lines = ["\t".join(head)]
    for row in rows:
        for field, label in (("ones", "한 쪽 구간"), ("sides", "곁 틈")):
            for one in row[field]:
                if one["r"] <= 1:
                    continue
                lines.append("\t".join(str(cell) for cell in (
                    row["name"], "예" if row["oracle"] else "-",
                    "예" if row["multi"] else "-", label, one["kind"],
                    one["first"], one["last"],
                    ",".join(str(index) for index in one["blocks"]),
                    "%.4f" % float(one["r"]),
                    *("%.4f" % float(one["single"][fix]) for fix in FIXES),
                    _name_of(one["combo"]))))
    with open(name, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    sys.exit(main())
