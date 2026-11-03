"""수식 전용 시험 문서: python3 build.py OUT_DIR
docx와 golden.md를 함께 쓴다. 정답 LaTeX는 아래 표에 손으로 적은 문자열이며 OMML에서 계산하지 않는다."""
import os
import sys
import zipfile
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "gen2"))
import parts as P2  # noqa: E402  (스타일: Normal 누락 함정 + 숫자 스타일 ID)
from mathx import (acc, bar, block, box, d, eqarr, frac, func, inline, j, limlow, mat, nary,  # noqa: E402
                   numbered, pre, rad, sub, subsup, sup, t, underbrace)

out_dir = sys.argv[1]
os.makedirs(out_dir, exist_ok=True)
DOC = "L2_math_spec"

BAR, DOT, DDOT = "̅", "̇", "̈"
p_ = lambda s: t(s, "p")  # 정체

# (ID, 앞 문장, OMML, 정답 LaTeX, 시험 요소)
SECTIONS = [
    ("1. 분수와 근호", [
        ("E01", "이차방정식의 근은 다음과 같다.",
         j("x", "=", frac(j("−b", "±", rad(j(sup("b", "2"), "−", "4ac"))), "2a")),
         r"x = \frac{-b \pm \sqrt{b^{2} - 4 a c}}{2 a}", "분수, 근호, ±, U+2212 빼기"),
        ("E02", "부피가 V인 구의 반지름은 다음과 같다.",
         j("r", "=", rad(frac("3V", j("4", "π")), deg="3")),
         r"r = \sqrt[3]{\frac{3 V}{4 \pi}}", "차수 있는 근호"),
        ("E03", "다음은 3단 연분수이다.",
         j("x", "=", "1", "+", frac("1", j("1", "+", frac("1", j("1", "+", frac("1", "n")))))),
         r"x = 1 + \frac{1}{1 + \frac{1}{1 + \frac{1}{n}}}", "분수 3중 중첩"),
    ]),
    ("2. 첨자와 전치 첨자", [
        ("E04", "평면 응력 상태의 등가 응력 제곱은 다음과 같다.",
         j(subsup("σ", p_("eq"), "2"), "=", subsup("σ", "x", "2"), "+", subsup("σ", "y", "2"), "−",
           sub("σ", "x"), sub("σ", "y"), "+", "3", subsup("τ", "xy", "2")),
         r"\sigma_{\mathrm{eq}}^{2} = \sigma_{x}^{2} + \sigma_{y}^{2} - \sigma_{x} \sigma_{y} + 3 \tau_{xy}^{2}",
         "아래·위 동시 첨자, 정체 아래첨자"),
        ("E05", "주응력으로 나타낸 폰 미제스 응력은 다음과 같다.",
         j(sub("σ", "v"), "=", rad(j(frac("1", "2"), d(j(
             sup(d(j(sub("σ", "1"), "−", sub("σ", "2"))), "2"), "+",
             sup(d(j(sub("σ", "2"), "−", sub("σ", "3"))), "2"), "+",
             sup(d(j(sub("σ", "3"), "−", sub("σ", "1"))), "2")), beg="[", end="]")))),
         r"\sigma_{v} = \sqrt{\frac{1}{2} \left[ \left( \sigma_{1} - \sigma_{2} \right)^{2} + \left( \sigma_{2} - \sigma_{3} \right)^{2} + \left( \sigma_{3} - \sigma_{1} \right)^{2} \right]}",
         "구분 기호 2중 중첩 + 근호"),
        ("E23", "우라늄 235의 핵분열 반응의 한 예는 다음과 같다.",
         j(pre("0", "1", p_("n")), "+", pre("92", "235", p_("U")), "→", pre("56", "141", p_("Ba")), "+",
           pre("36", "92", p_("Kr")), "+", "3", pre("0", "1", p_("n"))),
         r"{}_{0}^{1}\mathrm{n} + {}_{92}^{235}\mathrm{U} \to {}_{56}^{141}\mathrm{Ba} + {}_{36}^{92}\mathrm{Kr} + 3 {}_{0}^{1}\mathrm{n}",
         "전치 첨자(sPre), 화살표"),
    ]),
    ("3. 적분, 합, 곱", [
        ("E06", "기체가 팽창하며 한 일은 다음과 같다.",
         j("W", "=", nary("∫", "PdV", lo=sub("V", "1"), hi=sub("V", "2"), loc="subSup")),
         r"W = \int_{V_{1}}^{V_{2}} P d V", "정적분"),
        ("E07", "단면 2차 모멘트는 다음과 같다.",
         j(sub("I", "x"), "=", nary("∬", j(sup("y", "2"), "dA"), lo="A", loc="subSup")),
         r"I_{x} = \iint_{A} y^{2} d A", "이중 적분, 위 한계 없음"),
        ("E08", "폐곡선을 따라 힘이 한 일은 다음과 같다.",
         j("W", "=", nary("∮", j(t("F", "b"), "·", "d", t("r", "b")), lo="C", loc="subSup")),
         r"W = \oint_{C} \mathbf{F} \cdot d \mathbf{r}", "선적분, 굵은 벡터, 곱셈점"),
        ("E09", "직렬 시스템의 신뢰도는 다음과 같다.",
         j(sub("R", "s"), "=", nary("∏", sub("R", "i"), lo="i=1", hi="n")),
         r"R_{s} = \prod_{i=1}^{n} R_{i}", "곱(∏)"),
        ("E10", "표본 평균은 다음과 같다.",
         j(acc("x", BAR), "=", frac("1", "n"), nary("∑", sub("x", "i"), lo="i=1", hi="n")),
         r"\bar{x} = \frac{1}{n} \sum_{i=1}^{n} x_{i}", "강세 막대, 합"),
        ("E11", "표본 표준편차는 다음과 같다.",
         j("s", "=", rad(j(frac("1", j("n", "−", "1")),
                          nary("∑", sup(d(j(sub("x", "i"), "−", acc("x", BAR))), "2"), lo="i=1", hi="n")))),
         r"s = \sqrt{\frac{1}{n - 1} \sum_{i=1}^{n} \left( x_{i} - \bar{x} \right)^{2}}", "근호 안의 합"),
    ]),
    ("4. 함수와 극한", [
        ("E12", "도함수의 정의는 다음과 같다.",
         j(sup("f", "′"), "(x)", "=", func(limlow(p_("lim"), j("h", "→", "0")),
                                          frac(j("f(x+h)", "−", "f(x)"), "h"))),
         r"f^{\prime}(x) = \lim_{h \to 0} \frac{f(x+h) - f(x)}{h}", "극한(limLow), 프라임"),
        ("E13", "삼각함수의 기본 항등식은 다음과 같다.",
         j(func(sup(p_("sin"), "2"), "θ"), "+", func(sup(p_("cos"), "2"), "θ"), "=", "1"),
         r"\sin^{2} \theta + \cos^{2} \theta = 1", "함수명에 위첨자"),
        ("E14", "음압 레벨은 다음과 같다.",
         j(sub("L", "p"), "=", "20", func(sub(p_("log"), "10"), d(frac("p", sub("p", "0"))))),
         r"L_{p} = 20 \log_{10} \left( \frac{p}{p_{0}} \right)", "함수명에 아래첨자"),
        ("E15", "RC 회로의 충전 전압은 다음과 같다.",
         j("V(t)", "=", sub("V", "0"), d(j("1", "−", sup("e", j("−", frac("t", "τ")))))),
         r"V(t) = V_{0} \left( 1 - e^{-\frac{t}{\tau}} \right)", "위첨자 안의 분수"),
    ]),
    ("5. 행렬과 행렬식", [
        ("E16", "z축 회전 행렬은 다음과 같다.",
         j("R", "=", d(mat([[func("cos", "θ"), j("−", func("sin", "θ")), "0"],
                            [func("sin", "θ"), func("cos", "θ"), "0"],
                            ["0", "0", "1"]]), beg="[", end="]")),
         r"R = \begin{bmatrix} \cos \theta & -\sin \theta & 0 \\ \sin \theta & \cos \theta & 0 \\ 0 & 0 & 1 \end{bmatrix}",
         "대괄호 행렬, 행렬 안 함수"),
        ("E17", "2자유도 강성 방정식은 다음과 같다.",
         j(d(mat([[sub("F", "1")], [sub("F", "2")]])), "=",
           d(mat([[sub("k", "11"), sub("k", "12")], [sub("k", "21"), sub("k", "22")]])),
           d(mat([[sub("u", "1")], [sub("u", "2")]]))),
         r"\begin{pmatrix} F_{1} \\ F_{2} \end{pmatrix} = \begin{pmatrix} k_{11} & k_{12} \\ k_{21} & k_{22} \end{pmatrix} \begin{pmatrix} u_{1} \\ u_{2} \end{pmatrix}",
         "소괄호 행렬 3개"),
        ("E18", "2×2 행렬의 행렬식은 다음과 같다.",
         j(func("det", "(A)"), "=", d(mat([["a", "b"], ["c", "d"]]), beg="|", end="|"), "=", "ad", "−", "bc"),
         r"\det(A) = \begin{vmatrix} a & b \\ c & d \end{vmatrix} = a d - b c", "세로선 행렬"),
    ]),
    ("6. 경우 나눔과 다행 정렬", [
        ("E19", "구간별로 정의된 함수는 다음과 같다.",
         j("f(x)", "=", d(eqarr(j("0", "&", "x", "<", "0"),
                                j(sup("x", "2"), "&", "0", "≤", "x", "≤", "1"),
                                j("1", "&", "x", ">", "1")), beg="{", end="")),
         r"f(x) = \begin{cases} 0 & x < 0 \\ x^{2} & 0 \leq x \leq 1 \\ 1 & x > 1 \end{cases}",
         "한쪽 중괄호 + 수식 배열"),
        ("E20", "뉴턴 제2법칙은 다음과 같이 전개된다.",
         eqarr(j("F", "&=", "ma"), j("&=", "m", frac("dv", "dt"))),
         r"\begin{aligned} F &= m a \\ &= m \frac{d v}{d t} \end{aligned}", "정렬된 다행 수식"),
    ]),
    ("7. 강세, 묶음, 구분 기호", [
        ("E21", "1자유도 강제 진동의 운동 방정식은 다음과 같다.",
         j("m", acc("x", DDOT), "+", "c", acc("x", DOT), "+", "kx", "=", sub("F", "0"), func("sin", d("ωt"))),
         r"m \ddot{x} + c \dot{x} + k x = F_{0} \sin \left( \omega t \right)", "점 강세 1·2개"),
        ("E22", "역학적 에너지 보존은 다음과 같다.",
         j(underbrace(j(frac("1", "2"), "m", sup("v", "2")), t("운동 에너지", nor=True)), "+",
           underbrace("mgh", t("위치 에너지", nor=True)), "=", "E"),
         r"\underbrace{\frac{1}{2} m v^{2}}_{\text{운동 에너지}} + \underbrace{m g h}_{\text{위치 에너지}} = E",
         "아래 묶음 + 한글 일반 텍스트"),
        ("E24", "벡터의 노름은 다음과 같다.",
         j(d(t("x", "b"), beg="‖", end="‖"), "=",
           rad(nary("∑", sup(d(sub("x", "i"), beg="|", end="|"), "2"), lo="i"))),
         r"\left\| \mathbf{x} \right\| = \sqrt{\sum_{i} \left| x_{i} \right|^{2}}", "이중 세로선, 절댓값"),
        ("E25", "필요한 볼트 수는 다음과 같이 올림하여 구한다.",
         j("n", "=", d(frac("L", "p"), beg="⌈", end="⌉")),
         r"n = \left\lceil \frac{L}{p} \right\rceil", "올림 기호"),
        ("E26", "설계 결과는 다음과 같다.",
         box(j(sub("F", p_("max")), "=", "1.2", p_("kN"))),
         r"\boxed{F_{\mathrm{max}} = 1.2 \mathrm{kN}}", "테두리 상자"),
        ("E27", "두 점 사이의 거리는 다음과 같다.",
         j(bar("AB"), "=", rad(j(sup(d(j(sub("x", "B"), "−", sub("x", "A"))), "2"), "+",
                                sup(d(j(sub("y", "B"), "−", sub("y", "A"))), "2")))),
         r"\overline{AB} = \sqrt{\left( x_{B} - x_{A} \right)^{2} + \left( y_{B} - y_{A} \right)^{2}}",
         "윗줄(bar), 강세 막대와 구별"),
    ]),
    ("8. 종합", [
        ("E28", "테일러 급수는 다음과 같다.",
         j("f(x)", "=", nary("∑", j(frac(j(sup("f", "(n)"), "(a)"), "n!"), sup(d(j("x", "−", "a")), "n")),
                             lo="n=0", hi="∞")),
         r"f(x) = \sum_{n=0}^{\infty} \frac{f^{(n)}(a)}{n!} \left( x - a \right)^{n}", "합 + 분수 + 첨자"),
        ("E29", "1차원 열전도 방정식은 다음과 같다.",
         j(frac("∂u", "∂t"), "=", "α", frac(j(sup("∂", "2"), "u"), j("∂", sup("x", "2")))),
         r"\frac{\partial u}{\partial t} = \alpha \frac{\partial^{2} u}{\partial x^{2}}", "편미분"),
        ("E30", "연속 푸리에 변환은 다음과 같다.",
         j("X(f)", "=", nary("∫", j("x(t)", sup("e", j("−j2π", "ft")), "dt"), lo="−∞", hi="∞", loc="subSup")),
         r"X(f) = \int_{-\infty}^{\infty} x(t) e^{-j 2 \pi f t} d t", "무한 적분 한계"),
    ]),
]

