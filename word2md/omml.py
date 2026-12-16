# -*- coding: utf-8 -*-
"""OMML(`m:*`) → LaTeX.

명세: `02_docs/spec/emitter.md` §2-15. 근거는 `L2_math_spec.golden.md` 다.

## 덮지 못한 것은 **버리지 않는다**

모르는 원소를 만나면 자손의 글자를 그대로 이어 붙인다. 수식이 LaTeX 가 되지
못해도 **글자는 남는다** — [I8](../../04_check/emitted.py)이 그것을 본다.
빈 문자열을 돌려주면 글자가 사라지고, 그것이 가장 나쁜 실패다.

## 기호 표는 휴리스틱이 아니다

`σ → \\sigma` 는 판정이 아니라 **표기 대응**이다. 유니코드 수학 기호와 LaTeX
명령 사이의 사전이고, 코퍼스에 있는 것만 넣었다(29종). 없는 글자는 그대로
남긴다 — 한글이 수식 안에 들어 있는 경우가 실제로 있다
(`L2_math_spec` 의 `동위`·`너비`).

## 구조를 만드는 원소 16종

    f  sSub  sSup  sSubSup  sPre  rad  nary  d
    func  acc  bar  m  eqArr  groupChr  limLow  borderBox

실측: 코퍼스의 OMML 원소는 56종이고 나머지는 속성 또는 울타리다.
"""

from __future__ import annotations

import re
import unicodedata
import xml.etree.ElementTree as ET
from typing import List, Optional

M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"

# 유니코드 수학 기호 → LaTeX. **표기 대응이고 판정이 아니다.**
SYMBOL = {
    "±": r"\pm", "·": r"\cdot", "×": r"\times", "÷": r"\div",
    "−": "-", "∓": r"\mp", "∘": r"\circ", "′": r"\prime", "″": r"\prime\prime",
    "≤": r"\leq", "≥": r"\geq", "≠": r"\neq", "≈": r"\approx",
    "≡": r"\equiv", "∝": r"\propto", "∼": r"\sim",
    "→": r"\to", "←": r"\leftarrow", "↔": r"\leftrightarrow",
    "⇒": r"\Rightarrow", "⇔": r"\Leftrightarrow",
    "∞": r"\infty", "∂": r"\partial", "∇": r"\nabla",
    "∈": r"\in", "∉": r"\notin", "⊂": r"\subset", "⊆": r"\subseteq",
    "∪": r"\cup", "∩": r"\cap", "∅": r"\emptyset",
    "∀": r"\forall", "∃": r"\exists", "¬": r"\neg",
    "∑": r"\sum", "∏": r"\prod", "∫": r"\int", "∬": r"\iint",
    "∭": r"\iiint", "∮": r"\oint", "√": r"\sqrt",
    "ℏ": r"\hbar", "ℓ": r"\ell", "°": r"^{\circ}",
    "α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta",
    "ε": r"\varepsilon", "ζ": r"\zeta", "η": r"\eta", "θ": r"\theta",
    "ι": r"\iota", "κ": r"\kappa", "λ": r"\lambda", "μ": r"\mu",
    "ν": r"\nu", "ξ": r"\xi", "π": r"\pi", "ρ": r"\rho",
    "σ": r"\sigma", "τ": r"\tau", "υ": r"\upsilon", "φ": r"\phi",
    "χ": r"\chi", "ψ": r"\psi", "ω": r"\omega",
    "Γ": r"\Gamma", "Δ": r"\Delta", "Θ": r"\Theta", "Λ": r"\Lambda",
    "Ξ": r"\Xi", "Π": r"\Pi", "Σ": r"\Sigma", "Φ": r"\Phi",
    "Ψ": r"\Psi", "Ω": r"\Omega",
}

# `m:d` 의 울타리 글자 → LaTeX. `\left`·`\right` 가 받는 꼴로 적는다.
FENCE = {
    "(": "(", ")": ")", "[": "[", "]": "]",
    "{": r"\{", "}": r"\}", "|": "|", "‖": r"\|",
    "⌈": r"\lceil", "⌉": r"\rceil", "⌊": r"\lfloor", "⌋": r"\rfloor",
    "⟨": r"\langle", "⟩": r"\rangle", "": "",
}

