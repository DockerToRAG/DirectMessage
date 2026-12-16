# -*- coding: utf-8 -*-
"""수식 혼합 시험 문서(.docx)와 참고용 기대 출력(.md)을 한 정의에서 만든다.

수식은 조각(E)으로 짓고, 조각마다 OMML 과 LaTeX 를 함께 가진다.
"""
import html
import re
import sys
import zipfile


def xe(s):
    return html.escape(s, quote=False)


# ── LaTeX 쪽 글자 바꿈 ──────────────────────────────────────────────
TEXMAP = {
    'σ': r'\sigma', 'ε': r'\varepsilon', 'Δ': r'\Delta', 'μ': r'\mu',
    'π': r'\pi', '≥': r'\geq', '≤': r'\leq', '×': r'\times', '·': r'\cdot',
    '−': '-', '±': r'\pm', '∞': r'\infty', '→': r'\to', '∩': r'\cap',
    '∪': r'\cup', '≠': r'\neq', '≈': r'\approx', 'α': r'\alpha',
    'β': r'\beta', 'λ': r'\lambda', 'θ': r'\theta', '∂': r'\partial',
    'ω': r'\omega', 'ρ': r'\rho', 'η': r'\eta', 'τ': r'\tau',
    'γ': r'\gamma', 'Σ': r'\Sigma', '∈': r'\in', 'ℝ': r'\mathbb{R}',
    '°': r'^{\circ}', 'Ω': r'\Omega', '∗': '*', '|': r'\mid ',
    '%': r'\%', '#': r'\#', '&': r'\&', '_': r'\_', '$': r'\$',
    '{': r'\{', '}': r'\}',
}


def tex_math(s):
    out = ''
    for ch in s:
        c = TEXMAP.get(ch, ch)
        if c.startswith('\\') and c[-1].isalpha():
            c += ' '
        out += c
    return out


def tex_upright(s):
    out = ''
    for m in re.finditer(r'[A-Za-z]+|.', s, re.S):
        g = m.group(0)
        if g.isascii() and g.isalpha():
            out += r'\mathrm{' + g + '}'
        else:
            out += tex_math(g)
    return out


def tex_text(s):
    rep = {'\\': r'\textbackslash{}', '%': r'\%', '$': r'\$', '&': r'\&',
           '#': r'\#', '_': r'\_', '{': r'\{', '}': r'\}'}
    return ''.join(rep.get(c, c) for c in s)


# ── 수식 조각 ────────────────────────────────────────────────────────
class E:
    def __init__(self, o, t):
        self.o, self.t = o, t


def S(*xs):
    """조각을 잇는다. 문자열은 수학 기울임 글자로 본다."""
    xs = [R(x) if isinstance(x, str) else x for x in xs]
    return E(''.join(x.o for x in xs), ''.join(x.t for x in xs))


_FONT = ('<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"'
         ' w:eastAsia="맑은 고딕"/></w:rPr>')


def R(s, sty=None, nor=False):
    if nor:
        rpr = '<m:rPr><m:nor/></m:rPr>'
        t = r'\text{' + tex_text(s) + '}'
    elif sty:
        rpr = '<m:rPr><m:sty m:val="%s"/></m:rPr>' % sty
        t = tex_upright(s)
    else:
        rpr = ''
        t = tex_math(s)
    o = '<m:r>%s%s<m:t xml:space="preserve">%s</m:t></m:r>' % (rpr, _FONT, xe(s))
    return E(o, t)


def T(s):           # 수식 안의 보통 글자(한국어 등)
    return R(s, nor=True)


def U(s):           # 바로 선 글자(단위·함수 이름)
    return R(s, sty='p')


def _e(x):
    return R(x) if isinstance(x, str) else x


def F(n, d):
    n, d = _e(n), _e(d)
    return E('<m:f><m:num>%s</m:num><m:den>%s</m:den></m:f>' % (n.o, d.o),
             r'\frac{%s}{%s}' % (n.t, d.t))


def SUP(b, s):
    b, s = _e(b), _e(s)
    return E('<m:sSup><m:e>%s</m:e><m:sup>%s</m:sup></m:sSup>' % (b.o, s.o),
             '{%s}^{%s}' % (b.t, s.t))


def SUB(b, s):
    b, s = _e(b), _e(s)
    return E('<m:sSub><m:e>%s</m:e><m:sub>%s</m:sub></m:sSub>' % (b.o, s.o),
             '{%s}_{%s}' % (b.t, s.t))


