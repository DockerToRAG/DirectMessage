# -*- coding: utf-8 -*-
"""Word 번호 오라클 탐침 3 — 글머리 수준 뒤 번호 · 표 칸 안 깊은 빈 문단 · lvlRestart (합성 · 저장소 밖)."""
import sys, zipfile
src, out = sys.argv[1:3]
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
absn, nums, body = [], [], []
def lvl(i, fmt, text, extra=""):
    return '<w:lvl w:ilvl="%d"><w:start w:val="1"/><w:numFmt w:val="%s"/>%s<w:lvlText w:val="%s"/><w:lvlJc w:val="left"/></w:lvl>' % (i, fmt, extra, text)
def define(nid, levels):
    absn.append('<w:abstractNum w:abstractNumId="%d"><w:multiLevelType w:val="multilevel"/>%s</w:abstractNum>' % (nid, "".join(levels)))
    nums.append('<w:num w:numId="%d"><w:abstractNumId w:val="%d"/></w:num>' % (nid, nid))
def para(tag, nid, ilvl=0, runs=None):
    r = runs if runs is not None else '<w:r><w:t xml:space="preserve">%s: x</w:t></w:r>' % tag
    return '<w:p><w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="%d"/><w:numId w:val="%d"/></w:numPr></w:pPr>%s</w:p>' % (ilvl, nid, r)
def head(t):
    return '<w:p><w:r><w:t>%s</w:t></w:r></w:p>' % t
# H01 (가) 수준 0 번호 · 수준 1 글머리(%1.%2 가 아닌 •) · 수준 0 번호 — 글머리 수준이 먼저 나오면?
define(501, [lvl(0, "decimal", "%1."), lvl(1, "bullet", "•"), lvl(2, "decimal", "%1.%3.")])
body += [head("H01 글머리 수준 뒤"), para("H01a", 501, 1), para("H01b", 501, 0), para("H01c", 501, 1), para("H01d", 501, 2), para("H01e", 501, 0)]
# H02 (나) 표 칸 안 수준 2 빈 번호 문단 → 표 뒤 수준 1
define(502, [lvl(0, "decimal", "%1."), lvl(1, "decimal", "%1.%2."), lvl(2, "decimal", "%1.%2.%3.")])
cell = '<w:tc><w:tcPr><w:tcW w:w="4000" w:type="dxa"/></w:tcPr>%s</w:tc>'
tbl = '<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/></w:tblPr><w:tblGrid><w:gridCol w:w="4000"/></w:tblGrid><w:tr>%s</w:tr></w:tbl>' % (cell % para("", 502, 2, runs=""))
body += [head("H02 표 칸 안 깊은 빈 문단"), para("H02a", 502, 0), tbl, para("H02b", 502, 1), para("H02c", 502, 2)]
# H03 같은 것을 표 밖 빈 문단으로 (D-163 이 넓힐 자리)
define(503, [lvl(0, "decimal", "%1."), lvl(1, "decimal", "%1.%2."), lvl(2, "decimal", "%1.%2.%3.")])
body += [head("H03 표 밖 깊은 빈 문단"), para("H03a", 503, 0), para("", 503, 2, runs=""), para("H03b", 503, 1), para("H03c", 503, 2)]
# H04 lvlRestart=1 이 수준 2 에 — 수준 1 이 와도 다시 시작하지 않는가
define(504, [lvl(0, "decimal", "%1."), lvl(1, "decimal", "%1.%2."), lvl(2, "decimal", "%1.%2.%3.", '<w:lvlRestart w:val="1"/>')])
body += [head("H04 lvlRestart 1"), para("H04a", 504, 0), para("H04b", 504, 1), para("H04c", 504, 2), para("H04d", 504, 2), para("H04e", 504, 1), para("H04f", 504, 2), para("H04g", 504, 0), para("H04h", 504, 1), para("H04i", 504, 2)]
# H05 lvlRestart=2 가 수준 3 에 — 수준 1(ilvl 1)이 오면 다시 시작, 수준 2(ilvl 2)는?
define(505, [lvl(0, "decimal", "%1."), lvl(1, "decimal", "%1.%2."), lvl(2, "decimal", "%1.%2.%3."), lvl(3, "decimal", "%1.%2.%3.%4.", '<w:lvlRestart w:val="2"/>')])
body += [head("H05 lvlRestart 2"), para("H05a", 505, 0), para("H05b", 505, 1), para("H05c", 505, 2), para("H05d", 505, 3), para("H05e", 505, 2), para("H05f", 505, 3), para("H05g", 505, 1), para("H05h", 505, 2), para("H05i", 505, 3)]
doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document %s xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><w:body>%s<w:sectPr><w:pgSz w:w="11906" w:h="16838"/></w:sectPr></w:body></w:document>' % (W, "".join(body)))
num = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering %s>%s%s</w:numbering>' % (W, "".join(absn), "".join(nums))
zin = zipfile.ZipFile(src)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
    for name in zin.namelist():
        data = zin.read(name)
        if name == "word/document.xml": data = doc.encode("utf-8")
        if name == "word/numbering.xml": data = num.encode("utf-8")
        zout.writestr(name, data)
