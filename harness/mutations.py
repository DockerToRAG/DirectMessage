"""변이 테스트 — 하네스가 실제로 뭔가를 잡는지 검증한다.

`--self-test`(정답 md == 정답 md → 만점)는 필요조건일 뿐 거의 동어반복이다.
항상 PASS 를 반환하는 엉터리 프로브도 통과한다. 그래서 정답을 **한 군데씩
고의로 망가뜨리고**, 담당 프로브가 그 변이를 잡아내는지 본다.

각 변이는 (이름, 변환함수, 반응해야 할 프로브들)이다. 기대 프로브가 PASS 를
유지하면 그 프로브는 죽은 코드다.
"""

from __future__ import annotations

import re
from typing import Callable, Dict, List, Tuple

from . import mdmodel, probes
from .compare import compare

Mutator = Callable[[str], str]


def _swap(md: str, old: str, new: str) -> str:
    if old not in md:
        raise AssertionError("변이 앵커 없음: %r" % old[:60])
    return md.replace(old, new, 1)


# --- 구조 -----------------------------------------------------------------
def m_demote(md):
    for a, b in (("\n#### ", "\n### "), ("\n### ", "\n## "), ("\n## ", "\n# ")):
        md = md.replace(a, b)
    return md

def m_no_frontmatter(md): return md.split("---\n", 2)[2]
def m_heading_gone(md): return _swap(md, "#### 3.1.1 센서 노드 배치", "3.1.1 센서 노드 배치")

# --- 인라인 서식 -----------------------------------------------------------
def m_unbold(md): return md.replace("**SAT-EDGE-100**", "SAT-EDGE-100").replace("**반드시**", "반드시")
def m_unitalic(md): return _swap(md, "*권장한다*", "권장한다")
def m_uncode(md): return md.replace("`SE100_FW_MAIN`", "SE100_FW_MAIN").replace("`SE100_BL`", "SE100_BL")

# --- 목록 -----------------------------------------------------------------
def m_drop_item(md): return _swap(md, "- 정상 동작 온도 범위 및 열 설계 조건\n", "")
def m_dash_bullet(md): return _swap(md, "- ECSS-E-ST-20C", "– ECSS-E-ST-20C")
def m_flatten_ol(md):
    return _swap(md, "1. 모듈을 항온조에 투입하고 목표 온도에서 30분간 안정화한다.\n",
                 "모듈을 항온조에 투입하고 목표 온도에서 30분간 안정화한다.\n\n")
def m_keep_bracket(md): return _swap(md, "1. ECSS-Q-ST-60C", "1. [1] ECSS-Q-ST-60C")

# --- 표 -------------------------------------------------------------------
def m_drop_row2(md): return _swap(md, "| TID | Total Ionizing Dose. 총 이온화 선량 |\n", "")
def m_drop_row3(md): return _swap(md, "| 질량 | 74 g | 커넥터 포함 |\n", "")
def m_unalign(md): return _swap(md, "| --- | :---: | :---: | :---: | :---: |", "| --- | --- | --- | --- | --- |")
def m_uncaption(md): return _swap(md, "**표 1. 본 문서에서 사용하는 약어**", "표 1. 본 문서에서 사용하는 약어")
def m_cap_below(md):
    cap = "**표 2. 하드웨어 주요 사양**\n\n"
    md = _swap(md, cap, "")
    return _swap(md, "\n\n외부 메모리는 모델", "\n\n" + cap.strip() + "\n\n외부 메모리는 모델")
def m_add_caption(md):
    return _swap(md, "## 6. 개정 이력\n\n", "## 6. 개정 이력\n\n**표 6. 개정 이력**\n\n")
def m_merge_tables(md):
    return _swap(md, "| 클럭 편차 | -38 | ppm |\n\n| 항목 | +85 °C | 단위 |\n| --- | :---: | :---: |\n",
                 "| 클럭 편차 | -38 | ppm |\n")
def m_mangle_symbols(md): return _swap(md, "SPI ×2, I2C ×1, UART ×2", "SPI x2, I2C x1, UART x2")
def m_gap_before_table(md):
    return _swap(md, "## 6. 개정 이력\n\n| 개정", "## 6. 개정 이력\n\n(표가 이어집니다)\n\n| 개정")

