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

    ① 표 안 · 선언 없음    본문보다 큰 짧은 문단 → **제목이 아니다** (규칙 ①)
    ② 표 안 · 선언 있음    `heading 2`          → **제목이다** (선언은 남는다)
    ③ 표 밖 · 선언 없음    같은 큰 문단          → **제목이다**

③ 이 변이를 잡는다 — 추론 경로를 통째로 지우면 ③ 이 깨지고, 표 안의
예외를 되살리면 ① 이 깨진다. 둘을 한 문서에 담아 **표라는 조건** 하나만
다르게 뒀다.

두 문단은 **본문보다 큰 글자**로 둔다. 추론의 인정 신호는 그것과 "굵게 +
점이 있는 번호" 둘뿐이므로(D-134 ① · D-154) 굵게만 두면 표 안이든 밖이든
제목이 되지 않아 ① 이 이빨을 잃는다.

## 증인 — **D-134** (제목 판정 Λ)

선언 제목이 **하나도 없는** 문서 하나에 셋을 담는다.

    (가) 굵게만 · keepNext 만 · 앞 간격만 · 번호 세그먼트만 → **제목이 아니다**
    (나) 본문보다 큰 짧은 문단                           → **제목이다**
    (다) 크기 둘 → **큰 쪽이 위**. 같은 크기는 **번호가 깊은 쪽이 아래**

(가) 의 넷은 D-134 전에 각각 **그 신호 하나만으로** 제목이 되던 문단이다.
(다) 의 큰 쪽에는 **더 깊은 번호**를 줬다 — 키가 `(크기, 번호 깊이)` 의
사전순이므로 크기가 이긴다. 키의 순서를 뒤집는 변이가 그 자리에서 깨진다.

D-155 뒤로 (나) · (다) 의 문단은 **관계 신호(D)가 있어야** 확정이다. 셋 다
번호 모양이나 크기가 달라 꼴이 혼자이므로(D-159) 저마다 뒤에 본문 문단을 두어
D1 을 준다 — 없으면 바로 뒤의 수준 키(D-172 — 이 문서는 크기 순위)가 같거나 위인
후보가 D1 을 끊거나 문서가 끝나 약함이 되어, 크기 순위를 재는 자리가 사라진다.

## 증인 — **D-154** (굵게 + 점이 있는 번호)

선언 제목이 없는 문서 둘이다. 첫째는 인정 신호의 갈래를 문단마다 하나씩
담는다 — 굵게 + `1.` · 굵게 + `2.3.` → 제목 / 굵게 + 점 없는 `3` · 굵지 않은
`4.` · 굵게 + `5.` + 탭 + 숫자(목차 꼴) · 굵게 + 날짜(마디 셋 이상 자리) ·
표 안 → 제목 아님. 둘째는 **크기 없는 추론 제목**의 수준이다 — 본문 크기로
보므로 본문보다 작은 굵은 번호 제목보다 **위**에 온다 (D-154 보충).

## 증인 — **D-155** (제목 후보와 세 등급 · 보충 넷 · 보충 둘째)

선언 없는 문단은 등급을 받는다 — 확정은 제목, 약함은 절을 열지 않는 굵은
문단(`**…**`), 그 밖은 문단이다. D-159 뒤로 등급은 **꼴**(번호 모양 × 서식
서명)마다 한 번 매긴다. 문서 다섯에 나눠 담고, 등급 문서의 문단은 번호 모양
이나 서식 서명을 서로 달리 두어 저마다 혼자인 꼴이다 — 꼴이 엮이면 한
문단의 신호가 다른 문단의 등급을 정해 그 줄이 재는 것이 흐려진다.

    등급        점 번호 꼴 + 굵게 + 뒤에 본문         → 확정 (D1)
                점 번호 꼴 + keepNext · D 없음        → 약함 — `**…**` 를 ℓ 이 더한다
                점 번호 꼴 + 굵게 · D 없음 · 작은 글자 → 약함 — `**` 를 겹치지 않는다
                굵게 + 번호 없음 · 본문 크기           → 아님 (보충 ② — 글자 신호 없음)
                점 번호 꼴 + 직접 선언한 색(B3)만      → 아님 (보충 둘째)
    목차        손으로 친 목차 항목과 같은 글자(A5)    → 확정 (문단 단위)
                `_Toc` 책갈피(A4)                    → 확정 (문단 단위)
    번호        스타일 사슬이 건 번호 + 큰 글자        → 아님 (보충 ③ — 자동 번호 꼴)
    각주        각주 안 큰 글자                       → 아님 (보충 ④)
    선언        숫자만인 선언 제목                    → 제목 그대로 (보충 ①)

표 칸 안 점 번호 + 굵게 → 아님(D-72)은 D-154 증인의 `body[14].r0c0[0]` 이
지킨다.

## 증인 — **D-159** (C4 머리 낱말)

선언 제목이 없는 문서에 D-159 가 C4 에 더한 머리 낱말 넷(`Article` ·
`Статья` · `Глава` · `Раздел`)을 하나씩 굵게 두고 뒤에 본문을 둔다 → 넷 다
확정. 대문자(`ARTICLE` · `ГЛАВА`)도 둔다 — 머리 낱말은 대소문자를 가리지
않는다.

## 증인 — **D-159** (꼴 단위 판정)

선언 제목이 없는 문서 하나에 꼴 일곱을 담는다 — 같은 꼴의 긴 형제와 짧은
형제가 한 등급 · 과반이 길면 아님 · 과반이 문장 끝이면 아님 · A4 문단은 꼴
판정 밖에서 문단마다 · 문단 반대 증거(E6 그림)는 꼴과 무관하게 아님이고 꼴의
통계에서 빠진다 · 구성원 과반의 keepNext 가 서식 증거(동률은 과반이 아니다) ·
구성원 하나짜리 꼴 · 반대 증거로 막힌 꼴은 앞 제목의 D1 을 막지 않는다(보충
셋째) · 같은 서식 서명(D2)만으로는 확정이 아니다(보충 셋째). 자동 번호 꼴이
아님인 것은 D-155 번호 문서가 지킨다.

## 증인 — **F-114** (번호를 끈 문단)

스타일이 건 번호를 문단 직접 `numPr` 로 끈 큰 문단(`numId` 0 · `numId` 없음)은
자동 번호 문단이 아니다 — X3 의 눈이 목록 판정(`blocks.classify`)과 같다
(D-155 보충 ③). 둘 다 확정.

## 증인 — **F-111** (A5 와 같은 글자의 선언 제목)

손으로 친 목차 항목과 같은 글자의 문단 둘 — 같은 글자의 선언 제목이 문서에
없는 것은 A5 로 확정, 있는 것은 A5 를 걸지 않아 아님이다(그 목차 항목이
가리키는 것은 선언 제목이다).

## 증인 — **F-115** (머리 낱말 꼴의 번호 이어짐)

머리 낱말 꼴의 번호는 머리 낱말 뒤의 숫자(`РАЗДЕЛ 1`)이고 `제 N 장` 꼴은 낱말
안의 숫자다. 붙어 있는 머리 낱말 꼴 둘(구성원 둘씩)에 D1 을 주지 않고 이웃
구성원 쌍의 번호 이어짐(D3)만 남긴다 → 넷 다 확정.

## 증인 — **F-116** (번호 바로 뒤의 줄표)

번호 바로 뒤의 줄표(`—` · `–` · `-` · `‐` · `‑`)도 번호의 끝이고, 줄표 뒤가
숫자면 번호의 끝이 아니다. 번호는 추론 제목의 눈금(번호 깊이)과 D3 에 쓰인다.
점 번호 꼴(C1)은 줄표를 받지 않으므로 이 문단들의 꼴은 `none` 이다. 문서 셋이다.

    눈금   `030.1—Interpretation` 과 줄표 넷의 형제 · 줄표 뒤 문장부호
           (`030.6—[No criteria]`) → 눈금 1 (깊이 2) · 선언 `heading 2` 와
           같은 수준이다
    범위   `1–2 years` · `2024-2025 Annual Plan` → 번호가 아니다 — 이웃한 `1.` ·
           `2.` 의 D3 를 끊지 않는다
    이어짐 `155.6—Conditions` 다음 `155.7—Visa period` → D3 로 확정 (D1 없음)

## 증인 — **D-168 보탬** (기본 문단 스타일의 글자 크기 · F-155)

기본 문단 스타일(`w:default="1"`)은 스타일을 가리키지 않는 문단과 styles.xml 에
없는 스타일을 가리키는 문단에 걸린다 — 그 문단의 크기는 그 스타일 사슬의 `sz`
다. 알려진 스타일을 가리키는 문단은 그 스타일의 사슬만 보고, 사슬이 크기를
말하지 않으면 문서 기본값(`docDefaults`)이다. 문서 둘이 같은 styles.xml 을 쓴다
— 문서 기본값 `sz` 22 · 기본 문단 스타일 `sz` 32 · 크기 없는 알려진 스타일.

    본문   스타일 없는 긴 문단 → D0 본문 크기가 기본 문단 스타일의 크기 ·
           그보다 작은 짧은 줄은 제목이 아니다
    제목   pStyle 없음 · 없는 스타일 → 기본 문단 스타일의 크기로 제목 ·
           크기 없는 알려진 스타일 → 문서 기본값이라 제목이 아니다

## 증인 — **D-172** (D1 이 가르는 "같거나 위인 후보" 는 수준 키)

D1 은 뒤에 수준 키(`_level_keys` — 선언 제목이 없는 문서는 크기 순위의 키, 있는
문서는 눈금)가 같거나 위인 후보가 오기 전에 본문이 있는가다. 문서마다 증인
하나 — 앞 후보 · 수식 문단 · 뒤 후보 · 본문. 수식 문단은 글자가 없어 D1 을
주지 않고, 내용이라 두 후보의 묶기(D-158)와 빈 절을 막는다 — 묶이면 D1 이 뒤
후보를 건너뛰므로 앞 후보의 D1 이 뒤 후보와의 견줌 하나로 갈리게 한다.

    ⓐ   선언 없음  32 → 28            뒤가 아래  → 앞 후보 D1 · 확정
    ⓑ   선언 없음  28 → 28 (굵게)     같은 키    → 앞 후보 D1 없음 · 약함
    ⓒ   선언 없음  28 → 32            뒤가 위    → 앞 후보 D1 없음 · 약함
    ⓒ′  선언 없음  28 → 32 `1.1`      번호가 깊어도 크기로 위 → D1 없음 · 약함
    ⓓ   선언 섞임  32 → 28            눈금이 같다 → 앞 후보 D1 없음 · 약함

ⓑ 의 뒤 후보는 굵게 둔다 — 꼴(D-159)을 갈라 앞 후보가 혼자인 꼴이 되게 한다.
수준 키(크기 · 번호 깊이)는 같다. ⓒ′ 은 D-134 증인의 옛 짜임이다 — 눈금으로
가를 때는 뒤 후보의 번호가 더 깊어 D1 이 지나갔다. ⓓ 는 D-172 의 경계다 — 선언
제목이 섞인 문서는 크기가 수준을 가르지 않는다.

사용법:

    PYTHONPATH=03_src python3 04_check/headings.py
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

