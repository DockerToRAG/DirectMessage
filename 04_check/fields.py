# -*- coding: utf-8 -*-
"""IR₀ 가 **필드 구간과 책갈피**를 담는가 (F8-1).

    PYTHONPATH=03_src python3 04_check/fields.py

## 왜 합성 증인인가

우리 11문서에는 복합 필드가 **0건**이다 (`w:fldSimple` 도 0건). `04_check`
는 `00_test/**/*.docx` 만 보므로(D-25) 코퍼스 전수만으로는 **초록**이고
변이를 잡지 못한다. 그래서 기댓값을 **글자로 적은** 증인을 둔다 (§6.5).

증인 넷은 F8-1 이 요구한 세 경우와 책갈피다.

    ① 여러 문단에 걸친 필드   begin·separate 가 첫 문단, end 가 넷째 문단
    ② 중첩 필드             TOC 의 결과 안에 PAGEREF
    ③ `w:fldSimple`         `w:instr` 과 **그 안의 글자**
    ④ 책갈피                문단 안의 것과 문단 **밖**의 것

전수 대조(315문서에서 XML 직접 계산과 IR₀ 계산이 같은가)는 이 검사가 아니라
`05_external/tools/toc1_ir0.py` 가 한다 — 외부 문서는 `04_check` 의 분모가
아니다.
"""

from __future__ import annotations