# --- 이미지 ---------------------------------------------------------------
def m_drop_img1(md):
    return _swap(md, "![그림 1. SAT-EDGE-100 신호 처리 경로 블록도](media/img001.png)\n\n", "")
def m_empty_alt(md): return re.sub(r"!\[[^\]]*\]\(", "![](", md)
def m_layout_table(md):
    old = ("![그림 3. 무작위 배치 (Layout A)](media/img003.png)\n\n*그림 3. 무작위 배치 (Layout A)*\n\n"
           "![그림 4. 원형 배치 (Layout B)](media/img004.png)\n\n*그림 4. 원형 배치 (Layout B)*\n")
    new = ("|  |  |\n| --- | --- |\n| ![](media/img003.png) | ![](media/img004.png) |\n"
           "| 그림 3. 무작위 배치 (Layout A) | 그림 4. 원형 배치 (Layout B) |\n")
    return _swap(md, old, new)
def m_swap_56(md):
    a = "![그림 5. 동작 상태별 평균 전류](media/img005.png)\n\n*그림 5. 동작 상태별 평균 전류*\n\n"
    b = "![그림 6. 전력 스위칭 제어 PWM 파형](media/img006.png)\n\n*그림 6. 전력 스위칭 제어 PWM 파형*\n\n"
    return _swap(md, a + b, b + a)
def m_icon(md): return _swap(md, "**공급 전압이 3.13", "![](media/img007.png) **공급 전압이 3.13")

# --- 머리말/꼬리말/페이지 --------------------------------------------------
def m_footer(md): return _swap(md, "\n## 2. 시스템 구성", "\n- 3 / 5 -   Rev. 1.2\n\n## 2. 시스템 구성")
def m_footer_para(md): return _swap(md, "\n## 2. 시스템 구성", "\n3 / 5   Rev. 1.2\n\n## 2. 시스템 구성")
def m_field(md): return _swap(md, "\n## 2. 시스템 구성", "\nPAGE / NUMPAGES\n\n## 2. 시스템 구성")
def m_header(md):
    return _swap(md, "\n## 2. 시스템 구성",
                 "\nSAT-EDGE-100 기술 규격서   |   사내 기밀 (Confidential)\n\n## 2. 시스템 구성")
def m_pagebreak(md): return _swap(md, "\n## 2. 시스템 구성", "\n---\n\n## 2. 시스템 구성")
def m_spacer(md): return _swap(md, "| 클럭 편차 | -38 | ppm |\n\n| 항목", "| 클럭 편차 | -38 | ppm |\n\n&nbsp;\n\n| 항목")

# --- 기타 -----------------------------------------------------------------
def m_unquote(md): return _swap(md, '> "모듈은', '"모듈은')
def m_unlink(md):
    return _swap(md, "[https://spec.commonmark.org/0.31.2/](https://spec.commonmark.org/0.31.2/)",
                 "https://spec.commonmark.org/0.31.2/")
def m_smart_quotes(md): return _swap(md, '"모듈은', "“모듈은").replace('.” (제조사', '.” (제조사')
def m_minus(md): return _swap(md, "-0.03", "−0.03")
def m_squash_space(md): return _swap(md, "3.3 V LVTTL", "3.3V LVTTL")
def m_thousands(md): return _swap(md, "2,000 km", "2000 km")


