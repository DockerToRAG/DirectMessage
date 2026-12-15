# -*- coding: utf-8 -*-
"""목차 라벨 — `toc_field` · `toc_style` · `toc_gallery` (F8-2).

    PYTHONPATH=03_src python3 04_check/tocs.py

문서 쪽은 목차 라벨의 **수**를 본다 — 기댓값은 `TOCS` 에 글자로 적고 표에
없는 문서는 0 이다. 라벨의 내용(세 신호 · 해제 규칙)은 기댓값을 **글자로
적은** 합성 증인이 본다 (§6.5).

증인이 덮는 것

    ① 목차 필드의 결과 구역    두 문단에 걸친 `TOC` 필드
    ② 구역 밖 `toc N` 스타일   필드 없이 스타일만
    ③ `docPartGallery`        `Table of Contents` sdt 안 (기록만)
    ④ 캡션 목록               `\\c` 가 붙은 필드
    ⑤ **물려받은 이름은 쓰지 않는다**  `basedOn` 으로 `toc 2` 를 물려받은
                               스타일은 `toc_style` 이 **비어야** 한다

⑤ 가 중요한 이유: 코퍼스에 물려받은 사례가 **0건**이라 전수로는 둘을 가를
수 없다. 규칙이 성립한다는 것과 발화가 0 건이라는 것은 다른 사실이다.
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
from word2md.dla import headings as _headings          # noqa: E402
from word2md.dla import pipeline, walk                 # noqa: E402


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리(`w2m_*`)에 쓰면 검사 모음 두 벌을 함께 돌릴 때
    서로의 파일을 덮어 거짓 빨간불이 난다 (Q-59a C1)."""
    where = tempfile.mkdtemp(prefix="w2m_tocs_")
    atexit.register(shutil.rmtree, where, True)
    return where


# ── 문서 쪽 기댓값 — 목차 라벨의 수. **글자로 적는다** ──────────────────
#
# 표에 없는 문서는 0 이다. 수가 다르면 빨간불이다 — 없던 문서에 라벨이 생기는
# 것도, 있던 라벨이 늘거나 주는 것도 같은 종류의 변화다
TOCS = {"자동번호_시험문서": 15}

# ── 기댓값. **글자로 적는다** ──────────────────────────────────────────
#
# `(경로, 필드 ident, 캡션 목록, toc_style, gallery)`
LABELS = (
    ("body[0]", 0, False, 1, False),
    ("body[1]", 0, False, None, False),
    ("body[2]", -1, False, 2, False),
    ("body[3]sdt[0]", -1, False, None, True),
    ("body[5]", 1, True, None, False),
)
# ⑤ 물려받은 이름 — 라벨이 비어야 한다
INHERIT = ("body[4]", -1, False, None, False)

# ⑥ 제목 해제 (F8-3). **목차 구역의 문단은 제목이 되지 않는다.**
# 기댓값을 글자로 적는다 — 규칙이 켜지면 제목이 아니고, 끄면 제목이 된다
RELEASE_OFF = ("body[0]", "body[1]")   # 규칙을 끄면 제목이 되는 자리
RELEASE_ON = ()                        # 규칙이 켜지면 제목이 하나도 없다

HEAD = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/'
        'wordprocessingml/2006/main"><w:body>')
TAIL = "</w:body></w:document>"
STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
          'wordprocessingml/2006/main">'
          '<w:style w:styleId="TOC1"><w:name w:val="toc 1"/></w:style>'
          '<w:style w:styleId="TOC2"><w:name w:val="toc 2"/></w:style>'
          '<w:style w:styleId="Borrow"><w:basedOn w:val="TOC2"/></w:style>'
          '</w:styles>')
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


def run(*bits: str) -> str:
    return "<w:r>" + "".join(bits) + "</w:r>"


def text(body: str) -> str:
    return '<w:t xml:space="preserve">%s</w:t>' % body


def code(body: str) -> str:
    return '<w:instrText xml:space="preserve">%s</w:instrText>' % body


def char(kind: str) -> str:
    return '<w:fldChar w:fldCharType="%s"/>' % kind