import atexit
import glob
import os
import shutil
import sys
import tempfile
import unicodedata
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                              # noqa: E402


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리(`w2m_*`)에 쓰면 검사 모음 두 벌을 함께 돌릴 때
    서로의 파일을 덮어 거짓 빨간불이 난다 (Q-59a C1)."""
    where = tempfile.mkdtemp(prefix="w2m_fields_")
    atexit.register(shutil.rmtree, where, True)
    return where


# ── 기댓값. **글자로 적는다** ──────────────────────────────────────────
#
# `(경로, ident, kind, part, opens, closes, start, end)`
SPAN = (
    ("body[0]", 0, "TOC", "code", True, False, 0, 0),
    ("body[0]", 0, "TOC", "result", False, False, 0, 2),
    ("body[1]", 0, "TOC", "result", False, False, 0, 4),
    ("body[2]", 0, "TOC", "result", False, False, 0, 4),
    ("body[3]", 0, "TOC", "result", False, True, 0, 1),
)
SPAN_CODE = 'TOC \\o "1-3" \\h'
# 중첩 — 바깥이 depth 0, 안쪽이 depth 1
NEST = (("TOC", 0, False), ("PAGEREF", 1, False))
NEST_CODE = "PAGEREF _Toc1 \\h"
NEST_TEXT = "7"
# `w:fldSimple` — 글자가 **문단 글자에 들어온다**
SIMPLE_TEXT = "3"
SIMPLE = ("PAGE", "PAGE", True, "result", True, True, 0, 1)
# 책갈피 — 문단 밖의 것은 **다음 문단**에 붙고 `outside` 가 참이다.
# 뒤에 문단이 없는 것은 `Document.bookmarks` 로 간다
BOOK = (("바깥", "1", "start", 0, True),
        ("안쪽", "2", "start", 0, False),
        ("", "2", "end", 2, False))
BOOK_TAIL = (("", "1", "end", 0, True),)

HEAD = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/'
        'wordprocessingml/2006/main">'
        '<w:body>')
TAIL = "</w:body></w:document>"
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


def made(name: str, body: str) -> str:
    """최소 `.docx` 를 임시 자리에 쓴다. 저장소에 파일을 넣지 않는다."""
    where = _scratch()
    path = os.path.join(where, name + ".docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
    return path


def run(*bits: str) -> str:
    return "<w:r>" + "".join(bits) + "</w:r>"


def text(body: str) -> str:
    return '<w:t xml:space="preserve">%s</w:t>' % body


def code(body: str) -> str:
    return '<w:instrText xml:space="preserve">%s</w:instrText>' % body


def char(kind: str) -> str:
    return '<w:fldChar w:fldCharType="%s"/>' % kind


def para(body: str) -> str:
    return "<w:p>" + body + "</w:p>"


def marks(doc, index):
    return tuple(doc.body[index].fields)


def span(bad: list) -> None:
    """증인 ① — 네 문단에 걸친 하나의 필드."""
    path = made("span", "".join((
        para(run(char("begin")) + run(code(' TOC \\o "1-3" \\h '))
             + run(char("separate")) + run(text("머리"))),
        para(run(text("항목 1"))),
        para(run(text("항목 2"))),
        para(run(text("끝")) + run(char("end"))),
    )))
    doc = parse.parse(path)
    got = []
    for index in range(4):
        for item in marks(doc, index):
            got.append(("body[%d]" % index, item.ident, item.kind,
                        item.part, item.opens, item.closes, item.start,
                        item.end))
            if item.code != SPAN_CODE:
                bad.append("증인 ① — 코드가 %r 다 (기대 %r)"
                           % (item.code, SPAN_CODE))
    print("%-28s 필드 조각 %d개" % ("증인 ① 여러 문단", len(got)))
    if tuple(got) != SPAN:
        bad.append("증인 ① — 조각이 %s 다 (기대 %s)" % (got, list(SPAN)))


def nest(bad: list) -> None:
    """증인 ② — 목차 결과 안의 `PAGEREF`."""
    path = made("nest", para(
        run(char("begin")) + run(code(' TOC \\o "1-3" \\h '))
        + run(char("separate"))
        + run(char("begin")) + run(code(" PAGEREF _Toc1 \\h "))
        + run(char("separate")) + run(text("7")) + run(char("end"))
        + run(char("end"))))
    doc = parse.parse(path)
    seen, inner = [], None
    for item in marks(doc, 0):
        key = (item.kind, item.depth, item.simple)
        if key not in seen:
            seen.append(key)
        if item.kind == "PAGEREF" and item.part == "result":
            inner = item
    print("%-28s 필드 %d종" % ("증인 ② 중첩", len(seen)))
    if tuple(seen) != NEST:
        bad.append("증인 ② — 필드가 %s 다 (기대 %s)" % (seen, list(NEST)))
    if inner is None:
        bad.append("증인 ② — 안쪽 `PAGEREF` 의 결과 조각이 없다")
    else:
        if inner.code != NEST_CODE:
            bad.append("증인 ② — 안쪽 코드가 %r 다 (기대 %r)"
                       % (inner.code, NEST_CODE))
        here = doc.body[0].text[inner.start:inner.end]
        if here != NEST_TEXT:
            bad.append("증인 ② — 안쪽 결과 글자가 %r 다 (기대 %r)"
                       % (here, NEST_TEXT))


def simple(bad: list) -> None:
    """증인 ③ — `w:fldSimple` 의 글자가 문단 글자에 들어온다."""
    path = made("simple", para(
        '<w:fldSimple w:instr=" PAGE ">' + run(text("3"))
        + "</w:fldSimple>"))
    doc = parse.parse(path)
    body = doc.body[0]
    print("%-28s 글자 %r" % ("증인 ③ fldSimple", body.text))
    if body.text != SIMPLE_TEXT:
        bad.append("증인 ③ — 문단 글자가 %r 다 (기대 %r). `w:fldSimple` 의"
                   " 글자가 IR₀ 로 안 들어왔다" % (body.text, SIMPLE_TEXT))
    got = [(i.kind, i.code, i.simple, i.part, i.opens, i.closes, i.start,
            i.end) for i in marks(doc, 0)]
    if tuple(got) != (SIMPLE,):
        bad.append("증인 ③ — 조각이 %s 다 (기대 %s)" % (got, [SIMPLE]))


def book(bad: list) -> None:
    """증인 ④ — 문단 안의 책갈피와 문단 **밖**의 책갈피."""
    path = made("book", "".join((
        '<w:bookmarkStart w:id="1" w:name="바깥"/>',
        para('<w:bookmarkStart w:id="2" w:name="안쪽"/>' + run(text("가나"))
             + '<w:bookmarkEnd w:id="2"/>'),
        '<w:bookmarkEnd w:id="1"/>',
    )))
    doc = parse.parse(path)
    got = tuple((b.name, b.ident, b.kind, b.at, b.outside)
                for b in doc.body[0].bookmarks)
    tail = tuple((b.name, b.ident, b.kind, b.at, b.outside)
                 for b in doc.bookmarks)
    print("%-28s 문단 %d개 · 문서 끝 %d개" % ("증인 ④ 책갈피", len(got),
                                              len(tail)))
    if got != BOOK:
        bad.append("증인 ④ — 문단의 책갈피가 %s 다 (기대 %s)"
                   % (list(got), list(BOOK)))
    if tail != BOOK_TAIL:
        bad.append("증인 ④ — 문서 끝 책갈피가 %s 다 (기대 %s)"
                   % (list(tail), list(BOOK_TAIL)))


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def census(case: str, path: str) -> None:
    """우리 문서의 필드·책갈피 수를 **출력만** 한다 (0 이 정상이다)."""
    doc = parse.parse(path)
    fields = books = 0
    for block in walk_blocks(doc.body):
        if isinstance(block, parse.ir0.Paragraph):
            fields += len({item.ident for item in block.fields})
            books += len(block.bookmarks)
    print("%-28s 필드 %3d · 책갈피 %3d" % (case, fields, books))


def walk_blocks(blocks):
    for block in blocks:
        yield block
        if isinstance(block, parse.ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    yield from walk_blocks(cell.blocks)
        elif isinstance(block, parse.ir0.Sdt):
            yield from walk_blocks(block.blocks)


def main(argv=()) -> int:
    bad: list = []
    print("%-28s %s" % ("증인·문서", "결과"))
    print("-" * 64)
    span(bad)
    nest(bad)
    simple(bad)
    book(bad)
    synthetic = len(bad)
    found = _docs()
    for path in found:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(path))[:-len(".docx")]
        census(case, path)
    print()
    if not bad:
        print("증인 4 · 문서 %d개 · 어긋남 0건" % len(found))
        return 0
    print("── 어긋남 ──")
    for line in bad:
        print("   %s" % line)
    print()
    # 증인과 문서의 어긋남을 **한 수로 세지 않는다** — 분모가 다르다 (Q-56)
    print("어긋남 %d건 — 증인 %d건 · 문서 %d건"
          % (len(bad), synthetic, len(bad) - synthetic))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