from word2md import emit, materialize, parse                 # noqa: E402
from word2md.__main__ import convert                         # noqa: E402
from word2md.dla import headings, pipeline, stats, walk      # noqa: E402


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리(`w2m_*`)에 쓰면 검사 모음 두 벌을 함께 돌릴 때
    서로의 파일을 덮어 거짓 빨간불이 난다 (Q-59a C1)."""
    where = tempfile.mkdtemp(prefix="w2m_headings_")
    atexit.register(shutil.rmtree, where, True)
    return where


_HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*$")

# ── 증인의 기댓값. **글자로 적는다** ─────────────────────────────────
#
# `(경로, 수준, 출처)` — 제목이 되는 자리 전부다. 표 안의 큰 문단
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

# 본문 중위 길이를 올리는 긴 문단. 후보의 반대 증거 X1 이
# `len(text) > stat.median_len` 이므로 짧은 증인이 통과할 바탕이 필요하다
LONG = ("이 문단은 본문이다. 길이 관문의 바탕이 되는 중위 길이를 올리려고 "
        "충분히 길게 적었고 제목 신호는 하나도 주지 않았다.")


def _para(body: str, style: str = "", bold: bool = False,
          outline: int = -1, size: int = 0, before: int = 0,
          keep: bool = False, color: str = "", center: bool = False) -> str:
    pr = "<w:pPr>"
    if style:
        pr += '<w:pStyle w:val="%s"/>' % style
    if keep:
        pr += "<w:keepNext/>"
    if before:
        pr += '<w:spacing w:before="%d"/>' % before
    if center:
        pr += '<w:jc w:val="center"/>'
    if outline >= 0:
        pr += '<w:outlineLvl w:val="%d"/>' % outline
    pr += "</w:pPr>"
    rpr = ""
    if bold or size or color:
        rpr = ("<w:rPr>" + ("<w:b/>" if bold else "")
               + ('<w:color w:val="%s"/>' % color if color else "")
               + ('<w:sz w:val="%d"/>' % size if size else "") + "</w:rPr>")
    return ("<w:p>" + pr + "<w:r>" + rpr
            + '<w:t xml:space="preserve">%s</w:t>' % body
            + "</w:r></w:p>")


def _cell(body: str) -> str:
    return "<w:tc>" + body + "</w:tc>"


def _math_para() -> str:
    """수식 하나만 든 문단 — **내용이지만 D1 을 주지 않는다** (글자가 없다).

    HJ(D-158) 뒤로 내용 없는 절의 제목은 내려간다. 제목의 다른 판정(D3 · 크기
    순위 등)을 재는 증인은 제목 뒤에 이 문단을 두어 절을 채우고 D1 은 주지 않는다.
    """
    return ('<w:p><m:oMath xmlns:m="http://schemas.openxmlformats.org/'
            'officeDocument/2006/math"><m:r><m:t>x</m:t></m:r></m:oMath></w:p>')


def _witness_doc() -> str:
    """증인 문서. **표라는 조건 하나만** 다른 큰 문단 둘을 담는다.

    표는 **1 행**이므로 `degenerate_row` 로 풀린다 — 규칙 ① 이 말하는
    "풀려 나온 블록" 이 바로 그 칸이다.

    본문 크기는 긴 문단 둘이 정한다 (`sz` 22). 큰 문단은 `sz` 32 다.
    """
    body = "".join((
        _para(LONG, size=22),                          # body[0]
        _para(LONG, size=22),                          # body[1]
        _para("표 밖 큰 문단", size=32),                 # body[2]  ③
        "<w:tbl><w:tr>"                                # body[3]
        + _cell(_para("표 안 큰 문단", size=32))          #   r0c0  ①
        + _cell(_para("표 안 선언 제목", style="Heading2"))  # r0c1  ②
        + "</w:tr></w:tbl>",
    ))
    where = _scratch()
    path = os.path.join(where, "u2_rule1.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/styles.xml", STYLES)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
    return path


# D-134 증인의 기댓값. **글자로 적는다** (AGENTS §6.5).
#
# `(경로, 수준, 출처)` — 제목이 되는 자리 전부다. 선언 제목이 0 인 문서라
# 수준은 키 `(크기 — 큰 것이 위, 번호 깊이)` 의 촘촘한 순위다.
#     body[12]  sz 28 · 번호 없음      → 둘째
#     body[14]  sz 32 · `1.1` (깊이 2) → 첫째 (크기가 번호보다 먼저다)
#     body[16]  sz 28 · `1.1` (깊이 2) → 셋째 (같은 크기 · 번호가 더 깊다)
# 셋 다 확정이다 — 번호 모양(번호 없음 · `1.1`)이나 크기가 달라 저마다 혼자인
# 꼴(D-159)이고, 셋 다 바로 뒤의 본문(body[13] · body[15] · body[17])이 D1 이다
D134_EXPECT = (
    ("body[12]", 2, "inferred"),
    ("body[14]", 1, "inferred"),
    ("body[16]", 3, "inferred"),
)
# (가) — 신호 하나만 가진 문단. **제목이 되면 안 된다**
D134_NOT = (
    ("body[8]", "굵게"),
    ("body[9]", "keepNext"),
    ("body[10]", "앞 간격"),
    ("body[11]", "번호 세그먼트"),
)
# keepNext 를 선언한 문단 스타일. 이름이 제목·캡션·인용이 아니다
STYLES_D134 = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
               'wordprocessingml/2006/main">'
               '<w:style w:styleId="Keep"><w:name w:val="Keep Body"/>'
               '<w:pPr><w:keepNext/></w:pPr></w:style></w:styles>')


def _d134_doc() -> str:
    """D-134 증인 문서. **선언 제목이 하나도 없다.**

    긴 문단 열이 본문 크기(`sz` 22)와 중위 길이를 정한다. 짧은 문단이
    일곱이므로 긴 문단이 그보다 많아야 중위값이 긴 문단의 길이가 되고
    짧은 문단이 모두 길이 관문을 지난다. 아홉째 긴 문단(body[13])은 작은 쪽
    제목, 열째(body[15])는 큰 쪽 제목, 열한째(body[17])는 깊은 번호 제목의
    D1 이다.

    작은 쪽 제목은 바로 뒤의 본문(body[13])에서 D1 을 받는다 — 뒤의 큰 쪽
    제목은 번호가 더 깊어도 크기 순위로 위라 D1 을 끊는다(D-172). 그 본문이 작은
    쪽 제목의 절도 채운다 — 바로 뒤가 더 위인 큰 쪽 제목이면 절이 비어
    내려간다(D-158).
    """
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                 # body[0..7]
        + [
            _para("굵게만 한 짧은 문단", bold=True, size=22),       # body[8]
            _para("붙임만 한 짧은 문단", style="Keep", size=22),     # body[9]
            _para("앞 간격만 넓은 짧은 문단", before=480, size=22),  # body[10]
            _para("2.3 번호만 있는 짧은 문단", size=22),            # body[11]
            _para("작은 쪽 제목", size=28),                        # body[12]
            _para(LONG, size=22),                                 # body[13]
            _para("1.1 큰 쪽 제목", size=32),                      # body[14]
            _para(LONG, size=22),                                 # body[15]
            _para("1.1 같은 크기 깊은 번호 제목", size=28),           # body[16]
            _para(LONG, size=22),                                 # body[17]
        ])
    where = _scratch()
    path = os.path.join(where, "d134.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/styles.xml", STYLES_D134)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
    return path


# D-154 증인의 기댓값. **글자로 적는다** (AGENTS §6.5).
#
# `(경로, 수준, 출처)` — 제목이 되는 자리 전부다. 둘 다 본문 크기(`sz` 22)
# 이므로 크기 순위의 둘째 키인 번호 깊이가 수준을 가른다 (D-134 ②)
D154_EXPECT = (
    ("body[8]", 1, "inferred"),          # 굵게 + `1.`
    ("body[9]", 2, "inferred"),          # 굵게 + `2.3.`
)
# 제목이 되면 안 되는 자리와 그 까닭
D154_NOT = (
    ("body[10]", "점 없는 정수"),
    ("body[11]", "굵지 않다"),
    ("body[12]", "끝이 탭 + 숫자 (목차 꼴)"),
    ("body[13]", "마디가 셋 이상 자리 (날짜)"),
    ("body[14].r0c0[0]", "표 안"),
)
# 크기 없는 추론 제목의 수준. 본문 크기는 `sz` 22 이다.
#     body[8]   굵게 + `1.` · `sz` 20 (본문보다 작다)   → 셋째
#     body[10]  굵게 + `2.` · 크기 없음 → 본문 크기   → 첫째
#     body[12]  굵게 + `2.1` · 크기 없음 → 본문 크기  → 둘째 (번호가 깊다)
# 크기 없는 것을 가장 작은 쪽으로 두면 순서가 뒤집히고, 본문 크기로 보지
# 않으면 크기 순위가 셈을 하지 못한다. 셋은 크기나 번호 깊이가 달라 저마다
# 혼자인 꼴이므로(D-159) 저마다 뒤에 본문 문단을 두어 D1 로 확정한다
D154_SIZE_EXPECT = (
    ("body[8]", 3, "inferred"),
    ("body[10]", 1, "inferred"),
    ("body[12]", 2, "inferred"),
)
STYLES_PLAIN = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
                'wordprocessingml/2006/main"></w:styles>')


def _tab_para(head: str, tail: str, size: int) -> str:
    """굵은 런 하나에 `w:tab` 을 사이에 둔 문단 — 목차 꼴 `5. 목차 꼴⇥7`."""
    return ('<w:p><w:r><w:rPr><w:b/><w:sz w:val="%d"/></w:rPr>' % size
            + '<w:t xml:space="preserve">%s</w:t><w:tab/>' % head
            + '<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % tail)


def _d154_doc() -> str:
    """D-154 증인 문서. 긴 문단 여덟이 본문 크기와 중위 길이를 정한다."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                 # body[0..7]
        + [
            _para("1. 굵은 점 번호", bold=True, size=22),          # body[8]
            _para("2.3. 굵은 깊은 번호", bold=True, size=22),      # body[9]
            _para("3 점 없는 번호", bold=True, size=22),           # body[10]
            _para("4. 굵지 않은 번호", size=22),                   # body[11]
            _tab_para("5. 목차 꼴", "7", 22),                      # body[12]
            _para("17.05.2022 г.", bold=True, size=22),           # body[13]
            "<w:tbl><w:tr>"                                       # body[14]
            + _cell(_para("6. 표 안 번호", bold=True, size=22))
            + "</w:tr></w:tbl>",
        ])
    where = _scratch()
    path = os.path.join(where, "d154.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/styles.xml", STYLES_PLAIN)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
    return path


def _d154_size_doc() -> str:
    """D-154 보충 증인 문서 — 크기 없는 굵은 번호 제목 둘과 크기 있는 것 하나."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                 # body[0..7]
        + [
            _para("1. 작은 굵은 제목", bold=True, size=20),        # body[8]
            _para(LONG, size=22),                                 # body[9]
            _para("2. 크기 없는 제목", bold=True),                 # body[10]
            _para(LONG, size=22),                                 # body[11]
            _para("2.1 크기 없는 깊은 제목", bold=True),           # body[12]
            _para(LONG, size=22),                                 # body[13]
        ])
    where = _scratch()
    path = os.path.join(where, "d154_size.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/styles.xml", STYLES_PLAIN)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
    return path


# D-144 증인의 기댓값. **글자로 적는다** (AGENTS §6.5).
#
# 문서 제목 = **선언된** 본문 제목(Title 스타일 제외)보다 앞의 Title 스타일
# 문단 가운데 첫째다. Title 스타일은 outlineLvl 을 선언해도 본문 제목이
# 아니다. 첫째가 아닌 Title 스타일 문단과 문서 제목보다 앞의 추론 제목은
# 일반 문단이다 (D-133 · D-144).
#
#     body[8]   본문보다 큰 짧은 문단 · 문서 제목 앞      → 일반 문단 (③)
#     body[9]   Title 스타일 · outlineLvl 0 선언 · 첫째   → 문서 제목 (①)
#     body[10]  Title 스타일 · 둘째 · 본문보다 큼         → 일반 문단 (②)
#     body[11]  heading 1                                  → 본문 제목
#     body[12]  Title 스타일 · 첫 본문 제목 뒤 · 큼       → 일반 문단 (②)
#     body[13]  본문보다 큰 짧은 문단 · 문서 제목 뒤      → 추론 제목 (뒤의
#               본문 body[14] 가 D1 — 혼자인 꼴이라 D 가 없으면 약함이다)
#
# 일반 문단이 되는 Title 스타일 문단은 **본문보다 크게** 둔다 — 추론으로
# 새어 들어가면 제목이 되어 이 증인이 깨진다. 수준은 상대값이다: 문서
# 제목의 눈금(−1)이 가장 위라 `heading 1` 과 추론 제목이 h2 다
D144_TITLE_EXPECT = (
    ("body[9]", 1, "declared"),
    ("body[11]", 2, "declared"),
    ("body[13]", 2, "inferred"),
)
D144_TITLE_TAGS = (
    ("body[8]", "text"),
    ("body[9]", "title"),
    ("body[10]", "text"),
    ("body[11]", "heading"),
    ("body[12]", "text"),
    ("body[13]", "heading"),
)
STYLES_D144 = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
               'wordprocessingml/2006/main">'
               '<w:style w:styleId="Title"><w:name w:val="Title"/>'
               '</w:style>'
               '<w:style w:styleId="Heading1"><w:name w:val="heading 1"/>'
               '</w:style></w:styles>')


def _d144_doc() -> str:
    """D-144 증인 문서. 긴 문단 여덟이 본문 크기(`sz` 22)와 중위 길이를 정한다."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                 # body[0..7]
        + [
            _para("앞 추론 제목", size=32),                         # body[8]
            _para("문서 제목", style="Title", outline=0, size=32),  # body[9]
            _para("둘째 Title", style="Title", size=32),            # body[10]
            _para("가 본문 제목", style="Heading1"),                 # body[11]
            _para("뒤 Title", style="Title", size=32),              # body[12]
            _para("뒤 추론 제목", size=32),                         # body[13]
            _para(LONG, size=22),                                 # body[14]
        ])
    where = _scratch()
    path = os.path.join(where, "d144.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/styles.xml", STYLES_D144)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
    return path


# D-144 보완 증인의 기댓값 (Q-107). **글자로 적는다** (AGENTS §6.5).
#
# 문서 제목 후보는 **글자가 있는** Title 스타일 문단이다. 글자 없는 Title
# 스타일 문단은 일반 문단이고 문서 제목 자리를 차지하지 않는다 — 글자 없는
# 제목이 절을 열지 않는 것(D-132)과 같은 원칙이다.
#
#     body[8]   본문보다 큰 짧은 문단 · 빈 Title 앞          → 일반 문단 (③)
#     body[9]   Title 스타일 · 런이 없다                     → 일반 문단
#     body[10]  본문보다 큰 짧은 문단 · 빈 Title 뒤 · 문서 제목 앞 → 일반 문단 (③)
#     body[11]  Title 스타일 · 글자 있음                     → 문서 제목
#     body[12]  heading 1                                    → 본문 제목
#
# 빈 Title 이 문서 제목 자리를 차지하면 body[10] 이 문서 제목 뒤가 되어 추론
# 제목이 되고, body[11] 은 첫째가 아닌 Title 이라 일반 문단이 된다. 런 없는
# 빈 문단의 태그는 `artifact` 다 (DB)
D144_BLANK_EXPECT = (
    ("body[11]", 1, "declared"),
    ("body[12]", 2, "declared"),
)
D144_BLANK_TAGS = (
    ("body[8]", "text"),
    ("body[9]", "artifact"),
    ("body[10]", "text"),
    ("body[11]", "title"),
    ("body[12]", "heading"),
)


