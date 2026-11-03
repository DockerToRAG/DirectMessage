"""피처 단위 프로브 (F01~F35).

점수만으로는 "무엇이" 깨졌는지 알 수 없다. features.md의 피처 표를 실행 가능한
단정문으로 옮겨서, 변환기가 어떤 피처에서 무너지는지 지목한다.

프로브는 후보 문서(candidate)만 보고 판정한다. 정답 md 자체를 넣으면 전부
PASS가 나와야 하며, 이는 `--self-test`로 검증한다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

from .mdmodel import Block, Doc, norm_text

PASS, FAIL, PARTIAL = "PASS", "FAIL", "PARTIAL"
Verdict = Tuple[str, str]


@dataclass
class Probe:
    fid: str
    name: str
    difficulty: str
    fn: Callable[[Doc], Verdict]


@dataclass
class ProbeResult:
    fid: str
    name: str
    difficulty: str
    status: str
    detail: str


# --------------------------------------------------------------------------
# 헬퍼
# --------------------------------------------------------------------------

def body_raw(doc: Doc) -> str:
    """frontmatter를 제외한 원본 마크다운 (강조 마커 보존)."""
    raw = doc.raw
    if doc.has_frontmatter and raw.lstrip().startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            return parts[2]
    return raw


def heading(doc: Doc, pattern: str) -> Optional[Block]:
    rx = re.compile(pattern)
    for b in doc.headings:
        if rx.search(norm_text(b.text)):
            return b
    return None


def before(doc: Doc, blk: Optional[Block], n: int = 1) -> Optional[Block]:
    i = doc.index_of(blk)
    return doc.blocks[i - n] if i - n >= 0 else None


def after(doc: Doc, blk: Optional[Block], n: int = 1) -> Optional[Block]:
    i = doc.index_of(blk)
    return doc.blocks[i + n] if 0 <= i and i + n < len(doc.blocks) else None


def table_with(doc: Doc, *cells: str) -> Optional[Block]:
    for t in doc.tables:
        flat = [norm_text(c) for row in t.rows for c in row]
        if all(any(c == want or want in c for c in flat) for want in cells):
            return t
    return None


def image_with(doc: Doc, pattern: str) -> Optional[Block]:
    rx = re.compile(pattern)
    for b in doc.images:
        if rx.search(norm_text(b.alt)):
            return b
    return None


def verdict(ok: bool, good: str, bad: str, partial: bool = False) -> Verdict:
    if ok:
        return (PASS, good)
    return (PARTIAL if partial else FAIL, bad)


def caption_above(doc: Doc, tbl: Optional[Block], pattern: str) -> Verdict:
    """표 캡션이 표 '바로 위' 문단에 굵게 놓였는지."""
    if tbl is None:
        return (FAIL, "대상 표를 찾지 못함")
    prev = before(doc, tbl)
    rx = re.compile(pattern)
    if prev is None or prev.kind != "para" or not rx.search(norm_text(prev.text)):
        nxt = after(doc, tbl)
        if nxt is not None and nxt.kind == "para" and rx.search(norm_text(nxt.text)):
            return (FAIL, "캡션이 표 아래에 남아 있음 (위로 정규화되지 않음)")
        found = doc.find(pattern, "para")
        if found is None:
            return (FAIL, "캡션 문단이 사라짐")
        return (FAIL, "캡션이 표와 인접하지 않음: %r" % norm_text(found.text)[:50])
    if not prev.text.strip().startswith("**"):
        return (PARTIAL, "위치는 맞으나 굵게(**) 처리되지 않음: %r" % prev.text.strip()[:50])
    return (PASS, "표 바로 위, 굵게")


# --------------------------------------------------------------------------
# L1_naive_spec 프로브
# --------------------------------------------------------------------------

def f01(doc: Doc) -> Verdict:
    title = "SAT-EDGE-100 엣지 추론 모듈 기술 규격서"
    h = doc.headings[0] if doc.headings else None
    h_ok = h is not None and h.level == 1 and norm_text(h.text) == title
    fm_ok = norm_text(doc.frontmatter.get("doc_title", "")) == title
    if h_ok and fm_ok:
        return (PASS, "# 제목 + frontmatter doc_title")
    if h_ok:
        return (PARTIAL, "# 제목은 있으나 frontmatter doc_title 없음")
    if fm_ok:
        return (PARTIAL, "frontmatter만 있고 h1 제목 없음")
    lvl = "없음" if h is None else "h%d %r" % (h.level, norm_text(h.text)[:40])
    return (FAIL, "Title이 h1로 나오지 않음 (첫 헤딩: %s)" % lvl)


def f02(doc: Doc) -> Verdict:
    para = doc.find(r"문서번호:\s*DOC-SE100-SPEC-012", "para")
    fm = doc.frontmatter
    want = {"doc_id": "DOC-SE100-SPEC-012", "revision": "1.2", "issued": "2026-03-14"}
    missing = [k for k, v in want.items() if norm_text(fm.get(k, "")) != v]
    if para is not None and not missing:
        return (PASS, "본문 문단 유지 + doc_id/revision/issued 추출")
    if para is not None:
        return (PARTIAL, "본문 문단은 유지, frontmatter 미추출: %s" % ", ".join(missing))
    return (FAIL, "메타 문단이 본문에서 사라짐")


def f03(doc: Doc) -> Verdict:
    want = [(r"^1\. 개요", 2), (r"^1\.1 적용 범위", 3), (r"^3\.1\.1 센서 노드 배치", 4)]
    bad = []
    for pat, lvl in want:
        h = heading(doc, pat)
        if h is None:
            bad.append("%s 없음" % pat.strip("^"))
        elif h.level != lvl:
            bad.append("%s: h%d (기대 h%d)" % (norm_text(h.text), h.level, lvl))
    return verdict(not bad, "H1/H2/H3 -> ##/###/####", "; ".join(bad))


def f04(doc: Doc) -> Verdict:
    raw = body_raw(doc)
    hits = [s for s in ("**SAT-EDGE-100**", "**반드시**") if s in raw]
    if len(hits) == 2:
        return (PASS, "인라인 굵게 보존")
    return verdict(False, "", "굵게 소실 (%d/2): %s" % (len(hits), hits or "없음"), partial=bool(hits))


def f05(doc: Doc) -> Verdict:
    raw = body_raw(doc)
    return verdict("*권장한다*" in raw, "인라인 기울임 보존", "기울임 소실 (*권장한다* 없음)")


def f06(doc: Doc) -> Verdict:
    raw = body_raw(doc)
    hits = [s for s in ("`SE100_FW_MAIN`", "`SE100_BL`") if s in raw]
    if len(hits) == 2:
        return (PASS, "등폭 런 -> 인라인 코드")
    plain = "SE100_FW_MAIN" in raw or "SE100\\_FW\\_MAIN" in raw
    return verdict(
        False, "",
        "인라인 코드 미생성 (%d/2)%s" % (len(hits), "; 텍스트는 평문으로 남음" if plain else "; 텍스트도 소실"),
        partial=bool(hits),
    )


def _bullet_list(doc: Doc, first_item: str, count: int) -> Verdict:
    for b in doc.lists:
        if b.items and first_item in norm_text(b.items[0]):
            if b.ordered:
                return (FAIL, "글머리 기호 목록이 번호 목록으로 변환됨")
            if len(b.items) != count:
                return (PARTIAL, "항목 수 %d (기대 %d)" % (len(b.items), count))
            return (PASS, "- 글머리 목록 %d항목" % count)
    para = doc.find(re.escape(first_item))
    if para is not None:
        return (FAIL, "목록이 아닌 %s 블록으로 평탄화됨" % para.kind)
    return (FAIL, "목록을 찾지 못함")


def f07(doc: Doc) -> Verdict:
    return _bullet_list(doc, "모듈 단위의 전기적 인터페이스", 3)


def f08(doc: Doc) -> Verdict:
    status, detail = _bullet_list(doc, "ECSS-E-ST-20C", 3)
    if status == PASS and "–" in doc.text():
        return (PARTIAL, "목록은 정상이나 원본 불릿 문자 '–'가 본문에 남음")
    return (status, detail)


def _ordered_list(doc: Doc, first_item: str, count: int) -> Verdict:
    for b in doc.lists:
        if b.items and first_item in norm_text(b.items[0]):
            if not b.ordered:
                return (FAIL, "번호 목록이 글머리 기호 목록으로 변환됨")
            if len(b.items) != count:
                return (PARTIAL, "항목 수 %d (기대 %d)" % (len(b.items), count))
            return (PASS, "번호 목록 %d항목" % count)
    para = doc.find(re.escape(first_item))
    if para is not None:
        return (FAIL, "목록이 아닌 %s 블록으로 평탄화됨" % para.kind)
    return (FAIL, "목록을 찾지 못함")


def f09(doc: Doc) -> Verdict:
    return _ordered_list(doc, "모듈을 항온조에 투입", 3)


def f10(doc: Doc) -> Verdict:
    status, detail = _ordered_list(doc, "ECSS-Q-ST-60C", 3)
    raw = body_raw(doc)
    if re.search(r"\\?\[\d\]\s*ECSS-Q-ST-60C", raw):
        return (FAIL, "자동 번호 '[1]'이 텍스트로 남음" + ("" if status == PASS else "; " + detail))
    return (status, detail)


def _table_check(doc: Doc, cells: Tuple[str, ...], shape: Tuple[int, int],
                 aligns: Optional[List[str]] = None) -> Verdict:
    t = table_with(doc, *cells)
    if t is None:
        return (FAIL, "표를 찾지 못함 (헤더 %s)" % ", ".join(cells))
    problems = []
    if t.shape != shape:
        problems.append("행렬 %dx%d (기대 %dx%d)" % (t.shape + shape))
    if t.header_blank:
        problems.append("헤더 행이 비어 있음")
    if aligns is not None and t.aligns != aligns:
        problems.append("정렬 %s (기대 %s)" % (",".join(t.aligns), ",".join(aligns)))
    return verdict(not problems, "%dx%d 표 + 헤더" % shape, "; ".join(problems), partial=True)


def f11(doc: Doc) -> Verdict:
    return _table_check(doc, ("약어", "정의"), (5, 2))


def f12(doc: Doc) -> Verdict:
    return _table_check(doc, ("항목", "규격", "비고"), (6, 3))


def f13(doc: Doc) -> Verdict:
    return _table_check(doc, ("최소", "표준", "최대"), (6, 5),
                        ["none", "center", "center", "center", "center"])


def f14(doc: Doc) -> Verdict:
    a = caption_above(doc, table_with(doc, "약어", "정의"), r"^표 1\.")
    b = caption_above(doc, table_with(doc, "최소", "표준", "최대"), r"^표 3\.")
    if a[0] == b[0] == PASS:
        return (PASS, "표 1 · 표 3 캡션 정상")
    worst = FAIL if FAIL in (a[0], b[0]) else PARTIAL
    return (worst, "표1: %s / 표3: %s" % (a[1], b[1]))


def f15(doc: Doc) -> Verdict:
    return caption_above(doc, table_with(doc, "항목", "규격", "비고"), r"^표 2\.")


def f16(doc: Doc) -> Verdict:
    t = table_with(doc, "개정", "일자", "변경 내용")
    if t is None:
        return (FAIL, "개정 이력 표를 찾지 못함")
    prev = before(doc, t)
    if prev is not None and prev.kind == "heading":
        return (PASS, "캡션 생성하지 않음 (헤딩 직후)")
    return (FAIL, "표 앞에 없어야 할 블록이 있음: %s" % prev.describe() if prev else "표 앞이 비어 있음")


def f17(doc: Doc) -> Verdict:
    lo = table_with(doc, "-40 °C")
    hi = table_with(doc, "+85 °C")
    if lo is None or hi is None:
        merged = table_with(doc, "-40 °C", "+85 °C")
        if merged is not None:
            return (FAIL, "연속된 두 표가 하나로 병합됨 (%dx%d)" % merged.shape)
        return (FAIL, "저온/고온 표 중 일부를 찾지 못함")
    if lo is hi:
        return (FAIL, "연속된 두 표가 하나로 병합됨")
    if lo.shape != (3, 3) or hi.shape != (3, 3):
        return (PARTIAL, "분리는 되었으나 행렬 불일치: %s / %s" % (lo.shape, hi.shape))
    return (PASS, "3x3 표 2개로 분리")


def f18(doc: Doc) -> Verdict:
    flat = " ".join(norm_text(c) for t in doc.tables for row in t.rows for c in row)
    missing = [ch for ch in ("×", "°C", "→", "—") if ch not in flat]
    return verdict(not missing, "표 내 특수문자 원문 유지", "표에서 소실: %s" % " ".join(missing))


CAP_RE = r"^[*_ ]*그림 %d\."


def caption_of(doc: Doc, n: int) -> Optional[Block]:
    rx = re.compile(CAP_RE % n)
    for b in doc.blocks:
        if b.kind == "para" and rx.match(b.text.strip()):
            return b
    return None


def figure(doc: Doc, n: int) -> Tuple[Optional[Block], Optional[Block]]:
    """그림 N의 (이미지 블록, 캡션 문단) 짝.

    alt가 캡션으로 채워지지 않은 변환기도 많으므로, alt 매칭에 실패하면
    캡션 바로 위/아래의 이미지 블록으로 되짚는다. 그래야 '이미지가 사라짐'과
    'alt만 비었음'을 구분해서 보고할 수 있다.
    """
    cap = caption_of(doc, n)
    img = image_with(doc, r"그림 %d\." % n)
    if img is None and cap is not None:
        for probe in (before(doc, cap), after(doc, cap)):
            if probe is not None and probe.kind == "image":
                img = probe
                break
    return img, cap


def orphan_images(doc: Doc) -> List[Block]:
    """어떤 '그림 N' 캡션과도 짝이 없는 이미지 블록.

    캡션이 표 셀에 갇히면 이미지는 alt도 캡션도 없이 떠돌게 된다. 이걸
    '소실'로 보고하면 진단이 틀린다 — 바이트는 살아 있고 순서만 깨진 것이다.
    """
    out = []
    for img in doc.images:
        if re.search(r"그림 \d+\.", norm_text(img.alt)):
            continue
        neighbours = (before(doc, img), after(doc, img))
        if any(b is not None and b.kind == "para" and re.match(r"^[*_ ]*그림 \d+\.", b.text.strip())
               for b in neighbours):
            continue
        out.append(img)
    return out


def alt_ok(img: Optional[Block], n: int) -> bool:
    return img is not None and re.search(r"그림 %d\." % n, norm_text(img.alt)) is not None


def f19(doc: Doc) -> Verdict:
    img, cap = figure(doc, 1)
    if img is None:
        return (FAIL, "캡션만 남고 이미지가 소실됨" if cap else "그림 1 이미지·캡션 모두 소실")
    if not img.src:
        return (PARTIAL, "이미지 블록은 있으나 src가 비어 있음")
    if not alt_ok(img, 1):
        return (PARTIAL, "이미지는 보존되었으나 alt가 캡션으로 채워지지 않음 (alt=%r)" % norm_text(img.alt))
    return (PASS, "![alt](%s)" % img.src)


def f20(doc: Doc) -> Verdict:
    holder = [t for t in doc.tables if t.inline_images]
    layout = table_with(doc, "그림 3. 무작위 배치 (Layout A)")
    a, b = figure(doc, 3)[0], figure(doc, 4)[0]

    if holder:
        return (FAIL, "배치용 표가 표로 출력되고 이미지가 셀 안에 갇힘 (%dx%d)" % holder[0].shape)
    if layout is not None:
        if a is not None or b is not None:
            where = "이미지는 표 밖으로 분리됨"
        else:
            orphans = orphan_images(doc)
            if orphans:
                pos = doc.index_of(orphans[0]) + 1
                where = ("이미지 %d장은 바이트로 살아남았으나 캡션과 끊겨 "
                         "문서 순서를 이탈함 (블록 %d/%d)" % (len(orphans), pos, len(doc.blocks)))
            else:
                where = "이미지도 함께 소실"
        return (FAIL, "배치용 표가 표로 출력됨 (%dx%d); %s" % (layout.shape + (where,)))
    if a is None or b is None:
        return (FAIL, "평탄화되었으나 그림 3/4 이미지가 소실됨 (3=%s, 4=%s)" % (a is not None, b is not None))
    if doc.index_of(a) >= doc.index_of(b):
        return (FAIL, "그림 3/4 순서 역전")
    return (PASS, "표로 출력하지 않고 이미지 2개로 평탄화")


def f21(doc: Doc) -> Verdict:
    bad = []
    for n in (3, 4):
        img, cap = figure(doc, n)
        if img is None and cap is None:
            bad.append("그림 %d 이미지·캡션 모두 없음" % n)
        elif img is None:
            bad.append("그림 %d 캡션만 있고 이미지 없음" % n)
        elif cap is None:
            bad.append("그림 %d 캡션이 표 셀에 갇혀 문단으로 나오지 않음" % n)
        elif doc.index_of(cap) != doc.index_of(img) + 1:
            bad.append("그림 %d 캡션이 이미지 바로 아래가 아님" % n)
    return verdict(not bad, "각 이미지 아래 캡션 문단 유지", "; ".join(bad))


def f22(doc: Doc) -> Verdict:
    (a, ca), (b, cb) = figure(doc, 5), figure(doc, 6)
    if a is None or b is None:
        return (FAIL, "그림 5/6 이미지 소실 (5=%s, 6=%s)" % (a is not None, b is not None))
    if doc.index_of(a) >= doc.index_of(b):
        return (FAIL, "그림 5/6 순서 역전")
    if ca is None or cb is None:
        return (PARTIAL, "순서는 맞으나 캡션 문단이 짝을 잃음")
    if doc.index_of(ca) != doc.index_of(a) + 1 or doc.index_of(cb) != doc.index_of(b) + 1:
        return (PARTIAL, "순서는 맞으나 캡션이 이미지 바로 아래에 붙지 않음")
    if not (alt_ok(a, 5) and alt_ok(b, 6)):
        return (PARTIAL, "순서·캡션은 맞으나 alt가 캡션으로 채워지지 않음")
    return (PASS, "순서 보존 + 캡션 짝 유지")


def f23(doc: Doc) -> Verdict:
    warn = doc.find(r"공급 전압이 3\.13 V 미만")
    if warn is None:
        return (FAIL, "경고 문단 텍스트가 소실됨")
    if warn.inline_images:
        return (FAIL, "장식용 아이콘이 제거되지 않고 문단 안에 남음 (%s)" % warn.inline_images[0][1])
    # 4.1 구간에 독립 이미지 블록으로 떨어져 나온 경우
    h = heading(doc, r"^4\.1 주의 사항")
    tail = doc.find(r"장기 보관 시에는")
    if h is not None and tail is not None:
        span = doc.between(doc.index_of(h) + 1, doc.index_of(tail))
        stray = [b for b in span if b.kind == "image"]
        if stray:
            return (FAIL, "아이콘이 독립 이미지 블록으로 분리되어 문단을 쪼갬 (%s)" % stray[0].src)
    if not warn.text.strip().startswith("**"):
        return (PARTIAL, "아이콘은 제거되었으나 굵게 서식이 소실됨")
    return (PASS, "아이콘 제거, 텍스트·굵게 유지")


def f24(doc: Doc) -> Verdict:
    h = heading(doc, r"^6\. 개정 이력")
    if h is None:
        return (FAIL, "'6. 개정 이력' 헤딩 없음")
    nxt = after(doc, h)
    return verdict(nxt is not None and nxt.kind == "table",
                   "헤딩 직후 표", "헤딩 다음 블록이 표가 아님: %s" % (nxt.describe() if nxt else "없음"))


def f25(doc: Doc) -> Verdict:
    h = heading(doc, r"^2\. 시스템 구성")
    img = figure(doc, 1)[0]
    if h is None:
        return (FAIL, "'2. 시스템 구성' 헤딩 없음")
    if img is None:
        return (FAIL, "그림 1 이미지 소실로 순서 검증 불가")
    seq = [b.kind for b in doc.between(doc.index_of(h) + 1, doc.index_of(img) + 1)]
    return verdict(seq == ["para", "image"], "헤딩 -> 문단 -> 이미지 순서 보존",
                   "순서 교란: %s" % " -> ".join(seq))


def f26(doc: Doc) -> Verdict:
    q = doc.find(r"모듈은 전원 인가 후 최소 200 ms", "quote")
    if q is not None:
        return (PASS, "> 인용으로 승격")
    other = doc.find(r"모듈은 전원 인가 후 최소 200 ms")
    if other is None:
        return (FAIL, "인용 문단 텍스트가 소실됨")
    return (FAIL, "인용으로 승격되지 않고 %s 블록으로 남음" % other.kind)


def f27(doc: Doc) -> Verdict:
    raw = body_raw(doc)
    url = "https://spec.commonmark.org/0.31.2/"
    if "[%s](%s)" % (url, url) in raw or re.search(r"\[[^\]]+\]\(%s\)" % re.escape(url), raw):
        return (PASS, "[text](url) 링크 보존")
    if url in raw:
        return (PARTIAL, "URL 텍스트는 있으나 링크 문법이 아님")
    return (FAIL, "하이퍼링크 소실")


def f28(doc: Doc) -> Verdict:
    body = doc.text()
    if "기술 규격서   |" in doc.raw or re.search(r"사내 기밀 \(Confidential\)", body):
        return (FAIL, "머리말이 본문에 남음")
    if "사내 기밀" in body:
        return (PARTIAL, "머리말 일부('사내 기밀')가 본문에 남음")
    if doc.frontmatter.get("classification"):
        return (PASS, "머리말 제거 + classification frontmatter 이동")
    return (PARTIAL, "머리말은 제거되었으나 classification이 frontmatter로 이동하지 않음")


def f29(doc: Doc) -> Verdict:
    """꼬리말 `- {PAGE} / {NUMPAGES} -   Rev. 1.2` 가 본문에 남았는지.

    꼬리말이 `- ` 로 시작하는 탓에 변환기·파서가 이를 목록 항목으로 잡으면
    앞의 `-` 가 떨어져 나간다. 그래서 선행 `-` 에 의존하는 패턴은 쓰지 않는다.
    정상 본문과 구분하는 기준은 '짧은 블록'이다 — 개정 이력은 표(제외), 메타
    문단은 `문서번호` 를 포함(제외), 나머지 본문 문단은 전부 40자를 넘는다.
    """
    hits = []
    if re.search(r"\b(PAGE|NUMPAGES)\b", doc.text()):
        hits.append("필드 코드")
    for b in doc.blocks:
        if b.kind in ("table", "heading"):
            continue
        t = b.plain().strip()
        if not t or "문서번호" in t or len(t) >= 40:
            continue
        if re.search(r"\d+\s*/\s*\d+", t):
            hits.append("페이지 번호 패턴")
        if re.search(r"Rev\.\s*\d", t):
            hits.append("꼬리말 Rev. 문자열")
    return verdict(not hits, "꼬리말·PAGE/NUMPAGES 제거",
                   "꼬리말 잔재: %s" % ", ".join(sorted(set(hits))))


def f30(doc: Doc) -> Verdict:
    body = doc.raw
    hits = []
    if "\f" in body:
        hits.append("폼피드 문자")
    if re.search(r"^\s*(\*\s*){3,}$|^\s*(-\s*){3,}$", body[body.find("\n---\n") + 5:] if doc.has_frontmatter else body, re.M):
        hits.append("수평선(---/***)")
    if re.search(r"page\s*break|pagebreak|<!--\s*page", body, re.I):
        hits.append("페이지 나눔 주석")
    return verdict(not hits, "페이지 나눔 흔적 없음", "잔재: %s" % ", ".join(hits))


_BLANKISH = re.compile(r"^(?:\s|&nbsp;|&#160;|&#xa0;|\\|[\u00a0\u200b\u200c\u200d\ufeff])*$", re.I)


def is_blank(text: str) -> bool:
    """실질적으로 비어 있는 문단인지.

    변환기는 빈 문단을 그대로 `&nbsp;`, U+00A0, 영폭 공백, 혹은 pandoc 의 줄바꿈
    마커 `\` 로 흘려보내는 일이 잦다. 눈에는 안 보이지만 블록으로는 남아서
    청킹을 오염시키므로 전부 빈 문단으로 센다.
    """
    return bool(_BLANKISH.match(text.strip()))


def f31(doc: Doc) -> Verdict:
    empty = [b for b in doc.blocks if b.kind == "para" and is_blank(b.plain())]
    if empty:
        return (FAIL, "빈 문단 %d개가 블록으로 남음" % len(empty))
    lo, hi = table_with(doc, "-40 °C"), table_with(doc, "+85 °C")
    if lo is not None and hi is not None and lo is not hi:
        gap = doc.between(doc.index_of(lo) + 1, doc.index_of(hi))
        if any(g.kind == "para" and is_blank(g.plain()) for g in gap):
            return (FAIL, "표 사이 스페이서 문단이 남음")
    return (PASS, "빈 문단 제거")


def f32(doc: Doc) -> Verdict:
    body = doc.text()
    q = doc.find(r"모듈은 전원 인가 후 최소 200 ms")
    if q is None:
        return (FAIL, "대상 문단 소실")
    smart = "“" in q.plain() or "”" in q.plain()
    ascii_q = '"' in q.plain()
    if ascii_q and not smart:
        return (PASS, "golden 규약대로 ASCII 따옴표")
    if smart:
        return (PARTIAL, "원문 스마트 따옴표 유지 — 규약은 ASCII 따옴표로 정규화하도록 확정됨 (D-02)")
    return (FAIL, "따옴표가 모두 소실됨")


def f33(doc: Doc) -> Verdict:
    body = doc.text()
    if "−" in body:
        return (FAIL, "U+2212가 ASCII '-'로 정규화되지 않음")
    return verdict("-0.03" in body, "U+2212 -> ASCII '-'", "'-0.03' 문자열을 찾지 못함")


def f34(doc: Doc) -> Verdict:
    flat = " ".join(norm_text(c) for t in doc.tables for row in t.rows for c in row)
    return verdict("3.3 V LVTTL" in flat, "한·영 혼재 토큰 공백 보존",
                   "'3.3 V LVTTL' 공백이 깨지거나 소실됨")


def f35(doc: Doc) -> Verdict:
    body = doc.text()
    missing = [s for s in ("2,000 km", "1,000") if s not in body]
    return verdict(not missing, "천단위 구분 숫자 원문 유지", "소실: %s" % ", ".join(missing))


L1_NAIVE: List[Probe] = [
    Probe("F01", "Title 스타일 제목", "하", f01),
    Probe("F02", "문서 메타 문단", "중", f02),
    Probe("F03", "Heading 1/2/3 계층", "하", f03),
    Probe("F04", "인라인 굵게", "하", f04),
    Probe("F05", "인라인 기울임", "하", f05),
    Probe("F06", "등폭 식별자 런", "중", f06),
    Probe("F07", "글머리 기호 목록 (•)", "하", f07),
    Probe("F08", "글머리 기호 목록 (–)", "중", f08),
    Probe("F09", "번호 목록 (1.)", "하", f09),
    Probe("F10", "번호 목록 ([1] 형식)", "중", f10),
    Probe("F11", "헤더 행 있는 2열 표", "하", f11),
    Probe("F12", "헤더 행 있는 3열 표", "하", f12),
    Probe("F13", "5열 숫자 표 + 중앙 정렬", "중", f13),
    Probe("F14", "캡션이 표 위", "하", f14),
    Probe("F15", "캡션이 표 아래 -> 위로", "중", f15),
    Probe("F16", "캡션 없는 표", "하", f16),
    Probe("F17", "표 2개 연속", "중", f17),
    Probe("F18", "표 셀 내 특수문자", "중", f18),
    Probe("F19", "단독 이미지", "하", f19),
    Probe("F20", "한 줄에 이미지 2장", "상", f20),
    Probe("F21", "배치용 표 2행의 캡션", "상", f21),
    Probe("F22", "이미지 2장 연속", "중", f22),
    Probe("F23", "문단 내 인라인 소형 아이콘", "중", f23),
    Probe("F24", "헤딩 직후 곧바로 표", "하", f24),
    Probe("F25", "헤딩 직후 곧바로 이미지", "하", f25),
    Probe("F26", "들여쓰기 인용 문단", "중", f26),
    Probe("F27", "외부 하이퍼링크", "하", f27),
    Probe("F28", "머리말 (매 쪽 반복)", "중", f28),
    Probe("F29", "꼬리말 + PAGE/NUMPAGES", "중", f29),
    Probe("F30", "명시적 페이지 나눔", "하", f30),
    Probe("F31", "빈 스페이서 문단", "하", f31),
    Probe("F32", "스마트 따옴표 ASCII 정규화", "중", f32),
    Probe("F33", "U+2212 마이너스 부호", "중", f33),
    Probe("F34", "한·영 혼재 토큰", "하", f34),
    Probe("F35", "천단위 구분 숫자", "하", f35),
]

REGISTRY: Dict[str, List[Probe]] = {"L1_naive_spec": L1_NAIVE}


def run(case: str, doc: Doc) -> List[ProbeResult]:
    out: List[ProbeResult] = []
    for p in REGISTRY.get(case, []):
        try:
            status, detail = p.fn(doc)
        except Exception as exc:  # 프로브 자체의 버그가 실행을 멈추지 않도록
            status, detail = FAIL, "probe error: %s: %s" % (type(exc).__name__, exc)
        out.append(ProbeResult(p.fid, p.name, p.difficulty, status, detail))
    return out