MUTATIONS: List[Tuple[str, Mutator, List[str]]] = [
    ("M01 헤딩 레벨 일괄 승격",      m_demote,          ["F03"]),
    ("M02 헤딩을 본문으로",          m_heading_gone,    ["F03"]),
    ("M03 frontmatter 삭제",       m_no_frontmatter,  ["F01", "F02"]),
    ("M04 굵게 제거",               m_unbold,          ["F04"]),
    ("M05 기울임 제거",              m_unitalic,        ["F05"]),
    ("M06 인라인 코드 제거",          m_uncode,          ["F06"]),
    ("M07 목록 항목 삭제",           m_drop_item,       ["F07"]),
    ("M08 불릿을 literal – 로",      m_dash_bullet,     ["F08"]),
    ("M09 번호목록 평탄화",           m_flatten_ol,      ["F09"]),
    ("M10 [1] 자동번호 잔존",         m_keep_bracket,    ["F10"]),
    ("M11 2열 표 행 삭제",           m_drop_row2,       ["F11"]),
    ("M12 3열 표 행 삭제",           m_drop_row3,       ["F12"]),
    ("M13 표 정렬 제거",             m_unalign,         ["F13"]),
    ("M14 표 캡션 굵게 해제",         m_uncaption,       ["F14"]),
    ("M15 표2 캡션을 아래로",         m_cap_below,       ["F15"]),
    ("M16 없어야 할 캡션 추가",        m_add_caption,     ["F16"]),
    ("M17 연속 표 병합",             m_merge_tables,    ["F17"]),
    ("M18 표 내 특수문자 훼손",        m_mangle_symbols,  ["F18"]),
    ("M19 그림1 이미지 삭제",         m_drop_img1,       ["F19", "F25"]),
    ("M20 배치표를 표로 출력",         m_layout_table,    ["F20", "F21"]),
    ("M21 그림5/6 순서 뒤바꿈",       m_swap_56,         ["F22"]),
    ("M22 alt 비우기",              m_empty_alt,       ["F19", "F22"]),
    ("M23 장식 아이콘 삽입",          m_icon,            ["F23"]),
    ("M24 헤딩과 표 사이 문단 삽입",    m_gap_before_table, ["F24"]),
    ("M25 인용 해제",               m_unquote,         ["F26"]),
    ("M26 하이퍼링크 해제",           m_unlink,          ["F27"]),
    ("M27 머리말 삽입",              m_header,          ["F28"]),
    ("M28 꼬리말 삽입 (목록 형태)",     m_footer,          ["F29"]),
    ("M29 꼬리말 삽입 (문단 형태)",     m_footer_para,     ["F29"]),
    ("M30 PAGE 필드 코드 잔존",       m_field,           ["F29"]),
    ("M31 페이지 나눔 흔적",          m_pagebreak,       ["F30"]),
    ("M32 빈 스페이서 문단",          m_spacer,          ["F31"]),
    ("M33 스마트 따옴표",            m_smart_quotes,    ["F32"]),
    ("M34 U+2212 되돌림",           m_minus,           ["F33"]),
    ("M35 혼재 토큰 공백 제거",        m_squash_space,    ["F34"]),
    ("M36 천단위 구분 제거",          m_thousands,       ["F35"]),
]


def run(case: str, golden_path: str, verbose: bool = False) -> int:
    with open(golden_path, encoding="utf-8") as fh:
        gold_md = fh.read()
    gold = mdmodel.parse(gold_md)
    base = {p.fid: p.status for p in probes.run(case, gold)}
    if set(base.values()) != {probes.PASS}:
        print("기준선이 이미 깨져 있습니다. --self-test 를 먼저 보십시오.")
        return 2

    covered, failures = set(), []
    print("%-28s %-7s %-34s %s" % ("변이", "점수", "담당 프로브 반응", "부수 반응"))
    print("-" * 100)
    for name, fn, expect in MUTATIONS:
        covered.update(expect)
        try:
            mutated = mdmodel.parse(fn(gold_md))
        except Exception as exc:
            print("%-28s ERROR  %s" % (name, exc))
            failures.append(name)
            continue
        now = {p.fid: p.status for p in probes.run(case, mutated)}
        changed = [k for k in base if base[k] != now[k]]
        missed = [k for k in expect if k not in changed]
        extra = [k for k in changed if k not in expect]
        score = compare(gold, mutated).overall
        if missed:
            failures.append(name)
        print("%-28s %.3f  %-34s %s" % (
            name, score,
            "OK " + ",".join(expect) if not missed else "*** 미탐지: " + ",".join(missed),
            ",".join(extra) or "-"))

    all_ids = {p.fid for p in probes.REGISTRY.get(case, [])}
    uncovered = sorted(all_ids - covered)
    print()
    print("프로브 커버리지: %d/%d" % (len(covered & all_ids), len(all_ids)))
    if uncovered:
        print("변이로 검증되지 않은 프로브:", ", ".join(uncovered))
    print("탐지 실패:", ", ".join(failures) if failures else "없음")
    return 1 if failures or uncovered else 0
