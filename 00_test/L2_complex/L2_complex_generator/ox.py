"""L2용 WordprocessingML 조각: 병합 셀 표, 부동 이미지, 수식(OMML), 각주, 구역."""
from xml.sax.saxutils import escape

EMU_CM = 360000


# ---- 런과 문단 ----------------------------------------------------------
def r(text, bold=False, italic=False):
    props = ("<w:b/>" if bold else "") + ("<w:i/>" if italic else "")
    props = f"<w:rPr>{props}</w:rPr>" if props else ""
    return f'<w:r>{props}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def p(*parts, style=None, numbering=None, align=None, outline=None, sect=None):
    props = ""
    if style:
        props += f'<w:pStyle w:val="{style}"/>'
    if numbering:
        props += f'<w:numPr><w:ilvl w:val="{numbering[1]}"/><w:numId w:val="{numbering[0]}"/></w:numPr>'
    if align:
        props += f'<w:jc w:val="{align}"/>'
    if outline is not None:
        props += f'<w:outlineLvl w:val="{outline}"/>'
    if sect:
        props += sect
    props = f"<w:pPr>{props}</w:pPr>" if props else ""
    body = "".join(x if x.startswith("<") else r(x) for x in parts)
    return f"<w:p>{props}{body}</w:p>"


def footnote_ref(n):
    return f'<w:r><w:rPr><w:rStyle w:val="61"/></w:rPr><w:footnoteReference w:id="{n}"/></w:r>'


def link(rid, text):
    return (f'<w:hyperlink r:id="{rid}"><w:r><w:rPr><w:rStyle w:val="62"/></w:rPr>'
            f'<w:t>{escape(text)}</w:t></w:r></w:hyperlink>')


# ---- 구역 ----------------------------------------------------------------
def sect_pr(cols=1, continuous=False, headers=False):
    s = "<w:sectPr>"
    if headers:
        s += ('<w:headerReference w:type="default" r:id="rHdr"/>'
              '<w:footerReference w:type="default" r:id="rFtr"/>')
    if continuous:
        s += '<w:type w:val="continuous"/>'
    s += ('<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" '
          'w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>')
    s += f'<w:cols w:num="{cols}" w:space="720"/>' if cols > 1 else '<w:cols w:space="720"/>'
    return s + "</w:sectPr>"


# ---- 그림 ----------------------------------------------------------------
class Pics:
    def __init__(self):
        self.n = 0

    def _graphic(self, rid, cx, cy, name):
        self.n += 1
        i = self.n
        g = ('<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
             f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{i}" name="{escape(name)}"/><pic:cNvPicPr/></pic:nvPicPr>'
             f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
             f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
             '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>')
        return i, g

    def inline(self, rid, w_cm, ratio, name):
        cx, cy = int(w_cm * EMU_CM), int(w_cm * ratio * EMU_CM)
        i, g = self._graphic(rid, cx, cy, name)
        return (f'<w:r><w:drawing><wp:inline><wp:extent cx="{cx}" cy="{cy}"/>'
                f'<wp:docPr id="{i}" name="{escape(name)}"/>{g}</wp:inline></w:drawing></w:r>')

    def anchor_right(self, rid, w_cm, ratio, name):
        """문단에 고정된 부동 이미지: 열 오른쪽 정렬, 사각형 텍스트 배치."""
        cx, cy = int(w_cm * EMU_CM), int(w_cm * ratio * EMU_CM)
        i, g = self._graphic(rid, cx, cy, name)
        return ('<w:r><w:drawing><wp:anchor distT="0" distB="0" distL="114300" distR="114300" simplePos="0" '
                f'relativeHeight="{251658240 + i}" behindDoc="0" locked="0" layoutInCell="1" allowOverlap="1">'
                '<wp:simplePos x="0" y="0"/>'
                '<wp:positionH relativeFrom="column"><wp:align>right</wp:align></wp:positionH>'
                '<wp:positionV relativeFrom="paragraph"><wp:posOffset>0</wp:posOffset></wp:positionV>'
                f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
                '<wp:wrapSquare wrapText="bothSides"/>'
                f'<wp:docPr id="{i}" name="{escape(name)}"/><wp:cNvGraphicFramePr/>{g}'
                '</wp:anchor></w:drawing></w:r>')