def SUBSUP(b, sb, sp):
    b, sb, sp = _e(b), _e(sb), _e(sp)
    return E('<m:sSubSup><m:e>%s</m:e><m:sub>%s</m:sub><m:sup>%s</m:sup>'
             '</m:sSubSup>' % (b.o, sb.o, sp.o),
             '{%s}_{%s}^{%s}' % (b.t, sb.t, sp.t))


def RAD(e, deg=None):
    e = _e(e)
    if deg is None:
        return E('<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/>'
                 '<m:e>%s</m:e></m:rad>' % e.o, r'\sqrt{%s}' % e.t)
    deg = _e(deg)
    return E('<m:rad><m:deg>%s</m:deg><m:e>%s</m:e></m:rad>' % (deg.o, e.o),
             r'\sqrt[%s]{%s}' % (deg.t, e.t))


_NARY = {'∑': r'\sum', '∫': r'\int', '∏': r'\prod'}


def NARY(ch, sub, sup, e):
    e = _e(e)
    loc = 'subSup' if ch == '∫' else 'undOvr'
    pr = '<m:chr m:val="%s"/><m:limLoc m:val="%s"/>' % (ch, loc)
    t = _NARY[ch]
    so = po = ''
    if sub is None:
        pr += '<m:subHide m:val="1"/>'
        so = '<m:sub/>'
    else:
        sub = _e(sub)
        so = '<m:sub>%s</m:sub>' % sub.o
        t += '_{%s}' % sub.t
    if sup is None:
        pr += '<m:supHide m:val="1"/>'
        po = '<m:sup/>'
    else:
        sup = _e(sup)
        po = '<m:sup>%s</m:sup>' % sup.o
        t += '^{%s}' % sup.t
    return E('<m:nary><m:naryPr>%s</m:naryPr>%s%s<m:e>%s</m:e></m:nary>'
             % (pr, so, po, e.o), t + ' ' + e.t)


_LD = {'(': '(', ')': ')', '[': '[', ']': ']', '{': r'\{', '}': r'\}',
       '|': r'\lvert', '': '.'}
_RD = dict(_LD, **{'|': r'\rvert'})


def D(e, beg='(', end=')'):
    e = _e(e)
    return E('<m:d><m:dPr><m:begChr m:val="%s"/><m:endChr m:val="%s"/></m:dPr>'
             '<m:e>%s</m:e></m:d>' % (beg, end, e.o),
             r'\left%s %s \right%s' % (_LD[beg], e.t, _RD[end]))


def D2(a, b, beg='(', end=')'):
    """구분 글자(,)로 나뉜 두 칸."""
    a, b = _e(a), _e(b)
    return E('<m:d><m:dPr><m:begChr m:val="%s"/><m:sepChr m:val=","/>'
             '<m:endChr m:val="%s"/></m:dPr><m:e>%s</m:e><m:e>%s</m:e></m:d>'
             % (beg, end, a.o, b.o),
             r'\left%s %s, %s \right%s' % (_LD[beg], a.t, b.t, _RD[end]))


def CASES(rows):
    eo = ''.join('<m:e>%s%s%s</m:e>' % (v.o, R(',  ').o, c.o) for v, c in rows)
    o = ('<m:d><m:dPr><m:begChr m:val="{"/><m:endChr m:val=""/></m:dPr>'
         '<m:e><m:eqArr>%s</m:eqArr></m:e></m:d>' % eo)
    t = (r'\begin{cases} ' + r' \\ '.join('%s, & %s' % (v.t, c.t)
                                           for v, c in rows)
         + r' \end{cases}')
    return E(o, t)


def PMAT(rows):
    mo = ''.join('<m:mr>%s</m:mr>' % ''.join('<m:e>%s</m:e>' % _e(c).o
                                             for c in r) for r in rows)
    o = ('<m:d><m:dPr><m:begChr m:val="("/><m:endChr m:val=")"/></m:dPr>'
         '<m:e><m:m>%s</m:m></m:e></m:d>' % mo)
    t = (r'\begin{pmatrix} ' + r' \\ '.join(' & '.join(_e(c).t for c in r)
                                             for r in rows)
         + r' \end{pmatrix}')
    return E(o, t)


def EQARR(rows):
    rows = [_e(r) for r in rows]
    o = '<m:eqArr>%s</m:eqArr>' % ''.join('<m:e>%s</m:e>' % r.o for r in rows)
    t = (r'\begin{aligned} '
         + r' \\ '.join(r.t.replace('=', '&=', 1) for r in rows)
         + r' \end{aligned}')
    return E(o, t)


def BAR(e):
    e = _e(e)
    return E('<m:bar><m:barPr><m:pos m:val="top"/></m:barPr><m:e>%s</m:e>'
             '</m:bar>' % e.o, r'\overline{%s}' % e.t)