INLINE = [  # (ID, 앞, OMML, 뒤, LaTeX)
    ("I01", "여기서 ", j("τ", "=", "RC"), "는 시정수이다.", r"\tau = R C"),
    ("I02", "고유 진동수는 ", j(sub("ω", "n"), "=", rad(frac("k", "m"))), "으로 정의한다.",
     r"\omega_{n} = \sqrt{\frac{k}{m}}"),
    ("I03", "감쇠비 ", j("ζ"), "가 1보다 작으면 부족 감쇠이다.", r"\zeta"),
    ("I04", "변형률은 ", j("ε", "=", frac("ΔL", sub("L", "0"))), "이다.", r"\varepsilon = \frac{\Delta L}{L_{0}}"),
]
NUMBERED = [("N01", "1", j("σ", "=", frac("F", "A")), r"\sigma = \frac{F}{A}"),
            ("N02", "2", j("ε", "=", frac("σ", "E")), r"\varepsilon = \frac{\sigma}{E}")]
TABLE = [("응력", j("σ", "=", frac("F", "A")), r"\sigma = \frac{F}{A}"),
         ("동력", j("P", "=", "Tω"), r"P = T \omega"),
         ("운동 에너지", j(sub("E", "k"), "=", frac("1", "2"), "m", sup("v", "2")), r"E_{k} = \frac{1}{2} m v^{2}")]


