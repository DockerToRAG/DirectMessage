"""OMML(Office Math Markup Language) → LaTeX 번역.

조회·변환만 한다. 정책 판단도, IR 도 건드리지 않는다 — `styles.py`·`numbering.py`
와 같은 자리다. 수식을 IR 에 담는 것과 `$`·`$$` 구분자를 붙이는 것은 호출자 몫이다.

**간격은 번역기가 만든다.** `m:t` 에는 공백이 하나도 없다 (실측: 7개 수식 전부).
문맥에 따라 둘로 갈린다.

  본문 위치 (`oMath`·`num`·`den`·`e`) : 형제를 공백 하나로 잇는다
  첨자 위치 (`sub`·`sup`·`deg`)        : 붙여 쓴다

`\\sum_{i=1}^{n}` 의 `i=1` 과 `\\frac{P + 0.1013}{0.1013}` 의 `P + 0.1013` 이 그
차이다. 첨자에 공백을 넣으면 `\\sum_{i = 1}` 이 되어 정규형과 어긋난다.

모르는 원소는 **버리지 않고** 안쪽 텍스트를 살린다. OMML 에는 다루지 않는 원소가
많고(행렬·박스·악센트), 버리면 수식이 조용히 사라진다. 텍스트라도 남기면 사람이
보고 고칠 수 있다.
"""

from __future__ import annotations

import itertools
import re
import unicodedata
import xml.etree.ElementTree as ET
from typing import List, Optional

M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"

# 유니코드 기호 → LaTeX 명령. 원문은 문자를 그대로 담으므로(실측) 바꿔야 렌더된다.
# 대응표에 없는 기호는 그대로 둔다 — 버리면 수식이 조용히 틀린다.
SYMBOLS = {
    "π": r"\pi", "η": r"\eta", "σ": r"\sigma", "θ": r"\theta",
    "α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta",
    "λ": r"\lambda", "μ": r"\mu", "ρ": r"\rho", "ω": r"\omega",
    "Δ": r"\Delta", "Σ": r"\Sigma", "Ω": r"\Omega",
    "·": r"\cdot", "×": r"\times", "÷": r"\div", "±": r"\pm",
    "≥": r"\geq", "≤": r"\leq", "≠": r"\neq", "≈": r"\approx",
    "→": r"\rightarrow", "∞": r"\infty", "∂": r"\partial", "∇": r"\nabla",
    # 실측으로 원문 문자가 새어 나간 것들.
    "τ": r"\tau", "ζ": r"\zeta", "ε": r"\varepsilon",
    # U+2212 는 패스 9 가 못 잡는다 — 번역이 패스 9 뒤에 오기 때문이다.
    "−": "-",
}

# `m:nary` 의 `m:chr` → 연산자 명령. 기본은 적분이 아니라 합이다 (OOXML 기본값).
NARY = {
    "∑": r"\sum", "∏": r"\prod", "∐": r"\coprod",
    "∫": r"\int", "∬": r"\iint", "∭": r"\iiint", "∮": r"\oint",
    "⋃": r"\bigcup", "⋂": r"\bigcap",
}
NARY_DEFAULT = r"\sum"

# `m:acc` 의 결합 악센트 문자 → 명령. 모르는 악센트는 본문만 남긴다.
ACCENTS = {
    "\u0305": r"\bar", "\u0307": r"\dot", "\u0308": r"\ddot",
    "\u0302": r"\hat", "\u0303": r"\tilde", "\u20d7": r"\vec",
}

# `m:bar` 의 `m:pos`.
BARS = {"top": r"\overline", "bot": r"\underline"}

# `m:groupChr` 의 `m:chr`. ⏟ 는 아래 중괄호, ⏞ 는 위 중괄호다.
GROUP_CHARS = {"\u23df": r"\underbrace", "\u23de": r"\overbrace"}

# 구분자 문자 → LaTeX. `\left`·`\right` 뒤에 그대로 붙는다.
DELIMS = {
    "(": "(", ")": ")", "[": "[", "]": "]", "|": "|",
    "\u2016": r"\|", "\u2308": r"\lceil", "\u2309": r"\rceil",
    "\u230a": r"\lfloor", "\u230b": r"\rfloor",
    "{": r"\{", "}": r"\}", "": ".",
}
DELIM_DEFAULT_OPEN = "("
DELIM_DEFAULT_CLOSE = ")"