def ACC(e, ch, tex):
    e = _e(e)
    return E('<m:acc><m:accPr><m:chr m:val="%s"/></m:accPr><m:e>%s</m:e>'
             '</m:acc>' % (ch, e.o), r'%s{%s}' % (tex, e.t))


def HAT(e):
    return ACC(e, '\u0302', r'\hat')


def DOT(e):
    return ACC(e, '\u0307', r'\dot')


def UNDERBRACE(e, label):
    e, label = _e(e), _e(label)
    o = ('<m:limLow><m:e><m:groupChr><m:groupChrPr><m:chr m:val="⏟"/>'
         '<m:pos m:val="bot"/><m:vertJc m:val="top"/></m:groupChrPr>'
         '<m:e>%s</m:e></m:groupChr></m:e><m:lim>%s</m:lim></m:limLow>'
         % (e.o, label.o))
    return E(o, r'\underbrace{%s}_{%s}' % (e.t, label.t))


_FN = {'sin': r'\sin', 'cos': r'\cos', 'log': r'\log', 'ln': r'\ln',
       'min': r'\min', 'max': r'\max', 'det': r'\det', 'exp': r'\exp'}


def FUNC(name, arg, base=None):
    arg = _e(arg)
    if base is None:
        fn = U(name)
        tn = _FN[name]
    else:
        fn = SUB(U(name), base)
        tn = _FN[name] + '_{%s}' % _e(base).t
    return E('<m:func><m:fName>%s</m:fName><m:e>%s</m:e></m:func>'
             % (fn.o, arg.o), '%s{%s}' % (tn, arg.t))


def FUNCSUP(name, power, arg):
    """sin²θ 꼴."""
    arg = _e(arg)
    fn = SUP(U(name), power)
    return E('<m:func><m:fName>%s</m:fName><m:e>%s</m:e></m:func>'
             % (fn.o, arg.o), '%s^{%s}{%s}' % (_FN[name], power, arg.t))


def LIM(sub, e):
    sub, e = _e(sub), _e(e)
    o = ('<m:func><m:fName><m:limLow><m:e>%s</m:e><m:lim>%s</m:lim>'
         '</m:limLow></m:fName><m:e>%s</m:e></m:func>' % (U('lim').o, sub.o, e.o))
    return E(o, r'\lim_{%s} %s' % (sub.t, e.t))


# ── 문단 ────────────────────────────────────────────────────────────
class Disp:
    """디스플레이 수식(m:oMathPara). number 가 있으면 탭 + (n) 꼴."""

    def __init__(self, eq, number=None):
        self.eq, self.number = eq, number


def md_text(s, in_table=False):
    out = ''
    for ch in s:
        if ch in '\\*_`$[]<':
            out += '\\' + ch
        elif ch == '|' and in_table:
            out += '\\|'
        else:
            out += ch
    return out


def w_run(text, b=False, i=False):
    rpr = ''
    if b or i:
        rpr = '<w:rPr>%s%s</w:rPr>' % ('<w:b/>' if b else '', '<w:i/>' if i else '')
    x = ''
    for k, part in enumerate(text.split('\t')):
        if k:
            x += '<w:tab/>'
        if part:
            x += '<w:t xml:space="preserve">%s</w:t>' % xe(part)
    return '<w:r>%s%s</w:r>' % (rpr, x)


def inline_xml(items):
    out = ''
    for it in items:
        if isinstance(it, str):
            out += w_run(it)
        elif isinstance(it, tuple):
            out += w_run(it[1], b=(it[0] == 'b'), i=(it[0] == 'i'))
        else:
            out += '<m:oMath>%s</m:oMath>' % it.o
    return out


def inline_md(items, in_table=False):
    out = ''
    for it in items:
        if isinstance(it, str):
            out += md_text(it, in_table)
        elif isinstance(it, tuple):
            mark = '**' if it[0] == 'b' else '*'
            body = md_text(it[1], in_table)
            lead = body[:len(body) - len(body.lstrip())]
            tail = body[len(body.rstrip()):]
            out += lead + mark + body.strip() + mark + tail
        else:
            out += '$' + it.t.strip() + '$'
    return out


def p_xml(items, style=None, num=None, center_tabs=False):
    ppr = ''
    if style:
        ppr += '<w:pStyle w:val="%s"/>' % style
    if num:
        ppr += '<w:numPr><w:ilvl w:val="%d"/><w:numId w:val="%d"/></w:numPr>' % (num[1], num[0])
    if center_tabs:
        ppr += ('<w:tabs><w:tab w:val="center" w:pos="4513"/>'
                '<w:tab w:val="right" w:pos="9026"/></w:tabs>')
    ppr = '<w:pPr>%s</w:pPr>' % ppr if ppr else ''
    return '<w:p>%s%s</w:p>' % (ppr, inline_xml(items))