def para(body: str, style: str = "") -> str:
    pr = ('<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style) if style else ""
    return "<w:p>" + pr + body + "</w:p>"


def witness() -> str:
    """증인 문서. 자리마다 **무엇을 묻는지**가 다르다."""
    body = "".join((
        # ① 두 문단에 걸친 목차 필드. 첫 문단은 `toc 1` 스타일이다
        para(run(char("begin")) + run(code(' TOC \\o "1-3" \\h '))
             + run(char("separate")) + run(text("항목 A")), "TOC1"),
        para(run(text("항목 B")) + run(char("end"))),
        # ② 구역 **밖**의 `toc N` 스타일
        para(run(text("구역 밖 목차 문단")), "TOC2"),
        # ③ `docPartGallery` sdt 안 (기록만)
        '<w:sdt><w:sdtPr><w:docPartGallery w:val="Table of Contents"/>'
        "</w:sdtPr><w:sdtContent>"
        + para(run(text("목차"))) + "</w:sdtContent></w:sdt>",
        # ⑤ `basedOn` 으로 `toc 2` 를 물려받은 스타일 — 라벨이 **비어야** 한다
        para(run(text("물려받은 스타일")), "Borrow"),
        # ④ 캡션 목록
        para(run(char("begin")) + run(code(' TOC \\c "Figure" '))
             + run(char("separate")) + run(text("그림 1"))
             + run(char("end"))),
    ))
    where = _scratch()
    path = os.path.join(where, "tocs.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/styles.xml", STYLES)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
    return path


def rows(labels):
    return tuple((item.path, item.field, item.caption, item.style,
                  item.gallery) for item in labels.tocs)


def check_witness(bad: list) -> None:
    doc = parse.parse(witness())
    labels = pipeline.run(doc)
    got = rows(labels)
    print("%-28s 라벨 %d개" % ("증인 목차", len(got)))
    if got != LABELS:
        bad.append("증인 — 라벨이 %s 다 (기대 %s)" % (list(got), list(LABELS)))
    if INHERIT[0] in [one[0] for one in got]:
        bad.append("증인 ⑤ — 물려받은 이름으로 `toc_style` 이 붙었다: %s"
                   % [one for one in got if one[0] == INHERIT[0]])


def release_doc() -> str:
    """해제 증인 — 목차 항목 둘. 규칙을 끄면 추론이 제목으로 올린다.

    두 항목은 **목차 필드의 결과 구역**에만 들고 `toc N` 스타일이 아니다.
    D-155 의 반대 증거 E4 가 `toc N` 스타일을 따로 막으므로, 스타일을 두면
    규칙(D-67)을 꺼도 제목이 되지 않아 이 증인이 D-67 을 재지 못한다 — 그래서
    필드 결과 구역(`toc_field`)으로만 막히는 자리를 둔다.

    글자는 `1. 소개` 꼴이다. 규칙을 끄면 두 항목은 목차 필드 결과의 항목
    글자(A4b)라 꼴 판정 밖에서 문단마다 판정되고(D-159), 뒤에 본문이 와서
    (첫 항목은 더 깊은 눈금의 둘째 항목을 지나) D1 로 확정이다. 본문 크기
    (`sz` 22)와 중위 길이는 뒤의 긴 문단 둘이 정한다.
    """
    big = '<w:rPr><w:sz w:val="28"/></w:rPr>'
    body_sz = '<w:rPr><w:sz w:val="22"/></w:rPr>'
    long_text = ("이 문단은 본문이다. 본문 크기와 길이 관문의 바탕이 되는 "
                 "중위 길이를 정하려고 충분히 길게 적었다.")
    body = "".join((
        para(run(char("begin")) + run(code(' TOC \\o "1-3" \\h '))
             + run(char("separate")) + run(big, text("1. 소개"))),
        para(run(big, text("1.1. 배경")) + run(char("end"))),
        para(run(body_sz, text(long_text))),
        para(run(body_sz, text(long_text))),
    ))
    where = _scratch()
    path = os.path.join(where, "release.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/styles.xml", STYLES)
        zf.writestr("word/document.xml", HEAD + body + TAIL)
    return path


def check_release(bad: list) -> None:
    """규칙이 켜진 결과와 **끈 결과**를 함께 본다 (변이를 코드로 둔다)."""
    doc = parse.parse(release_doc())
    labels = pipeline.run(doc)
    on = tuple(item.path for item in labels.headings)
    # 규칙을 끈 판정 — `pipeline._d3` 와 같은 차례(선언 라벨 → 등급 → 라벨)를
    # `blocked=()` 로 밟는다. 추론 제목은 등급의 확정이다 (D-155)
    every = walk.paragraphs(doc) + walk.parts(doc)
    sites = pipeline._outside_box(every)
    first = _headings.label(sites, labels.stats, blocked=(), inferred=False)
    graded = _headings.grade(doc, sites, every, walk.tables(doc),
                             labels.stats, first, blocked=())
    off = tuple(item.path for item in
                _headings.label(sites, labels.stats, blocked=(),
                                graded=graded))
    print("%-28s 규칙 켬 %s · 끔 %s" % ("증인 해제", list(on), list(off)))
    if on != RELEASE_ON:
        bad.append("증인 ⑥ — 규칙이 켜졌는데 제목이 %s 다 (기대 %s)"
                   % (list(on), list(RELEASE_ON)))
    if off != RELEASE_OFF:
        bad.append("증인 ⑥ 변이 — 규칙을 끄면 제목이 %s 여야 한다 (받은 값"
                   " %s). 이 자리가 비면 증인이 아무것도 재지 않는다"
                   % (list(RELEASE_OFF), list(off)))


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def main(argv=()) -> int:
    bad: list = []
    print("%-28s %s" % ("증인·문서", "결과"))
    print("-" * 64)
    check_witness(bad)
    check_release(bad)
    synthetic = len(bad)
    found = _docs()
    for path in found:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(path))[:-len(".docx")]
        labels = pipeline.run(parse.parse(path))
        print("%-28s 라벨 %3d개" % (case, len(labels.tocs)))
        want = TOCS.get(case, 0)
        if len(labels.tocs) != want:
            bad.append("%s — 목차 라벨이 %d개다 (기대 %d): %s"
                       % (case, len(labels.tocs), want, rows(labels)[:3]))
    print()
    if not bad:
        print("증인 2 · 문서 %d개 · 어긋남 0건" % len(found))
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
