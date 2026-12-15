# -*- coding: utf-8 -*-
"""Word 번호 꼴 탐침 4 — 꼴마다 여러 값(시작값 하나짜리 목록을 값마다)."""
import sys, zipfile
src, out = sys.argv[1:3]
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
VALUES = list(range(1, 31)) + [39, 40, 41, 52, 53, 54, 78, 79, 99, 100, 101, 110, 111, 120, 702, 703, 999, 1000, 1001, 10000]
FORMATS = ["koreanDigital", "ganada", "chosung", "upperLetter", "lowerLetter"]
absn, nums, body = [], [], []
nid = 1000
for k, fmt in enumerate(FORMATS, 1):
    body.append('<w:p><w:r><w:t>%s</w:t></w:r></w:p>' % fmt)
    for v in VALUES:
        nid += 1
        absn.append('<w:abstractNum w:abstractNumId="%d"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="%d"/><w:numFmt w:val="%s"/><w:lvlText w:val="%%1"/><w:lvlJc w:val="left"/></w:lvl></w:abstractNum>' % (nid, v, fmt))
        nums.append('<w:num w:numId="%d"><w:abstractNumId w:val="%d"/></w:num>' % (nid, nid))
        body.append('<w:p><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="%d"/></w:numPr></w:pPr><w:r><w:t xml:space="preserve">K%02dv%d: x</w:t></w:r></w:p>' % (nid, k, v))
doc = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document %s><w:body>%s<w:sectPr><w:pgSz w:w="11906" w:h="16838"/></w:sectPr></w:body></w:document>' % (W, "".join(body))
num = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering %s>%s%s</w:numbering>' % (W, "".join(absn), "".join(nums))
zin = zipfile.ZipFile(src)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
    for name in zin.namelist():
        data = zin.read(name)
        if name == "word/document.xml": data = doc.encode("utf-8")
        if name == "word/numbering.xml": data = num.encode("utf-8")
        zout.writestr(name, data)