# `m:d` 의 괄호 → 행렬 환경 (B2). 환경이 괄호를 품으므로 구분자를 따로 내지
# 않는다. 증거: 정답지에 `\left\{` 가 없다 — `{` 로 감싼 `eqArr` 이
# `\begin{cases}` 가 되면서 구분자가 사라졌다.
ENVIRONMENTS = {
    ("[", "]"): "bmatrix",
    ("(", ")"): "pmatrix",
    ("|", "|"): "vmatrix",
    ("\u2016", "\u2016"): "Vmatrix",
    ("{", ""): "cases",
}
MATRIX_DEFAULT = "matrix"
EQ_ARRAY_DEFAULT = "aligned"
CELL_JOIN = " & "
ROW_JOIN = r" \\ "

# 정체로 선언된 함수 이름 중 LaTeX 명령이 있는 것. 목록에 없으면 `\mathrm` 으로
# 둔다 — 명령을 만들어내면 렌더러가 모르는 매크로가 된다.
FUNCTIONS = frozenset({
    "sin", "cos", "tan", "sec", "csc", "cot",
    "arcsin", "arccos", "arctan", "sinh", "cosh", "tanh",
    "log", "ln", "lg", "exp", "lim", "max", "min", "sup", "inf",
    "det", "dim", "ker", "deg", "gcd", "arg",
})

# 형제를 공백으로 잇는 위치. 그 밖(첨자)은 붙인다.
_BODY = frozenset({"oMath", "oMathPara", "num", "den", "e", "lim"})

# 끝이 LaTeX 명령 이름인지. 뒤에 글자가 바로 붙으면 이름이 오염된다
# (`\partial` + `u` → `\partialu`).
_COMMAND_END = re.compile(r"\\[A-Za-z]+$")


def _val(parent: Optional[ET.Element], tag: str) -> str:
    node = None if parent is None else parent.find(M + tag)
    return "" if node is None else (node.get(M + "val") or "")


def _text(node: ET.Element) -> str:
    """원소 안의 모든 `m:t` 를 이어 붙인다. 모르는 원소의 최후 수단."""
    return "".join(t.text or "" for t in node.iter(M + "t"))


def _append(left: str, right: str) -> str:
    """명령 이름이 오염되지 않게 이어 붙인다.

    `\\partial` 뒤에 `u` 가 바로 붙으면 `\\partialu` 라는 없는 명령이 된다.
    규약이 아니라 버그 방지다 (`02_docs/08_math_rules_review.md` §1.4).
    """
    if left and right[:1].isalpha() and _COMMAND_END.search(left):
        return left + " " + right
    return left + right


def _symbol(text: str) -> str:
    """기호를 하나씩 바꾼다. 한 `m:t` 에 여러 글자가 올 수 있다."""
    out = ""
    for ch in text:
        out = _append(out, SYMBOLS.get(ch, ch))
    return out


def _needs_text(char: str) -> bool:
    r"""수식 모드가 변수로 조판하지 못하는 글자인지 (RQ-OM-05).

    LaTeX 수식 폰트는 라틴과 그리스 글자만 담는다. 한글·한자·키릴은 글리프가
    없어 렌더되지 않거나 깨진다. **규약이 아니라 문법이다.**

    유니코드 이름으로 판정하므로 언어 목록을 들고 다니지 않는다 — 어휘집이
    아니다. 글자가 아닌 것(숫자·연산자·구두점·공백)은 애초에 대상이 아니다.
    """
    if not unicodedata.category(char).startswith("L"):
        return False
    name = unicodedata.name(char, "")
    return not (name.startswith("LATIN ") or name.startswith("GREEK "))


def _wrap_script(text: str) -> str:
    r"""비라틴 글자 **구간만** `	ext{}` 로 감싼다 (RQ-OM-05).

    통째로 감싸면 섞여 있는 라틴 변수가 글이 되어 기울임을 잃는다. 실측:
    `t=ABC( 계` 를 통째로 감싸면 `t` 와 `ABC` 가 변수가 아니게 된다.
    """
    out = []
    for needs, group in itertools.groupby(text, _needs_text):
        chunk = "".join(group)
        out.append(r"\text{%s}" % chunk if needs else chunk)
    return "".join(out)