# ---- docx ----------------------------------------------------------------
def wr(text, bold=False):
    b = "<w:rPr><w:b/></w:rPr>" if bold else ""
    return f'<w:r>{b}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def para(*inner, style=None, align=None):
    ppr = (f'<w:pStyle w:val="{style}"/>' if style else "") + (f'<w:jc w:val="{align}"/>' if align else "")
    return f"<w:p>{'<w:pPr>' + ppr + '</w:pPr>' if ppr else ''}{''.join(inner)}</w:p>"


def cell(w, inner, bold=False):
    return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>{para(inner) if inner.startswith("<m:") else para(wr(inner, bold))}</w:tc>'


body = [para(wr("수식 변환 시험 문서"), style="10"),
        para(wr("본 문서는 Word 수식(OMML)을 LaTeX로 변환하는 기능을 시험하기 위한 문서이다."))]
gold = ["---", f"source_file: {DOC}.docx", "doc_title: 수식 변환 시험 문서", "---", "",
        "# 수식 변환 시험 문서", "", "본 문서는 Word 수식(OMML)을 LaTeX로 변환하는 기능을 시험하기 위한 문서이다.", ""]
for title, eqs in SECTIONS:
    body.append(para(wr(title), style="11"))
    gold += [f"## {title}", ""]
    for _id, lead, omml, latex, _what in eqs:
        body += [para(wr(lead)), block(omml)]
        gold += [lead, "", f"$${latex}$$", ""]