# ---- 표: 병합 셀 지원 ------------------------------------------------------
class C:
    """셀. span: 가로 병합 칸 수, vm: None | 'restart' | 'continue'."""
    def __init__(self, content="", span=1, vm=None, bold=False):
        self.content, self.span, self.vm, self.bold = content, span, vm, bold


def _borders(tag, kind, sides):
    if kind == "nil":
        return f"<w:{tag}>" + "".join(f'<w:{s} w:val="nil"/>' for s in sides) + f"</w:{tag}>"
    return (f"<w:{tag}>" + "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                                    for s in sides) + f"</w:{tag}>")


def tbl(rows, widths, style=None, own_borders=False, header_rows=0, look=None):
    """rows: [[C | str, ...], ...]. str은 C(str)로 취급. header_rows행은 tblHeader + 굵게."""
    props = f'<w:tblStyle w:val="{style}"/>' if style else ""
    props += f'<w:tblW w:w="{sum(widths)}" w:type="dxa"/>'
    if own_borders:
        props += _borders("tblBorders", "single", ("top", "left", "bottom", "right", "insideH", "insideV"))
    props += '<w:tblLayout w:type="fixed"/>'
    props += look or ('<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" '
                      'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>')
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    xml = [f"<w:tbl><w:tblPr>{props}</w:tblPr><w:tblGrid>{grid}</w:tblGrid>"]
    for ri, row in enumerate(rows):
        hdr = ri < header_rows
        xml.append("<w:tr>" + ("<w:trPr><w:tblHeader/></w:trPr>" if hdr else ""))
        col = 0
        for cell in row:
            cell = cell if isinstance(cell, C) else C(cell)
            w = sum(widths[col:col + cell.span])
            tc = f'<w:tcW w:w="{w}" w:type="dxa"/>'
            if cell.span > 1:
                tc += f'<w:gridSpan w:val="{cell.span}"/>'
            if cell.vm == "restart":
                tc += '<w:vMerge w:val="restart"/>'
            elif cell.vm == "continue":
                tc += "<w:vMerge/>"
            if isinstance(cell.content, list):
                inner = "".join(cell.content)
            elif cell.vm == "continue":
                inner = "<w:p/>"
            else:
                inner = p(r(cell.content, bold=hdr or cell.bold))
            xml.append(f"<w:tc><w:tcPr>{tc}</w:tcPr>{inner}</w:tc>")
            col += cell.span
        xml.append("</w:tr>")
    xml.append("</w:tbl>")
    return "".join(xml)


# ---- 수식 (OMML) ----------------------------------------------------------
def mr(text, upright=False):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if upright else ""
    font = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'
    return f"<m:r>{sty}{font}<m:t>{escape(text)}</m:t></m:r>"


def frac(num, den):
    return f"<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>"


def sup(base, s):
    return f"<m:sSup><m:e>{base}</m:e><m:sup>{s}</m:sup></m:sSup>"


def sub(base, s):
    return f"<m:sSub><m:e>{base}</m:e><m:sub>{s}</m:sub></m:sSub>"


def sqrt(e):
    return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{e}</m:e></m:rad>'


def nsum(lo, hi, e):
    return (f'<m:nary><m:naryPr><m:chr m:val="∑"/></m:naryPr>'
            f"<m:sub>{lo}</m:sub><m:sup>{hi}</m:sup><m:e>{e}</m:e></m:nary>")


def math_inline(*parts):
    return "<m:oMath>" + "".join(parts) + "</m:oMath>"


def math_block(*parts):
    return '<w:p><w:pPr><w:jc w:val="center"/></w:pPr><m:oMathPara><m:oMath>' + "".join(parts) + \
        "</m:oMath></m:oMathPara></w:p>"