def disp_xml(d):
    if d.number is None:
        return ('<w:p><w:pPr><w:jc w:val="center"/></w:pPr><m:oMathPara>'
                '<m:oMath>%s</m:oMath></m:oMathPara></w:p>' % d.eq.o)
    return p_xml(['\t', d.eq, '\t(%s)' % d.number], center_tabs=True)


def disp_md(d):
    if d.number is None:
        return '$$\n%s\n$$' % d.eq.t.strip()
    return '$$\n%s \\tag{%s}\n$$' % (d.eq.t.strip(), d.number)


# ── 문서 정의 ───────────────────────────────────────────────────────
NUM, BUL, GANADA = 1, 2, 3
blocks = []          # (kind, payload)


def title(items):
    blocks.append(('title', items))


def h1(items):
    blocks.append(('h1', items))


def h2(items):
    blocks.append(('h2', items))


def p(*items):
    blocks.append(('p', list(items)))


def li(numid, lvl, *items):
    blocks.append(('li', (numid, lvl, list(items))))


def disp(eq, number=None):
    blocks.append(('disp', Disp(eq, number)))


def caption(*items):
    blocks.append(('caption', list(items)))


def table(rows):
    blocks.append(('table', rows))


# 자주 쓰는 조각
xbar = BAR('x')
sigma = R('σ')

title(['수식 혼합 시험 문서 — 품질·공정 계산 예제'])

h1(['1. 개요'])
p('이 문서는 본문 글자와 Word 수식(OMML)이 한 문단 안에 섞인 경우를 시험하기 위해 만들었다. '
  '각 절은 변환기가 깨뜨리기 쉬운 꼴을 하나씩 담는다. 수식은 모두 Word 수식 개체이고, '
  '글자로 흉내 낸 수식은 없다.')

h1(['2. 인라인 수식과 한국어 조사'])
p('응력은 ', S('σ=', F('F', 'A')), ' 이고, 변형률은 ', S('ε=', F('ΔL', SUB('L', '0'))),
  ' 이므로 탄성계수는 ', S('E=', F('σ', 'ε')), ' 로 구한다.')
p('원의 방정식 ', S(SUP('x', '2'), '+', SUP('y', '2'), '=', SUP('r', '2')),
  '에서 반지름 ', R('r'), '은 양수이고, ', SUP(D('a+b'), '2'), '의 전개식은 ',
  S(SUP('a', '2'), '+2ab+', SUP('b', '2')), '이다.')
p(R('−1≤ρ≤1'), ' 은 상관계수의 범위이다. 이 문단은 수식으로 시작하고, 수식의 첫 글자가 빼기 부호다.')
p('평균은 다음과 같다: ', S(xbar, '=', F('1', 'n'), NARY('∑', 'i=1', 'n', SUB('x', 'i'))), '.')
p('허용 공차(단, ', R('k=1.2'), ')를 적용하고, 측정값 ', SUB('x', 'i'), ', ', SUB('x', 'j'),
  ' 를 비교한다.')
p('연속된 두 수식 ', R('a=1'), R('b=2'), ' 사이에는 글자가 없다.')
p(('b', '굵은 글씨 안의 수식 '), S(SUB('C', 'p'), '=', F(U('USL−LSL'), '6σ')),
  ('b', ' 는 공정능력지수다.'))

h1(['3. 마크다운 특수 문자와 붙은 수식'])
p('단가 $120 에 할인율 ', R('r=5%'), ' 를 적용하면 금액은 ', S('120×', D('1−r')),
  ' 달러이고, 세금 $12 는 따로 붙는다.')
p('변수명 var_1 과 수식의 ', SUB('x', '1'), ' 은 다르고, 파일 경로 C:\\data\\x_1.csv 도 글자다.')
p('*별표*와 _밑줄_ 은 강조가 아니라 글자이고, 합성곱 ', R('f∗g'), ' 와 점곱 ',
  R('a·b'), ' 는 수식이다.')
p('조건부 확률 ', S('P', D('A|B'), '=', F(S('P', D('A∩B')), S('P', D('B')))),
  ' 에는 세로 막대가 들어간다. 글자 A|B 에도 세로 막대가 있다.')