body.append(para(wr("9. 문장 속 수식과 번호 붙은 수식"), style="11"))
gold += ["## 9. 문장 속 수식과 번호 붙은 수식", ""]
for _id, before, omml, after, latex in INLINE:
    body.append(para(wr(before), inline(omml), wr(after)))
    gold += [f"{before}${latex}$ {after}", ""]
body.append(para(wr("훅의 법칙과 관련된 식에는 다음과 같이 번호를 붙인다.")))
gold += ["훅의 법칙과 관련된 식에는 다음과 같이 번호를 붙인다.", ""]
for _id, num, omml, latex in NUMBERED:
    body.append(numbered(num, omml))
    gold += [f"$${latex} \\tag{{{num}}}$$", ""]
body.append(para(wr("기본 물리량의 정의식은 다음 표와 같다.")))
gold += ["기본 물리량의 정의식은 다음 표와 같다.", "", "**표 1. 기본 물리량의 정의식**", "",
         "| 물리량 | 정의식 |", "| --- | --- |"]
rows = [f'<w:tr><w:trPr><w:tblHeader/></w:trPr>{cell(3000, "물리량", True)}{cell(6000, "정의식", True)}</w:tr>']
for name, omml, latex in TABLE:
    rows.append(f'<w:tr>{cell(3000, name)}<w:tc><w:tcPr><w:tcW w:w="6000" w:type="dxa"/></w:tcPr>'
                f'{para(inline(omml))}</w:tc></w:tr>')
    gold.append(f"| {name} | ${latex}$ |")