def _d144_blank_doc() -> str:
    """D-144 보완 증인 문서 (Q-107). 빈 Title 뒤에 글자 있는 Title 이 온다."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                 # body[0..7]
        + [
            _para("앞 추론 제목", size=32),                         # body[8]
            '<w:p><w:pPr><w:pStyle w:val="Title"/></w:pPr></w:p>',  # body[9]
            _para("사이 추론 제목", size=32),                       # body[10]
            _para("문서 제목", style="Title", size=32),             # body[11]
            _para("가 본문 제목", style="Heading1"),                 # body[12]
            _para(LONG, size=22),                                 # body[13]
        ])
    where = _scratch()
    path = os.path.join(where, "d144_blank.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/styles.xml", STYLES_D144)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
    return path


# h7 이상 접힘 증인의 기대값. **글자로 적는다** (AGENTS §6.5) —
# `emit` 의 상한을 읽어 만들면 그 상수를 바꾼 변이를 놓친다.
#
# `#` 개수는 1 + 절 깊이다 (D-132). 제목 여덟이 깊이 1…8 로 겹치므로
# `#` 2…9 이고 깊이 6·7·8 이 접힌다 — (경로, 접기 전 개수, 그 블록의 글자)
FOLD_EXPECT = (("body[7]", 7, "수준 6 제목"), ("body[8]", 8, "수준 7 제목"),
               ("body[9]", 9, "수준 8 제목"))
FOLD_FORBIDDEN = "#######"


def _fold_doc() -> str:
    """접힘 증인. `outlineLvl` 0~7 을 선언한 문단 여덟을 담는다.

    `#` 개수가 **절 깊이**에서 오므로(D-132) 제목이 여섯 단 넘게 겹쳐야
    접힌다. 여덟이 차례로 겹쳐 깊이 1…8 이 된다.

    **`00_test` 에는 이 현상이 없다** — 여섯 단 넘게 겹친 절이 없고 외부
    문서에도 드물다. 검사기는 `00_test` 만 본다 (D-25). 그래서 합성 증인이
    Red 를 만든다 (`once` 가 `w:sdt` 본문 블록에 쓴 것과 같은 방식).
    """
    body = "".join([_para(LONG), _para(LONG)]
                   + [_para("수준 %d 제목" % (k + 1), outline=k)
                      for k in range(8)]
                   + [_para(LONG)])
    where = _scratch()
    path = os.path.join(where, "fold_h7.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/styles.xml", STYLES)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
    return path


def check_fold(bad: list) -> None:
    """D-63 (a)② · D-85 — **접히는 것을 드러낸다.**

    Markdown 에 `#` 이 여섯까지만 있으므로 접는 것 자체는 피할 수 없다.
    요구는 **조용히 접지 않는 것**이고, `Output.folded` 가 그 자리를
    적는다. 이 검사는 세 가지를 본다.

        ① 접힌 자리가 기대와 같은가
        ② 출력에 `#######` 이 **없는가** (일곱 개를 내면 GFM 이 제목으로
           읽지 않는다)
        ③ 접힌 블록이 출력에 `######` 제목으로 **남아 있는가**
    """
    doc = parse.parse(_fold_doc())
    labels = pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc), pages=labels.pages1)
    out = emit.render(doc, labels, result)
    print()
    print("## 증인 — h7 이상 접힘 (D-63 (a)② · D-85)")
    for path, raw in out.folded:
        print("   %-20s 원래 h%d → `######`" % (path, raw))
    if not out.folded:
        print("   (접힌 자리 없음)")
    want = tuple((path, raw) for path, raw, _ in FOLD_EXPECT)
    if out.folded != want:
        bad.append("접힘 증인 — 접힌 자리가 %s 다 (기대 %s)"
                   % (list(out.folded), list(want)))
    if FOLD_FORBIDDEN in out.markdown:
        bad.append("접힘 증인 — 출력에 `%s` 가 있다" % FOLD_FORBIDDEN)
    for _path, _raw, text in FOLD_EXPECT:
        if "###### %s" % text not in out.markdown:
            bad.append("접힘 증인 — 접힌 블록이 `######` 로 나가지 않았다: %r"
                       % text)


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


def check_d134(bad: list) -> None:
    """D-134 — 신호 하나만으로는 제목이 아니다 · 선언 0 문서는 크기 순위.

    (가) 의 넷은 신호를 **하나씩만** 가진다 — 굵게와 번호가 함께인 자리는
    D-154 증인(`check_d154`)이 본다.
    """
    doc = parse.parse(_d134_doc())
    labels = pipeline.run(doc)
    got = tuple((item.path, item.level, item.source)
                for item in labels.headings)
    print()
    print("## 증인 — D-134 (제목 판정 Λ)")
    for row in got:
        print("   %-20s h%d  %s" % row)
    if not got:
        print("   (제목 없음)")
    if got != D134_EXPECT:
        bad.append("D-134 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(D134_EXPECT)))
    paths = [one[0] for one in got]
    for path, signal in D134_NOT:
        if path in paths:
            bad.append("D-134 증인 (가) — %s 하나로 제목이 됐다: %s"
                       % (signal, path))


def check_d154(bad: list) -> None:
    """D-154 — 굵게 **그리고** 점이 있는 번호(마디 1~2자리 · 목차 꼴 아님)."""
    labels = pipeline.run(parse.parse(_d154_doc()))
    got = tuple((item.path, item.level, item.source)
                for item in labels.headings)
    print()
    print("## 증인 — D-154 (굵게 + 점이 있는 번호)")
    for row in got:
        print("   %-20s h%d  %s" % row)
    if not got:
        print("   (제목 없음)")
    if got != D154_EXPECT:
        bad.append("D-154 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(D154_EXPECT)))
    paths = [one[0] for one in got]
    for path, why in D154_NOT:
        if path in paths:
            bad.append("D-154 증인 — %s 인데 제목이 됐다: %s" % (why, path))


def check_d154_size(bad: list) -> None:
    """D-154 보충 — 크기 없는 추론 제목은 크기 순위에서 본문 크기로 본다."""
    labels = pipeline.run(parse.parse(_d154_size_doc()))
    got = tuple((item.path, item.level, item.source)
                for item in labels.headings)
    print()
    print("## 증인 — D-154 보충 (크기 없는 추론 제목은 본문 크기)")
    for row in got:
        print("   %-20s h%d  %s" % row)
    if not got:
        print("   (제목 없음)")
    if got != D154_SIZE_EXPECT:
        bad.append("D-154 보충 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(D154_SIZE_EXPECT)))


def check_d144(bad: list) -> None:
    """D-144 — 문서 제목은 Title 스타일 하나 · 나머지 Title 스타일과 그 앞 추론은 문단."""
    doc = parse.parse(_d144_doc())
    labels = pipeline.run(doc)
    got = tuple((item.path, item.level, item.source)
                for item in labels.headings)
    tags = {node.path: node.tag for node in labels.refined}
    seen = tuple((path, tags.get(path, "-")) for path, _ in D144_TITLE_TAGS)
    print()
    print("## 증인 — D-144 (문서 제목 · Title 스타일 문단)")
    for path, tag in seen:
        print("   %-20s %s" % (path, tag))
    if got != D144_TITLE_EXPECT:
        bad.append("D-144 증인 — 제목 라벨이 %s 다 (기대 %s)"
                   % (list(got), list(D144_TITLE_EXPECT)))
    if seen != D144_TITLE_TAGS:
        bad.append("D-144 증인 — 태그가 %s 다 (기대 %s)"
                   % (list(seen), list(D144_TITLE_TAGS)))


def check_d144_blank(bad: list) -> None:
    """D-144 보완 (Q-107) — 글자 없는 Title 스타일 문단은 문서 제목 후보가 아니다."""
    doc = parse.parse(_d144_blank_doc())
    labels = pipeline.run(doc)
    got = tuple((item.path, item.level, item.source)
                for item in labels.headings)
    tags = {node.path: node.tag for node in labels.refined}
    seen = tuple((path, tags.get(path, "-")) for path, _ in D144_BLANK_TAGS)
    print()
    print("## 증인 — D-144 보완 (빈 Title 은 문서 제목 후보가 아니다 · Q-107)")
    for path, tag in seen:
        print("   %-20s %s" % (path, tag))
    if got != D144_BLANK_EXPECT:
        bad.append("D-144 보완 증인 — 제목 라벨이 %s 다 (기대 %s)"
                   % (list(got), list(D144_BLANK_EXPECT)))
    if seen != D144_BLANK_TAGS:
        bad.append("D-144 보완 증인 — 태그가 %s 다 (기대 %s)"
                   % (list(seen), list(D144_BLANK_TAGS)))

# ── D-155 증인의 기댓값. **글자로 적는다** (AGENTS §6.5) ────────────────
#
# 등급 문서 (`_hc_grade_doc`). 선언 제목이 0 이고 본문 크기는 `sz` 22 다. 다섯
# 문단은 번호 모양이나 서식 서명이 서로 달라 저마다 혼자인 꼴이다 (D-159).
#     body[8]   `1. 굵은 번호 절` 굵게 · sz 22       → 확정 — 점 번호 꼴 + 굵게(꼴의 서식
#               증거) · 뒤의 본문 body[9] 가 D1
#     body[10]  `굵은 머리 줄` 굵게 · sz 22          → 아님 — 번호 없는 꼴이고 본문보다 크지
#               않다. 문장 아님(C3)은 후보를 만들지 않는다 (보충 ②)
#     body[12]  `3. 색이 다른 번호 줄` 색 직접 선언   → 아님 — 서식이 B3 하나뿐이고 B3 은 꼴의
#               서식 증거가 아니다 (보충 둘째)
#     body[14]  `7.1 붙임 외톨이` keepNext · sz 22  → 약함 — 구성원 과반(1/1)의 keepNext 가
#               서식 증거 · 바로 뒤가 같거나 위인 눈금의 후보라 D1 이 없고, 쌍이 없다
#     body[15]  `9. 굵은 외톨이` 굵게 · sz 20        → 약함 — 문서 끝이라 D1 이 없고 쌍이 없다
# body[14] 를 `7.` 이 아니라 `7.1` 로 둔 것은 body[12] 와 꼴을 가르려는 것이다 —
# 같은 꼴(점 번호 한 마디 · 22 · 굵지 않음)이면 keepNext 가 1/2 로 과반이 아니어서
# 둘 다 아님이 되고, 이 줄이 재던 "약함에 `**` 를 더한다" 가 사라진다.
# 약함은 제목 라벨이 아니다 — 절을 열지 않고 `**글자**` 로 나간다. body[15] 는
# 이미 굵으므로 `**` 를 겹치지 않는다. 수준은 크기 순위이고 제목이 하나뿐이다
HC_HEADINGS = (("body[8]", 1, "inferred"),)
HC_GRADES = (
    ("body[8]", "confirmed"),
    ("body[10]", ""),
    ("body[12]", ""),
    ("body[14]", "weak"),
    ("body[15]", "weak"),
)
# (경로, 태그, `heading_grade` 속성) — 약함은 문단 태그에 실리는 속성이다
HC_TAGS = (
    ("body[8]", "heading", ""),
    ("body[10]", "text", ""),
    ("body[12]", "text", ""),
    ("body[14]", "text", "weak"),
    ("body[15]", "text", "weak"),
)
# 출력의 제목 줄 전부와 약함 두 줄
HC_HEAD_LINES = ("## 1. 굵은 번호 절",)
HC_WEAK_LINES = ("**7.1 붙임 외톨이**", "**9. 굵은 외톨이**")

# 목차 문서 (`_hc_toc_doc`).
#     body[8..10]  `가. 머리⇥3` · `나. 둘째⇥5` · `다. 셋째⇥7` — 손으로 친 목차 줄 셋
#     body[12]  `가. 머리`                  → 확정 — 목차 항목과 같은 글자(A5) · 뒤의 본문이 D1
#     body[14]  `라. 책갈피 절` + `_Toc` 책갈피 → 확정 — A4 · 뒤의 본문이 D1
# 선언 제목이 0 이라 크기 순위다 — 둘 다 본문 크기이고 번호 세그먼트가 없어 같은 칸
HC_TOC_HEADINGS = (("body[12]", 1, "inferred"), ("body[14]", 1, "inferred"))

# 번호 문서 (`_hc_number_doc`). 스타일 `Num Body` 가 `numPr` 을 건다 — 문단은
# 번호를 직접 선언하지 않는다.
#     body[8]  `큰 번호 항목` sz 32 · 스타일 사슬 번호 → 아님 — 실효 번호(보충 ③)의 자동
#              번호 꼴은 본문보다 커도 후보가 아니다 (D-159 · 지시문 2-3 의 2)
# 제목 라벨이 하나도 없다
HC_NUMBER_HEADINGS = ()

# 각주 문서 (`_hc_note_doc`). 각주의 글자가 본문보다 크다 (sz 32).
#     word/footnotes.xml 의 그 문단 → 아님 (E1 · 보충 ④) — 제목 라벨도 약함도 없다
HC_NOTE_TEXT = "각주 안 큰 글자"

# 선언 문서 (`_hc_declared_doc`).
#     body[8]  `051.221` heading 2 → 제목 그대로 (보충 ①). 선언 없는 문단이라면
#              숫자 · 기호만(E5)이라 아님이다 — 선언에는 E · X 를 걸지 않는다
HC_DECLARED_HEADINGS = (("body[8]", 1, "declared"),)

# 별표 문서 (`_hc_star_doc` · F-110).
#     body[8]  `* 기업명 가나다순 정렬` sz 32 → 약함 — 번호 없는 꼴이고 본문보다 커서
#              후보 · 짧고 문장 끝이 아니라 반대 증거가 없다 · 문서 끝이라 D1 이 없다
# 약함은 `**…**` 로 나간다. 글자 머리의 `*` 는 강조 안에서 **문장부호 앞의 `\`** 로
# 막는다(D-143 · F-84 의 정준 꼴) — 막지 않으면 `*** 기업명…**` 가 되어 CommonMark 가
# 여는 표지를 짝짓지 못한다. **막는 것은 E 다** (D-158 ③) — IR₂ 의 그 문단은 굵게
# 하나 · 그 안 글자 노드 하나이고 글자는 원문 그대로다 (`\` 가 없다 · D-122)
HC_STAR_GRADE = ("body[8]", "weak")
HC_STAR_LINE = "**\\* 기업명 가나다순 정렬**"
HC_STAR_IR2 = (("Strong", ("* 기업명 가나다순 정렬",)),)

NUMBERING = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<w:numbering xmlns:w="http://schemas.openxmlformats.org/'
             'wordprocessingml/2006/main">'
             '<w:abstractNum w:abstractNumId="0"><w:lvl w:ilvl="0">'
             '<w:start w:val="1"/><w:numFmt w:val="decimal"/>'
             '<w:lvlText w:val="%1."/></w:lvl></w:abstractNum>'
             '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
             '</w:numbering>')
STYLES_NUMBER = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
                 'wordprocessingml/2006/main">'
                 '<w:style w:type="paragraph" w:styleId="NumBody">'
                 '<w:name w:val="Num Body"/><w:pPr><w:numPr>'
                 '<w:numId w:val="1"/></w:numPr></w:pPr></w:style>'
                 '</w:styles>')
NOTE_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<Relationships xmlns="http://schemas.openxmlformats.org/'
             'package/2006/relationships"><Relationship Id="rId1" '
             'Type="http://schemas.openxmlformats.org/officeDocument/2006/'
             'relationships/footnotes" Target="footnotes.xml"/>'
             '</Relationships>')


def _write(name: str, body: str, styles: str, extra=()) -> str:
    """증인 `.docx` 하나를 쓴다. `extra` 는 `(묶음 안 경로, 글자)` 의 열이다."""
    path = os.path.join(_scratch(), name)
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/styles.xml", styles)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
        for where, data in extra:
            zf.writestr(where, data)
    return path


def _hc_grade_doc() -> str:
    """D-155 등급 증인. 긴 문단 열하나가 본문 크기(`sz` 22)와 중위 길이를 정한다."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _para("1. 굵은 번호 절", bold=True, size=22),            # body[8]
            _para(LONG, size=22),                                  # body[9]
            _para("굵은 머리 줄", bold=True, size=22),               # body[10]
            _para(LONG, size=22),                                  # body[11]
            _para("3. 색이 다른 번호 줄", color="FF0000", size=22),   # body[12]
            _para(LONG, size=22),                                  # body[13]
            _para("7.1 붙임 외톨이", keep=True, size=22),            # body[14]
            _para("9. 굵은 외톨이", bold=True, size=20),             # body[15]
        ])
    return _write("hc_grade.docx", body, STYLES_PLAIN)


def _toc_line(head: str, page: str) -> str:
    """손으로 친 목차 줄 — 글자 · `w:tab` · 쪽 번호 (필드도 `toc N` 도 없다)."""
    return ('<w:p><w:r><w:rPr><w:sz w:val="22"/></w:rPr>'
            '<w:t xml:space="preserve">%s</w:t><w:tab/>'
            '<w:t>%s</w:t></w:r></w:p>' % (head, page))