p('부등식 ', R('0<x<1'), ' 과 ', R('y>x'), ' 는 꺾쇠를 포함하고, 글자 <주의> 도 꺾쇠를 쓴다.')
p('효율 ', S('η=', F(SUB('W', U('out')), SUB('W', U('in'))), '×100%'),
  ' 와 글자 100% 가 한 문단에 함께 있다.')

h1(['4. 수식 안의 글자'])
p('불량률은 ', S(T('불량률'), '=', F(T('불량 수'), T('검사 수')), '×100', U('%')),
  ' 로 정의한다.')
p('최고 온도는 ', S(SUB('T', T('최대')), '=', SUB('T', '0'), '+ΔT'),
  ' 이고, 아래 첨자가 한국어다.')
p('판정 함수는 다음과 같다.')
disp(S('g', D('x'), '=', CASES([
    (T('합격'), S(D(S('x−μ'), '|', '|'), '≤3σ ', T('일 때'))),
    (T('불합격'), T('그 밖')),
])))
p('단위가 붙은 수식 ', S('L=25.4 ', U('mm')), ', ', S('T=180 ', U('°C')), ', ',
  S('R=4.7 ', U('kΩ')), ' 를 본문에 쓴다.')

h1(['5. 복합 구조'])
h2(['5.1 분수·근호·합'])
p('표본 표준편차는 다음과 같다.')
disp(S('s=', RAD(S(F('1', 'n−1'), NARY('∑', 'i=1', 'n',
                                      SUP(D(S(SUB('x', 'i'), '−', xbar)), '2'))))),
     number=1)
p('여기서 ', R('n'), ' 은 표본 수, ', xbar, ' 는 표본 평균이다. 표준화 값은 식 (2) 로 구한다.')
disp(S('Z=', F(S(xbar, '−μ'), F('σ', RAD('n')))), number=2)
h2(['5.2 적분·극한·함수'])
p('누적 분포는 ', S('F', D('x'), '=', NARY('∫', '−∞', 'x', S('f', D('t'), U('d'), 't'))),
  ' 이고, 극한 ', S(LIM('n→∞', SUP(D(S('1+', F('1', 'n'))), 'n')), '=e'),
  ' 를 이용한다. 삼각함수 ', S(FUNCSUP('sin', '2', 'θ'), '+', FUNCSUP('cos', '2', 'θ'), '=1'),
  ' 과 로그 ', FUNC('log', 'x', base='10'), ', 세제곱근 ', RAD('27', deg='3'), '=3 도 섞는다.')
h2(['5.3 행렬과 연립식'])
disp(S('A=', PMAT([[SUB('a', '11'), SUB('a', '12')], [SUB('a', '21'), SUB('a', '22')]]),
       ',  ', FUNC('det', 'A'), '=', SUB('a', '11'), SUB('a', '22'), '−',
       SUB('a', '12'), SUB('a', '21')))
p('전력 식은 한 줄씩 바꿔 쓸 수 있다.')
disp(EQARR([R('P=VI'), S('P=', SUP('I', '2'), 'R'), S('P=', F(SUP('V', '2'), 'R'))]))
p('역행렬 ', SUP('A', '−1'), ' 은 ', S(FUNC('det', 'A'), '≠0'), ' 일 때만 존재한다.')
h2(['5.4 강조 기호'])
p('추정값 ', HAT('y'), ', 평균 ', xbar, ', 시간 미분 ', DOT('x'), ', 묶음 ',
  UNDERBRACE(R('a+b+c'), T('합계')), ' 를 쓴다.')

h1(['6. 목록 안의 수식'])
li(NUM, 0, S(SUB('C', 'p'), '≥1.33'), ' 이면 공정 능력이 충분하다.')
li(NUM, 0, '공정 중심이 치우치면 ',
   S(SUB('C', U('pk')), '=', FUNC('min', D2(F(U('USL−μ'), '3σ'), F(U('μ−LSL'), '3σ'))))
   , ' 를 본다.')
li(NUM, 0, S(U('ppm'), '=', SUP('10', '6'), '×p'))
li(NUM, 1, '하위 번호 항목: ', R('0≤p≤1'))
li(BUL, 0, '전력 ', R('P=VI'), ', 에너지 ', S('E=', NARY('∫', None, None, S('P', U('d'), 't'))))
li(BUL, 1, '하위 항목: ', R('η<1'), ' 이고 손실은 ', S('1−η'), ' 이다.')
li(GANADA, 0, '온도 보정 ', S(SUB('R', 'T'), '=', SUB('R', '0'), D('1+αΔT')))
li(GANADA, 0, '압력 보정 ', S(SUB('p', U('abs')), '=', SUB('p', U('gauge')), '+',
                           SUB('p', U('atm'))))