body.append('<w:tbl><w:tblPr><w:tblStyle w:val="71"/><w:tblW w:w="9000" w:type="dxa"/>'
            '<w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid><w:gridCol w:w="3000"/><w:gridCol w:w="6000"/>'
            "</w:tblGrid>" + "".join(rows) + "</w:tbl>")
body.append(para(wr("표 1. 기본 물리량의 정의식"), style="40"))

SECT = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" '
        'w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>')
DECL = P2.DECL
DOCUMENT = (DECL + '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">'
            "<w:body>" + "".join(body) + SECT + "</w:body></w:document>")
WT = "application/vnd.openxmlformats-officedocument.wordprocessingml"
CT = (DECL + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="xml" ContentType="application/xml"/>'
      f'<Override PartName="/word/document.xml" ContentType="{WT}.document.main+xml"/>'
      f'<Override PartName="/word/styles.xml" ContentType="{WT}.styles+xml"/></Types>')
RELS = (DECL + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
DRELS = (DECL + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
         '<Relationship Id="rStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')

FIXED = (2026, 10, 31, 0, 0, 0)
with zipfile.ZipFile(os.path.join(out_dir, f"{DOC}.docx"), "w") as z:
    for name, data in (("[Content_Types].xml", CT), ("_rels/.rels", RELS), ("word/document.xml", DOCUMENT),
                       ("word/_rels/document.xml.rels", DRELS), ("word/styles.xml", P2.STYLES)):
        info = zipfile.ZipInfo(name, FIXED)
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data.encode("utf-8"))

with open(os.path.join(out_dir, f"{DOC}.golden.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(gold).rstrip("\n") + "\n")

# 대장용 목록
with open(os.path.join(out_dir, "equations.tsv"), "w", encoding="utf-8", newline="\n") as f:
    for title, eqs in SECTIONS:
        for _id, _l, _o, latex, what in eqs:
            f.write(f"{_id}\t{title}\t{what}\t{latex}\n")
n = sum(len(e) for _, e in SECTIONS)
print("display", n, "inline", len(INLINE), "numbered", len(NUMBERED), "table", len(TABLE))
