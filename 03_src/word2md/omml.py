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
}

# `m:nary` 의 `m:chr` → 연산자 명령. 기본은 적분이 아니라 합이다 (OOXML 기본값).
NARY = {
    "∑": r"\sum", "∏": r"\prod", "∐": r"\coprod",
    "∫": r"\int", "∬": r"\iint", "∭": r"\iiint", "∮": r"\oint",
    "⋃": r"\bigcup", "⋂": r"\bigcap",
}
NARY_DEFAULT = r"\sum"

# 형제를 공백으로 잇는 위치. 그 밖(첨자)은 붙인다.
_BODY = frozenset({"oMath", "oMathPara", "num", "den", "e", "lim"})


def _val(parent: Optional[ET.Element], tag: str) -> str:
    node = None if parent is None else parent.find(M + tag)
    return "" if node is None else (node.get(M + "val") or "")


def _text(node: ET.Element) -> str:
    """원소 안의 모든 `m:t` 를 이어 붙인다. 모르는 원소의 최후 수단."""
    return "".join(t.text or "" for t in node.iter(M + "t"))


def _symbol(text: str) -> str:
    """기호를 하나씩 바꾼다. 한 `m:t` 에 여러 글자가 올 수 있다."""
    return "".join(SYMBOLS.get(ch, ch) for ch in text)


def _run(node: ET.Element) -> str:
    """`m:r` 하나. `m:sty val="p"` 는 정체(upright)다.

    기울임이 수식의 기본이므로, 이것을 놓치면 `F_{max}` 가 되어 `m`·`a`·`x` 세
    변수의 곱으로 읽힌다.
    """
    text = _symbol("".join(t.text or "" for t in node.findall(M + "t")))
    if not text:
        return ""
    if _val(node.find(M + "rPr"), "sty") == "p":
        return r"\mathrm{%s}" % text
    return text


def _children(node: ET.Element, tight: bool) -> str:
    """자식들을 문맥에 맞게 잇는다."""
    parts = [p for p in (_render(child) for child in node) if p]
    return ("" if tight else " ").join(parts)


def _slot(parent: ET.Element, tag: str) -> str:
    """`num`·`den`·`sub` 같은 자리 하나. 없으면 빈 문자열."""
    node = parent.find(M + tag)
    if node is None:
        return ""
    return _children(node, tight=tag not in _BODY)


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
    if tag == "d":
        return "(%s)" % _slot(node, "e")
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