def _run(node: ET.Element) -> str:
    r"""`m:r` 하나. `m:sty val="p"` 는 정체(upright)다.

    기울임이 수식의 기본이므로, 이것을 놓치면 `F_{max}` 가 되어 `m`·`a`·`x` 세
    변수의 곱으로 읽힌다.
    """
    text = _symbol("".join(t.text or "" for t in node.findall(M + "t")))
    if not text:
        return ""
    rpr = node.find(M + "rPr")
    if rpr is not None and rpr.find(M + "nor") is not None:
        # `m:nor` 는 수식이 아닌 글이다. 한글 라벨이 이 꼴로 온다.
        return r"\text{%s}" % text
    style = _val(rpr, "sty")
    if style == "p":
        # `\mathrm` 은 **라틴 글자**를 세우는 명령이라 한글 글리프를 주지 않는다.
        # 정체라는 뜻은 `\text` 로도 지켜지므로 그쪽을 쓴다.
        if any(_needs_text(char) for char in text):
            return r"\text{%s}" % text
        return r"\mathrm{%s}" % text
    if style == "b":
        return r"\mathbf{%s}" % text
    return _wrap_script(text)


def _children(node: ET.Element, tight: bool) -> str:
    """자식들을 문맥에 맞게 잇는다.

    붙여 쓰는 자리에서도 **명령 경계만은 띄운다.** 실측: `e^{−j2π}` 뒤에 `ft`
    런이 와서 `\\pift` 가 됐다.
    """
    parts = [p for p in (_render(child) for child in node) if p]
    if not tight:
        return " ".join(parts)
    out = ""
    for part in parts:
        out = _append(out, part)
    return out


def _slot(parent: ET.Element, tag: str) -> str:
    """`num`·`den`·`sub` 같은 자리 하나. 없으면 빈 문자열."""
    node = parent.find(M + tag)
    if node is None:
        return ""
    return _children(node, tight=tag not in _BODY)


def _function(node: ET.Element) -> str:
    """`m:func` — 함수 이름과 인수.

    이름이 아는 함수면 `\\mathrm{sin}` 을 `\\sin` 으로 바꾼다. 정답지가 명령 꼴을
    쓴다. 목록에 없으면 정체로 둔다 — 없는 매크로를 만들어내지 않는다.

    이름 안쪽에 첨자가 올 수 있어서(`sin^2`, `lim_{h→0}`) 치환은 **렌더된 문자열
    위에서** 한다. 이름 원소만 보면 `m:sSup` 이 감싸고 있어 닿지 않는다.
    """
    name = _slot(node, "fName")
    found = re.search(r"\\mathrm\{([A-Za-z]+)\}", name)
    if found and found.group(1) in FUNCTIONS:
        name = name[:found.start()] + "\\" + found.group(1) + name[found.end():]
    body = _slot(node, "e")
    return "%s %s" % (name, body) if body else name


def _matrix(node: ET.Element, env: str) -> str:
    """`m:m` — 행은 `m:mr`, 칸은 그 안의 `m:e`."""
    rows = []
    for row in node.findall(M + "mr"):
        rows.append(CELL_JOIN.join(_children(cell, tight=False)
                                   for cell in row.findall(M + "e")))
    return r"\begin{%s} %s \end{%s}" % (env, ROW_JOIN.join(rows), env)


def _eq_array(node: ET.Element, env: str) -> str:
    """`m:eqArr` — 행이 `m:e` 로 바로 온다. 정렬 문자 `&` 는 원문에 들어 있다."""
    rows = [_children(row, tight=False) for row in node.findall(M + "e")]
    return r"\begin{%s} %s \end{%s}" % (env, ROW_JOIN.join(rows), env)


def _delim_pair(node: ET.Element) -> tuple:
    """`m:d` 의 여닫는 문자. 선언이 **없는 것**과 빈 값으로 선언된 것은 다르다.

    `cases` 로 가는 `m:eqArr` 은 `begChr="{"` 와 **빈 `endChr`** 로 온다 (실측).
    없으면 OOXML 기본값인 괄호다.
    """
    pr = node.find(M + "dPr")
    beg, end = DELIM_DEFAULT_OPEN, DELIM_DEFAULT_CLOSE
    if pr is not None:
        opened, closed = pr.find(M + "begChr"), pr.find(M + "endChr")
        if opened is not None:
            beg = opened.get(M + "val") or ""
        if closed is not None:
            end = closed.get(M + "val") or ""
    return beg, end


