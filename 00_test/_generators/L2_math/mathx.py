"""OMML 조각 생성기. 각 함수는 OMML 문자열을 돌려준다."""
from xml.sax.saxutils import escape

_FONT = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'


def t(text, sty=None, nor=False):
    """수식 런. sty: None(기울임 기본) | 'p'(정체) | 'b'(굵게). nor: 일반 텍스트."""
    mrpr = ""
    if nor:
        mrpr = "<m:rPr><m:nor/></m:rPr>"
    elif sty:
        mrpr = f'<m:rPr><m:sty m:val="{sty}"/></m:rPr>'
    return f"<m:r>{mrpr}{_FONT}<m:t>{escape(text)}</m:t></m:r>"


def j(*parts):
    """여러 조각을 잇는다. 문자열은 기울임 런으로 바꾼다."""
    return "".join(x if x.startswith(("<m:", "<w:")) else t(x) for x in parts)


def frac(num, den):
    return f"<m:f><m:num>{j(num)}</m:num><m:den>{j(den)}</m:den></m:f>"


def sup(e, s):
    return f"<m:sSup><m:e>{j(e)}</m:e><m:sup>{j(s)}</m:sup></m:sSup>"


def sub(e, s):
    return f"<m:sSub><m:e>{j(e)}</m:e><m:sub>{j(s)}</m:sub></m:sSub>"


def subsup(e, lo, hi):
    return f"<m:sSubSup><m:e>{j(e)}</m:e><m:sub>{j(lo)}</m:sub><m:sup>{j(hi)}</m:sup></m:sSubSup>"


def pre(lo, hi, e):
    return f"<m:sPre><m:sub>{j(lo)}</m:sub><m:sup>{j(hi)}</m:sup><m:e>{j(e)}</m:e></m:sPre>"


def rad(e, deg=None):
    if deg is None:
        return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{j(e)}</m:e></m:rad>'
    return f"<m:rad><m:deg>{j(deg)}</m:deg><m:e>{j(e)}</m:e></m:rad>"


def nary(chr_, e, lo=None, hi=None, loc=None):
    pr = f'<m:chr m:val="{chr_}"/>'
    if loc:
        pr += f'<m:limLoc m:val="{loc}"/>'
    if lo is None:
        pr += '<m:subHide m:val="1"/>'
    if hi is None:
        pr += '<m:supHide m:val="1"/>'
    return (f"<m:nary><m:naryPr>{pr}</m:naryPr><m:sub>{j(lo) if lo else ''}</m:sub>"
            f"<m:sup>{j(hi) if hi else ''}</m:sup><m:e>{j(e)}</m:e></m:nary>")


def d(*items, beg="(", end=")"):
    """늘어나는 구분 기호. items가 여럿이면 기본 구분자(|)로 나뉜다."""
    pr = ""
    if beg != "(":
        pr += f'<m:begChr m:val="{escape(beg)}"/>'
    if end != ")":
        pr += f'<m:endChr m:val="{escape(end)}"/>'
    pr = f"<m:dPr>{pr}</m:dPr>" if pr else ""
    return "<m:d>" + pr + "".join(f"<m:e>{j(x)}</m:e>" for x in items) + "</m:d>"


def mat(rows):
    n = len(rows[0])
    pr = (f'<m:mPr><m:mcs><m:mc><m:mcPr><m:count m:val="{n}"/><m:mcJc m:val="center"/>'
          "</m:mcPr></m:mc></m:mcs></m:mPr>")
    body = "".join("<m:mr>" + "".join(f"<m:e>{j(c)}</m:e>" for c in row) + "</m:mr>" for row in rows)
    return f"<m:m>{pr}{body}</m:m>"


def eqarr(*rows):
    """행 안의 '&'는 정렬 지점(Word 선형 입력 관례)."""
    return "<m:eqArr>" + "".join(f"<m:e>{j(r)}</m:e>" for r in rows) + "</m:eqArr>"


def func(name, e):
    """name은 OMML 조각(예: t('sin','p')) 또는 문자열(정체로 변환)."""
    fname = name if name.startswith(("<m:", "<w:")) else t(name, "p")
    return f"<m:func><m:fName>{fname}</m:fName><m:e>{j(e)}</m:e></m:func>"


def limlow(e, lim):
    return f"<m:limLow><m:e>{j(e)}</m:e><m:lim>{j(lim)}</m:lim></m:limLow>"


def acc(e, chr_=None):
    pr = f'<m:accPr><m:chr m:val="{chr_}"/></m:accPr>' if chr_ else ""
    return f"<m:acc>{pr}<m:e>{j(e)}</m:e></m:acc>"


def bar(e):
    return f'<m:bar><m:barPr><m:pos m:val="top"/></m:barPr><m:e>{j(e)}</m:e></m:bar>'


def underbrace(e, label):
    g = ('<m:groupChr><m:groupChrPr><m:chr m:val="⏟"/><m:pos m:val="bot"/><m:vertJc m:val="top"/>'
         f"</m:groupChrPr><m:e>{j(e)}</m:e></m:groupChr>")
    return limlow(g, label)


def box(e):
    return f"<m:borderBox><m:e>{j(e)}</m:e></m:borderBox>"


def inline(*parts):
    return "<m:oMath>" + j(*parts) + "</m:oMath>"


def block(*parts):
    return ('<w:p><w:pPr><w:jc w:val="center"/></w:pPr><m:oMathPara><m:oMath>' + j(*parts) +
            "</m:oMath></m:oMathPara></w:p>")


def numbered(number, *parts):
    """Word 관례의 번호 붙은 수식: 가운데 탭 + 인라인 수식 + 오른쪽 탭 + (번호)."""
    return ('<w:p><w:pPr><w:tabs><w:tab w:val="center" w:pos="4513"/><w:tab w:val="right" w:pos="9026"/>'
            '</w:tabs></w:pPr><w:r><w:tab/></w:r>' + inline(*parts) +
            f'<w:r><w:tab/></w:r><w:r><w:t>({number})</w:t></w:r></w:p>')