h1(['7. 표 안의 수식'])
caption('표 1. 공정 변수와 ', SUB('x', 'i'), ' 의 정의')
table([
    [['기호'], ['정의'], ['식'], ['비고']],
    [[SUB('x', 'i')], ['i번째 측정값'], [S(SUB('x', 'i'), '∈ℝ')], ['단위 mm']],
    [[D(S('x−μ'), '|', '|')], ['편차의 크기'], [S(D(S('x−μ'), '|', '|'), '≤3σ')],
     ['막대 기호 | 포함']],
    [[S('P', D('A|B'))], ['조건부 확률'], [F(S('P', D('A∩B')), S('P', D('B')))],
     ['세로 막대']],
    [[SUB('C', U('pk'))], ['공정능력'], [FUNC('min', D2(SUB('C', U('pu')), SUB('C', U('pl'))))],
     ['값이 ', R('≥1.33'), ' 이면 양호']],
    [['첫 줄 ', R('a=1'), '\n', R('b=2'), ' 둘째 줄'], ['칸 안 두 문단'], [R('a+b=3')],
     ['$5 와 ', R('x_y'), ' 표기']],
])
p('표 바로 뒤 문단: 위 표의 ', SUB('C', U('pk')), ' 는 ', R('1.33'), ' 이상이어야 한다.')

h1(['8. 제목 안의 수식'])
h2(['8.1 공정능력지수 ', SUB('C', 'p'), ' 의 계산'])
p('제목에 수식이 들어가도 제목 수준이 유지되어야 한다.')
h2(['8.2 회귀식 ', S(HAT('y'), '=', SUB('β', '0'), '+', SUB('β', '1'), 'x')])
p('회귀 계수 ', SUB('β', '1'), ' 은 최소제곱법으로 구한다.')

h1(['9. 긴 혼합 문단'])
p('측정 시스템 분석에서 반복성 ', SUB('σ', 'e'), ' 과 재현성 ', SUB('σ', 'o'), ' 을 합친 ',
  S(SUB('σ', U('GRR')), '=', RAD(S(SUP(SUB('σ', 'e'), '2'), '+', SUP(SUB('σ', 'o'), '2')))),
  ' 를 구하고, 전체 변동 ', SUB('σ', 'T'), ' 에 대한 비율 ',
  S(U('%GRR'), '=', F(SUB('σ', U('GRR')), SUB('σ', 'T')), '×100'), ' 이 ', R('10%'),
  ' 미만이면 합격, ', S('10%≤', U('%GRR'), '≤30%'), ' 이면 조건부 합격으로 본다. '
  '이때 구별 범주 수 ', S(U('ndc'), '=1.41×', F(SUB('σ', 'P'), SUB('σ', U('GRR')))),
  ' 는 5 이상이어야 한다.')

h1(['10. 짧은 수식과 글자가 번갈아 나오는 문단'])
p('값 ', R('a'), '과 ', R('b'), '를 더해 ', R('c'), '를 얻고, ', R('c'), '에 ', R('d'),
  '를 곱하면 ', R('cd'), '가 된다.')
p('공백이 앞뒤에 붙은 수식 ', R(' x + y '), ' 은 앞뒤 공백을 다듬어야 한다.')
p('긴 인라인 수식 ',
  S('y=', SUB('β', '0'), '+', SUB('β', '1'), SUB('x', '1'), '+', SUB('β', '2'),
    SUP(SUB('x', '1'), '2'), '+', SUB('β', '3'), SUB('x', '1'), SUB('x', '2'), '+',
    NARY('∑', 'k=4', 'K', S(SUB('β', 'k'), SUB('x', 'k'))), '+ε'),
  ' 가 한 줄을 넘겨도 한 덩어리여야 한다.')
disp(S('x=', F(S('−b±', RAD(S(SUP('b', '2'), '−4ac'))), '2a')))
p('위 근의 공식 바로 뒤에 오는 문단이다.')


# ── 쓰기: document.xml ──────────────────────────────────────────────
def cell_xml(items, width, header=False):
    paras = [[]]
    for it in items:
        if it == '\n':
            paras.append([])
        else:
            paras[-1].append(it)
    if header:
        paras = [[('b', x) if isinstance(x, str) else x for x in q] for q in paras]
    body = ''.join(p_xml(q) for q in paras)
    shade = '<w:shd w:val="clear" w:color="auto" w:fill="D9E2F3"/>' if header else ''
    return ('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s</w:tcPr>%s</w:tc>'
            % (width, shade, body))