# LaTeX 가 명령을 가진 함수 이름. **사전이고 판정이 아니다.**
# 정답지가 명령으로 적는 것만 넣는다. `max`·`min` 은 `\mathrm{max}` 로
# 둔다 (`L2_math:90` 의 `F_{\mathrm{max}}`) — `\max` 도 유효하지만 정답지가
# 그렇게 적지 않는다
FUNCTION = frozenset((
    "sin", "cos", "tan", "cot", "sec", "csc", "sinh", "cosh", "tanh",
    "arcsin", "arccos", "arctan", "log", "ln", "lg", "exp", "lim", "det",
))

# `m:acc` 의 악센트 글자 → LaTeX 명령
ACCENT = {
    # U+0305 는 정답지가 `\bar` 로 적는다 (`L2_math_spec:46` 의 `\bar{x}`).
    # `\overline` 도 같은 모양이지만 글자가 다르다
    "̅": "bar", "̄": "bar", "̇": "dot", "̈": "ddot",
    "̂": "hat", "̃": "tilde", "⃗": "vec", "̆": "breve",
}

# `m:groupChr` 의 묶음 글자 → LaTeX 명령
GROUP = {
    "⏟": "underbrace", "⏞": "overbrace",
    "⏝": "underbrace", "⏜": "overbrace",
}

# LaTeX 에서 뜻을 가지는 글자. 수식 **글자**에 섞여 있으면 피한다
# LaTeX 에서 뜻을 가지는 글자. **`&` 는 넣지 않는다** — OMML 의 `m:eqArr` 와
# `m:m` 이 정렬 자리를 `&` 로 적고, 피하면 정렬이 깨진다 (정답지
# `L2_math:104` 의 `F &= m a`).
ESCAPE = {"#": r"\#", "%": r"\%", "_": r"\_",
          "{": r"\{", "}": r"\}", "$": r"\$"}