def _hc_toc_doc() -> str:
    """D-155 목차 증인 — A5(손으로 친 목차 항목) · A4(`_Toc` 책갈피)."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _toc_line("가. 머리", "3"),                             # body[8]
            _toc_line("나. 둘째", "5"),                             # body[9]
            _toc_line("다. 셋째", "7"),                             # body[10]
            _para(LONG, size=22),                                  # body[11]
            _para("가. 머리", size=22),                             # body[12]
            _para(LONG, size=22),                                  # body[13]
            '<w:p><w:bookmarkStart w:id="1" w:name="_Toc100"/>'     # body[14]
            '<w:r><w:rPr><w:sz w:val="22"/></w:rPr>'
            '<w:t xml:space="preserve">라. 책갈피 절</w:t></w:r>'
            '<w:bookmarkEnd w:id="1"/></w:p>',
            _para(LONG, size=22),                                  # body[15]
        ])
    return _write("hc_toc.docx", body, STYLES_PLAIN)


def _hc_number_doc() -> str:
    """D-155 보충 ③ 증인 — 스타일 사슬이 건 번호 + 큰 글자."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _para("큰 번호 항목", style="NumBody", size=32),          # body[8]
            _para(LONG, size=22),                                  # body[9]
        ])
    return _write("hc_number.docx", body, STYLES_NUMBER,
                  (("word/numbering.xml", NUMBERING),))


def _hc_note_doc() -> str:
    """D-155 보충 ④ 증인 — 각주 안 큰 글자. 본문의 마지막 긴 문단이 각주를 부른다."""
    run = '<w:r><w:rPr><w:sz w:val="22"/></w:rPr><w:t xml:space="preserve">%s</w:t></w:r>'
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + ['<w:p>' + run % LONG                                     # body[8]
           + '<w:r><w:footnoteReference w:id="1"/></w:r></w:p>'])
    notes = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<w:footnotes xmlns:w="http://schemas.openxmlformats.org/'
             'wordprocessingml/2006/main">'
             '<w:footnote w:id="0"><w:p><w:r><w:separator/></w:r></w:p>'
             '</w:footnote><w:footnote w:id="1"><w:p><w:r><w:rPr>'
             '<w:sz w:val="32"/></w:rPr><w:t>%s</w:t></w:r></w:p>'
             '</w:footnote></w:footnotes>' % HC_NOTE_TEXT)
    return _write("hc_note.docx", body, STYLES_PLAIN,
                  (("word/_rels/document.xml.rels", NOTE_RELS),
                   ("word/footnotes.xml", notes)))


def _hc_declared_doc() -> str:
    """D-155 보충 ① 증인 — 글자가 숫자 · 기호뿐인 선언 제목."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _para("051.221", style="Heading2"),                     # body[8]
            _para(LONG, size=22),                                  # body[9]
        ])
    return _write("hc_declared.docx", body, STYLES)


def _hc_star_doc() -> str:
    """F-110 증인 — 글자가 `* ` 로 시작하는 약함 문단 하나."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [_para("* 기업명 가나다순 정렬", size=32)])                # body[8]
    return _write("hc_star.docx", body, STYLES_PLAIN)


# ── D-159 증인의 기댓값. **글자로 적는다** (AGENTS §6.5) ────────────────
#
# 머리 낱말 문서 (`_words_doc`). 선언 제목이 0 이고 본문 크기는 `sz` 22 다.
# D-159 가 C4 머리 낱말에 더한 넷을 하나씩 굵게 둔다 — 대문자 · 소문자 ·
# 키릴. 굵게(B2) + 머리 낱말(C4)이 후보이고 뒤의 본문 문단이 D1 이다.
#     body[8]   `ARTICLE 1` 굵게   → 확정
#     body[10]  `Статья 2` 굵게    → 확정
#     body[12]  `ГЛАВА 3` 굵게     → 확정
#     body[14]  `Раздел 4` 굵게    → 확정
# 넷 다 본문 크기이고 줄 머리 번호 세그먼트가 없어 크기 순위의 같은 칸이다
WORDS_HEADINGS = (("body[8]", 1, "inferred"), ("body[10]", 1, "inferred"),
                  ("body[12]", 1, "inferred"), ("body[14]", 1, "inferred"))


def _words_doc() -> str:
    """D-159 머리 낱말 증인. 긴 문단 여덟이 본문 크기와 중위 길이를 정한다."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _para("ARTICLE 1", bold=True, size=22),               # body[8]
            _para(LONG, size=22),                                  # body[9]
            _para("Статья 2", bold=True, size=22),                # body[10]
            _para(LONG, size=22),                                  # body[11]
            _para("ГЛАВА 3", bold=True, size=22),                 # body[12]
            _para(LONG, size=22),                                  # body[13]
            _para("Раздел 4", bold=True, size=22),                # body[14]
            _para(LONG, size=22),                                  # body[15]
        ])
    return _write("words.docx", body, STYLES_PLAIN)


# 번호 끈 문서 (`_numid0_doc` · F-114). 스타일 `Num Body` 가 `numPr` 을 걸고
# 문단이 직접 `numPr` 로 그 번호를 끈다 — `numId` 0 과 `numId` 없음(빈 값).
# 목록 판정(`blocks.classify`)이 그 둘을 번호로 세지 않으므로 X3 도 걸지 않고
# 자동 번호 꼴도 아니다 (D-155 보충 ③ — 목록 판정과 같은 눈 · D-159).
#     body[8]   `번호 끈 큰 항목` numId 0 · sz 32    → 확정 — 본문보다 큰 꼴 · 뒤의 본문이 D1
#     body[10]  `번호 빈 큰 항목` numId 없음 · sz 32 → 확정 — 같은 꼴이다
# 스타일 사슬 번호를 끄지 않은 큰 문단이 아님인 것은 번호 문단 증인이 지킨다
NUMID0_HEADINGS = (("body[8]", 1, "inferred"), ("body[10]", 1, "inferred"))


def _off_para(body: str, num_id) -> str:
    """스타일 `Num Body` 의 번호를 문단 직접 `numPr` 로 끈 큰 문단 (`sz` 32).
    `num_id` 가 `None` 이면 `w:numId` 를 두지 않는다."""
    num = "" if num_id is None else '<w:numId w:val="%s"/>' % num_id
    return ('<w:p><w:pPr><w:pStyle w:val="NumBody"/><w:numPr>'
            '<w:ilvl w:val="0"/>' + num + '</w:numPr></w:pPr>'
            '<w:r><w:rPr><w:sz w:val="32"/></w:rPr>'
            '<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % body)


def _numid0_doc() -> str:
    """F-114 증인 — 스타일 번호를 끈 문단은 자동 번호 문단이 아니다."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _off_para("번호 끈 큰 항목", "0"),                       # body[8]
            _para(LONG, size=22),                                  # body[9]
            _off_para("번호 빈 큰 항목", None),                      # body[10]
            _para(LONG, size=22),                                  # body[11]
        ])
    return _write("numid0.docx", body, STYLES_NUMBER,
                  (("word/numbering.xml", NUMBERING),))


# 목차 중복 문서 (`_dup_doc` · F-111). 손으로 친 목차 줄 셋 뒤에 그 항목과
# 같은 글자의 문단 둘이 있고, 하나(`나. 둘째`)는 같은 글자의 선언 제목이 문서에
# 따로 있다 — 그 목차 항목이 가리키는 것은 선언 제목이므로 A5 를 걸지 않는다.
#     body[12]  `가. 머리`          → 확정 — A5 · 뒤의 본문이 D1 (같은 글자의 선언 없음)
#     body[14]  `나. 둘째`          → 아님 — A5 를 걸지 않고 다른 후보 신호가 없다
#     body[16]  `나. 둘째` heading 1 → 선언 제목
# 선언 제목이 있어 수준은 눈금 그대로다 — 번호 없는 추론 제목(0)과 heading 1(0)
DUP_HEADINGS = (("body[12]", 1, "inferred"), ("body[16]", 1, "declared"))


def _dup_doc() -> str:
    """F-111 증인 — A5 는 같은 글자의 선언 제목이 있는 문단에 걸지 않는다."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _toc_line("가. 머리", "3"),                             # body[8]
            _toc_line("나. 둘째", "5"),                             # body[9]
            _toc_line("다. 셋째", "7"),                             # body[10]
            _para(LONG, size=22),                                  # body[11]
            _para("가. 머리", size=22),                             # body[12]
            _para(LONG, size=22),                                  # body[13]
            _para("나. 둘째", size=22),                             # body[14]
            _para(LONG, size=22),                                  # body[15]
            _para("나. 둘째", style="Heading1"),                    # body[16]
            _para(LONG, size=22),                                  # body[17]
        ])
    return _write("dup.docx", body, STYLES_D144)


# 머리 낱말 번호 문서 (`_head_number_doc` · F-115). 머리 낱말 꼴의 번호는 머리
# 낱말 뒤의 숫자(`РАЗДЕЛ 1` → 1)이고 `제 N 장` 꼴은 낱말 안의 숫자다. 넷 다
# 굵게 · sz 22 이고 머리 낱말이 같은 둘씩 한 꼴이다(머리 낱말이 다르면 다른 꼴 —
# D-159). 굵게가 꼴의 서식 증거라 두 꼴 다 후보다. 넷이 서로 붙어 있어 D1 이
# 없다 — 바로 뒤가 같은 눈금 후보이거나 문서 끝이다. 같은 서식 서명(D2)은 쓰지
# 않으므로 남는 관계는 이웃 구성원 쌍의 번호 이어짐(D3)뿐이다.
#     body[8]   `РАЗДЕЛ 1`     → 확정 — 쌍 (1, 2) 가 이어진다 (1/1)
#     body[9]   `РАЗДЕЛ 2`     → 확정
#     body[10]  `제 7 장 총칙`  → 확정 — 쌍 (7, 8) 이 이어진다 (1/1)
#     body[11]  `제 8 장 보칙`  → 확정
# 선언 제목이 없어 수준은 크기 순위다 — 넷 다 같은 크기 · 번호 세그먼트 없음
HEAD_NUMBER_HEADINGS = (("body[8]", 1, "inferred"), ("body[10]", 1, "inferred"),
                        ("body[12]", 1, "inferred"),
                        ("body[14]", 1, "inferred"))


def _head_number_doc() -> str:
    """F-115 증인 — 머리 낱말 꼴의 번호 이어짐. 긴 문단 여덟이 본문을 정한다."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _para("РАЗДЕЛ 1", bold=True, size=22),                # body[8]
            _math_para(),                                          # body[9]
            _para("РАЗДЕЛ 2", bold=True, size=22),                # body[10]
            _math_para(),                                          # body[11]
            _para("제 7 장 총칙", bold=True, size=22),              # body[12]
            _math_para(),                                          # body[13]
            _para("제 8 장 보칙", bold=True, size=22),              # body[14]
            _math_para(),                                          # body[15]
        ])
    return _write("head_number.docx", body, STYLES_PLAIN)


# ── D-159 꼴 증인의 기댓값. **글자로 적는다** (AGENTS §6.5) ─────────────
#
# 꼴 문서 (`_class_doc`). 선언 제목이 0 이고 본문 크기는 `sz` 22 · 본문 중위
# 길이는 `LONG` 의 길이다(긴 문단이 과반이다). 꼴 = 번호 모양 × 서식 서명이고
# 판정은 꼴마다 한 번 · 구성원 모두에 같다. 과반은 절반을 넘는 것이다.
#
#   꼴 P — 점 번호 두 마디 · 굵게 (꼴의 서식 증거)
#     body[10]  `1.1 짧은 조항`         → 확정
#     body[12]  `1.2 ` + 긴 문장        → 확정 — 본문 중위보다 길어도 꼴이 정한다
#     body[14]  `1.3 짧은 조항`         → 확정 — 셋 다 뒤에 본문(D1 3/3) · 길다 1/3 ·
#                                         문장 끝 1/3
#     body[16]  `1.4 …이다.` + 그림     → 아님 — 문단 반대 증거(E6) · 꼴 통계에서 뺀다
#     body[18]  `1.5 …이다.` + 그림     → 아님 — 같다. 둘을 통계에 넣으면 문장 끝이
#                                         3/5 로 과반이 되어 P 가 막힌다
#   꼴 Q — 점 번호 세 마디 · 굵게
#     body[20]  `2.1.1 ` + 긴 이름      → 아님 — 길다 2/3 로 과반 (꼴의 반대 증거)
#     body[22]  `2.1.2 ` + 긴 이름      → 아님
#     body[24]  `2.1.3 짧은 줄`         → 아님 — 짧아도 꼴이 정한다
#     body[26]  `2.1.4 책갈피 조항` + `_Toc` 책갈피 → 확정 — A4 문단은 꼴 판정 밖에서
#               문단마다(뒤의 본문이 D1). 통계에 넣으면 길다가 2/4 로 Q 가 열린다
#   꼴 K — 점 번호 두 마디 · 굵지 않음 (서식 서명에 서식 증거가 없다)
#     body[28]  `5.1 붙임 조항` keepNext  → 확정 — keepNext 2/3 이 과반이라 서식 증거
#     body[30]  `5.2 붙임 조항` keepNext  → 확정
#     body[32]  `5.3 붙임 없는 조항`      → 확정 — keepNext 가 없어도 꼴이 정한다
#   꼴 T — 점 번호 세 마디 · 굵지 않음
#     body[34]  `6.1.1 붙임 조항` keepNext → 아님 — keepNext 1/2 은 과반이 아니다(동률)
#     body[36]  `6.1.2 붙임 없는 조항`    → 아님
#   꼴 X — 번호 없음 · sz 30 (구성원 하나짜리 꼴)
#     body[38]  `단독 큰 제목`          → 확정 — 바로 뒤의 body[39] 가 막힌 꼴의
#               구성원이라 후보 집합에 없고 글자 있는 문단으로 센다(D1). 막힌 꼴을
#               후보로 세면 같은 눈금의 후보가 D1 을 끊어 약함이 된다
#   꼴 R — 점 번호 한 마디 · 굵게
#     body[39]  `3. …이다.`             → 아님 — 문장 끝 2/3 로 과반 (꼴의 반대 증거)
#     body[41]  `4. …이다.`             → 아님
#     body[43]  `5. 문장 아닌 줄`        → 아님 — 문장이 아니어도 꼴이 정한다
#   꼴 Y — 번호 없음 · sz 26
#     body[45]  `가 큰 이름`            → 약함 — 같은 수준 후보 둘이 붙어 있고 뒤가
#     body[46]  `나 큰 이름`            → 약함   번호로 시작하지 않아 묶음 하나다(D-158).
#               묶음의 D1 은 뒤 문단 다음부터인데 문서 끝이다 · 번호 없음. 같은 서식
#               서명(D2)만으로는 확정이 아니다 — 약한 묶음은 `**…**` 한 줄이다
#
# 선언 제목이 없어 수준은 크기 순위다 — sz 30 (번호 없음) · sz 22 의 두 마디 ·
# 세 마디 차례로 1 · 2 · 3
CLASS_HEADINGS = (
    ("body[10]", 2, "inferred"), ("body[12]", 2, "inferred"),
    ("body[14]", 2, "inferred"), ("body[26]", 3, "inferred"),
    ("body[28]", 2, "inferred"), ("body[30]", 2, "inferred"),
    ("body[32]", 2, "inferred"), ("body[38]", 1, "inferred"),
)
CLASS_GRADES = (
    ("body[10]", "confirmed"), ("body[12]", "confirmed"),
    ("body[14]", "confirmed"), ("body[16]", ""), ("body[18]", ""),
    ("body[20]", ""), ("body[22]", ""), ("body[24]", ""),
    ("body[26]", "confirmed"),
    ("body[28]", "confirmed"), ("body[30]", "confirmed"),
    ("body[32]", "confirmed"), ("body[34]", ""), ("body[36]", ""),
    ("body[38]", "confirmed"),
    ("body[39]", ""), ("body[41]", ""), ("body[43]", ""),
    ("body[45]", "weak"), ("body[46]", "weak"),
)
CLASS_WEAK_LINES = ("**가 큰 이름 나 큰 이름**",)
# 본문 중위 길이(`LONG` 의 길이)보다 길고 문장으로 끝나지 않는 제목 꼴의 이름
LONG_NAME = ("아주 길게 늘여 적은 조항의 이름으로 본문 중위 길이를 넘기려고 "
             "여러 낱말을 이어 붙였지만 문장으로 끝나지 않는 줄")