def table_xml(rows):
    widths = [1700, 2200, 3200, 1926]
    grid = ''.join('<w:gridCol w:w="%d"/>' % w for w in widths)
    out = ('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/>'
           '<w:tblW w:w="9026" w:type="dxa"/></w:tblPr><w:tblGrid>%s</w:tblGrid>' % grid)
    for k, r in enumerate(rows):
        trpr = '<w:trPr><w:tblHeader/></w:trPr>' if k == 0 else ''
        out += '<w:tr>%s%s</w:tr>' % (trpr, ''.join(
            cell_xml(c, widths[j], header=(k == 0)) for j, c in enumerate(r)))
    return out + '</w:tbl>'


body = ''
for kind, x in blocks:
    if kind == 'title':
        body += p_xml(x, style='Title')
    elif kind == 'h1':
        body += p_xml(x, style='Heading1')
    elif kind == 'h2':
        body += p_xml(x, style='Heading2')
    elif kind == 'p':
        body += p_xml(x)
    elif kind == 'li':
        numid, lvl, items = x
        body += p_xml(items, style='ListParagraph', num=(numid, lvl))
    elif kind == 'disp':
        body += disp_xml(x)
    elif kind == 'caption':
        body += p_xml(x, style='Caption')
    elif kind == 'table':
        body += table_xml(x) + '<w:p/>'

SECT = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"'
        ' w:header="708" w:footer="708" w:gutter="0"/></w:sectPr>')

DOC = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
       '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
       ' xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"'
       ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
       '<w:body>%s%s</w:body></w:document>' % (body, SECT))

FONTS = '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="맑은 고딕" w:cs="Calibri"/>'
STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
          '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
          '<w:docDefaults><w:rPrDefault><w:rPr>%s<w:sz w:val="21"/><w:szCs w:val="21"/>'
          '<w:lang w:val="en-US" w:eastAsia="ko-KR"/></w:rPr></w:rPrDefault>'
          '<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/>'
          '</w:pPr></w:pPrDefault></w:docDefaults>'
          '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>'
          '<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/>'
          '<w:next w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="240"/><w:outlineLvl w:val="0"/></w:pPr>'
          '<w:rPr><w:b/><w:sz w:val="40"/><w:szCs w:val="40"/></w:rPr></w:style>'
          '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/>'
          '<w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="360" w:after="120"/>'
          '<w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="30"/><w:szCs w:val="30"/></w:rPr></w:style>'
          '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/>'
          '<w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="80"/>'
          '<w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:sz w:val="25"/><w:szCs w:val="25"/></w:rPr></w:style>'
          '<w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="caption"/><w:basedOn w:val="Normal"/>'
          '<w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="60"/></w:pPr>'
          '<w:rPr><w:b/><w:sz w:val="19"/><w:szCs w:val="19"/></w:rPr></w:style>'
          '<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/>'
          '<w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:ind w:left="720"/><w:contextualSpacing/></w:pPr></w:style>'
          '<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/>'
          '<w:tblPr><w:tblInd w:w="0" w:type="dxa"/><w:tblCellMar><w:top w:w="0" w:type="dxa"/>'
          '<w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/>'
          '</w:tblCellMar></w:tblPr></w:style>'
          '<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/>'
          '<w:basedOn w:val="TableNormal"/><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
          '<w:tblPr><w:tblBorders>'
          '<w:top w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
          '<w:left w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
          '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
          '<w:right w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
          '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
          '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
          '</w:tblBorders></w:tblPr></w:style>'
          '</w:styles>' % FONTS)


def lvl(ilvl, fmt, text, left, font=None):
    rpr = ('<w:rPr><w:rFonts w:ascii="%s" w:hAnsi="%s" w:hint="default"/></w:rPr>' % (font, font)
           if font else '')
    return ('<w:lvl w:ilvl="%d"><w:start w:val="1"/><w:numFmt w:val="%s"/>'
            '<w:lvlText w:val="%s"/><w:lvlJc w:val="left"/>'
            '<w:pPr><w:ind w:left="%d" w:hanging="360"/></w:pPr>%s</w:lvl>'
            % (ilvl, fmt, text, left, rpr))


NUMBERING = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
             '<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
             '<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/>'
             + lvl(0, 'decimal', '%1.', 720) + lvl(1, 'decimal', '%1.%2.', 1440) +
             '</w:abstractNum>'
             '<w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="hybridMultilevel"/>'
             + lvl(0, 'bullet', '•', 720, 'Arial') + lvl(1, 'bullet', '◦', 1440, 'Arial') +
             '</w:abstractNum>'
             '<w:abstractNum w:abstractNumId="2"><w:multiLevelType w:val="hybridMultilevel"/>'
             + lvl(0, 'ganada', '%1.', 720) +
             '</w:abstractNum>'
             '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
             '<w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>'
             '<w:num w:numId="3"><w:abstractNumId w:val="2"/></w:num>'
             '</w:numbering>')

