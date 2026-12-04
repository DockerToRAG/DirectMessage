# -*- coding: utf-8 -*-
"""쪽 나눔 증거를 **센다**. 0 단계 측정 — 코드를 바꾸지 않는다.

제품 코드를 거치지 않고 **원문 OOXML** 을 직접 읽는다. 이유: 재려는 것의
일부(`w:lastRenderedPageBreak` · `sectPr` 의 자리)를 지금 `parse.py` 가
버리므로, IR₀ 로는 **있는지 없는지조차 알 수 없다**.

    python3 05_external/tools/page_census.py <경로...>

센다:

1. `w:lastRenderedPageBreak`(이하 **캐시**) 보유 문서 수 · `<Application>` 분포
2. `캐시 수 + 1` 과 `docProps/app.xml` 의 `<Pages>` 가 맞는 비율
3. 수동 나눔(`w:br type=page` · `w:pageBreakBefore` · `w:sectPr`)과 캐시의
   위치 관계
4. 쪽 경계가 문단 중간 · 표 중간에 걸리는 건수
"""

from __future__ import annotations

import os
import sys
import xml.etree.ElementTree as ET
import zipfile
from typing import Dict

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
EP = "{http://schemas.openxmlformats.org/officeDocument/2006/extended-properties}"


def _part(src: str, name: str):
    try:
        with zipfile.ZipFile(src) as zf:
            return zf.read(name)
    except Exception:
        return None


def _app(src: str):
    """(`<Application>`, `<Pages>`). 없으면 (`""`, `None`)."""
    raw = _part(src, "docProps/app.xml")
    if raw is None:
        return "", None
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        return "", None
    app = root.find(EP + "Application")
    pages = root.find(EP + "Pages")
    try:
        count = int((pages.text or "").strip()) if pages is not None else None
    except ValueError:
        count = None
    return (app.text or "").strip() if app is not None else "", count


def _runs_of(para):
    for child in para:
        if child.tag == W + "r":
            yield child
        elif child.tag == W + "hyperlink":
            for inner in child:
                if inner.tag == W + "r":
                    yield inner


def _para_scan(para):
    """문단 하나. (캐시 자리들, 수동 `br page` 수, 글자 길이).

    캐시 자리 = (앞에 글자가 있었나, 뒤에 글자가 있나).
    """
    events = []           # ("cache",) | ("text", n) | ("br",)
    for run in _runs_of(para):
        for child in run:
            if child.tag == W + "lastRenderedPageBreak":
                events.append(("cache",))
            elif child.tag == W + "t":
                if (child.text or "").strip():
                    events.append(("text", len(child.text or "")))
            elif child.tag == W + "br":
                if child.get(W + "type") == "page":
                    events.append(("br",))
    spots = []
    for index, item in enumerate(events):
        if item[0] != "cache":
            continue
        before = any(e[0] == "text" for e in events[:index])
        after = any(e[0] == "text" for e in events[index + 1:])
        spots.append((before, after))
    manual = sum(1 for e in events if e[0] == "br")
    chars = sum(e[1] for e in events if e[0] == "text")
    return spots, manual, chars


def _pPr(para):
    found = para.find(W + "pPr")
    return found if found is not None else ET.Element("none")


def _blocks(body):
    for child in body:
        if child.tag in (W + "p", W + "tbl"):
            yield child
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            if content is not None:
                for inner in _blocks(content):
                    yield inner