def _picture_para(body: str) -> str:
    """굵은 글자 런 뒤에 그림(`wp:inline`) 하나를 품은 문단 (E6)."""
    return ('<w:p><w:r><w:rPr><w:b/><w:sz w:val="22"/></w:rPr>'
            '<w:t xml:space="preserve">%s</w:t></w:r>' % body
            + '<w:r><w:drawing><wp:inline xmlns:wp="http://schemas.'
            'openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
            '<wp:extent cx="9525" cy="9525"/><wp:docPr id="1" name="그림 1"/>'
            "</wp:inline></w:drawing></w:r></w:p>")


def _class_doc() -> str:
    """D-159 꼴 증인. 긴 문단 열이 앞에 서고 증인마다 뒤에 긴 문단을 둔다."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(10)]                 # body[0..9]
        + [
            _para("1.1 짧은 조항", bold=True, size=22),              # body[10]
            _para(LONG, size=22),                                  # body[11]
            _para("1.2 " + LONG, bold=True, size=22),              # body[12]
            _para(LONG, size=22),                                  # body[13]
            _para("1.3 짧은 조항", bold=True, size=22),              # body[14]
            _para(LONG, size=22),                                  # body[15]
            _picture_para("1.4 그림 든 조항이다."),                   # body[16]
            _para(LONG, size=22),                                  # body[17]
            _picture_para("1.5 그림 든 둘째 조항이다."),               # body[18]
            _para(LONG, size=22),                                  # body[19]
            _para("2.1.1 " + LONG_NAME, bold=True, size=22),       # body[20]
            _para(LONG, size=22),                                  # body[21]
            _para("2.1.2 " + LONG_NAME, bold=True, size=22),       # body[22]
            _para(LONG, size=22),                                  # body[23]
            _para("2.1.3 짧은 줄", bold=True, size=22),              # body[24]
            _para(LONG, size=22),                                  # body[25]
            '<w:p><w:bookmarkStart w:id="2" w:name="_Toc200"/>'     # body[26]
            '<w:r><w:rPr><w:b/><w:sz w:val="22"/></w:rPr>'
            '<w:t xml:space="preserve">2.1.4 책갈피 조항</w:t></w:r>'
            '<w:bookmarkEnd w:id="2"/></w:p>',
            _para(LONG, size=22),                                  # body[27]
            _para("5.1 붙임 조항", keep=True, size=22),              # body[28]
            _para(LONG, size=22),                                  # body[29]
            _para("5.2 붙임 조항", keep=True, size=22),              # body[30]
            _para(LONG, size=22),                                  # body[31]
            _para("5.3 붙임 없는 조항", size=22),                    # body[32]
            _para(LONG, size=22),                                  # body[33]
            _para("6.1.1 붙임 조항", keep=True, size=22),            # body[34]
            _para(LONG, size=22),                                  # body[35]
            _para("6.1.2 붙임 없는 조항", size=22),                  # body[36]
            _para(LONG, size=22),                                  # body[37]
            _para("단독 큰 제목", size=30),                          # body[38]
            _para("3. 문장으로 끝나는 짧은 줄이다.", bold=True,       # body[39]
                  size=22),
            _para(LONG, size=22),                                  # body[40]
            _para("4. 문장으로 끝나는 둘째 줄이다.", bold=True,       # body[41]
                  size=22),
            _para(LONG, size=22),                                  # body[42]
            _para("5. 문장 아닌 줄", bold=True, size=22),            # body[43]
            _para(LONG, size=22),                                  # body[44]
            _para("가 큰 이름", size=26),                            # body[45]
            _para("나 큰 이름", size=26),                            # body[46]
        ])
    return _write("classes.docx", body, STYLES_PLAIN)


# ── D-158 증인의 기댓값 — 묶기. **글자로 적는다** (AGENTS §6.5) ──────────
#
# 묶음 문서 가 (`_join_doc`). 선언 제목이 0 이라 수준은 크기 순위이고 본문 크기는
# `sz` 22 다. 번호가 없거나 한 마디라 후보의 눈금은 모두 0 이다 — D1 은 바로 뒤의
# 후보가 끊는다. 꼴 다섯(번호 모양 × 서식 서명)이 저마다 다르다.
#   꼴 K1 — sz 28 · 굵게 · 가운데
#     body[8]   `OPERATING AGREEMENT FOR`  ┐ 사이에 빈 문단(body[9])만 있어 붙어 있다 ·
#     body[10]  `LAW FIRM L.L.C.`          ┘ 같은 수준 둘 · 뒤가 번호로 시작하지 않는다 →
#               묶음. 묶기 전에는 둘 다 약함(D1 1/2)이고 묶음은 확정이다 — 묶음의 D1 은
#               뒤 문단 다음(body[11] 본문)부터다 · 뒤 문단은 꼴의 통계에서 빠진다 ·
#               문장 끝(C3)은 앞 문단의 값이다(뒤 문단이 `.` 로 끝나도 문장 끝이 아니다)
#   꼴 K2 — sz 26 · 굵게
#     body[12]  `Schedule of Members`  ┐ 묶음 · 뒤 문단 다음이 바로 후보(body[14])라
#     body[13]  `Member Roster`        ┘ D1 이 없어 약함 — 굵은 문단 한 줄
#   꼴 K3 — 점 번호 한 마디 · sz 28 · 굵게 · 가운데 (K1 과 같은 수준)
#     body[14]  `1. Definitions`  → 확정 (D1 2/3)
#     body[16]  `2. Purpose`      ┐ 같은 수준 둘이 붙어 있지만 뒤가 번호로 시작한다 →
#     body[17]  `3. Scope`        ┘ 묶지 않는다. 등급은 둘 다 확정인데 `2. Purpose` 의
#               절은 비어 있어(바로 뒤가 같은 수준 제목) 내린다 — 굵은 문단 (D-158 ②)
#   꼴 K4 — sz 24 · 굵게
#     body[19..21]  `Alpha Item` · `Beta Item` · `Gamma Item` → 같은 수준 셋이 이어져
#               묶지 않는다 — 셋 다 약함(D1 1/3)
#   꼴 K5 — sz 32 · 가운데
#     body[23]  `Housing Program`     ┐ 묶음 — 뒤 문단을 꼴의 통계에서 빼면 문장 끝이
#     body[24]  `Photo Release Form`  ┘ 2/3(body[26] · body[28])로 과반이 되어 꼴이
#     body[26]  `First notice applies.`    막힌다 → 묶음은 아님 — **묶지 않고 두 문단
#     body[28]  `Second notice applies.`   그대로** 낸다(감독 결정). 꼴의 구성원 넷이 다
#               아님이다. 묶기 전에는 문장 끝 2/4(동률)라 열려 있어 넷 다 확정이었다
JOIN_GRADES = (
    ("body[8]", "confirmed", "body[10]", ""),
    ("body[10]", "confirmed", "", "body[8]"),
    ("body[12]", "weak", "body[13]", ""),
    ("body[13]", "weak", "", "body[12]"),
    ("body[14]", "confirmed", "", ""),
    ("body[16]", "weak", "", ""),
    ("body[17]", "confirmed", "", ""),
    ("body[19]", "weak", "", ""), ("body[20]", "weak", "", ""),
    ("body[21]", "weak", "", ""),
    ("body[23]", "", "", ""), ("body[24]", "", "", ""),
    ("body[26]", "", "", ""), ("body[28]", "", "", ""),
)
# (경로, 태그, 묶음 속성) — 앞 문단은 `join_next`, 뒤 문단은 `join_prev`
JOIN_TAGS = (
    ("body[8]", "heading", ("join_next", "body[10]")),
    ("body[10]", "text", ("join_prev", "body[8]")),
    ("body[12]", "text", ("join_next", "body[13]")),
    ("body[13]", "text", ("join_prev", "body[12]")),
)
# 출력 — 제목 줄 전부 · 굵은 문단 줄 전부 · K5 의 네 줄
JOIN_HEAD_LINES = ("## OPERATING AGREEMENT FOR LAW FIRM L.L.C.",
                   "## 1. Definitions", "## 3. Scope")
JOIN_WEAK_LINES = ("**Schedule of Members Member Roster**", "**2. Purpose**",
                   "**Alpha Item**", "**Beta Item**", "**Gamma Item**")
JOIN_PLAIN_LINES = ("Housing Program", "Photo Release Form",
                    "First notice applies.", "Second notice applies.")
# IR₂ — 묶음의 블록은 앞 문단을 가리키고, 뒤 문단의 글자는 뒤 문단의 잎을 가리킨다.
# 뒤 문단을 가리키는 블록은 없다 — 뒤 문단의 글자는 정확히 한 번 나간다
JOIN_SRC = (("body[8]", "Heading", "body[10]", "LAW FIRM L.L.C."),
            ("body[12]", "Paragraph", "body[13]", "Member Roster"))

# 묶음 문서 나 (`_join_declared_doc`). 선언 `heading 2` 의 눈금은 1 이고 점 번호 두
# 마디(`1.1`)의 눈금도 1 이라 같은 수준이다.
#     body[8] + body[9]    `Приложение Г` · `Шкалы оценки` 둘 다 선언 → 묶음 · 확정
#     body[11] + body[12]  `1.1 Mixed Name`(추론 — 점 번호 꼴 · 굵게) · `Notes on Terms`
#                          (선언) → 묶음 · 하나가 선언이라 확정. 앞 문단은 번호가 있어도 된다
#     body[14..16]         `Lone Heading` · 글자 없는 선언 제목 · `Next Heading` → 글자 없는
#                          선언 제목도 연속의 후보라 셋이 이어진다 → 묶지 않는다. 글자 없는
#                          제목은 절을 열지 않고 내용도 아니라 `Lone Heading` 의 절은 비어
#                          내린다 — 굵은 문단 (D-158 ②)
JOIN_DECLARED_HEADINGS = (("body[8]", 1, "declared"), ("body[11]", 1, "inferred"),
                          ("body[15]", 1, "declared"), ("body[16]", 1, "declared"))
JOIN_DECLARED_LINES = ("## Приложение Г Шкалы оценки",
                       "## 1.1 Mixed Name Notes on Terms",
                       "## Next Heading")


def _join_doc() -> str:
    """D-158 묶음 증인 가 — 선언 제목이 없는 문서."""
    k1 = dict(size=28, bold=True, center=True)
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _para("OPERATING AGREEMENT FOR", **k1),                 # body[8]
            "<w:p/>",                                               # body[9]
            _para("LAW FIRM L.L.C.", **k1),                         # body[10]
            _para(LONG, size=22),                                  # body[11]
            _para("Schedule of Members", size=26, bold=True),       # body[12]
            _para("Member Roster", size=26, bold=True),             # body[13]
            _para("1. Definitions", **k1),                          # body[14]
            _para(LONG, size=22),                                  # body[15]
            _para("2. Purpose", **k1),                              # body[16]
            _para("3. Scope", **k1),                                # body[17]
            _para(LONG, size=22),                                  # body[18]
            _para("Alpha Item", size=24, bold=True),                # body[19]
            _para("Beta Item", size=24, bold=True),                 # body[20]
            _para("Gamma Item", size=24, bold=True),                # body[21]
            _para(LONG, size=22),                                  # body[22]
            _para("Housing Program", size=32, center=True),         # body[23]
            _para("Photo Release Form", size=32, center=True),      # body[24]
            _para(LONG, size=22),                                  # body[25]
            _para("First notice applies.", size=32, center=True),   # body[26]
            _para(LONG, size=22),                                  # body[27]
            _para("Second notice applies.", size=32, center=True),  # body[28]
            _para(LONG, size=22),                                  # body[29]
        ])
    return _write("join.docx", body, STYLES_PLAIN)


def _join_declared_doc() -> str:
    """D-158 묶음 증인 나 — 선언 제목이 있는 문서."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _para("Приложение Г", style="Heading2"),               # body[8]
            _para("Шкалы оценки", style="Heading2"),               # body[9]
            _para(LONG, size=22),                                  # body[10]
            _para("1.1 Mixed Name", bold=True, size=22),            # body[11]
            _para("Notes on Terms", style="Heading2"),              # body[12]
            _para(LONG, size=22),                                  # body[13]
            _para("Lone Heading", style="Heading2"),                # body[14]
            '<w:p><w:pPr><w:pStyle w:val="Heading2"/></w:pPr></w:p>',  # body[15]
            _para("Next Heading", style="Heading2"),                # body[16]
            _para(LONG, size=22),                                  # body[17]
        ])
    return _write("join_declared.docx", body, STYLES)