def _delimited(node: ET.Element) -> str:
    """`m:d` — 유일한 자식이 행렬이면 **괄호가 환경을 고르고 소모된다** (B2).

    OMML 의 행렬에는 괄호가 없고 바깥 `m:d` 가 들고 있다. LaTeX 는 반대로 괄호가
    환경 이름에 붙어 있다(`pmatrix` 가 괄호를 품는다). 그래서 짝이 표에 있으면
    구분자를 따로 내지 않는다 — 증거: 정답지에 `\\left\\{` 가 없다.

    표에 없는 괄호는 `matrix` + `\\left…\\right` 로 쪼갠다. 괄호를 잘못 바꾸는
    것보다 환경과 괄호를 따로 내는 쪽이 의미를 덜 왜곡한다.
    """
    beg, end = _delim_pair(node)
    slot = node.find(M + "e")
    inner = list(slot) if slot is not None else []
    if len(inner) == 1 and inner[0].tag in (M + "m", M + "eqArr"):
        env = ENVIRONMENTS.get((beg, end))
        if env:
            if inner[0].tag == M + "m":
                return _matrix(inner[0], env)
            return _eq_array(inner[0], env)
    body = _children(slot, tight=False) if slot is not None else ""
    return r"\left%s %s \right%s" % (DELIMS.get(beg, beg), body,
                                     DELIMS.get(end, end))


def _render(node: ET.Element) -> str:
    if not node.tag.startswith(M):
        return ""
    tag = node.tag[len(M):]

    if tag == "r":
        return _run(node)
    if tag in ("t", "rPr", "sty", "ctrlPr"):
        return ""                       # 서식 선언은 `_run` 이 이미 읽었다
    if tag.endswith("Pr"):
        return ""                       # naryPr·radPr 등 속성 묶음
    if tag == "f":
        return r"\frac{%s}{%s}" % (_slot(node, "num"), _slot(node, "den"))
    if tag == "sSub":
        return "%s_{%s}" % (_slot(node, "e"), _slot(node, "sub"))
    if tag == "sSup":
        return "%s^{%s}" % (_slot(node, "e"), _slot(node, "sup"))
    if tag == "sSubSup":
        return "%s_{%s}^{%s}" % (_slot(node, "e"), _slot(node, "sub"),
                                 _slot(node, "sup"))
    if tag == "nary":
        char = _val(node.find(M + "naryPr"), "chr")
        operator = NARY.get(char, NARY_DEFAULT)
        lower, upper = _slot(node, "sub"), _slot(node, "sup")
        if lower:
            operator += "_{%s}" % lower
        if upper:
            operator += "^{%s}" % upper
        body = _slot(node, "e")
        return "%s %s" % (operator, body) if body else operator
    if tag == "rad":
        hidden = _val(node.find(M + "radPr"), "degHide") == "1"
        degree = _slot(node, "deg")
        body = _slot(node, "e")
        if hidden or not degree:
            return r"\sqrt{%s}" % body
        return r"\sqrt[%s]{%s}" % (degree, body)
    if tag == "sPre":
        return "{}_{%s}^{%s}%s" % (_slot(node, "sub"), _slot(node, "sup"),
                                   _slot(node, "e"))
    if tag == "acc":
        command = ACCENTS.get(_val(node.find(M + "accPr"), "chr"), "")
        inner = _slot(node, "e")
        return "%s{%s}" % (command, inner) if command else inner
    if tag == "bar":
        command = BARS.get(_val(node.find(M + "barPr"), "pos"), r"\overline")
        return "%s{%s}" % (command, _slot(node, "e"))
    if tag == "borderBox":
        return r"\boxed{%s}" % _slot(node, "e")
    if tag == "groupChr":
        command = GROUP_CHARS.get(
            _val(node.find(M + "groupChrPr"), "chr"), "")
        inner = _slot(node, "e")
        return "%s{%s}" % (command, inner) if command else inner
    if tag == "limLow":
        return "%s_{%s}" % (_slot(node, "e"), _slot(node, "lim"))
    if tag == "func":
        return _function(node)
    if tag == "m":
        return _matrix(node, MATRIX_DEFAULT)
    if tag == "eqArr":
        return _eq_array(node, EQ_ARRAY_DEFAULT)
    if tag == "d":
        return _delimited(node)
    if tag in _BODY:
        return _children(node, tight=False)

    # 모르는 원소: 구조는 못 살리지만 내용은 지킨다.
    return _symbol(_text(node))


def to_latex(node: ET.Element) -> str:
    """`m:oMath` 또는 `m:oMathPara` 를 LaTeX 본문으로. 구분자는 붙이지 않는다."""
    return _children(node, tight=False)


def is_display(node: ET.Element) -> bool:
    """`m:oMathPara` 는 별도 줄에 놓이는 블록 수식이다 (`$$…$$`)."""
    return node.tag == M + "oMathPara"