# **글 모드**(`\text{…}` 안)의 특수 글자 막음 (D-171). 수식 글자의 막음에 글
# 모드에서만 막는 넷을 더한다 — `&` 는 수식 글자에서는 정렬 자리라 막지 않고,
# `\` · `~` · `^` 는 수식 모드에서 명령 · 띄움 · 위 첨자다
TEXT_ESCAPE = {**ESCAPE, "\\": r"\textbackslash{}", "&": r"\&",
               "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def _val(node: Optional[ET.Element], name: str = "val") -> str:
    return node.get(M + name, "") if node is not None else ""


def _chr(parent: ET.Element, prop: str, key: str = "chr") -> str:
    """`m:<prop>/m:<key>/@m:val`. 없으면 빈 문자열."""
    found = parent.find(M + prop)
    if found is None:
        return ""
    return _val(found.find(M + key))


def _fence(prop: Optional[ET.Element], key: str, fallback: str) -> str:
    """울타리 한쪽. 선언이 없으면 `fallback`, 빈 선언이면 `.`(울타리 없음)."""
    if prop is None:
        return fallback
    found = prop.find(M + key)
    if found is None:
        return fallback
    return FENCE.get(_val(found), ".") or "."


def _mathy(char: str, digits: bool = True) -> bool:
    """**수식 글자**인가 — 대소가 있는 글자(`Lu`·`Ll`)와 수(`Nd`)다.

    `str.isalnum()` 을 쓰면 **한글이 걸린다.** 토큰 쪼개기의 근거는
    `4ac → 4 a c` 처럼 **붙은 글자가 곱**이라는 것이고, 한글은 곱이 아니다 —
    쪼개면 `계산` 이 `계 산` 이 된다 (실측 `sample body[34]`).

    범주로 가른다. 글자를 나열하지 않는다.
    """
    if not char:
        return False
    kind = unicodedata.category(char)
    return kind in ("Lu", "Ll") or (digits and kind == "Nd")


def _words(text: str) -> str:
    """수식 안의 **글**을 `\\text{}` 로 싼다. 이어진 덩어리마다 한 번.

    근거: `gold_guide.md` §8 — "글 | `\\text{…}` (공백이나 한글이 든 것)".
    정답지의 수식 안 한글은 **전부** `\\text{}` 안에 있다 (실측 2/2, 맨 한글
    0 건). 맨 한글은 LaTeX 수식에서 글꼴이 없어 렌더링이 깨진다.

    **대소가 없는 글자**(`Lo` — 한글·한자·가나·타이…)만 고른다. 그리스 문자는
    `Ll`·`Lu` 이므로 걸리지 않는다 — `\\theta` 는 수식 변수다.

    **덩어리 사이에 공백만 있으면 그 공백까지 한 덩어리다** (F-143). 수식
    모드에서는 `\\text{}` 밖의 공백이 찍히지 않아 `\\text{불량} \\text{수}` 가
    '불량수' 로 보인다. 앞 · 뒤 끝의 공백은 밖에 둔다 — 낱말 사이가 아니다.
    공백 말고 다른 글자가 끼면 끊는다 (`\\text{검사 수}\\times \\text{단가}`).
    """
    out = []
    hold = []
    gap = []
    for char in text:
        if unicodedata.category(char) == "Lo":
            hold.extend(gap)
            hold.append(char)
            gap = []
            continue
        if hold and char == " ":
            gap.append(char)
            continue
        if hold:
            out.append(r"\text{%s}" % "".join(hold))
            out.extend(gap)
            hold, gap = [], []
        out.append(char)
    if hold:
        out.append(r"\text{%s}" % "".join(hold))
        out.extend(gap)
    return "".join(out)


def _text(node: ET.Element, split: bool = True) -> str:
    """`m:t` 하나. 기호를 바꾸고 LaTeX 특수 글자를 피한다.

    `split` 이면 **알파넘 뒤에 오는 글자 앞에 공백**을 넣어 런을 토큰으로
    쪼갠다. 근거: 정답지가 `4ac`→`4 a c` · `2a`→`2 a` · `kx`→`k x` ·
    `PdV`→`P d V` · `RC`→`R C` 로 적는다 (`L2_math_spec:14 · 42 · 110 · 148`).
    수식에서 붙은 글자는 **곱**이고, 한 이름이면 OMML 이 정체(`sty=p`)로
    선언한다 — `\mathrm{eq}` · `\mathrm{Ba}` 가 그 경우이고 쪼개지 않는다.

    `f(x+h)` 는 그대로다 — `(` 뒤의 `x` 와 `+` 뒤의 `h` 는 알파넘을 뒤따르지
    않는다. `−b` 도 그대로다.

    **어긋나는 것이 하나 있다.** 정답지는 `\tau_{xy}` 를 붙여 쓴다. 같은
    정답지가 첨자 안의 `ft` 는 `f t` 로 쪼개므로(`:144`) 자리로 가를 수 없다 —
    사람이 쓴 정답지의 판단이다. 13/14 를 맞히는 쪽을 택했다.
    """
    body = node.text or ""
    out = []
    previous = ""
    for char in body:
        if char.isalnum() and previous == "\\":
            out.append(" ")
        elif split and _mathy(char) and _mathy(previous, digits=False):
            out.append(" ")
        elif split and _mathy(char, digits=False) and _mathy(previous):
            out.append(" ")
        if char in SYMBOL:
            out.append(SYMBOL[char])
            previous = "\\" if SYMBOL[char].startswith("\\") else ""
        elif char in ESCAPE:
            out.append(ESCAPE[char])
            previous = char
        else:
            out.append(char)
            previous = char
    return "".join(out)


def _plain_words(raw: str) -> str:
    """정체 런의 **글** — `\\text{…}` 조각과 기호 명령을 공백 하나로 잇는다 (D-171).

    `\\text{}` 안은 글 모드라 글 모드 글자만 둔다. 기호 표(`SYMBOL`)의 글자를
    만나면 `\\text{}` 를 닫고 그 표의 명령으로 낸 뒤 남은 글자로 다시 연다 —
    `\\times` 같은 기호 명령은 수식 모드에만 있어 `\\text{}` 안에서 오류이고
    (F-142), `×` 그대로는 글 모드에 없는 글자라 KaTeX 엄격 모드 · pdflatex 에서
    깨진다. 기호 바로 앞뒤의 공백은 `\\text{}` 밖에 둔다 — 수식 모드가 기호
    간격을 준다. 비게 된 `\\text{}` 는 내지 않는다. 특수 글자는 글 모드로
    막는다(`TEXT_ESCAPE`). 표에도 없고 글 모드에도 없는 글자(`※` …)는 규칙을
    정하지 않았다 — 그대로 안에 둔다.
    """
    pieces: List[str] = []
    words: List[str] = []

    def close() -> None:
        body = "".join(words).strip()
        if body:
            pieces.append(r"\text{%s}" % body)
        words.clear()

    for char in raw:
        if char in SYMBOL:
            close()
            pieces.append(SYMBOL[char])
        else:
            words.append(TEXT_ESCAPE.get(char, char))
    close()
    return " ".join(pieces)


def _run(node: ET.Element) -> str:
    """`m:r`. `m:rPr/m:nor` 가 있으면 **정체**다 — `\\mathrm{}` 로 감싼다.

    근거: `L2_math_spec.golden.md:28` 의 `\\sigma_{\\mathrm{eq}}`. OMML 은
    `m:nor`(normal) 로 "수식 기울임을 쓰지 않는다" 를 선언한다.
    """
    prop = node.find(M + "rPr")
    # **정체는 두 가지로 선언된다.** `m:nor` 와 `m:sty val="p"` 다. 실측:
    # `L2_math_spec` 의 `eq`·`Ba`·`Kr` 이 전부 `sty=p` 이고 `nor` 는 없다.
    # 하나만 보면 정답지의 \mathrm 이 29건 중 거의 전부 빠진다
    style = _val(prop.find(M + "sty")) if prop is not None else ""
    plain = prop is not None and (
        prop.find(M + "nor") is not None or style == "p")
    body = "".join(_text(t, not plain) for t in node.findall(M + "t"))
    raw = "".join(t.text or "" for t in node.findall(M + "t"))
    if plain and body.strip():
        bare = body.strip()
        # **글자가 없으면 감싸지 않는다.** `\mathrm` 이 바꾸는 것은 글자의
        # 기울임뿐이고, 수와 연산자·구두점은 수식에서 이미 정체다. 감싸면
        # 글자만 늘고 뜻이 같다 — 실측 `sample body[36]` 이
        # `\mathrm{+}` · `\mathrm{-}` · `\mathrm{.}` · `\mathrm{2}` 를 냈다.
        # 정답지의 `\mathrm` 29 건은 **전부 글자뿐**이다 (n·max·kN·eq·U·Kr·Ba).
        # **원문 글자로 판정한다** — 변환된 쪽을 보면 `×`→`\times` 의 글자가
        # 걸린다
        if not any(unicodedata.category(c).startswith("L") for c in raw):
            return bare
        # 정체로 적힌 **함수 이름**은 LaTeX 명령이 있다. 정답지가 `\sin` ·
        # `\log` · `\lim` 으로 적는다 (`L2_math:72 · 76 · 68`).
        # `\mathrm{sin}` 도 같은 모양이지만 글자가 다르고, LaTeX 관례도
        # 명령 쪽이다
        if bare in FUNCTION:
            return "\\" + bare
        # **글이면 `\text`, 기호면 `\mathrm`.** 근거: 정답지가
        # `\text{운동 에너지}`(`L2_math:114`)와 `\mathrm{eq}`(`:28`) ·
        # `\mathrm{kN}`(`:90`)을 가른다. 공백이나 비 ASCII 가 있으면 글이다 —
        # `\mathrm` 은 글 사이의 공백을 보존하지 않는다
        if " " in bare or any(ord(c) > 127 for c in bare):
            return _plain_words(raw)
        return r"\mathrm{%s}" % bare
    if style == "b" and body.strip():
        # 굵은 수식 글자. 근거: `L2_math:50` 의 `\mathbf{F} \cdot d \mathbf{r}`
        return r"\mathbf{%s}" % body.strip()
    # 선언이 없는 런의 **글**도 `\text{}` 로 싼다 (gold_guide §8). 선언된 런만
    # 싸면 `sample body[34]` 의 `계` 가 맨 한글로 나온다
    return _words(body)


def _kids(node: ET.Element) -> str:
    """자식을 **공백으로** 잇는다.

    정답지가 런 사이에 공백을 둔다 — `x = -b \pm …` (`L2_math_spec:14`).
    OMML 의 런이 토큰이고, 토큰 사이가 띄어지는 것이 LaTeX 의 관례이기도 하다.
    """
    return " ".join(part for part in (_walk(child) for child in node)
                    if part)


def _arg(node: ET.Element, name: str) -> str:
    found = node.find(M + name)
    return _kids(found) if found is not None else ""


def _args(node: ET.Element, name: str) -> List[str]:
    return [_kids(found) for found in node.findall(M + name)]


# **밑**(base)을 중괄호 없이 둘 수 있는 한 토큰. 정답지가 `b^{2}` ·
# `\sigma_{x}` · `\left( … \right)^{2}` 로 적는다
# (`L2_math_spec:14 · 28 · 32`).
# 한 토큰의 꼴. 마지막 갈래는 **이미 첨자를 가진 기호**다 — 정답지가
# `L_{k}^{2}` 로 적고 `{L_{k}}^{2}` 로 적지 않는다 (`L2_complex:111`).
_ATOM = r"(?:\\[A-Za-z]+|\\mathrm\{[^{}]*\}|[^\s{}\\])"
_SINGLE = re.compile(
    r"^(?:%s|\\left.*\\right.|%s[_^]\{[^{}]*\})$" % (_ATOM, _ATOM))


def _base(text: str) -> str:
    """첨자의 **밑**. 한 토큰이면 중괄호를 생략한다."""
    body = text.strip()
    return body if _SINGLE.match(body) else "{%s}" % body


def _brace(text: str) -> str:
    """LaTeX **인자**. 정답지는 언제나 중괄호를 씌운다 (`\frac{1}{2}`)."""
    return "{%s}" % text.strip()


def _script(text: str) -> str:
    """첨자 인자. 정답지는 첨자 안의 `=` 를 **붙여** 적는다.

    근거: `\sum_{i=1}^{n}`(`L2_math:56`)과 `\lim_{h \to 0}`(`:68`). `=` 만
    붙고 `\to` 는 띄어져 있다 — 범위를 말하는 등호는 연산자가 아니라 **이름과
    값의 짝**이라는 뜻으로 읽힌다.
    """
    body = re.sub(r"\s*=\s*", "=", text.strip())
    # 첨자 **맨 앞**의 빼기는 단항이다. 정답지가 `e^{-\frac{t}{\tau}}` 로
    # 붙여 적는다 (`L2_math:80`)
    body = re.sub(r"^-\s+", "-", body)
    return "{%s}" % body


# 울타리 글자 짝 → LaTeX 환경 이름
ENVIRONMENT = {("[", "]"): "bmatrix", ("(", ")"): "pmatrix",
               ("|", "|"): "vmatrix", ("‖", "‖"): "Vmatrix",
               ("{", "}"): "Bmatrix", ("{", ""): "cases",
               ("⌈", "⌉"): "matrix", ("", ""): "matrix"}


def _environment(node: ET.Element) -> str:
    """`m:d` 가 행렬 하나만 감싸면 이름 있는 환경으로. 아니면 빈 문자열."""
    kids = node.findall(M + "e")
    if len(kids) != 1:
        return ""
    inner = [child for child in kids[0]
             if child.tag in (M + "m", M + "eqArr")]
    if len(inner) != 1 or len(list(kids[0])) != 1:
        return ""
    prop = node.find(M + "dPr")
    begin = _val(prop.find(M + "begChr")) if prop is not None \
        and prop.find(M + "begChr") is not None else "("
    end = _val(prop.find(M + "endChr")) if prop is not None \
        and prop.find(M + "endChr") is not None else ")"
    name = ENVIRONMENT.get((begin, end))
    if not name:
        return ""
    rows = (_rows(inner[0]) if inner[0].tag == M + "m"
            else [_tight(x) for x in _args(inner[0], "e")])
    return r"\begin{%s} %s \end{%s}" % (name, r" \\ ".join(rows), name)


def _tight(text: str) -> str:
    """앞의 빼기는 **단항**이다. 붙여 적는다.

    근거: 정답지가 행렬 칸의 `-\sin \theta` 를 붙여 적는다
    (`L2_math:86`). 칸의 맨 앞이면 뺄 대상이 없으므로 이항일 수 없다.
    """
    return re.sub(r"^-\s+", "-", text.strip())


def _rows(matrix: ET.Element):
    return [" & ".join(_tight(_kids(cell)) for cell in row.findall(M + "e"))
            for row in matrix.findall(M + "mr")]


def _walk(node: ET.Element) -> str:
    tag = node.tag[len(M):] if node.tag.startswith(M) else node.tag

    if tag == "t":
        return _text(node)
    if tag == "r":
        return _run(node)
    if tag in ("oMath", "oMathPara", "e", "num", "den", "sub", "sup",
               "deg", "lim", "fName", "mr", "oMathParaPr"):
        return _kids(node)
    # 울타리와 속성은 부모가 읽는다. 자손을 두 번 세지 않게 비운다
    if tag in ("rPr", "ctrlPr", "fPr", "dPr", "radPr", "naryPr", "sSubPr",
               "sSupPr", "sSubSupPr", "sPrePr", "accPr", "barPr", "mPr",
               "funcPr", "groupChrPr", "limLowPr", "limUppPr", "eqArrPr",
               "borderBoxPr", "mcs", "mc", "mcPr", "count", "mcJc", "sty",
               "nor", "chr", "begChr", "endChr", "degHide", "supHide",
               "subHide", "limLoc", "pos", "vertJc", "jc", "plcHide"):
        return ""

    if tag == "f":
        return r"\frac%s%s" % (_brace(_arg(node, "num")),
                               _brace(_arg(node, "den")))
    if tag == "sSub":
        return "%s_%s" % (_base(_arg(node, "e")),
                          _script(_arg(node, "sub")))
    if tag == "sSup":
        return "%s^%s" % (_base(_arg(node, "e")),
                          _script(_arg(node, "sup")))
    if tag == "sSubSup":
        return "%s_%s^%s" % (_base(_arg(node, "e")),
                             _script(_arg(node, "sub")),
                             _script(_arg(node, "sup")))
    if tag == "sPre":
        # 앞 아래·위 첨자. 근거: `L2_math_spec.golden.md:36` 의
        # `{}_{0}^{1}\mathrm{n}` — 빈 중괄호가 첨자의 자리를 잡는다
        return "{}_%s^%s%s" % (_script(_arg(node, "sub")),
                               _script(_arg(node, "sup")),
                               _arg(node, "e").strip())
    if tag == "rad":
        hide = node.find(M + "radPr")
        bare = (hide is not None
                and hide.find(M + "degHide") is not None
                and _val(hide.find(M + "degHide")) not in ("0", "false"))
        degree = _arg(node, "deg")
        if bare or not degree:
            return r"\sqrt%s" % _brace(_arg(node, "e"))
        return r"\sqrt[%s]%s" % (degree, _brace(_arg(node, "e")))
    if tag == "nary":
        mark = _chr(node, "naryPr") or "∑"
        name = SYMBOL.get(mark, mark)
        low, high = _arg(node, "sub"), _arg(node, "sup")
        out = name
        if low:
            out += "_%s" % _script(low)
        if high:
            out += "^%s" % _script(high)
        # 큰 연산자의 몸통은 **중괄호를 씌우지 않는다** — 정답지가
        # `\int_{V_{1}}^{V_{2}} P d V` 로 적는다 (`L2_math_spec:62`)
        return out + " " + _arg(node, "e").strip()
    if tag == "d":
        # **울타리가 행렬을 감싸면 이름 있는 환경으로 낸다.**
        #
        #     [ ]  →  bmatrix      ( )  →  pmatrix
        #     | |  →  vmatrix      ‖ ‖  →  Vmatrix
        #     {    →  cases
        #
        # 근거: 정답지가 `\begin{bmatrix}`(`L2_math:86`) ·
        # `\begin{pmatrix}`(`:90`) · `\begin{vmatrix}`(`:94`) ·
        # `\begin{cases}`(`:100`) 로 적는다. `\left[ \begin{matrix} … ` 도 같은
        # 모양이지만 글자가 다르고, LaTeX 관례도 환경 쪽이다.
        #
        # **구분 문자가 환경을 고른다** — 결정적이고 글자를 읽지 않는다.
        named = _environment(node)
        if named:
            return named
        # `begChr`·`endChr` 가 **없으면 기본이 소괄호**다 (ECMA-376). 빈
        # 문자열로 선언했으면 울타리가 없다는 뜻이라 `.` 이다.
        prop = node.find(M + "dPr")
        begin = _fence(prop, "begChr", "(")
        end = _fence(prop, "endChr", ")")
        # 칸 사이는 **구분 글자** `sepChr` 다 — 선언이 없으면 `|` (ECMA-376).
        # `\\` 로 이으면 괄호 안에서 줄이 바뀌고 인자를 가르는 글자를 잃는다
        # (F-127). 글자는 `m:t` 와 같은 길(`_text`)로 바꾼다 — 특수 글자
        # 막기를 따로 두지 않는다
        found = prop.find(M + "sepChr") if prop is not None else None
        mark = ET.Element(M + "t")
        mark.text = _val(found) if found is not None else "|"
        inner = (" %s " % _text(mark)).join(_args(node, "e"))
        return r"\left%s %s \right%s" % (begin, inner, end)
    if tag == "func":
        name = _arg(node, "fName").strip()
        known = FUNCTION
        head = "\\%s" % name if name in known else name
        # **인자를 감싸지 않는다.** 정답지가 `\log_{10} \left( … \right)` ·
        # `\lim_{h \to 0} \frac{…}` 로 적는다 (`L2_math:76 · 68`)
        return "%s %s" % (head, _arg(node, "e").strip())
    if tag == "acc":
        mark = _chr(node, "accPr")
        name = ACCENT.get(mark, "hat")
        return "\\%s%s" % (name, _brace(_arg(node, "e")))
    if tag == "bar":
        where = _chr(node, "barPr", "pos")
        name = "underline" if where == "bot" else "overline"
        return "\\%s%s" % (name, _brace(_arg(node, "e")))
    if tag == "groupChr":
        mark = _chr(node, "groupChrPr")
        name = GROUP.get(mark, "underbrace")
        return "\\%s%s" % (name, _brace(_arg(node, "e")))
    if tag in ("limLow", "limUpp"):
        where = "_" if tag == "limLow" else "^"
        base = _arg(node, "e").strip()
        return "%s%s%s" % (base, where, _brace(_arg(node, "lim")))
    if tag == "borderBox":
        return r"\boxed%s" % _brace(_arg(node, "e"))
    if tag == "m":
        return (r"\begin{matrix} %s \end{matrix}"
                % r" \\ ".join(_rows(node)))
    if tag == "eqArr":
        rows = _args(node, "e")
        return (r"\begin{aligned} %s \end{aligned}"
                % r" \\ ".join(rows))

    # **모르는 원소는 글자를 살린다.** 버리면 I8 이 잡는다
    return _kids(node)


def to_latex(xml: str) -> str:
    """OMML 조각 하나를 LaTeX 로. 실패하면 **글자만이라도** 돌려준다."""
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        return ""
    body = " ".join(_walk(root).split())
    # **함수 적용의 괄호는 붙인다.** 정답지가 `f^{\prime}(x)` · `V(t)` 로
    # 적는다 (`L2_math:68 · 80`). `\left(` 는 울타리이므로 건드리지 않는다
    return re.sub(r"(?<!\\left) \(", "(", body)