def scan(src: str):
    """문서 하나. 세부 수치를 담은 사전."""
    raw = _part(src, "word/document.xml")
    if raw is None:
        return None
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        return None
    body = root.find(W + "body")
    if body is None:
        return None

    out = {"cache": 0, "br_page": 0, "break_before": 0, "sect_inline": 0,
           "mid_para": 0, "head_para": 0, "tail_para": 0,
           "in_table": 0, "mid_table": 0, "head_table": 0,
           "cache_with_manual": 0, "cache_after_manual": 0, "cache_alone": 0,
           "manual_no_cache": 0}
    # block 하나가 걸친 쪽 수 → block 수. 쪽 번호를 **범위**로 두는 설계의
    # 근거다 (`PAGE_CRITERION.md` §7). block 머리가 아닌 자리의 캐시 수
    # + 1 이 그 block 이 걸친 쪽 수다
    span: Dict[int, int] = {}
    widest = (0, "")

    blocks = list(_blocks(body))
    # 블록마다: (캐시 자리 수, 수동 나눔 신호)
    prev_manual_tail = False
    for block in blocks:
        here_cache = 0
        manual_here = False
        if block.tag == W + "p":
            props = _pPr(block)
            if props.find(W + "pageBreakBefore") is not None:
                out["break_before"] += 1
                manual_here = True
            if props.find(W + "sectPr") is not None:
                out["sect_inline"] += 1
            spots, manual, _ = _para_scan(block)
            out["br_page"] += manual
            if manual:
                manual_here = True
            here_cache = len(spots)
            inside = 0
            for before, after in spots:
                if before and after:
                    out["mid_para"] += 1
                elif not before:
                    out["head_para"] += 1
                else:
                    out["tail_para"] += 1
                if before:
                    inside += 1          # 머리가 아니다 — 이 block 을 쪼갠다
            span[inside + 1] = span.get(inside + 1, 0) + 1
            if inside + 1 > widest[0]:
                widest = (inside + 1, "문단")
            tail_manual = bool(manual) or props.find(W + "sectPr") is not None
        else:
            rows = [r for r in block if r.tag == W + "tr"]
            inside = 0
            for index, row in enumerate(rows):
                for para in row.iter(W + "p"):
                    spots, manual, _ = _para_scan(para)
                    out["br_page"] += manual
                    here_cache += len(spots)
                    for before, after in spots:
                        out["in_table"] += 1
                        if index == 0 and not before:
                            out["head_table"] += 1
                        else:
                            out["mid_table"] += 1
                            inside += 1   # 표 머리가 아니다 — 표를 쪼갠다
                        if before and after:
                            out["mid_para"] += 1
                        elif not before:
                            out["head_para"] += 1
                        else:
                            out["tail_para"] += 1
            span[inside + 1] = span.get(inside + 1, 0) + 1
            if inside + 1 > widest[0]:
                widest = (inside + 1, "표")
            tail_manual = False
        out["cache"] += here_cache
        if here_cache:
            if manual_here:
                out["cache_with_manual"] += here_cache
            elif prev_manual_tail:
                out["cache_after_manual"] += here_cache
            else:
                out["cache_alone"] += here_cache
        elif manual_here or prev_manual_tail:
            out["manual_no_cache"] += 1
        prev_manual_tail = tail_manual

    # 문서 끝 `sectPr` 은 본문 직속이고 쪽 나눔이 아니다 — 세지 않는다
    app, pages = _app(src)
    out["app"] = app
    out["pages"] = pages
    out["src"] = src
    out["span"] = span
    out["widest"] = widest
    return out


def _bucket(app: str) -> str:
    low = app.lower()
    for name in ("microsoft office word", "libreoffice", "openoffice",
                 "polaris", "hancom", "wps", "docx4j", "aspose",
                 "python-docx"):
        if name in low:
            return app
    return app or "(없음)"