SETTINGS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
            ' xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">'
            '<w:defaultTabStop w:val="800"/>'
            '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word"'
            ' w:val="15"/></w:compat>'
            '<m:mathPr><m:mathFont m:val="Cambria Math"/><m:brkBin m:val="before"/>'
            '<m:brkBinSub m:val="--"/><m:smallFrac m:val="0"/><m:dispDef/><m:lMargin m:val="0"/>'
            '<m:rMargin m:val="0"/><m:defJc m:val="centerGroup"/><m:wrapIndent m:val="1440"/>'
            '<m:intLim m:val="subSup"/><m:naryLim m:val="undOvr"/></m:mathPr>'
            '</w:settings>')

CT = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="xml" ContentType="application/xml"/>'
      '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
      '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
      '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
      '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
      '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
      '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
      '</Types>')

RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
        '</Relationships>')

DOC_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>'
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>'
            '</Relationships>')

CORE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"'
        ' xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/"'
        ' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        '<dc:title>수식 혼합 시험 문서</dc:title><dc:creator>word2md test</dc:creator>'
        '<dcterms:created xsi:type="dcterms:W3CDTF">2026-12-15T00:00:00Z</dcterms:created>'
        '</cp:coreProperties>')

APP = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
       '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
       '<Application>word2md test generator</Application></Properties>')

out = sys.argv[1]
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', CT)
    z.writestr('_rels/.rels', RELS)
    z.writestr('word/document.xml', DOC)
    z.writestr('word/_rels/document.xml.rels', DOC_RELS)
    z.writestr('word/styles.xml', STYLES)
    z.writestr('word/numbering.xml', NUMBERING)
    z.writestr('word/settings.xml', SETTINGS)
    z.writestr('docProps/core.xml', CORE)
    z.writestr('docProps/app.xml', APP)

# ── 참고용 기대 출력(.md) ───────────────────────────────────────────
GANA = '가나다라마바사아자차카타파하'
md = ['<!-- 참고용 기대 출력: 정답지가 아니다. 수식의 LaTeX 꼴과 글자 이스케이프의 한 예. -->', '']
counters = {}
prev = None
for kind, x in blocks:
    if kind != 'li':
        counters = {}
        if prev == 'li':
            md.append('')
    prev = kind
    if kind == 'title':
        md += ['# ' + inline_md(x), '']
    elif kind == 'h1':
        md += ['## ' + inline_md(x), '']
    elif kind == 'h2':
        md += ['### ' + inline_md(x), '']
    elif kind == 'p' or kind == 'caption':
        md += [inline_md(x), '']
    elif kind == 'disp':
        md += [disp_md(x), '']
    elif kind == 'li':
        numid, lv, items = x
        key = (numid, lv)
        counters[key] = counters.get(key, 0) + 1
        for (n2, l2) in list(counters):
            if n2 == numid and l2 > lv:
                del counters[(n2, l2)]
        n = counters[key]
        ind = '   ' * lv
        if numid == NUM:
            mark = '%d.' % n if lv == 0 else '- %d.%d.' % (counters[(NUM, 0)], n)
        elif numid == BUL:
            mark = '-'
        else:
            mark = '* %s.' % GANA[n - 1]   # 앞 글머리표 목록과 붙지 않게 표지를 바꾼다
        md += [ind + mark + ' ' + inline_md(items)]
        continue
    elif kind == 'table':
        def cell(c):
            parts, cur = [], []
            for it in c:
                if it == '\n':
                    parts.append(cur)
                    cur = []
                else:
                    cur.append(it)
            parts.append(cur)
            return '<br>'.join(inline_md(q, in_table=True) for q in parts)
        rows = [[cell(c) for c in r] for r in x]
        md += ['| ' + ' | '.join(rows[0]) + ' |',
               '|' + '---|' * len(rows[0])]
        md += ['| ' + ' | '.join(r) + ' |' for r in rows[1:]]
        md += ['']
    if md and md[-1] != '' and kind != 'li':
        md.append('')
# 목록 뒤 빈 줄
text = '\n'.join(md)
text = re.sub(r'\n{3,}', '\n\n', text)
open(sys.argv[2], 'w', encoding='utf-8').write(text + '\n')
print('ok', out, sys.argv[2], 'blocks', len(blocks))