# ── D-158 · D-161 증인의 기댓값 — 빈 절 내리기. **글자로 적는다** ──────
#
# 내림 문서 (`_empty_doc`). 선언은 `outlineLvl` 0 · 1 (눈금 0 · 1 → h1 · h2)이고
# 추론 제목 `030.1—Interpretation` 은 줄표 번호 두 마디라 눈금 1 이다.
#     body[8]   o0 `Part A`               → 남는다 — 바로 뒤가 더 깊은 제목(하위 절을 담았다)
#     body[9]   o1 `Section A1`           → 남는다 — 뒤에 본문
#     body[11]  o1 `2.4.2 First Item`     ┐ 같은 수준 셋이 이어진다 — 셋 다 내린다. 차례대로
#     body[12]  o1 `2.4.3 Second Item`    │ 내리면 `2.4.3` 이 내려간 `2.4.4` 를 내용으로 얻어
#     body[13]  o1 `2.4.4 Third Item`     ┘ 남는다 — 내리기 전의 트리에서 한꺼번에 정한다
#     body[14]  o0 `3. Next Part`         → 남는다
#     body[16]  o1 `Commercial Division`      ┐ 묶음(선언 둘) · 바로 뒤가 위 수준 제목이라
#     body[17]  o1 `Commercial Transactions`  ┘ 비었다 → 묶음째 내린다 — 굵은 문단 한 줄
#     body[18]  o0 `4. Closing Part`      → 남는다
#     body[20]  o1 `Subclass 030—Bridging C` → **남는다** — 바로 뒤가 같은 수준 **추론**
#               제목이다. 선언 제목의 절은 선언 제목만 닫는다 (D-161)
#     body[21]  `030.1—Interpretation` 굵게 · sz 28 → 추론 확정 · 남는다
#     body[23]  o1 `* Starred Note`       → 내린다 — 바로 뒤가 같은 수준 선언 제목(번호로
#               시작해 묶지 않는다) · 글자 머리 `*` 는 막는다 (F-110)
#     body[24]  o1 `5.1 Numbered Next`    → 남는다
#     body[26]  o0 `Partly` 굵게 + ` bold words` → 내린다 — 바로 뒤가 같은 수준 제목(번호로
#               시작해 묶지 않는다). 줄 전체가 굵으므로 안의 일부 굵게는 푼다 — 겹치면
#               `****Partly** bold words**` 다
#     body[27]  o0 `6. Last Part`         → 내린다 — 문서 끝
EMPTY_GRADES = (
    ("body[8]", "confirmed", ""), ("body[9]", "confirmed", ""),
    ("body[11]", "weak", "empty"), ("body[12]", "weak", "empty"),
    ("body[13]", "weak", "empty"), ("body[14]", "confirmed", ""),
    ("body[16]", "weak", "empty"), ("body[17]", "weak", "empty"),
    ("body[18]", "confirmed", ""), ("body[20]", "confirmed", ""),
    ("body[21]", "confirmed", ""), ("body[23]", "weak", "empty"),
    ("body[24]", "confirmed", ""), ("body[26]", "weak", "empty"),
    ("body[27]", "weak", "empty"),
)
EMPTY_HEADINGS = (
    ("body[8]", 1, "declared"), ("body[9]", 2, "declared"),
    ("body[14]", 1, "declared"), ("body[18]", 1, "declared"),
    ("body[20]", 2, "declared"), ("body[21]", 2, "inferred"),
    ("body[24]", 2, "declared"),
)
# (경로, 태그, 약함 사유) — 내린 제목은 약함과 같은 모양이고 사유가 `empty` 다
EMPTY_TAGS = (("body[11]", "text", "empty"), ("body[16]", "text", "empty"),
              ("body[27]", "text", "empty"), ("body[20]", "heading", ""))
EMPTY_HEAD_LINES = ("## Part A", "### Section A1", "## 3. Next Part",
                    "## 4. Closing Part", "### Subclass 030—Bridging C",
                    "### 030.1—Interpretation", "### 5.1 Numbered Next")
EMPTY_WEAK_LINES = ("**2.4.2 First Item**", "**2.4.3 Second Item**",
                    "**2.4.4 Third Item**",
                    "**Commercial Division Commercial Transactions**",
                    "**\\* Starred Note**", "**Partly bold words**",
                    "**6. Last Part**")


def _empty_doc() -> str:
    """D-158 ② · D-161 증인 — 빈 절 내리기. 선언은 `outlineLvl` 이다."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _para("Part A", outline=0),                             # body[8]
            _para("Section A1", outline=1),                         # body[9]
            _para(LONG, size=22),                                  # body[10]
            _para("2.4.2 First Item", outline=1),                   # body[11]
            _para("2.4.3 Second Item", outline=1),                  # body[12]
            _para("2.4.4 Third Item", outline=1),                   # body[13]
            _para("3. Next Part", outline=0),                       # body[14]
            _para(LONG, size=22),                                  # body[15]
            _para("Commercial Division", outline=1),                # body[16]
            _para("Commercial Transactions", outline=1),            # body[17]
            _para("4. Closing Part", outline=0),                    # body[18]
            _para(LONG, size=22),                                  # body[19]
            _para("Subclass 030—Bridging C", outline=1),            # body[20]
            _para("030.1—Interpretation", bold=True, size=28),      # body[21]
            _para(LONG, size=22),                                  # body[22]
            _para("* Starred Note", outline=1),                     # body[23]
            _para("5.1 Numbered Next", outline=1),                  # body[24]
            _para(LONG, size=22),                                  # body[25]
            '<w:p><w:pPr><w:outlineLvl w:val="0"/></w:pPr>'          # body[26]
            '<w:r><w:rPr><w:b/></w:rPr><w:t>Partly</w:t></w:r>'
            '<w:r><w:t xml:space="preserve"> bold words</w:t></w:r></w:p>',
            _para("6. Last Part", outline=0),                       # body[27]
        ])
    return _write("empty.docx", body, STYLES_PLAIN)


# ── F-116 증인의 기댓값. **글자로 적는다** (AGENTS §6.5) ────────────────
#
# 세 문서 모두 본문 크기는 `sz` 22 · 본문 중위 길이는 `LONG` 의 길이다. 줄표
# 번호 문단은 굵게 · `sz` 28 — 점 번호 꼴(C1)이 아니라 `none` 꼴이고 본문보다
# 커서 꼴 후보다.
#
# 눈금 문서 (`_dash_tier_doc`). 번호 `030.N` 은 마디 둘이라 눈금 1 이다 (깊이
# d → 눈금 d − 1). 앞 다섯 문단의 줄표가 저마다 다르다 — 줄표 하나를 빼면 그
# 문단만 번호 없음(눈금 0)이 된다. 여섯째는 줄표 뒤가 문장부호다 — 줄표 뒤에
# 올 것은 공백도 숫자도 아닌 글자이고 문장부호도 든다. 여섯 다 뒤에 본문이
# 있어 확정(D1)이다.
#     body[8]   `Schedule 2—Provisions` heading 1      → 눈금 0 · h1
#     body[9]   `Subclass 030—Bridging C` heading 2    → 눈금 1 · h2
#     body[10]  `030.1—Interpretation`  U+2014          → 눈금 1 · h2
#     body[12]  `030.2–Primary criteria`  U+2013        → 눈금 1 · h2
#     body[14]  `030.3-Secondary criteria`  U+002D      → 눈금 1 · h2
#     body[16]  `030.4‐Circumstances`  U+2010           → 눈금 1 · h2
#     body[18]  `030.5‑When visa is in effect`  U+2011  → 눈금 1 · h2
#     body[20]  `030.6—[No criteria]`  줄표 뒤 문장부호  → 눈금 1 · h2
# 번호를 읽지 못하면 눈금 0 이라 선언 `heading 2` 위의 h1 이 된다
DASH_TIERS = (("body[10]", 1), ("body[12]", 1), ("body[14]", 1),
              ("body[16]", 1), ("body[18]", 1), ("body[20]", 1))
DASH_HEADINGS = (
    ("body[8]", 1, "declared"), ("body[9]", 2, "declared"),
    ("body[10]", 2, "inferred"), ("body[12]", 2, "inferred"),
    ("body[14]", 2, "inferred"), ("body[16]", 2, "inferred"),
    ("body[18]", 2, "inferred"), ("body[20]", 2, "inferred"),
)
STYLES_DASH = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
               'wordprocessingml/2006/main">'
               '<w:style w:styleId="Heading1"><w:name w:val="heading 1"/>'
               '</w:style>'
               '<w:style w:styleId="Heading2"><w:name w:val="heading 2"/>'
               '</w:style></w:styles>')

# 범위 문서 (`_dash_range_doc`). 줄표 뒤가 숫자인 둘은 번호가 아니다 — 눈금 0 이고
# D3 를 갖지 않는다. 그 둘을 점 번호 `1.` 과 `2.`(굵게 · 한 꼴) 사이에 둔다.
# 번호가 없으면 D3 가 건너뛰므로 `1.` 과 `2.` 가 서로 같은 깊이의 가장 가까운
# 후보가 되어 이어진다. 둘 가운데 하나라도 번호로 읽히면(`1–2` → 1 ·
# `2024-2025` → 2024) 그것이 가장 가까운 후보가 되어 `1.` 이나 `2.` 의 D3 가
# 끊긴다. 넷 다 뒤에 본문이 있어 등급은 D3 와 무관하게 확정이다.
#     body[8]   `1. Scope`               → D3
#     body[10]  `1–2 years`              → 눈금 0 · D3 없음
#     body[12]  `2024-2025 Annual Plan`  → 눈금 0 · D3 없음
#     body[14]  `2. Terms`               → D3
RANGE_D3 = (("body[8]", True), ("body[10]", False), ("body[12]", False),
            ("body[14]", True))
RANGE_TIERS = (("body[10]", 0), ("body[12]", 0))

# 이어짐 문서 (`_dash_d3_doc`). 한 꼴(굵게 · `sz` 28 · `none`)의 구성원 둘 뒤에
# 저마다 수식 문단을 둔다 — 절을 채우지만(D-158 의 내용) 글자가 없어 D1 을 주지
# 않으므로 앞의 것은 다음 후보까지 · 뒤의 것은 문서 끝까지 D1 이 없다 — 0/2
# 다. 이웃 구성원 쌍 (155.6, 155.7) 이 이어져(앞 마디 같음 · 마지막 마디 1 차이)
# 1/1 로 과반이다 → 둘 다 확정. 번호를 읽지 못하면 쌍이 0/1 이라 약함이다.
# 선언 제목이 없어 수준은 크기 순위다 — 같은 크기 · 같은 눈금이라 둘 다 h1
CONT_GRADES = (("body[8]", "confirmed"), ("body[10]", "confirmed"))
CONT_HEADINGS = (("body[8]", 1, "inferred"), ("body[10]", 1, "inferred"))


def _dash_tier_doc() -> str:
    """F-116 눈금 증인 — 선언 제목 둘 뒤에 줄표 번호 문단 여섯."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _para("Schedule 2\u2014Provisions", style="Heading1"),  # body[8]
            _para("Subclass 030\u2014Bridging C",                   # body[9]
                  style="Heading2"),
            _para("030.1\u2014Interpretation", bold=True, size=28),  # body[10]
            _para(LONG, size=22),                                  # body[11]
            _para("030.2\u2013Primary criteria", bold=True,         # body[12]
                  size=28),
            _para(LONG, size=22),                                  # body[13]
            _para("030.3-Secondary criteria", bold=True, size=28),  # body[14]
            _para(LONG, size=22),                                  # body[15]
            _para("030.4\u2010Circumstances", bold=True, size=28),  # body[16]
            _para(LONG, size=22),                                  # body[17]
            _para("030.5\u2011When visa is in effect", bold=True,   # body[18]
                  size=28),
            _para(LONG, size=22),                                  # body[19]
            _para("030.6\u2014[No criteria]", bold=True, size=28),  # body[20]
            _para(LONG, size=22),                                  # body[21]
        ])
    return _write("dash_tier.docx", body, STYLES_DASH)