def main(argv) -> int:
    rows, bad = [], 0
    for path in sorted(argv):
        got = scan(path)
        if got is None:
            bad += 1
            continue
        rows.append(got)

    total = len(rows)
    with_cache = [r for r in rows if r["cache"]]
    print("## 1. 캐시 보유")
    print()
    print("파일 %d개 · 잰 것 %d개 · 재지 못한 것 %d개"
          % (len(argv), total, bad))
    print()
    print("캐시 보유 문서 **%d / %d** (%.1f%%) · 캐시 총 %d개"
          % (len(with_cache), total, 100.0 * len(with_cache) / max(total, 1),
             sum(r["cache"] for r in rows)))
    print()
    print("| `<Application>` | 문서 | 캐시 있는 문서 | 캐시 총수 |")
    print("|---|---:|---:|---:|")
    apps = {}
    for r in rows:
        key = _bucket(r["app"])
        a, b, c = apps.get(key, (0, 0, 0))
        apps[key] = (a + 1, b + (1 if r["cache"] else 0), c + r["cache"])
    for key in sorted(apps, key=lambda k: (-apps[k][0], k)):
        print("| %s | %d | %d | %d |" % ((key,) + apps[key]))
    print()

    print("## 2. `캐시 + 1` 과 `<Pages>`")
    print()
    have = [r for r in with_cache if r["pages"]]
    # **잘라서 적지 않는다.** 앞선 판은 `sorted(off)[:14]` 로 분포를 잘라
    # 양수 꼬리를 숨겼다 — 음수만 보이니 "캐시가 모자란다" 로 읽혔는데
    # 실제로는 캐시가 `<Pages>` 를 657 넘는 문서가 있었다. 방향 집계와
    # 양쪽 극단을 먼저 내고, 적은 쪽(양수)은 전부 적는다.
    delta_of = {}
    for r in have:
        delta_of[r["src"]] = (r["cache"] + 1) - r["pages"]
    neg = [r for r in have if delta_of[r["src"]] < 0]
    zero = [r for r in have if delta_of[r["src"]] == 0]
    pos = [r for r in have if delta_of[r["src"]] > 0]
    print("캐시도 있고 `<Pages>` 도 있는 문서 **%d개**" % len(have))
    print()
    print("| 방향 | 문서 | 비율 |")
    print("|---|---:|---:|")
    for label, group in (("음수 (캐시가 모자람)", neg),
                         ("**0 (일치)**", zero),
                         ("**양수 (캐시가 넘침)**", pos)):
        print("| %s | %d | %.1f%% |"
              % (label, len(group), 100.0 * len(group) / max(len(have), 1)))
    print()
    if neg:
        print("음수 폭 `%d … -1`" % min(delta_of[r["src"]] for r in neg))
    if pos:
        print("양수 폭 `+1 … +%d`" % max(delta_of[r["src"]] for r in pos))
    print()
    if pos:
        print("양수 쪽 **전부** (캐시+1 / `<Pages>`):")
        print()
        print("| 차이 | 캐시+1 | `<Pages>` | 문서 |")
        print("|---:|---:|---:|---|")
        for r in sorted(pos, key=lambda x: -delta_of[x["src"]]):
            print("| %+d | %d | %d | %s |"
                  % (delta_of[r["src"]], r["cache"] + 1, r["pages"],
                     os.path.basename(r["src"])[:44]))
        print()
    if neg:
        bucket = {}
        for r in neg:
            d = delta_of[r["src"]]
            key = ("-1" if d == -1 else "-2 … -5" if d >= -5
                   else "-6 … -20" if d >= -20 else "-21 이하")
            bucket[key] = bucket.get(key, 0) + 1
        print("음수 쪽 분포:")
        print()
        print("| 차이 | 문서 |")
        print("|---|---:|")
        for key in ("-1", "-2 … -5", "-6 … -20", "-21 이하"):
            if key in bucket:
                print("| %s | %d |" % (key, bucket[key]))
        print()
    print("`<Pages>` 가 없는 문서: %d · 캐시는 있으나 `<Pages>` 없음: %d"
          % (sum(1 for r in rows if not r["pages"]),
             len(with_cache) - len(have)))
    print()

    print("## 3. 수동 나눔과 캐시의 위치 관계")
    print()
    print("| 항목 | 건수 | 문서 |")
    print("|---|---:|---:|")
    for key, label in (("br_page", "`w:br type=page`"),
                       ("break_before", "`w:pageBreakBefore`"),
                       ("sect_inline", "문단에 붙은 `w:sectPr`"),
                       ("cache_with_manual", "캐시 — **같은 블록에 수동 나눔**"),
                       ("cache_after_manual", "캐시 — 직전 블록이 수동으로 끝남"),
                       ("cache_alone", "캐시 — 수동 신호 없음 (자연 나눔)"),
                       ("manual_no_cache", "수동 나눔인데 그 블록에 캐시 없음")):
        print("| %s | %d | %d |"
              % (label, sum(r[key] for r in rows),
                 sum(1 for r in rows if r[key])))
    print()

    print("## 5. 한 block 이 걸친 쪽 수")
    print()
    print("쪽 번호를 **범위**(`n_from … n_to`)로 두는 설계의 근거다 —")
    print("`PAGE_CRITERION.md` §7. 단일값이면 긴 표 하나가 레코드 수백 개를")
    print("만들고 그 전부가 표 **안쪽**을 가리킨다.")
    print()
    span = {}
    for r in rows:
        for width, count in r["span"].items():
            span[width] = span.get(width, 0) + count
    total_blocks = sum(span.values())
    multi = total_blocks - span.get(1, 0)
    multi_docs = sum(1 for r in rows
                     if any(k > 1 for k in r["span"]))
    print("| 걸친 쪽 수 | block 수 |")
    print("|---:|---:|")
    for width in sorted(span):
        if width == 1:
            print("| 1 (한 쪽에 들어간다) | %d |" % span[width])
        else:
            print("| **%d** | %d |" % (width, span[width]))
    print()
    print("최상위 block **%d개** · 두 쪽 이상 걸치는 것 **%d개 · %d문서** "
          "(%.2f%%) · 최대 **%d쪽**"
          % (total_blocks, multi, multi_docs,
             100.0 * multi / max(total_blocks, 1), max(span) if span else 0))
    print()

    print("## 4. 쪽 경계가 걸리는 자리")
    print()
    print("| 자리 | 건수 | 문서 |")
    print("|---|---:|---:|")
    for key, label in (("head_para", "문단 **머리** (앞에 글자 없음)"),
                       ("mid_para", "문단 **중간** (앞뒤 모두 글자)"),
                       ("tail_para", "문단 **끝** (뒤에 글자 없음)"),
                       ("in_table", "표 **안** (아래 둘의 합)"),
                       ("head_table", "표 머리 (첫 행 · 앞에 글자 없음)"),
                       ("mid_table", "표 **중간**")):
        print("| %s | %d | %d |"
              % (label, sum(r[key] for r in rows),
                 sum(1 for r in rows if r[key])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
