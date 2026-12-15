# -*- coding: utf-8 -*-
"""Word 번호 오라클 탐침 문서 — 번호 꼴 · 글상자 · 빈 번호 문단 (합성 · 저장소 밖)."""
import sys, zipfile
src, out = sys.argv[1:3]
FORMATS = [("koreanDigital", 1, 12), ("koreanCounting", 1, 12), ("koreanLegal", 1, 12), ("koreanDigital2", 1, 12),
           ("ideographDigital", 1, 12), ("chineseCounting", 1, 12), ("japaneseCounting", 1, 12),
           ("ordinal", 1, 4), ("cardinalText", 1, 4), ("ordinalText", 1, 4),
           ("decimalFullWidth", 8, 4), ("decimalEnclosedFullstop", 1, 4), ("decimalEnclosedParen", 1, 4),
           ("ganada", 13, 4), ("chosung", 13, 4), ("decimalEnclosedCircle", 19, 4), ("upperLetter", 25, 4),
           ("decimalZero", 8, 4), ("ideographTraditional", 1, 4), ("iroha", 1, 4), ("aiueo", 1, 4),
           ("hex", 9, 4), ("lowerRoman", 38, 3), ("upperRoman", 3998, 3)]
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
absn, nums, body = [], [], []
def lvl(i, fmt, text, start=1, pstyle=""):
    ps = '<w:pStyle w:val="%s"/>' % pstyle if pstyle else ""
    return ('<w:lvl w:ilvl="%d"><w:start w:val="%d"/><w:numFmt w:val="%s"/>%s<w:lvlText w:val="%s"/><w:lvlJc w:val="left"/></w:lvl>'
            % (i, start, fmt, ps, text))
def define(nid, levels):
    absn.append('<w:abstractNum w:abstractNumId="%d"><w:multiLevelType w:val="multilevel"/>%s</w:abstractNum>' % (nid, "".join(levels)))
    nums.append('<w:num w:numId="%d"><w:abstractNumId w:val="%d"/></w:num>' % (nid, nid))
def para(tag, nid=None, ilvl=0, text="x", extra_ppr="", runs=None, pstyle="ListParagraph"):
    np_ = '<w:numPr><w:ilvl w:val="%d"/><w:numId w:val="%d"/></w:numPr>' % (ilvl, nid) if nid else ""
    ps = '<w:pStyle w:val="%s"/>' % pstyle if pstyle else ""
    r = runs if runs is not None else '<w:r><w:t xml:space="preserve">%s: %s</w:t></w:r>' % (tag, text)
    return '<w:p><w:pPr>%s%s%s</w:pPr>%s</w:p>' % (ps, np_, extra_ppr, r)
for k, (fmt, start, count) in enumerate(FORMATS, 1):
    nid = 100 + k
    define(nid, [lvl(0, fmt, "%1.", start)])
    body.append(para("", text="", runs='<w:r><w:t>%s start=%d</w:t></w:r>' % (fmt, start), pstyle=""))
    for j in range(count):
        body.append(para("F%02d%s" % (k, "abcdefghijkl"[j]), nid))
# 글상자 — 본문 · 상자 1(수준 0 둘) · 상자 2(수준 0 · 수준 1) · 본문
define(201, [lvl(0, "decimal", "%1."), lvl(1, "decimal", "%1.%2.")])
def box(ident, paras):
    return ('<w:p><w:r><w:pict><v:shape id="%s" type="#_x0000_t202" style="width:360pt;height:60pt"><v:textbox><w:txbxContent>%s</w:txbxContent></v:textbox></v:shape></w:pict></w:r><w:r><w:t>닻 %s</w:t></w:r></w:p>'
            % (ident, "".join(paras), ident))
body.append(para("B01a", 201))
body.append(box("tb1", [para("B01b", 201), para("B01c", 201)]))
body.append(para("B01d", 201))
body.append(box("tb2", [para("B01e", 201), para("B01f", 201, 1)]))
body.append(para("B01g", 201))
# 빈 번호 문단의 갈래
kinds = [("직접 numPr · 빈 문단", lambda nid: para("", nid, runs="")),
         ("문단표 숨김", lambda nid: para("", nid, runs="", extra_ppr="<w:rPr><w:vanish/></w:rPr>")),
         ("쪽 나눔만", lambda nid: para("", nid, runs='<w:r><w:br w:type="page"/></w:r>')),
         ("책갈피만", lambda nid: para("", nid, runs='<w:bookmarkStart w:id="77" w:name="bm77"/><w:bookmarkEnd w:id="77"/>')),
         ("공백만", lambda nid: para("", nid, runs='<w:r><w:t xml:space="preserve">   </w:t></w:r>')),
         ("탭만", lambda nid: para("", nid, runs='<w:r><w:tab/></w:r>'))]
for k, (name, make) in enumerate(kinds, 1):
    nid = 300 + k
    define(nid, [lvl(0, "decimal", "%1.")])
    body.append(para("", text="", runs='<w:r><w:t>빈 문단 갈래 %d %s</w:t></w:r>' % (k, name), pstyle=""))
    body.append(para("E%02da" % k, nid))
    body.append(make(nid))
    body.append(para("E%02db" % k, nid))
# 스타일에서 온 번호 — 빈 문단
define(11, [lvl(0, "decimal", "제%1장", 1, "ChapterKo")])
body.append(para("", text="", runs='<w:r><w:t>빈 문단 갈래 7 스타일 번호</w:t></w:r>', pstyle=""))
body.append(para("E07a", pstyle="ChapterKo"))
body.append(para("", pstyle="ChapterKo", runs=""))
body.append(para("E07b", pstyle="ChapterKo"))
doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document %s xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office"><w:body>%s<w:sectPr><w:pgSz w:w="11906" w:h="16838"/></w:sectPr></w:body></w:document>'
       % (W, "".join(body)))
num = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering %s>%s%s</w:numbering>' % (W, "".join(absn), "".join(nums))
zin = zipfile.ZipFile(src)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
    for name in zin.namelist():
        data = zin.read(name)
        if name == "word/document.xml": data = doc.encode("utf-8")
        if name == "word/numbering.xml": data = num.encode("utf-8")
        zout.writestr(name, data)
print("문단", len(body))
