# -*- coding: utf-8 -*-
"""`page_marks` 를 **원문에서 독립으로 다시 계산해** 견준다.

## 왜 필요했나

`04_check/roundtrip.py` 는 `page_marks` 의 **개수**와 **불변식**(`0 ≤ off ≤
len(text)` · 단조 증가)을 본다. 그런데 **값**을 원문과 대조하는 검사는
없다 — 값을 지키는 것은 동결 스냅샷뿐이고, `00_test` 전체의 캐시가
**2 개**다. offset 을 한 칸 밀어 두는 변이는 스냅샷만 잡는다.

3 단계가 offset 으로 쪽을 자르기 시작하면 그 표본으로는 부족하다. 이
도구는 외부 코퍼스 2,500 여 개로 **값까지** 견준다.

## 독립 구현이다

`parse.py` 를 부르지 않고 XML 에서 다시 센다. `ir0.Paragraph.text` 의
담김 규칙을 그대로 옮긴다 — 그래야 검사에 힘이 있다 (AGENTS.md §6.5:
기댓값을 제품 코드에서 유도하지 않는다).

    문단 자리   `w:r` 직속 · `w:hyperlink` 의 **직속 `w:r`** · `w:sdt` 의 문단
    링크 안     **직속 `w:r` 만** — 그래서 링크 안 `w:sdt` 글자는 세지 않는다

링크 안의 세지 않는 컨테이너에 든 캐시는 그 컨테이너가 **시작하는 자리**로
접는다 (`parse._inlines` 와 같은 규약).

    python3 05_external/tools/page_offsets.py <경로...>
"""

from __future__ import annotations

import os
import sys
import xml.etree.ElementTree as ET
import zipfile
from typing import List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                          # noqa: E402

W = parse.W


def _run_chars(run: ET.Element) -> Tuple[str, Tuple[int, ...]]:
    """`w:r` 하나의 글자와, 그 안 캐시의 지역 offset."""
    text: List[str] = []
    marks: List[int] = []
    count = 0
    for child in run:
        if child.tag == W + "t":
            body = child.text or ""
            text.append(body)
            count += len(body)
        elif child.tag == W + "tab":
            text.append("\t")
            count += 1
        elif child.tag == W + "lastRenderedPageBreak":
            marks.append(count)
    return "".join(text), tuple(marks)


def scan(owner: ET.Element, inside_link: bool = False
         ) -> Tuple[str, Tuple[int, ...]]:
    """컨테이너 하나의 (글자, 캐시 offset). **`Paragraph.text` 규칙이다.**"""
    out: List[str] = []
    marks: List[int] = []
    base = 0
    for child in owner:
        if child.tag == W + "r":
            body, local = _run_chars(child)
            marks.extend(base + off for off in local)
            out.append(body)
            base += len(body)
        elif child.tag == W + "hyperlink":
            body, inner = scan(child, inside_link=True)
            marks.extend(base + min(off, len(body)) for off in inner)
            if not inside_link:
                out.append(body)
                base += len(body)
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            if content is None:
                continue
            # 인라인 `w:sdt` 는 안쪽 문단에 담긴다 — 겉 문단의 캐시가 아니다.
            # 글자만 센다
            body, _ = scan(content)
            if not inside_link:
                out.append(body)
                base += len(body)
    return "".join(out), tuple(marks)


def paragraphs(owner: ET.Element):
    """`w:p` 를 **IR₀ 가 담는 것과 같은 자리에서** 거둔다."""
    for child in owner:
        if child.tag == W + "p":
            yield child
            for item in child:
                if item.tag == W + "sdt":
                    content = item.find(W + "sdtContent")
                    if content is not None and content.find(W + "p") is None:
                        # 인라인 `w:sdt` → `_sdt_inline` 이 문단으로 감싼다
                        yield content
        elif child.tag == W + "tbl":
            for row in child:
                if row.tag != W + "tr":
                    continue
                for cell in row:
                    if cell.tag == W + "tc":
                        yield from paragraphs(cell)
                    elif cell.tag == W + "sdt":
                        inner = cell.find(W + "sdtContent")
                        if inner is not None:
                            yield from paragraphs(inner)
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            if content is not None:
                yield from paragraphs(content)


def mine(doc: ir0.Document):
    """IR₀ 쪽 `(text, marks)` 다중집합. 인라인 `Sdt` 안까지 내려간다."""
    out = []

    def blocks(items):
        for block in items:
            if isinstance(block, ir0.Paragraph):
                yield block
                for item in block.inlines:
                    if isinstance(item, ir0.Sdt):
                        yield from blocks(item.blocks)
            elif isinstance(block, ir0.Table):
                for row in block.rows:
                    for cell in row.cells:
                        yield from blocks(cell.blocks)
            elif isinstance(block, ir0.Sdt):
                yield from blocks(block.blocks)

    for para in blocks(doc.body):
        if para.page_marks:
            out.append((para.text, tuple(para.page_marks)))
    return sorted(out)


def main(argv) -> int:
    files = ok = bad = 0
    total_marks = 0
    wrong = []
    for path in sorted(argv):
        files += 1
        try:
            doc = parse.parse(path)
            root = ET.fromstring(zipfile.ZipFile(path).read(
                "word/document.xml"))
        except Exception:
            continue
        body = root.find(W + "body")
        if body is None:
            continue
        ok += 1
        want = []
        for para in paragraphs(body):
            text, marks = scan(para)
            if marks:
                want.append((text, marks))
        want = sorted(want)
        got = mine(doc)
        total_marks += sum(len(m) for _, m in want)
        if got != want:
            bad += 1
            only_want = [x for x in want if x not in got][:2]
            only_got = [x for x in got if x not in want][:2]
            wrong.append((os.path.basename(path)[:44], len(want), len(got),
                          only_want, only_got))
        if files % 100 == 0:
            print("  … %d/%d" % (files, len(argv)), flush=True)

    print()
    print("파일 %d개 · 잰 것 %d개 · 캐시 %d개" % (files, ok, total_marks))
    print("`(text, marks)` 가 **어긋난 문서: %d개**" % bad)
    for name, nw, ng, ow, og in wrong[:8]:
        print()
        print("   %s  원문 %d문단 / IR₀ %d문단" % (name, nw, ng))
        for text, marks in ow:
            print("      원문만 %s %r" % (list(marks), text[:40]))
        for text, marks in og:
            print("      IR₀만  %s %r" % (list(marks), text[:40]))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