def _dash_range_doc() -> str:
    """F-116 범위 증인 — 줄표 뒤가 숫자인 문단은 번호가 아니다."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _para("1. Scope", bold=True, size=22),                  # body[8]
            _para(LONG, size=22),                                  # body[9]
            _para("1\u20132 years", bold=True, size=28),            # body[10]
            _para(LONG, size=22),                                  # body[11]
            _para("2024-2025 Annual Plan", bold=True, size=28),     # body[12]
            _para(LONG, size=22),                                  # body[13]
            _para("2. Terms", bold=True, size=22),                  # body[14]
            _para(LONG, size=22),                                  # body[15]
        ])
    return _write("dash_range.docx", body, STYLES_PLAIN)


def _dash_d3_doc() -> str:
    """F-116 이어짐 증인 — 줄표 번호 문단 둘 · 뒤마다 수식 문단 (D1 없음)."""
    body = "".join(
        [_para(LONG, size=22) for _ in range(8)]                  # body[0..7]
        + [
            _para("155.6\u2014Conditions", bold=True, size=28),     # body[8]
            _math_para(),                                          # body[9]
            _para("155.7\u2014Visa period", bold=True, size=28),    # body[10]
            _math_para(),                                          # body[11]
        ])
    return _write("dash_d3.docx", body, STYLES_PLAIN)


def _heads(labels):
    return tuple((item.path, item.level, item.source)
                 for item in labels.headings)


def check_hc(bad: list) -> None:
    """D-155 — 후보 · 등급 · 약함 출력 · 보충 넷 · 보충 둘째."""
    print()
    print("## 증인 — D-155 (제목 후보와 세 등급)")

    path = _hc_grade_doc()
    labels = pipeline.run(parse.parse(path))
    got = _heads(labels)
    grades = {item.path: item.grade for item in labels.grades}
    seen = tuple((one, grades.get(one, "-")) for one, _ in HC_GRADES)
    nodes = {node.path: node for node in labels.refined}
    tags = tuple((one, nodes[one].tag if one in nodes else "-",
                  dict(nodes[one].attrs).get("heading_grade", "")
                  if one in nodes else "")
                 for one, _, _ in HC_TAGS)
    lines = convert(path)[0].split("\n")
    heads = tuple(line for line in lines if line.startswith("#"))
    for one, grade in seen:
        print("   등급  %-12s %s" % (one, grade or "아님"))
    for line in heads + tuple(line for line in lines if line in HC_WEAK_LINES):
        print("   출력  %s" % line)
    if got != HC_HEADINGS:
        bad.append("D-155 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(HC_HEADINGS)))
    if seen != HC_GRADES:
        bad.append("D-155 증인 — 등급이 %s 다 (기대 %s)"
                   % (list(seen), list(HC_GRADES)))
    if tags != HC_TAGS:
        bad.append("D-155 증인 — 태그가 %s 다 (기대 %s)"
                   % (list(tags), list(HC_TAGS)))
    if heads != HC_HEAD_LINES:
        bad.append("D-155 증인 — 출력의 제목 줄이 %s 다 (기대 %s)"
                   % (list(heads), list(HC_HEAD_LINES)))
    for line in HC_WEAK_LINES:
        if line not in lines:
            bad.append("D-155 증인 — 약함 줄 %r 가 출력에 없다" % line)
    if any("****" in line for line in lines):
        bad.append("D-155 증인 — 출력에 `****` 가 있다 (굵게를 겹쳤다)")

    got = _heads(pipeline.run(parse.parse(_hc_toc_doc())))
    print("   목차  %s" % (list(got),))
    if got != HC_TOC_HEADINGS:
        bad.append("D-155 목차 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(HC_TOC_HEADINGS)))

    got = _heads(pipeline.run(parse.parse(_hc_number_doc())))
    print("   번호  %s" % (list(got),))
    if got != HC_NUMBER_HEADINGS:
        bad.append("D-155 보충 ③ 증인 — 스타일 사슬 번호 문단이 제목이 됐다: %s"
                   % (list(got),))

    labels = pipeline.run(parse.parse(_hc_note_doc()))
    notes = [node for node in labels.refined
             if node.path.startswith("word/footnotes.xml")]
    print("   각주  %s" % ([(node.path, node.tag, node.attrs)
                           for node in notes if node.text],))
    if not any(node.text == HC_NOTE_TEXT for node in notes):
        bad.append("D-155 보충 ④ 증인 — 각주 문단을 읽지 못했다 (증인이 비었다)")
    if any(node.tag in ("heading", "title")
           or dict(node.attrs).get("heading_grade") for node in notes):
        bad.append("D-155 보충 ④ 증인 — 각주 문단이 제목이나 약함이 됐다")
    if any(item.path.startswith("word/footnotes.xml") and item.grade
           for item in labels.grades):
        bad.append("D-155 보충 ④ 증인 — 각주 문단이 등급을 받았다")

    got = _heads(pipeline.run(parse.parse(_hc_declared_doc())))
    print("   선언  %s" % (list(got),))
    if got != HC_DECLARED_HEADINGS:
        bad.append("D-155 보충 ① 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(HC_DECLARED_HEADINGS)))


def check_star(bad: list) -> None:
    """F-110 — 약함 문단 글자 머리의 `*` 는 강조 안에서 막는다 · 막는 것은 E 다."""
    path = _hc_star_doc()
    labels = pipeline.run(parse.parse(path))
    grades = {item.path: item.grade for item in labels.grades}
    seen = (HC_STAR_GRADE[0], grades.get(HC_STAR_GRADE[0], "-"))
    made, markdown = _lowered(path)
    lines = [line for line in markdown.split("\n") if line.strip()]
    shape = tuple((type(node).__name__,
                   tuple(getattr(kid, "text", "") for kid in node.inlines))
                  for block in made.blocks if block.src == HC_STAR_GRADE[0]
                  for node in block.inlines)
    print("   별표  %s %s · %s · IR₂ %s"
          % (seen[0], seen[1] or "아님", lines[-1], shape))
    if seen != HC_STAR_GRADE:
        bad.append("F-110 증인 — 등급이 %s 다 (기대 %s)" % (seen, HC_STAR_GRADE))
    if lines[-1] != HC_STAR_LINE:
        bad.append("F-110 증인 — 약함 줄이 %r 다 (기대 %r)"
                   % (lines[-1], HC_STAR_LINE))
    if shape != HC_STAR_IR2:
        bad.append("F-110 증인 — IR₂ 가 %s 다 (기대 %s — 글자 노드는 원문 "
                   "글자 그대로 · 막음은 E 가 한다)" % (shape, HC_STAR_IR2))


def check_words(bad: list) -> None:
    """D-159 — C4 머리 낱말에 `Article` · `Статья` · `Глава` · `Раздел`."""
    labels = pipeline.run(parse.parse(_words_doc()))
    got = _heads(labels)
    signals = {item.path: item.signals for item in labels.grades}
    print()
    print("## 증인 — D-159 (C4 머리 낱말 넷)")
    for row in got:
        print("   %-20s h%d  %s" % row)
    if not got:
        print("   (제목 없음)")
    if got != WORDS_HEADINGS:
        bad.append("D-159 머리 낱말 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(WORDS_HEADINGS)))
    for path, _, _ in WORDS_HEADINGS:
        if "C4" not in signals.get(path, ()):
            bad.append("D-159 머리 낱말 증인 — %s 에 C4 가 없다" % path)


def check_numid0(bad: list) -> None:
    """F-114 — `numId` 빈 값 · 0 은 번호가 아니다 (X3 의 눈 = 목록 판정의 눈)."""
    labels = pipeline.run(parse.parse(_numid0_doc()))
    got = _heads(labels)
    signals = {item.path: item.signals for item in labels.grades}
    print()
    print("## 증인 — F-114 (번호를 끈 문단은 자동 번호가 아니다)")
    for row in got:
        print("   %-20s h%d  %s" % row)
    if not got:
        print("   (제목 없음)")
    if got != NUMID0_HEADINGS:
        bad.append("F-114 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(NUMID0_HEADINGS)))
    for path, _, _ in NUMID0_HEADINGS:
        if "X3" in signals.get(path, ()):
            bad.append("F-114 증인 — 번호를 끈 %s 에 X3 가 걸렸다" % path)


def check_dup(bad: list) -> None:
    """F-111 — A5 는 같은 글자의 선언 제목이 문서에 있는 문단에 걸지 않는다."""
    labels = pipeline.run(parse.parse(_dup_doc()))
    got = _heads(labels)
    signals = {item.path: item.signals for item in labels.grades}
    print()
    print("## 증인 — F-111 (A5 와 같은 글자의 선언 제목)")
    for row in got:
        print("   %-20s h%d  %s" % row)
    if got != DUP_HEADINGS:
        bad.append("F-111 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(DUP_HEADINGS)))
    if "A5" not in signals.get("body[12]", ()):
        bad.append("F-111 증인 — 같은 글자의 선언 제목이 없는 body[12] 에 A5 가"
                   " 없다")
    if "A5" in signals.get("body[14]", ()):
        bad.append("F-111 증인 — 같은 글자의 선언 제목이 있는 body[14] 에 A5 가"
                   " 걸렸다")


def check_head_number(bad: list) -> None:
    """F-115 — 머리 낱말 꼴의 번호는 머리 낱말 뒤의 숫자로 읽는다 (D3)."""
    labels = pipeline.run(parse.parse(_head_number_doc()))
    got = _heads(labels)
    signals = {item.path: item.signals for item in labels.grades}
    print()
    print("## 증인 — F-115 (머리 낱말 꼴의 번호 이어짐)")
    for row in got:
        print("   %-20s h%d  %s" % row)
    if not got:
        print("   (제목 없음)")
    if got != HEAD_NUMBER_HEADINGS:
        bad.append("F-115 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(HEAD_NUMBER_HEADINGS)))
    for path, _, _ in HEAD_NUMBER_HEADINGS:
        if "D3" not in signals.get(path, ()):
            bad.append("F-115 증인 — %s 에 D3 가 없다" % path)


def check_classes(bad: list) -> None:
    """D-159 — 꼴 단위 판정 (지시문 2절 · 보충 셋째)."""
    path = _class_doc()
    labels = pipeline.run(parse.parse(path))
    got = _heads(labels)
    grades = {item.path: item.grade for item in labels.grades}
    seen = tuple((one, grades.get(one, "-")) for one, _ in CLASS_GRADES)
    lines = convert(path)[0].split("\n")
    print()
    print("## 증인 — D-159 (꼴 단위 판정)")
    for one, grade in seen:
        print("   등급  %-12s %s" % (one, grade or "아님"))
    for line in lines:
        if line in CLASS_WEAK_LINES:
            print("   출력  %s" % line)
    if got != CLASS_HEADINGS:
        bad.append("D-159 꼴 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(CLASS_HEADINGS)))
    if seen != CLASS_GRADES:
        bad.append("D-159 꼴 증인 — 등급이 %s 다 (기대 %s)"
                   % (list(seen), list(CLASS_GRADES)))
    for line in CLASS_WEAK_LINES:
        if line not in lines:
            bad.append("D-159 꼴 증인 — 약함 줄 %r 가 출력에 없다" % line)


def check_dash(bad: list) -> None:
    """F-116 — 번호 바로 뒤의 줄표도 번호의 끝이다 (줄표 뒤가 숫자면 아니다)."""
    print()
    print("## 증인 — F-116 (번호 바로 뒤의 줄표)")

    labels = pipeline.run(parse.parse(_dash_tier_doc()))
    got = _heads(labels)
    tiers = {item.path: item.tier for item in labels.grades}
    seen = tuple((one, tiers.get(one)) for one, _ in DASH_TIERS)
    for row in got:
        print("   눈금 문서  %-10s h%d  %s" % row)
    if seen != DASH_TIERS:
        bad.append("F-116 눈금 증인 — 눈금이 %s 다 (기대 %s)"
                   % (list(seen), list(DASH_TIERS)))
    if got != DASH_HEADINGS:
        bad.append("F-116 눈금 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(DASH_HEADINGS)))

    labels = pipeline.run(parse.parse(_dash_range_doc()))
    tiers = {item.path: item.tier for item in labels.grades}
    signals = {item.path: item.signals for item in labels.grades}
    seen = tuple((one, "D3" in signals.get(one, ())) for one, _ in RANGE_D3)
    print("   범위 문서  D3 %s · 눈금 %s" % (
        list(seen), [(one, tiers.get(one)) for one, _ in RANGE_TIERS]))
    if seen != RANGE_D3:
        bad.append("F-116 범위 증인 — D3 가 %s 다 (기대 %s)"
                   % (list(seen), list(RANGE_D3)))
    seen = tuple((one, tiers.get(one)) for one, _ in RANGE_TIERS)
    if seen != RANGE_TIERS:
        bad.append("F-116 범위 증인 — 눈금이 %s 다 (기대 %s)"
                   % (list(seen), list(RANGE_TIERS)))

    labels = pipeline.run(parse.parse(_dash_d3_doc()))
    got = _heads(labels)
    grades = {item.path: item.grade for item in labels.grades}
    signals = {item.path: item.signals for item in labels.grades}
    seen = tuple((one, grades.get(one, "-")) for one, _ in CONT_GRADES)
    for one, grade in seen:
        print("   이어짐 문서  %-8s %s" % (one, grade or "아님"))
    if seen != CONT_GRADES:
        bad.append("F-116 이어짐 증인 — 등급이 %s 다 (기대 %s)"
                   % (list(seen), list(CONT_GRADES)))
    if got != CONT_HEADINGS:
        bad.append("F-116 이어짐 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(CONT_HEADINGS)))
    for path, _ in CONT_GRADES:
        if "D3" not in signals.get(path, ()):
            bad.append("F-116 이어짐 증인 — %s 에 D3 가 없다" % path)



def _lowered(path: str):
    """문서 하나 → (IR₂, 출력 글자). CLI 의 변환을 그대로 부르고 ℓ 이 낸 IR₂ 를 받아 둔다."""
    from word2md import lower
    seen = []
    plain = lower.lower

    def keep(*args, **kwargs):
        made = plain(*args, **kwargs)
        seen.append(made)
        return made

    lower.lower = keep
    try:
        markdown = convert(path)[0]
    finally:
        lower.lower = plain
    return seen[-1], markdown


def _srcs(inlines, acc):
    """인라인 열의 (src, 글자) — 강조 · 링크 안까지."""
    for node in inlines:
        if hasattr(node, "inlines"):
            _srcs(node.inlines, acc)
        elif hasattr(node, "text"):
            acc.append((node.src, node.text))
    return acc


def check_joins(bad: list) -> None:
    """D-158 — 같은 수준 제목 후보 둘을 묶는다 (지시문 2-2 · 2-5)."""
    print()
    print("## 증인 — D-158 (묶기)")
    path = _join_doc()
    labels = pipeline.run(parse.parse(path))
    grades = {item.path: item for item in labels.grades}
    seen = tuple((one, grades[one].grade,
                  getattr(grades[one], "joins", ""),
                  getattr(grades[one], "joined", ""))
                 if one in grades else (one, "-", "", "")
                 for one, _, _, _ in JOIN_GRADES)
    nodes = {node.path: node for node in labels.refined}
    tags = tuple((one, nodes[one].tag,
                  next((kv for kv in nodes[one].attrs
                        if kv[0] in ("join_next", "join_prev")), ()))
                 if one in nodes else (one, "-", ())
                 for one, _, _ in JOIN_TAGS)
    document, markdown = _lowered(path)
    lines = [line for line in markdown.split("\n") if line.strip()]
    heads = tuple(line for line in lines if line.startswith("#"))
    weak = tuple(line for line in lines if line.startswith("**"))
    plain = tuple(line for line in lines if line in JOIN_PLAIN_LINES)
    for one, grade, joins, joined in seen:
        print("   등급  %-9s %-9s %s" % (one, grade or "아님",
                                       ("+" + joins if joins else "")
                                       + ("<" + joined if joined else "")))
    for line in heads + weak:
        print("   출력  %s" % line)
    if seen != JOIN_GRADES:
        bad.append("D-158 묶음 증인 — 등급 · 묶음이 %s 다 (기대 %s)"
                   % (list(seen), list(JOIN_GRADES)))
    if tags != JOIN_TAGS:
        bad.append("D-158 묶음 증인 — 태그 · 속성이 %s 다 (기대 %s)"
                   % (list(tags), list(JOIN_TAGS)))
    if heads != JOIN_HEAD_LINES:
        bad.append("D-158 묶음 증인 — 제목 줄이 %s 다 (기대 %s)"
                   % (list(heads), list(JOIN_HEAD_LINES)))
    if weak != JOIN_WEAK_LINES:
        bad.append("D-158 묶음 증인 — 굵은 문단 줄이 %s 다 (기대 %s)"
                   % (list(weak), list(JOIN_WEAK_LINES)))
    if plain != JOIN_PLAIN_LINES:
        bad.append("D-158 묶음 증인 — 아님 묶음의 문단 줄이 %s 다 (기대 %s)"
                   % (list(plain), list(JOIN_PLAIN_LINES)))
    blocks = {block.src: block for block in document.blocks}
    for head, kind, tail, text in JOIN_SRC:
        block = blocks.get(head)
        got = (type(block).__name__ if block is not None else "-",
               "".join(t for src, t in _srcs(block.inlines, []) if src == tail)
               if block is not None else "")
        if got != (kind, text):
            bad.append("D-158 묶음 증인 — IR₂ %s 이 %s 다 (기대 %s)"
                       % (head, got, (kind, text)))
        if tail in blocks:
            bad.append("D-158 묶음 증인 — 뒤 문단 %s 을 가리키는 IR₂ 블록이 "
                       "따로 있다" % tail)

    path = _join_declared_doc()
    got = _heads(pipeline.run(parse.parse(path)))
    lines = tuple(line for line in convert(path)[0].split("\n")
                  if line.startswith("#"))
    print("   선언  %s" % (list(got),))
    for line in lines:
        print("   출력  %s" % line)
    if got != JOIN_DECLARED_HEADINGS:
        bad.append("D-158 선언 묶음 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(JOIN_DECLARED_HEADINGS)))
    if lines != JOIN_DECLARED_LINES:
        bad.append("D-158 선언 묶음 증인 — 제목 줄이 %s 다 (기대 %s)"
                   % (list(lines), list(JOIN_DECLARED_LINES)))


def check_empty(bad: list) -> None:
    """D-158 ② · D-161 — 빈 절의 제목을 내린다 (선언 제목 포함 · 한꺼번에)."""
    print()
    print("## 증인 — D-158 ② · D-161 (빈 절 내리기)")
    path = _empty_doc()
    labels = pipeline.run(parse.parse(path))
    grades = {item.path: item for item in labels.grades}
    seen = tuple((one, grades[one].grade, getattr(grades[one], "why", ""))
                 if one in grades else (one, "-", "")
                 for one, _, _ in EMPTY_GRADES)
    nodes = {node.path: node for node in labels.refined}
    tags = tuple((one, nodes[one].tag,
                  dict(nodes[one].attrs).get("heading_why", ""))
                 if one in nodes else (one, "-", "")
                 for one, _, _ in EMPTY_TAGS)
    got = _heads(labels)
    lines = [line for line in convert(path)[0].split("\n") if line.strip()]
    heads = tuple(line for line in lines if line.startswith("#"))
    weak = tuple(line for line in lines if line.startswith("**"))
    for one, grade, why in seen:
        print("   등급  %-9s %-9s %s" % (one, grade or "아님", why))
    for line in heads + weak:
        print("   출력  %s" % line)
    if seen != EMPTY_GRADES:
        bad.append("D-158 ② 증인 — 등급 · 사유가 %s 다 (기대 %s)"
                   % (list(seen), list(EMPTY_GRADES)))
    if got != EMPTY_HEADINGS:
        bad.append("D-158 ② 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(EMPTY_HEADINGS)))
    if tags != EMPTY_TAGS:
        bad.append("D-158 ② 증인 — 태그 · 사유가 %s 다 (기대 %s)"
                   % (list(tags), list(EMPTY_TAGS)))
    if heads != EMPTY_HEAD_LINES:
        bad.append("D-158 ② 증인 — 제목 줄이 %s 다 (기대 %s)"
                   % (list(heads), list(EMPTY_HEAD_LINES)))
    if weak != EMPTY_WEAK_LINES:
        bad.append("D-158 ② 증인 — 굵은 문단 줄이 %s 다 (기대 %s)"
                   % (list(weak), list(EMPTY_WEAK_LINES)))


# ── D-168 보탬 증인의 기댓값. **글자로 적는다** (AGENTS §6.5 · F-155) ───────
#
# 두 문서가 같은 styles.xml(`STYLES_DEFAULT`)을 쓴다 — 문서 기본값 `sz` 22 ·
# 기본 문단 스타일 `Normal` `sz` 32 · 사슬이 크기를 말하지 않는 알려진 스타일
# `Plain`(`basedOn` 없음). 크기는 `stats.para_size` 가 읽은 값이다 — D0 와 제목
# 판정이 함께 읽는 자리다.
#
# 본문 문서 (`_default_body_doc`). 긴 문단은 스타일을 가리키지 않으므로 그
# 크기가 기본 문단 스타일의 32 이고 D0 의 본문 크기도 32 다.
#     body[8]   `가 작은 짧은 줄` 직접 sz 28  → 아님 — 본문보다 작다
#     body[10]  `나 큰 짧은 줄` 직접 sz 40    → 확정 — 본문보다 크고 뒤의 본문이 D1
# 제목 문서 (`_default_head_doc`). 긴 문단은 `Plain` 이므로 크기가 없고 D0 는
# 문서 기본값 22 로 본다.
#     body[8]   `가 기본 스타일 줄` pStyle 없음          → 확정 — 크기 32
#     body[10]  `나 없는 스타일 줄` 없는 스타일 `Missing` → 확정 — 크기 32
#     body[12]  `다 알려진 스타일 줄` `Plain`            → 아님 — 크기 없음
# body[8] 과 body[10] 은 같은 꼴(번호 없음 · 32)이고 수준도 같다
DEFAULT_BODY_SIZE = 32
DEFAULT_BODY_HEADINGS = (("body[10]", 1, "inferred"),)
DEFAULT_HEAD_BODY_SIZE = 22
DEFAULT_HEAD_HEADINGS = (("body[8]", 1, "inferred"),
                         ("body[10]", 1, "inferred"))
DEFAULT_HEAD_SIZES = (("body[8]", 32), ("body[10]", 32), ("body[12]", None))
STYLES_DEFAULT = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                  '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
                  'wordprocessingml/2006/main">'
                  '<w:docDefaults><w:rPrDefault><w:rPr>'
                  '<w:sz w:val="22"/></w:rPr></w:rPrDefault></w:docDefaults>'
                  '<w:style w:type="paragraph" w:default="1" '
                  'w:styleId="Normal"><w:name w:val="Normal"/>'
                  '<w:rPr><w:sz w:val="32"/></w:rPr></w:style>'
                  '<w:style w:type="paragraph" w:styleId="Plain">'
                  '<w:name w:val="Plain"/></w:style></w:styles>')


def _default_body_doc() -> str:
    """D-168 보탬 본문 증인. 스타일 없는 긴 문단 열하나가 본문 크기를 정한다."""
    body = "".join(
        [_para(LONG) for _ in range(8)]                           # body[0..7]
        + [
            _para("가 작은 짧은 줄", size=28),                       # body[8]
            _para(LONG),                                           # body[9]
            _para("나 큰 짧은 줄", size=40),                         # body[10]
            _para(LONG),                                           # body[11]
        ])
    return _write("default_body.docx", body, STYLES_DEFAULT)


def _default_head_doc() -> str:
    """D-168 보탬 제목 증인. `Plain` 긴 문단 열하나가 본문 크기를 정한다."""
    body = "".join(
        [_para(LONG, style="Plain") for _ in range(8)]            # body[0..7]
        + [
            _para("가 기본 스타일 줄"),                              # body[8]
            _para(LONG, style="Plain"),                            # body[9]
            _para("나 없는 스타일 줄", style="Missing"),              # body[10]
            _para(LONG, style="Plain"),                            # body[11]
            _para("다 알려진 스타일 줄", style="Plain"),              # body[12]
            _para(LONG, style="Plain"),                            # body[13]
        ])
    return _write("default_head.docx", body, STYLES_DEFAULT)


def check_default_size(bad: list) -> None:
    """D-168 보탬 — D0 · 제목 판정도 기본 문단 스타일의 크기를 읽는다 (F-155)."""
    print()
    print("## 증인 — D-168 보탬 (기본 문단 스타일의 글자 크기 · F-155)")
    labels = pipeline.run(parse.parse(_default_body_doc()))
    size = labels.stats.body_size
    got = _heads(labels)
    print("   본문 문서  D0 body_size=%s  제목 %s" % (size, list(got)))
    if size != DEFAULT_BODY_SIZE:
        bad.append("D-168 보탬 본문 증인 — D0 본문 크기가 %s 다 (기대 %s)"
                   % (size, DEFAULT_BODY_SIZE))
    if got != DEFAULT_BODY_HEADINGS:
        bad.append("D-168 보탬 본문 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(DEFAULT_BODY_HEADINGS)))

    doc = parse.parse(_default_head_doc())
    labels = pipeline.run(doc)
    size = labels.stats.body_size
    got = _heads(labels)
    paras = {site.path: site.para for site in walk.paragraphs(doc)}
    sizes = tuple((path, stats.para_size(paras[path]) if path in paras
                   else "-") for path, _ in DEFAULT_HEAD_SIZES)
    print("   제목 문서  D0 body_size=%s  제목 %s" % (size, list(got)))
    print("   제목 문서  크기 %s" % (list(sizes),))
    if size != DEFAULT_HEAD_BODY_SIZE:
        bad.append("D-168 보탬 제목 증인 — D0 본문 크기가 %s 다 (기대 %s)"
                   % (size, DEFAULT_HEAD_BODY_SIZE))
    if sizes != DEFAULT_HEAD_SIZES:
        bad.append("D-168 보탬 제목 증인 — 문단 크기가 %s 다 (기대 %s)"
                   % (list(sizes), list(DEFAULT_HEAD_SIZES)))
    if got != DEFAULT_HEAD_HEADINGS:
        bad.append("D-168 보탬 제목 증인 — 제목이 %s 다 (기대 %s)"
                   % (list(got), list(DEFAULT_HEAD_HEADINGS)))


# ── D-172 증인의 기댓값. **글자로 적는다** (AGENTS §6.5) ───────────────────
#
# 문서마다 긴 문단 여덟(body[0..7])이 본문 크기 `sz` 22 와 중위 길이를 정하고
# 앞 후보 · 수식 문단 · 뒤 후보 · 본문이 이어진다. ⓓ 는 그 앞에 선언 제목
# (`heading 1`)과 본문을 두어 두 칸 밀린다. 후보는 모두 본문보다 커서 꼴
# 후보이고 저마다 혼자인 꼴이다 — 크기가 다르거나(ⓐ ⓒ ⓒ′ ⓓ) 굵기가
# 다르다(ⓑ). 뒤 후보는 바로 뒤의 본문이 D1 이라 확정이다. 수준은 선언 제목이
# 없으면 크기 순위(D-134 ②), 있으면 눈금이다 — 번호 없는 추론 제목은
# `heading 1` 과 같은 눈금이다.
#     ⓐ   body[8]   `큰 앞 후보` 32 → `작은 뒤 후보` 28       → D1 · 확정 · h1
#     ⓑ   body[8]   `같은 크기 앞 후보` 28 → 굵은 28          → D1 없음 · 약함
#     ⓒ   body[8]   `작은 앞 후보` 28 → `큰 뒤 후보` 32       → D1 없음 · 약함
#     ⓒ′  body[8]   `작은 앞 후보` 28 → `1.1 큰 뒤 후보` 32   → D1 없음 · 약함
#     ⓓ   body[10]  `큰 앞 후보` 32 → `작은 뒤 후보` 28       → D1 없음 · 약함
# (증인, 앞 후보 경로, 등급, D1, 제목 줄, 굵은 문단 줄)
D172_EXPECT = (
    ("ⓐ", "body[8]", "confirmed", True,
     ("## 큰 앞 후보", "### 작은 뒤 후보"), ()),
    ("ⓑ", "body[8]", "weak", False,
     ("## 같은 크기 뒤 후보",), ("**같은 크기 앞 후보**",)),
    ("ⓒ", "body[8]", "weak", False,
     ("## 큰 뒤 후보",), ("**작은 앞 후보**",)),
    ("ⓒ′", "body[8]", "weak", False,
     ("## 1.1 큰 뒤 후보",), ("**작은 앞 후보**",)),
    ("ⓓ", "body[10]", "weak", False,
     ("## 선언 제목", "## 작은 뒤 후보"), ("**큰 앞 후보**",)),
)


def _d172_doc(name: str, front: str, back: str, declared: bool = False) -> str:
    """D-172 증인 문서 하나 — 앞 후보 · 수식 문단 · 뒤 후보 · 본문.

    `front` · `back` 은 `_para` 가 만든 문단이다. `declared` 면 그 앞에 선언
    제목과 본문을 둔다 — 선언 제목이 섞인 문서다.
    """
    head = ([_para("선언 제목", style="Heading1"), _para(LONG, size=22)]
            if declared else [])
    body = "".join([_para(LONG, size=22) for _ in range(8)] + head
                   + [front, _math_para(), back, _para(LONG, size=22)])
    return _write(name, body, STYLES_D144 if declared else STYLES_PLAIN)


def check_d172(bad: list) -> None:
    """D-172 — D1 이 가르는 "같거나 위인 후보" 는 수준 키다 (Q-174)."""
    print()
    print("## 증인 — D-172 (D1 의 같거나 위인 후보는 수준 키)")
    docs = {
        "ⓐ": _d172_doc("d172_a.docx", _para("큰 앞 후보", size=32),
                       _para("작은 뒤 후보", size=28)),
        "ⓑ": _d172_doc("d172_b.docx", _para("같은 크기 앞 후보", size=28),
                       _para("같은 크기 뒤 후보", bold=True, size=28)),
        "ⓒ": _d172_doc("d172_c.docx", _para("작은 앞 후보", size=28),
                       _para("큰 뒤 후보", size=32)),
        "ⓒ′": _d172_doc("d172_c2.docx", _para("작은 앞 후보", size=28),
                        _para("1.1 큰 뒤 후보", size=32)),
        "ⓓ": _d172_doc("d172_d.docx", _para("큰 앞 후보", size=32),
                       _para("작은 뒤 후보", size=28), declared=True),
    }
    for name, front, grade, d1, heads, weak in D172_EXPECT:
        path = docs[name]
        grades = {item.path: item
                  for item in pipeline.run(parse.parse(path)).grades}
        item = grades.get(front)
        seen = (("-", False) if item is None
                else (item.grade, "D1" in item.signals))
        lines = [line for line in convert(path)[0].split("\n") if line.strip()]
        got_heads = tuple(line for line in lines if line.startswith("#"))
        got_weak = tuple(line for line in lines if line.startswith("**"))
        print("   %-3s 앞 %-9s %-9s D1=%d  제목 %s  굵은 %s"
              % (name, front, seen[0] or "아님", seen[1], list(got_heads),
                 list(got_weak)))
        if seen != (grade, d1):
            bad.append("D-172 증인 %s — 앞 후보 %s 의 (등급, D1) 이 %s 다 "
                       "(기대 %s)" % (name, front, seen, (grade, d1)))
        if got_heads != heads:
            bad.append("D-172 증인 %s — 제목 줄이 %s 다 (기대 %s)"
                       % (name, list(got_heads), list(heads)))
        if got_weak != weak:
            bad.append("D-172 증인 %s — 굵은 문단 줄이 %s 다 (기대 %s)"
                       % (name, list(got_weak), list(weak)))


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
        everything = sites + walk.parts(doc)
        modes = (
            ("선언만", dict(declared=True, inferred=False)),
            ("추론만", dict(declared=False, inferred=True)),
            ("둘 다", dict(declared=True, inferred=True)),
        )
        for name, flags in modes:
            # 추론 제목은 등급의 확정이다 (D-155) — 선언 라벨로 등급을 먼저 낸다
            first = headings.label(sites, stat, declared=flags["declared"],
                                   inferred=False)
            graded = headings.grade(doc, sites, everything, walk.tables(doc),
                                    stat, first, declared=flags["declared"])
            rows.append((case, name, len(gold),
                         *_score(gold, headings.label(sites, stat,
                                                      graded=graded,
                                                      **flags))))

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
    check_d134(bad)
    check_d154(bad)
    check_d154_size(bad)
    check_d144(bad)
    check_d144_blank(bad)
    check_fold(bad)
    check_hc(bad)
    check_star(bad)
    check_words(bad)
    check_numid0(bad)
    check_dup(bad)
    check_head_number(bad)
    check_classes(bad)
    check_dash(bad)
    check_joins(bad)
    check_empty(bad)
    check_default_size(bad)
    check_d172(bad)
    if bad:
        print()
        for line in bad:
            print("실패 — %s" % line)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
