# -*- coding: utf-8 -*-
"""Word 번호 오라클 탐침 2 — 구역 나눔 문단 · 표 칸 안 빈 문단 · 숨긴 문단표 (합성 · 저장소 밖)."""
import sys, zipfile
src, out = sys.argv[1:3]
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
absn, nums, body = [], [], []
def define(nid, pstyle=""):
    ps = '<w:pStyle w:val="%s"/>' % pstyle if pstyle else ""
    absn.append('<w:abstractNum w:abstractNumId="%d"><w:multiLevelType w:val="multilevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/>%s<w:lvlText w:val="%%1."/><w:lvlJc w:val="left"/></w:lvl></w:abstractNum>' % (nid, ps))
    nums.append('<w:num w:numId="%d"><w:abstractNumId w:val="%d"/></w:num>' % (nid, nid))
def para(tag, nid=None, runs=None, extra="", pstyle="ListParagraph"):
    np_ = '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="%d"/></w:numPr>' % nid if nid else ""
    ps = '<w:pStyle w:val="%s"/>' % pstyle if pstyle else ""
    r = runs if runs is not None else '<w:r><w:t xml:space="preserve">%s: x</w:t></w:r>' % tag
    return '<w:p><w:pPr>%s%s%s</w:pPr>%s</w:p>' % (ps, np_, extra, r)
def head(text):
    return '<w:p><w:r><w:t>%s</w:t></w:r></w:p>' % text
SECT = '<w:sectPr><w:type w:val="continuous"/><w:pgSz w:w="11906" w:h="16838"/></w:sectPr>'
# G01 직접 numPr · 구역 나눔만 든 빈 문단
define(401); body += [head("G01 구역 나눔 문단(직접)"), para("G01a", 401), para("", 401, runs="", extra=SECT), para("G01b", 401)]
# G02 스타일 번호 · 구역 나눔만 든 빈 문단
define(11, "ChapterKo"); body += [head("G02 구역 나눔 문단(스타일)"), para("G02a", pstyle="ChapterKo"), para("", pstyle="ChapterKo", runs="", extra=SECT), para("G02b", pstyle="ChapterKo")]
# G03 글자가 있는 문단에 구역 나눔
define(403); body += [head("G03 글자 있는 구역 나눔 문단"), para("G03a", 403), para("G03b", 403, extra=SECT), para("G03c", 403)]
# G04 표 칸 안의 빈 번호 문단 — 세 행 한 열
define(404)
def cell(inner):
    return '<w:tc><w:tcPr><w:tcW w:w="4000" w:type="dxa"/></w:tcPr>%s</w:tc>' % inner
rows = [cell(para("G04a", 404)), cell(para("", 404, runs="")), cell(para("G04b", 404))]
body += [head("G04 표 칸 안 빈 번호 문단"), '<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/></w:tblPr><w:tblGrid><w:gridCol w:w="4000"/></w:tblGrid>%s</w:tbl>' % "".join("<w:tr>%s</w:tr>" % r for r in rows), para("G04c", 404)]
# G05 글자가 있고 문단표만 숨김 (스타일 구분선 꼴)
define(405); body += [head("G05 글자 있음 · 문단표만 숨김"), para("G05a", 405), para("G05b", 405, extra="<w:rPr><w:vanish/></w:rPr>"), para("G05c", 405), para("G05d", 405)]
# G06 문단 전체가 숨김 (N14b 꼴) 뒤 하위 수준 없이
define(406); body += [head("G06 문단 전체 숨김"), para("G06a", 406), para("G06b", 406, runs='<w:r><w:rPr><w:vanish/></w:rPr><w:t>G06b: x</w:t></w:r>', extra="<w:rPr><w:vanish/></w:rPr>"), para("G06c", 406)]
doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document %s xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office"><w:body>%s<w:sectPr><w:pgSz w:w="11906" w:h="16838"/></w:sectPr></w:body></w:document>' % (W, "".join(body)))
num = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering %s>%s%s</w:numbering>' % (W, "".join(absn), "".join(nums))
zin = zipfile.ZipFile(src)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
    for name in zin.namelist():
        data = zin.read(name)
        if name == "word/document.xml": data = doc.encode("utf-8")
        if name == "word/numbering.xml": data = num.encode("utf-8")
        zout.writestr(name, data)
