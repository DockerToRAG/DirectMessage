# -*- coding: utf-8 -*-
r"""왕복 검사 — `G(E(IR₂)) = IR₂` 를 **갈래별로 세고 늘지 않게** 지킨다 (Q-90e).
그리고 **출력을 다시 읽은 절 트리 = IR₁ 절 트리** (D-132 · Q-92).

근거: D-122 · 회의록 §7-5(정준형) · §7-6(IR₂ 가 완전하면 MD 도 완전하다) ·
F-80(지금 출력의 비정준 꼴 장부) · F-83.

## 무엇을 보는가

ℓ 이 만든 IR₂ 를 E 로 찍고, 그 글자를 **작은 재파서 G** 로 되읽어 IR₂ 와
견준다. `src` 는 견주지 않는다. 지금 출력에는 정준형이 아닌 꼴이 있으므로
(F-80) 왕복이 그대로는 성립하지 않는다 — 그래서 **어긋남을 갈래로 나눠 세고**
갈래마다 기준 수를 아래 `BASE` 에 글자로 둔다.

    수가 기준보다 늘었다      빨간불
    갈래 밖 어긋남이 있다      빨간불
    수가 기준보다 줄었다      초록 — "줄었다 — 기준을 내려라" 를 찍는다

## G — 작은 재파서

`_blocks` · `_inlines` · `document_of` 와 그것이 부르는 함수다. **`emit` ·
`lower` 를 import 하지 않는다** — 같은 코드로 되읽으면 자명하게 초록이다. 쓰는
것은 표준 라이브러리(`re` · `html.entities` · `unicodedata`)뿐이고 돌려주는 것은
튜플 모양이다.

읽는 것은 **우리 정준형**과, 그 글자를 GFM 이 다르게 읽게 만드는 꼴이다.

    블록    머리글(YAML 두 열 · 목록 열 둘) · ATX 제목 · 문단 · 인용 · 목록(`-` `+` `*` ·
           `N.` `N)`) · GFM 표 · 쪽 표식 `[Page_n]` · 각주 정의 `[^n]:` ·
           수식 블록 `$$… \tag{n}$$`. 그리고 정준형이 쓰지 않는 블록 —
           가로줄 · 밑줄 제목 · 울타리 코드 · 들여 쓴 코드 · HTML 블록 ·
           링크 정의 — 을 알아본다 (알아보기만 하고 `Foreign` 으로 둔다)
    인라인  역슬래시 이스케이프 · 엔티티 · 코드 · 수식 `$…$` `$$…$$` ·
           자동 링크 · HTML 조각 · 링크 · 그림 · 각주 참조 · 강조 `*` `_` ·
           지운 줄 `~`
    규칙    CommonMark 의 블록 끊기 · 게으른 이음 · 목록 항목 폭 · 강조
           짝짓기(구분자 열 · 3의 규칙)를 따른다

**읽지 않는 것**: GFM 확장 자동 링크(`www.…` · 맨 URL — 글자가 그대로 남는다) ·
문단을 끊는 표 · 밑줄 제목 `===` 의 게으른 줄 · 탭 자리의 칸 계산(줄 머리 탭만
4칸으로 편다). 이 꼴의 어긋남은 이 검사가 보지 못한다.

## 견주는 단위

    블록            문서의 블록 하나. 목록은 **항목 하나씩** 따로 찍어 견준다
    이웃 블록 사이    블록마다 되읽은 것을 이은 열 ≠ 문서 전체를 되읽은 것
    머리글           YAML 두 열 · 머리말·꼬리말 목록 열 둘 (D-140)

블록 하나를 찍는 것은 E 다 (`emit._write` 에 블록 하나만 든 문서). 블록 글자를
빈 줄로 이은 것이 E 의 문서 출력과 **바이트로 같은지** 먼저 확인한다 — 다르면
이 검사의 전제가 무너진 것이므로 빨간불이다.

## 갈래 — 어긋난 단위에 **아래 순서로 처음 맞는 하나**를 붙인다

조건은 **IR₂ 쪽**(그리고 견주기의 결과)만 본다. 반드시 어긋나는 조건을 먼저
두고, 그럴 수 있는 조건을 뒤에 둔다. 한 단위가 여러 조건에 맞으면 앞의 것
하나로만 센다 — **뒤 갈래의 어긋남이 앞 갈래에 가려질 수 있다.** 목록을 항목
하나씩 견주는 것이 그 가림을 줄인다.

| 갈래 | 조건 (어긋난 단위에서) | 세는 것 | 출처 |
|---|---|---|---|
| 임시 노드 | `Unlowered*` 노드가 있다 | 단위 | F-80 (행 한 줄 임시 인라인) |
| 비-GFM 목록 표지 | 항목 표지가 `-` `+` `*` `N.` `N)` 이 아니다 | 항목 | F-80 · Q-94 |
| 제목 안 줄바꿈 | 제목 글자에 줄바꿈 | 단위 | F-80 |
| 줄바꿈 뒤 빈 줄 | 글자에 빈 줄 | 단위 | F-80 |
| 줄 머리 `##` | 줄 머리 글자가 `##`…`######` + 공백·끝 | 단위 | F-83 |
| 줄 머리 그 밖 표지 | 줄 머리 글자가 E 가 피하지 않는 블록 표지 (`#`·`-`·`N)` 만 있는 줄 · 공백 없는 `>` · 가로줄 · 울타리 · HTML) · 각주 정의 글자 머리의 표지 | 단위 | 카드 밖 |
| 줄바꿈 뒤 블록 표지 | 줄바꿈 뒤 줄이 블록을 여는 꼴 | 단위 | F-80 |
| 링크 주소 꼴 | 링크·그림 주소에 공백 · `<` `>` · 짝 없는 괄호 · 이스케이프 · 엔티티 | 단위 | 카드 밖 |
| 줄바꿈 둘레 공백 | 글자의 줄바꿈 앞뒤 · 양 끝에 공백 | 단위 | 카드 밖 |
| 항목 둘째 블록 | 항목의 둘째 블록이 목록이 아니다 — D-149 뒤로 정준 꼴은 왕복한다 | 단위 | F-80 · Q-94 |
| 강조 표지의 짝 | 블록 뼈대가 같고, 강조를 풀고 `*` `_` `~` 를 지우면 같다 | 단위 | F-80 (짝 없는 강조) |
| 항목 안 이음 줄 | 항목에 여러 줄로 찍히는 블록 — D-149 보강 뒤로 첫 블록의 표는 왕복한다 | 단위 | F-80 · Q-94 |
| 글자 표지 오독 | 블록 뼈대가 같고, 글자에 `<` `&` `\` `` ` `` `$` `[` | 단위 | 카드 밖 |
| 이웃 목록 합침 | 이웃한 같은 종류 목록 — 합쳐 보면 문서 전체를 되읽은 것과 같다 | 쌍 | 카드 밖 |
| 머리글 | YAML 이 다르게 읽는 값 (값 안의 줄바꿈 · 피하지 않은 `"` …) | 문서 | 카드 밖 |

"카드 밖" 은 F-80 의 장부에 없고 이 검사가 처음 센 갈래다.

## 인용 가드의 증인 (F-79 순서)

인용 줄은 **벗긴 뒤** 줄 머리를 피한다. 글자로만 된 인용 줄 `* * * *` 가
강조로 오인돼 걷히면 글자 둘이 사라진다. `.docx` 하나를 만들어 제품 전체로
돌리고 그 줄이 `> \* * * *` 로 나가는지, 그리고 그 문서가 왕복하는지 본다.

## 절 트리 — **출력을 다시 읽은 절 트리 = IR₁ 절 트리** (D-132 · Q-92)

지시문 4-2 의 검사다. `#` 개수가 1 + 절 깊이이므로(문서 제목만 `#`) 되읽은
제목의 나무가 IR₁ 의 문서 제목 · 절의 나무와 같아야 한다. 갈래와 규칙은
`outline_tally` 위의 주석에 있다. 상시 묶음은 갈래 수가 전부 0 이어야 한다.

## 합성 증인

갈래마다 IR₂ 하나를 손으로 만들어 같은 셈에 넣는다 — 정준 꼴은 어긋남이 0 ·
갈래 꼴은 **그 갈래 하나로** 세어짐 · 갈래 밖 꼴은 갈래 밖. 기댓값은 글자로
적는다. 증인의 수는 코퍼스 수에 섞지 않고 따로 찍는다.

E 의 정준형을 정한 결정(D-148 · D-149)은 **찍은 글자와 왕복을 함께** 본다 —
IR₂ 하나와 E 가 찍을 글자를 글자로 적는다. "항목 둘째 블록" · "항목 안 이음
줄" 갈래의 증인은 D-149 와 그 보강이 그 꼴(둘째 블록 · 첫 블록의 표)을
정준형으로 만들었으므로 이 쪽으로 옮겼다. 두 갈래는 E 가 옛 꼴로 돌아갈 때의
어긋남을 세는 자리로 남는다.

절 트리도 같다 — 손으로 만든 IR₁ 트리와 IR₂ 로 갈래마다 하나씩, 그리고
`.docx` 하나를 제품 전체로 돌려 제목 줄 · 머리글 · 접힘 기록 · 절 트리를
글자로 견주는 제품 증인 하나 (Title · 수준 건너뜀 · 글자 없는 제목 · 6 넘는
깊이).

머리말·꼬리말 → 머리글(D-140 · Q-97)도 제품 증인 하나다 — 머리말 둘 ·
꼬리말 하나를 가진 `.docx` 를 제품 전체로 돌려 머리글 줄 · 되읽은 머리글 ·
왕복을 글자로 견준다 (표 칸 · 글상자 · 같은 글자 · 쪽 번호 필드 · 인라인
`w:sdt` 안의 쪽 번호 · 코드 범위 · 공백 접기 · `"` 와 `\`).

    PYTHONPATH=03_src python3 04_check/reparse.py
    PYTHONPATH=03_src python3 04_check/reparse.py <경로...>   # 외부 코퍼스

경로를 주면 기준 수와 견주지 않고 갈래별 수만 찍는다 — 빨간불은 갈래 밖
어긋남과 전제가 무너진 경우뿐이다. 상시 묶음에서는 변환에 실패한 문서도
빨간불이다 (그 문서만큼 수가 줄어 초록으로 보이므로).

끝값: 위반이 없으면 0, 있으면 1.
"""

from __future__ import annotations

import atexit
import collections
import glob
import html.entities
import os
import re
import shutil
import sys
import tempfile
import unicodedata
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir2                                   # noqa: E402


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리(`w2m_*`)에 쓰면 검사 모음 두 벌을 함께 돌릴 때
    서로의 파일을 덮어 거짓 빨간불이 난다 (Q-59a C1)."""
    where = tempfile.mkdtemp(prefix="w2m_reparse_")
    atexit.register(shutil.rmtree, where, True)
    return where


# ── 기준 수 — 상시 묶음(`00_test/**`)의 값. **글자로 적는다** ──────────
#
# 갈래 이름 → 수. 표에 없는 갈래는 0 이다. 수를 내리는 것은 그 꼴을 없앤
# 과업이 한다 — 늘리지 않는다
BASE = {
    "강조 표지의 짝": 1,
}

# ══ G — 작은 재파서 ═════════════════════════════════════════════════════
#
# 이 절은 제품을 부르지 않는다. 블록은 (줄, 게으름) 열을 받는다 — 게으른
# 이음으로 붙은 줄은 문단을 잇기만 하고 표 · 밑줄 제목을 열지 않는다.

_ATX = re.compile(r"^ {0,3}(#{1,6})(?=[ \t]|$)(.*)$")
_ATX_CLOSE = re.compile(r"(?:^|[ \t]+)#+[ \t]*$")
_QUOTE = re.compile(r"^ {0,3}>")
_ITEM = re.compile(r"^( {0,3})([-+*]|(\d{1,9})([.)]))([ \t].*|)$")
_THEMATIC = re.compile(
    r"^ {0,3}(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,})$")
_SETEXT = re.compile(r"^ {0,3}(=+|-+)[ \t]*$")
_FENCE = re.compile(r"^ {0,3}(?:`{3,}(?!.*`)|~{3,})")
_FOOTDEF = re.compile(r"^ {0,3}\[\^([^\]\s]+)\]:(?:[ \t]+(.*)|$)")
_LINKDEF = re.compile(r"^ {0,3}\[(?!\^)(?:[^\]\\\n]|\\.)+\]:[ \t]*\S")
_PAGE = re.compile(r"^\[Page_(\d+)(?:-(\d+))?\]$")
_MATHBLOCK = re.compile(r"^\$\$(.*) \\tag\{([^{}]*)\}\$\$$")
_DELIM_CELL = re.compile(r"^:?-+:?$")

_TAG = r"[A-Za-z][A-Za-z0-9-]*"
_ATTR = (r"(?:\s+[a-zA-Z_:][a-zA-Z0-9:._-]*"
         r"(?:\s*=\s*(?:[^\"'=<>`\x00-\x20]+|'[^']*'|\"[^\"]*\"))?)")
_OPEN_TAG = r"<%s%s*\s*/?>" % (_TAG, _ATTR)
_CLOSE_TAG = r"</%s\s*>" % _TAG
_HTML_INLINE = re.compile(
    r"(?:%s|%s|<!-->|<!--->|<!--[\s\S]*?-->|<\?[\s\S]*?\?>"
    r"|<![A-Za-z]+[^>]*>|<!\[CDATA\[[\s\S]*?\]\]>)" % (_OPEN_TAG, _CLOSE_TAG))
_BLOCK_TAGS = (
    "address|article|aside|base|basefont|blockquote|body|caption|center|"
    "col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|"
    "figure|footer|form|frame|frameset|h1|h2|h3|h4|h5|h6|head|header|hr|"
    "html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|"
    "optgroup|option|p|param|search|section|summary|table|tbody|td|tfoot|"
    "th|thead|title|tr|track|ul")
# HTML 블록 일곱 갈래 (시작, 끝). 끝이 None 이면 빈 줄에서 끝난다.
# 마지막 갈래는 문단을 끊지 못한다
_HTML_BLOCK = (
    (re.compile(r"^ {0,3}<(?:script|pre|style|textarea)(?:\s|>|$)", re.I),
     re.compile(r"</(?:script|pre|style|textarea)>", re.I)),
    (re.compile(r"^ {0,3}<!--"), re.compile(r"-->")),
    (re.compile(r"^ {0,3}<\?"), re.compile(r"\?>")),
    (re.compile(r"^ {0,3}<![A-Za-z]"), re.compile(r">")),
    (re.compile(r"^ {0,3}<!\[CDATA\["), re.compile(r"\]\]>")),
    (re.compile(r"^ {0,3}</?(?:%s)(?:\s|/?>|$)" % _BLOCK_TAGS, re.I), None),
    (re.compile(r"^ {0,3}(?:%s|%s)\s*$" % (_OPEN_TAG, _CLOSE_TAG)), None),
)
_PARAGRAPH_LIKE = ("Paragraph", "PageMark", "MathBlock")


def _expand(text: str) -> str:
    """줄 머리의 탭을 공백으로 편다 (탭 자리 4)."""
    out, col, k = [], 0, 0
    while k < len(text) and text[k] in " \t":
        step = 4 - col % 4 if text[k] == "\t" else 1
        out.append(" " * step)
        col += step
        k += 1
    return "".join(out) + text[k:]


def _indent(text: str) -> int:
    return len(text) - len(text.lstrip(" "))


def _blank(text: str) -> bool:
    return not text.strip(" \t")


def _item(text: str):
    """목록 항목 머리면 (표지, 종류, 번호, 내용 칸, 내용), 아니면 None."""
    if _THEMATIC.match(text):
        return None
    found = _ITEM.match(text)
    if not found:
        return None
    pad, marker, number, delim, rest = found.groups()
    kind = delim if number else marker
    base = len(pad) + len(marker)
    if _blank(rest):
        return marker, kind, number, base + 1, ""
    spaces = len(rest) - len(rest.lstrip(" \t"))
    if spaces > 4:
        return marker, kind, number, base + 1, rest[1:]
    return marker, kind, number, base + spaces, rest[spaces:]


def _html(text: str):
    """HTML 블록 머리면 (갈래 번호, 끝 정규식), 아니면 None."""
    for index, (start, end) in enumerate(_HTML_BLOCK):
        if start.match(text):
            return index, end
    return None


def _starts(text: str, lazy: bool) -> bool:
    """그 줄이 열린 문단을 끊고 새 블록을 여는가.

    `lazy` 면 컨테이너 표지가 맞지 않은 줄이다 — 목록 항목은 번호와 빈
    항목을 가리지 않고 새 블록을 연다. 아니면 문단 안의 줄이다 — 빈 항목과
    1 이 아닌 번호는 문단을 끊지 못한다.
    """
    if _indent(text) >= 4:
        return False
    if (_FENCE.match(text) or _THEMATIC.match(text) or _ATX.match(text)
            or _QUOTE.match(text) or _FOOTDEF.match(text)):
        return True
    html_block = _html(text)
    if html_block is not None and html_block[0] < 6:
        return True
    item = _item(text)
    if item:
        if lazy:
            return True
        number, content = item[2], item[4]
        return bool(content.strip(" \t")) and (not number or int(number) == 1)
    return False


def _deepest(blocks):
    """마지막 블록을 안쪽으로 따라간 끝 블록."""
    if not blocks:
        return None
    last = blocks[-1]
    while True:
        if last[0] == "List" and last[1]:
            inner = last[1][-1]
            if inner[0] == "Item" and inner[2]:
                last = inner[2][-1]
                continue
            return inner
        if last[0] == "BlockQuote" and last[1]:
            last = last[1][-1]
            continue
        if last[0] == "FootnoteDef" and last[2]:
            last = last[2][-1]
            continue
        return last


def _open_paragraph(lines) -> bool:
    """그 줄들을 읽은 끝에 문단이 열려 있는가 — 게으른 이음의 조건."""
    if not lines or _blank(lines[-1][0]):
        return False
    last = _deepest(_blocks(lines))
    return last is not None and last[0] in _PARAGRAPH_LIKE


def _cells(text: str):
    """표의 한 줄을 칸 글자로. `\\|` 는 칸 경계가 아니고 `|` 로 읽는다."""
    body = text.strip(" \t")
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    out, cur, k = [], [], 0
    while k < len(body):
        if body[k] == "\\" and k + 1 < len(body) and body[k + 1] == "|":
            cur.append("|")
            k += 2
        elif body[k] == "|":
            out.append("".join(cur).strip(" \t"))
            cur = []
            k += 1
        else:
            cur.append(body[k])
            k += 1
    out.append("".join(cur).strip(" \t"))
    return out


def _align(cell: str) -> str:
    if cell.startswith(":") and cell.endswith(":"):
        return "center"
    if cell.startswith(":"):
        return "left"
    if cell.endswith(":"):
        return "right"
    return ""


def _blocks(lines, labels=frozenset()):
    """(줄, 게으름) 열 → 블록 모양 열. `labels` 는 문서의 각주 정의 이름."""
    out = []
    lines = [(_expand(text), lazy) for text, lazy in lines]
    i, n = 0, len(lines)
    while i < n:
        text, lazy = lines[i]
        if _blank(text):
            i += 1
            continue
        if _indent(text) >= 4:
            j = i + 1
            while j < n and (_blank(lines[j][0])
                             or _indent(lines[j][0]) >= 4):
                j += 1
            out.append(("Foreign", "들여 쓴 코드"))
            i = j
            continue
        if _FENCE.match(text):
            mark = re.escape(text.strip(" \t")[0])
            j = i + 1
            while j < n and not re.match(r"^ {0,3}%s{3,}[ \t]*$" % mark,
                                         lines[j][0]):
                j += 1
            out.append(("Foreign", "울타리 코드"))
            i = j + 1
            continue
        html_block = _html(text)
        if html_block is not None:
            end, j = html_block[1], i
            if end is None:
                while j < n and not _blank(lines[j][0]):
                    j += 1
            else:
                while j < n and not end.search(lines[j][0]):
                    j += 1
                j += 1
            out.append(("Foreign", "HTML 블록"))
            i = j
            continue
        if _THEMATIC.match(text):
            out.append(("Foreign", "가로줄"))
            i += 1
            continue
        atx = _ATX.match(text)
        if atx:
            raw = atx.group(2).strip(" \t")
            body = "" if re.fullmatch(r"#*", raw) else _ATX_CLOSE.sub(
                "", raw).strip(" \t")
            out.append(("Heading", len(atx.group(1)), _inlines(body, labels)))
            i += 1
            continue
        if _QUOTE.match(text):
            inner = []
            while i < n:
                here, here_lazy = lines[i]
                if _QUOTE.match(here):
                    rest = here[here.index(">") + 1:]
                    if rest[:1] in (" ", "\t"):
                        rest = rest[1:]
                    inner.append((rest, here_lazy))
                elif (not _blank(here) and _open_paragraph(inner)
                      and not _starts(here, True)):
                    inner.append((here, True))
                else:
                    break
                i += 1
            out.append(("BlockQuote", tuple(_blocks(inner, labels))))
            continue
        if _item(text):
            block, i = _list(lines, i, labels)
            out.append(block)
            continue
        foot = _FOOTDEF.match(text)
        if foot:
            inner = [(foot.group(2) or "", lazy)]
            i += 1
            while i < n:
                here, here_lazy = lines[i]
                if _blank(here):
                    j = i
                    while j < n and _blank(lines[j][0]):
                        j += 1
                    if j < n and _indent(lines[j][0]) >= 4:
                        inner.extend(("", False) for _ in range(i, j))
                        i = j
                        continue
                    break
                if _indent(here) >= 4:
                    inner.append((here[4:], here_lazy))
                elif _open_paragraph(inner) and not _starts(here, True):
                    inner.append((here, True))
                else:
                    break
                i += 1
            out.append(("FootnoteDef", foot.group(1),
                        tuple(_blocks(inner, labels))))
            continue
        if not lazy and "|" in text and i + 1 < n and not lines[i + 1][1]:
            delim = lines[i + 1][0]
            head = _cells(text)
            marks = _cells(delim) if "|" in delim else []
            if (marks and len(marks) == len(head)
                    and all(_DELIM_CELL.match(x) for x in marks)):
                rows = []
                j = i + 2
                while (j < n and not _blank(lines[j][0])
                       and not _starts(lines[j][0], True)):
                    cells = (_cells(lines[j][0]) + [""] * len(head))
                    rows.append(tuple(_inlines(x, labels)
                                      for x in cells[:len(head)]))
                    j += 1
                out.append(("Table", tuple(_align(x) for x in marks),
                            tuple(_inlines(x, labels) for x in head),
                            tuple(rows)))
                i = j
                continue
        # 문단 — 빈 줄이나 문단을 끊는 블록까지
        para = [text]
        i += 1
        level = 0
        while i < n:
            here, here_lazy = lines[i]
            if _blank(here):
                break
            if not here_lazy:
                setext = _SETEXT.match(here)
                if setext:
                    level = 1 if setext.group(1)[0] == "=" else 2
                    i += 1
                    break
                if _starts(here, False):
                    break
            para.append(here)
            i += 1
        if _LINKDEF.match(para[0]):
            out.append(("Foreign", "링크 정의"))
            continue
        raw = "\n".join(line.strip(" \t") for line in para).strip(" \t\n")
        page = _PAGE.match(raw) if len(para) == 1 else None
        math = _MATHBLOCK.match(raw) if len(para) == 1 else None
        if level:
            out.append(("Heading", level, _inlines(raw, labels)))
        elif page:
            out.append(("PageMark", int(page.group(1)),
                        int(page.group(2) or page.group(1))))
        elif math:
            out.append(("MathBlock", math.group(1), math.group(2)))
        else:
            out.append(("Paragraph", _inlines(raw, labels)))
    return out


def _list(lines, i, labels):
    """목록 하나 — 같은 종류 표지의 항목이 이어지는 동안. 표지는 GFM 의 뜻대로
    다시 적는다 (순서 목록은 첫 번호부터 하나씩)."""
    first = _item(lines[i][0])
    kind, start = first[1], int(first[2]) if first[2] else 0
    items = []
    n = len(lines)
    while i < n:
        found = _item(lines[i][0])
        if not found or found[1] != kind:
            break
        width = found[3]
        body = [(found[4], lines[i][1])]
        i += 1
        while i < n:
            here, here_lazy = lines[i]
            if _blank(here):
                j = i
                while j < n and _blank(lines[j][0]):
                    j += 1
                if (j < n and _indent(lines[j][0]) >= width
                        and (len(body) > 1 or not _blank(body[0][0]))):
                    body.extend(("", False) for _ in range(i, j))
                    i = j
                    continue
                break
            if _indent(here) >= width:
                body.append((here[width:], here_lazy))
            elif _open_paragraph(body) and not _starts(here, True):
                body.append((here, True))
            else:
                break
            i += 1
        shown = "%d%s" % (start + len(items), kind) if first[2] else kind
        items.append(("Item", shown, tuple(_blocks(body, labels))))
        j = i
        while j < n and _blank(lines[j][0]):
            j += 1
        if j == i:
            continue
        nxt = _item(lines[j][0]) if j < n else None
        if not nxt or nxt[1] != kind:
            break
        i = j
    return ("List", tuple(items)), i


# ── G — 인라인 ──────────────────────────────────────────────────────────

_PUNCT = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
_ENTITY = re.compile(
    r"&(?:#[xX]([0-9a-fA-F]{1,6})|#([0-9]{1,7})|([A-Za-z][A-Za-z0-9]{1,31}));")
_AUTOLINK = re.compile(r"<([A-Za-z][A-Za-z0-9.+-]{1,31}:[^<>\x00-\x20]*)>")
_EMAIL = re.compile(
    r"<([a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9]"
    r"(?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
    r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*)>")
_FOOTREF = re.compile(r"^\^([^\]\s]+)$")
_PLAIN_STOP = "\\`$<&*_~[]!"


def _space(ch: str) -> bool:
    return ch == "" or ch in " \t\n\r\f" or unicodedata.category(ch) == "Zs"


def _mark(ch: str) -> bool:
    """CommonMark 의 문장부호 — 유니코드 P · S."""
    return ch != "" and unicodedata.category(ch)[0] in "PS"


def _entity(found):
    hexa, dec, name = found.groups()
    if name is not None:
        return html.entities.html5.get(name + ";")
    code = int(hexa, 16) if hexa is not None else int(dec)
    if code == 0 or code > 0x10FFFF or 0xD800 <= code <= 0xDFFF:
        return "\ufffd"
    return chr(code)


def _unescape(text: str) -> str:
    out, k = [], 0
    while k < len(text):
        if text[k] == "\\" and k + 1 < len(text) and text[k + 1] in _PUNCT:
            out.append(text[k + 1])
            k += 2
            continue
        found = _ENTITY.match(text, k) if text[k] == "&" else None
        if found and _entity(found) is not None:
            out.append(_entity(found))
            k = found.end()
            continue
        out.append(text[k])
        k += 1
    return "".join(out)


class _Run:
    """되읽는 중인 글자 조각. 강조 구분자와 대괄호가 이것으로 남는다."""

    __slots__ = ("text",)

    def __init__(self, text: str):
        self.text = text


def _inlines(text: str, labels=frozenset()):
    """한 블록의 글자 → 인라인 모양 열."""
    seq = []
    delims = []
    brackets = []
    k, n = 0, len(text)
    while k < n:
        ch = text[k]
        if ch == "\\":
            if k + 1 < n and text[k + 1] in _PUNCT:
                seq.append(_Run(text[k + 1]))
                k += 2
            elif k + 1 < n and text[k + 1] == "\n":
                seq.append(("HardBreak",))
                k += 2
            else:
                seq.append(_Run("\\"))
                k += 1
        elif ch == "`":
            k = _code(text, k, seq)
        elif ch == "$":
            k = _math(text, k, seq)
        elif ch == "<":
            found = _AUTOLINK.match(text, k) or _EMAIL.match(text, k)
            raw = None if found else _HTML_INLINE.match(text, k)
            if found:
                seq.append(("Link", found.group(1),
                            (("Text", found.group(1)),)))
                k = found.end()
            elif raw:
                seq.append(("Raw", raw.group(0)))
                k = raw.end()
            else:
                seq.append(_Run("<"))
                k += 1
        elif ch == "&":
            found = _ENTITY.match(text, k)
            if found and _entity(found) is not None:
                seq.append(_Run(_entity(found)))
                k = found.end()
            else:
                seq.append(_Run("&"))
                k += 1
        elif ch in "*_~":
            k = _delimiter(text, k, seq, delims)
        elif ch == "[" or text.startswith("![", k):
            image = ch == "!"
            node = _Run(text[k:k + (2 if image else 1)])
            seq.append(node)
            k += 2 if image else 1
            brackets.append({"node": node, "image": image, "active": True,
                             "bottom": len(delims), "pos": k})
        elif ch == "]":
            k = _close(text, k, seq, delims, brackets, labels)
        else:
            end = k + 1
            while end < n and text[end] not in _PLAIN_STOP:
                end += 1
            seq.append(_Run(text[k:end]))
            k = end
    _emphasis(seq, delims, 0)
    return _finish(seq)


def _code(text, k, seq):
    run = len(text[k:]) - len(text[k:].lstrip("`"))
    look = k + run
    while True:
        look = text.find("`", look)
        if look < 0:
            seq.append(_Run("`" * run))
            return k + run
        length = len(text[look:]) - len(text[look:].lstrip("`"))
        if length == run:
            break
        look += length
    body = text[k + run:look].replace("\n", " ")
    if (len(body) > 1 and body[0] == " " and body[-1] == " "
            and body.strip(" ")):
        body = body[1:-1]
    seq.append(("Code", body))
    return look + run


def _math(text, k, seq):
    """수식 (우리 확장). `$` 바로 뒤와 닫는 `$` 바로 앞이 공백이 아니고, 닫는
    `$` 뒤가 숫자가 아니어야 한다."""
    n = len(text)
    if text.startswith("$$", k):
        close = text.find("$$", k + 2)
        if close > k + 2:
            seq.append(("Math", text[k + 2:close], True))
            return close + 2
        seq.append(_Run("$$"))
        return k + 2
    if k + 1 < n and not _space(text[k + 1]) and text[k + 1] != "$":
        close = k + 1
        while True:
            close = text.find("$", close + 1)
            if close < 0:
                break
            if (text[close - 1] != "\\" and not _space(text[close - 1])
                    and not (close + 1 < n and text[close + 1].isdigit())):
                seq.append(("Math", text[k + 1:close], False))
                return close + 1
    seq.append(_Run("$"))
    return k + 1


def _delimiter(text, k, seq, delims):
    """강조 구분자 열. 왼쪽·오른쪽 붙음으로 열고 닫을 수 있는지 정한다."""
    ch = text[k]
    run = len(text[k:]) - len(text[k:].lstrip(ch))
    before = text[k - 1] if k > 0 else ""
    after = text[k + run] if k + run < len(text) else ""
    left = not _space(after) and (not _mark(after) or _space(before)
                                  or _mark(before))
    right = not _space(before) and (not _mark(before) or _space(after)
                                    or _mark(after))
    if ch == "_":
        can_open = left and (not right or _mark(before))
        can_close = right and (not left or _mark(after))
    else:
        can_open, can_close = left, right
    node = _Run(ch * run)
    seq.append(node)
    if not (ch == "~" and run > 2):
        delims.append({"node": node, "ch": ch, "num": run, "orig": run,
                       "open": can_open, "close": can_close})
    return k + run


def _destination(text, k):
    """링크 주소 → (주소, 끝), 아니면 None."""
    n = len(text)
    if k < n and text[k] == "<":
        end = k + 1
        while end < n and text[end] not in "<>\n":
            end += 2 if text[end] == "\\" else 1
        if end < n and text[end] == ">":
            return _unescape(text[k + 1:end]), end + 1
        return None
    depth, end = 0, k
    while end < n:
        ch = text[end]
        if ch == "\\" and end + 1 < n and text[end + 1] in _PUNCT:
            end += 2
            continue
        if ch == "(":
            depth += 1
            if depth > 32:
                return None
        elif ch == ")":
            if depth == 0:
                break
            depth -= 1
        elif ord(ch) <= 0x20:
            break
        end += 1
    if depth or (end == k and (end >= n or text[end] != ")")):
        return None
    return _unescape(text[k:end]), end


def _close(text, k, seq, delims, brackets, labels):
    """`]` — 링크 · 그림 · 각주 참조를 닫거나 글자로 둔다."""
    if not brackets or not brackets[-1]["active"]:
        if brackets:
            brackets.pop()
        seq.append(_Run("]"))
        return k + 1
    opener = brackets[-1]
    made = None
    if k + 1 < len(text) and text[k + 1] == "(":
        j = k + 2
        while j < len(text) and text[j] in " \t\n":
            j += 1
        dest = _destination(text, j)
        if dest is not None:
            url, j = dest
            while j < len(text) and text[j] in " \t\n":
                j += 1
            if j < len(text) and text[j] == ")":
                made = ("link", url, j + 1)
    if made is None and not opener["image"]:
        foot = _FOOTREF.match(text[opener["pos"]:k])
        if foot and foot.group(1) in labels:
            made = ("foot", foot.group(1), k + 1)
    brackets.pop()
    if made is None:
        seq.append(_Run("]"))
        return k + 1
    _emphasis(seq, delims, opener["bottom"])
    index = next(i for i, x in enumerate(seq) if x is opener["node"])
    inside = _finish(seq[index + 1:])
    del seq[index:]
    if made[0] == "foot":
        seq.append(("FootnoteRef", made[1]))
    elif opener["image"]:
        seq.append(("Image", made[1], _plain(inside)))
    else:
        seq.append(("Link", made[1], inside))
        for one in brackets:
            if not one["image"]:
                one["active"] = False
    return made[2]


def _plain(nodes) -> str:
    """그림의 대체 글자 — 안쪽 노드의 글자만."""
    out = []
    for node in nodes:
        if node[0] in ("Text", "Code", "Math"):
            out.append(node[1])
        elif node[0] in ("Emph", "Strong", "Del"):
            out.append(_plain(node[1]))
        elif node[0] == "Link":
            out.append(_plain(node[2]))
        elif node[0] == "Image":
            out.append(node[2])
    return "".join(out)


def _emphasis(seq, delims, bottom):
    """CommonMark 의 강조 짝짓기 — `bottom` 위의 구분자만 다룬다.

    여는 쪽을 찾는 바닥은 **구분자 자체**를 쥔다 (색인이 아니다 — 사이의
    구분자가 지워지면 색인이 밀린다).
    """
    floor = {}
    index = bottom
    while index < len(delims):
        closer = delims[index]
        if not closer["close"]:
            index += 1
            continue
        key = (closer["ch"], closer["open"], closer["orig"] % 3)
        low = floor.get(key)
        found = None
        j = index - 1
        while j >= bottom and delims[j] is not low:
            opener = delims[j]
            odd = ((closer["open"] or opener["close"])
                   and closer["orig"] % 3 != 0
                   and (opener["orig"] + closer["orig"]) % 3 == 0)
            if opener["ch"] == closer["ch"] and opener["open"] and not odd:
                found = j
                break
            j -= 1
        if found is None:
            floor[key] = delims[index - 1] if index - 1 >= bottom else None
            if closer["open"]:
                index += 1
            else:
                del delims[index]
            continue
        opener = delims[found]
        if closer["ch"] == "~":
            # 지운 줄은 여는 쪽과 닫는 쪽의 길이가 같아야 한다
            if opener["num"] == closer["num"]:
                _wrap(seq, opener["node"], closer["node"], "Del")
                _drop(seq, opener["node"])
                _drop(seq, closer["node"])
            del delims[found:index + 1]
            index = found
            continue
        use = 2 if closer["num"] >= 2 and opener["num"] >= 2 else 1
        opener["num"] -= use
        closer["num"] -= use
        opener["node"].text = opener["node"].text[:-use]
        closer["node"].text = closer["node"].text[:-use]
        _wrap(seq, opener["node"], closer["node"],
              "Strong" if use == 2 else "Emph")
        del delims[found + 1:index]
        index = found + 1
        if not opener["num"]:
            _drop(seq, opener["node"])
            del delims[found]
            index -= 1
        if not closer["num"]:
            _drop(seq, closer["node"])
            del delims[index]
    del delims[bottom:]


def _wrap(seq, opener, closer, kind):
    start = next(i for i, x in enumerate(seq) if x is opener)
    end = next(i for i, x in enumerate(seq) if x is closer)
    seq[start + 1:end] = [(kind, _finish(seq[start + 1:end]))]


def _drop(seq, node):
    del seq[next(i for i, x in enumerate(seq) if x is node)]


def _finish(seq):
    """조각 열을 모양 열로 — 빈 글자를 버리고 이웃한 글자를 잇는다."""
    out = []
    for item in seq:
        node = ("Text", item.text) if isinstance(item, _Run) else item
        if node[0] == "Text":
            if not node[1]:
                continue
            if out and out[-1][0] == "Text":
                out[-1] = ("Text", out[-1][1] + node[1])
                continue
        out.append(node)
    return tuple(out)


# ── G — 문서 ────────────────────────────────────────────────────────────

_YAML_BAD = re.compile(r"^(?:[\[\]{},#&*!|>'\"%@`]|[-?:](?:\s|$))|:\s|\s#|:$")
# YAML 큰따옴표 값 — 안에는 맨 `"` · `\` 가 없고 피한 것은 `\"` · `\\` 뿐이다.
# 다른 이스케이프(`\n` · `\t` …)는 우리 정준형이 쓰지 않는다
_YAML_QUOTED = re.compile(r'^"((?:[^"\\]|\\["\\])*)"$')
# 머리글의 목록 열 (D-140). 값은 언제나 큰따옴표다
_FRONT_LISTS = ("page_header", "page_footer")


def _quoted(value: str):
    """큰따옴표 값 하나 → 글자. 우리 정준형이 아니면 None."""
    found = _YAML_QUOTED.match(value)
    if not found:
        return None
    return re.sub(r'\\(["\\])', r"\1", found.group(1))


def _scalar(value: str):
    """머리글 값 하나. YAML 이 우리 글자 그대로 읽지 않는 꼴이면 None."""
    if value.startswith('"'):
        return _quoted(value)
    if not value or value != value.strip() or _YAML_BAD.search(value):
        return None
    return value


def _front_of(lines):
    """머리글 줄(앞뒤 `---` 를 뺀 것) → 머리글 모양. 정준형이 아니면 None 칸.

    두 열은 `열: 값` 한 줄이고, 목록 열은 `열:` 한 줄 뒤에 `  - "값"` 줄이
    하나 이상 온다. 같은 열이 두 번 · 모르는 열 · 빈 목록 · 읽지 못하는 값은
    정준형이 아니다.
    """
    values, lists, ok, current = {}, {}, True, None
    for line in lines:
        if current is not None and line.startswith("  - "):
            got = _quoted(line[4:])
            ok = ok and got is not None
            lists[current].append(got)
            continue
        current = None
        if line.endswith(":") and line[:-1] in _FRONT_LISTS:
            ok = ok and line[:-1] not in lists
            current = line[:-1]
            lists[current] = []
            continue
        key, sep, value = line.partition(": ")
        got = _scalar(value)
        if (not sep or key not in ("source_file", "doc_title")
                or key in values or got is None):
            ok = False
        values[key] = got
    if not ok or "source_file" not in values or not all(lists.values()):
        return ("Front", None, None, None, None)
    return ("Front", values["source_file"], values.get("doc_title", ""),
            tuple(lists.get("page_header", ())),
            tuple(lists.get("page_footer", ())))


def labels_of(lines) -> frozenset:
    """문서의 각주 정의 이름 — 참조 `[^n]` 는 정의가 있을 때만 참조다."""
    return frozenset(found.group(1) for found in map(_FOOTDEF.match, lines)
                     if found)


def document_of(markdown: str):
    """G — Markdown 전체 → (머리글 모양, 블록 모양 열)."""
    lines = markdown.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    front, body = ("Front", None, None, None, None), lines
    if lines and lines[0] == "---" and "---" in lines[1:]:
        end = lines.index("---", 1)
        front = _front_of(lines[1:end])
        body = lines[end + 1:]
    return front, tuple(_blocks([(t, False) for t in body], labels_of(body)))


def blocks_of(text: str, labels=frozenset()):
    """G — 블록 몇 개의 글자 → 블록 모양 열."""
    if _blank(text.replace("\n", " ")):
        return ()
    return tuple(_blocks([(t, False) for t in text.split("\n")], labels))


# ══ IR₂ 의 모양 — 견주기 쪽 ═════════════════════════════════════════════
#
# G 가 돌려주는 모양과 같은 튜플로 IR₂ 를 옮긴다. `src` 는 옮기지 않는다.
# 이웃한 글자 노드는 하나로 잇는다 — 찍힌 글자가 같다.


def shape_inlines(items):
    out = []
    for node in items:
        if isinstance(node, ir2.Text):
            one = ("Text", node.text)
        elif isinstance(node, ir2.Emph):
            one = ("Emph", shape_inlines(node.inlines))
        elif isinstance(node, ir2.Strong):
            one = ("Strong", shape_inlines(node.inlines))
        elif isinstance(node, ir2.Code):
            one = ("Code", node.text)
        elif isinstance(node, ir2.Link):
            one = ("Link", node.url, shape_inlines(node.inlines))
        elif isinstance(node, ir2.Image):
            one = ("Image", node.url, node.alt)
        elif isinstance(node, ir2.FootnoteRef):
            one = ("FootnoteRef", node.label)
        elif isinstance(node, ir2.MathInline):
            one = ("Math", node.tex, node.display)
        elif isinstance(node, ir2.RawInline):
            one = ("Raw", node.html)
        elif isinstance(node, ir2.UnloweredInline):
            one = ("Unlowered", node.text)
        else:
            raise TypeError("모양이 없는 인라인 노드: %s" % type(node).__name__)
        if one[0] == "Text":
            if not one[1]:
                continue
            if out and out[-1][0] == "Text":
                out[-1] = ("Text", out[-1][1] + one[1])
                continue
        out.append(one)
    return tuple(out)


def shape_block(node):
    if isinstance(node, ir2.Paragraph):
        return ("Paragraph", shape_inlines(node.inlines))
    if isinstance(node, ir2.Heading):
        return ("Heading", node.level, shape_inlines(node.inlines))
    if isinstance(node, ir2.PageMark):
        return ("PageMark", node.first, node.last)
    if isinstance(node, ir2.MathBlock):
        return ("MathBlock", node.tex, node.tag)
    if isinstance(node, ir2.FootnoteDef):
        # 각주 글자는 문자열이다 — 글자 노드 하나인 문단으로 본다
        return ("FootnoteDef", node.label,
                (("Paragraph", (("Text", node.text),)),) if node.text else ())
    if isinstance(node, ir2.BlockQuote):
        return ("BlockQuote", tuple(shape_block(b) for b in node.blocks))
    if isinstance(node, ir2.List):
        return ("List", tuple(_shape_entry(x) for x in node.items))
    if isinstance(node, ir2.Table):
        return ("Table", tuple(node.align),
                tuple(shape_inlines(c.inlines) for c in node.head.cells),
                tuple(tuple(shape_inlines(c.inlines) for c in row.cells)
                      for row in node.rows))
    if isinstance(node, ir2.UnloweredGlue):
        return ("UnloweredGlue", tuple(shape_block(b) for b in node.blocks))
    raise TypeError("모양이 없는 블록 노드: %s" % type(node).__name__)


def _shape_entry(entry):
    if isinstance(entry, ir2.ListItem):
        return ("Item", entry.marker,
                tuple(shape_block(b) for b in entry.blocks))
    if isinstance(entry, ir2.UnloweredNest):
        return ("UnloweredNest", entry.width, shape_block(entry.inner))
    return shape_block(entry)


# ══ 갈래 — 어긋난 단위에 붙이는 조건 ════════════════════════════════════

_GFM_MARK = re.compile(r"^(?:[-+*]|\d{1,9}[.)])$")
_HEAD_HASH = re.compile(r"^#{2,6}(?:[ \t\n]|$)")
_HEAD_OTHER = re.compile(
    r"^(?:#(?:\n|$)|>|[-+*](?:\n|$)|\d{1,9}[.)](?:\n|$)|<[A-Za-z/!?]|```|~~~"
    r"|(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,})(?:\n|$))")
_FOOT_HEAD = re.compile(r"^(?:[-+*>]|#{1,6}|\d{1,9}[.)])(?:[ \t]|$)")
_AFTER_BREAK = re.compile(
    r"\n {0,3}(?:#{1,6}(?:[ \t\n]|$)|>|[-+*][ \t]+\S|\d{1,9}[.)][ \t]+\S"
    r"|[-+*](?:\n|$)|\d{1,9}[.)](?:\n|$)|```|~~~"
    r"|(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,}|=+[ \t]*)(?:\n|$))")
_BLANK_LINE = re.compile(r"\n[ \t]*(?:\n|$)")
_EDGE_SPACE = re.compile(r"[ \t]\n|\n[ \t]|^[ \t\n]|[ \t\n]$")
_MISREAD = re.compile(
    r"<[A-Za-z/!?]|&(?:#[0-9xX]|[A-Za-z])|\\[!-/:-@\[-`{-~]|`|\$|\[")
_UNLOWERED = ("Unlowered", "UnloweredNest", "UnloweredGlue")


def _text(seq) -> str:
    """인라인 열의 글자 — 강조 · 링크 안의 글자를 잇는다 (코드 · 수식 제외)."""
    out = []
    for node in seq:
        if node[0] in ("Text", "Unlowered"):
            out.append(node[1])
        elif node[0] in ("Emph", "Strong", "Del"):
            out.append(_text(node[1]))
        elif node[0] == "Link":
            out.append(_text(node[2]))
    return "".join(out)


def _spans(shape, acc=None):
    """(줄 머리인가, 자리, 인라인 열) 을 모은다."""
    acc = [] if acc is None else acc
    kind = shape[0]
    if kind == "Paragraph":
        acc.append((True, "문단", shape[1]))
    elif kind == "Heading":
        acc.append((False, "제목", shape[2]))
    elif kind == "Table":
        for cell in shape[2] + tuple(c for row in shape[3] for c in row):
            acc.append((False, "칸", cell))
    elif kind in ("BlockQuote", "List", "UnloweredGlue"):
        for one in shape[1]:
            _spans(one, acc)
    elif kind in ("Item", "FootnoteDef"):
        for one in shape[2]:
            _spans(one, acc)
    elif kind == "UnloweredNest":
        _spans(shape[2], acc)
    return acc


def _items(shape, acc=None):
    """목록 항목 모양을 깊이와 상관없이 모은다."""
    acc = [] if acc is None else acc
    kind = shape[0]
    if kind == "Item":
        acc.append(shape)
    if kind in ("Item", "FootnoteDef"):
        for one in shape[2]:
            _items(one, acc)
    elif kind in ("BlockQuote", "List", "UnloweredGlue"):
        for one in shape[1]:
            _items(one, acc)
    elif kind == "UnloweredNest":
        _items(shape[2], acc)
    return acc


def _has(shape, kinds) -> bool:
    if not isinstance(shape, tuple):
        return False
    if shape and shape[0] in kinds:
        return True
    return any(_has(x, kinds) for x in shape)


def _links(seq, acc=None):
    acc = [] if acc is None else acc
    for node in seq:
        if node[0] in ("Link", "Image"):
            acc.append(node[1])
        if node[0] in ("Emph", "Strong", "Del"):
            _links(node[1], acc)
        if node[0] == "Link":
            _links(node[2], acc)
    return acc


def _bad_url(url: str) -> bool:
    """인라인 링크 `(…)` 안에 그대로 두면 GFM 이 다르게 읽는 주소."""
    if (re.search(r"[\s<>]", url) or re.search(r"\\[!-/:-@\[-`{-~]", url)
            or re.search(r"&(?:#[0-9xX]|[A-Za-z][A-Za-z0-9]*;)", url)):
        return True
    depth = 0
    for ch in url:
        depth += {"(": 1, ")": -1}.get(ch, 0)
        if depth < 0:
            return True
    return depth != 0


def _skeleton(node):
    """인라인을 뺀 뼈대 — 인라인만 다른가를 가린다."""
    if isinstance(node, tuple) and node and isinstance(node[0], str):
        kind = node[0]
        if kind == "Paragraph":
            return ("Paragraph",)
        if kind == "Heading":
            return ("Heading", node[1])
        if kind == "Table":
            return ("Table", node[1], len(node[2]),
                    tuple(len(row) for row in node[3]))
        if kind == "FootnoteDef":
            return ("FootnoteDef", node[1], _skeleton(node[2]))
    if isinstance(node, tuple):
        return tuple(_skeleton(x) for x in node)
    return node


def _unemph(seq):
    """강조를 풀고 `*` `_` `~` 를 지운 인라인 열."""
    out = []
    for node in seq:
        if node[0] == "Text":
            out.append(("Text", re.sub(r"[*_~]", "", node[1])))
        elif node[0] in ("Emph", "Strong", "Del"):
            out.extend(_unemph(node[1]))
        elif node[0] == "Link":
            out.append(("Link", node[1], _unemph(node[2])))
        else:
            out.append(node)
    return _finish(out)


def _pairs(want, got):
    """뼈대가 같으면 어긋난 (IR₂, G) 인라인 열의 짝, 아니면 None."""
    if len(got) != 1 or _skeleton(got[0]) != _skeleton(want):
        return None
    mine, theirs = _spans(want), _spans(got[0])
    if len(mine) != len(theirs):
        return None
    return [(a[2], b[2]) for a, b in zip(mine, theirs) if a[2] != b[2]]


def _r_unlowered(want, got):
    return int(_has(want, _UNLOWERED))


def _r_marker(want, got):
    return sum(1 for one in _items(want) if not _GFM_MARK.match(one[1]))


def _r_heading_break(want, got):
    return int(any(where == "제목" and "\n" in _text(seq)
                   for _, where, seq in _spans(want)))


def _r_blank(want, got):
    return int(any(_BLANK_LINE.search(_text(seq))
                   for _, _, seq in _spans(want)))


def _head(seq) -> str:
    return seq[0][1] if seq and seq[0][0] == "Text" else ""


def _r_head_hash(want, got):
    return int(any(head and where == "문단" and _HEAD_HASH.match(_head(seq))
                   for head, where, seq in _spans(want)))


def _r_head_other(want, got):
    if any(head and where == "문단" and _HEAD_OTHER.match(_head(seq))
           for head, where, seq in _spans(want)):
        return 1
    return int(want[0] == "FootnoteDef" and bool(want[2])
               and bool(_FOOT_HEAD.match(_text(want[2][0][1]))))


def _r_after_break(want, got):
    return int(any(_AFTER_BREAK.search(_text(seq))
                   for _, _, seq in _spans(want)))


def _r_url(want, got):
    return int(any(_bad_url(url) for _, _, seq in _spans(want)
                   for url in _links(seq)))


def _r_edge_space(want, got):
    return int(any(_EDGE_SPACE.search(_text(seq))
                   for _, _, seq in _spans(want)))


def _r_second_block(want, got):
    return int(any(block[0] != "List" for one in _items(want)
                   for block in one[2][1:]))


def _r_emphasis(want, got):
    pairs = _pairs(want, got)
    return int(bool(pairs) and all(_unemph(a) == _unemph(b)
                                   for a, b in pairs))


def _r_item_lines(want, got):
    return int(any(block[0] != "List"
                   and (block[0] != "Paragraph" or "\n" in _text(block[1]))
                   for one in _items(want) for block in one[2]))


def _r_misread(want, got):
    pairs = _pairs(want, got)
    return int(bool(pairs) and any(_MISREAD.search(_text(a))
                                   for a, _ in pairs))


# 블록 단위의 갈래 — **이 순서로** 처음 맞는 것 하나
RULES = (
    ("임시 노드", _r_unlowered),
    ("비-GFM 목록 표지", _r_marker),
    ("제목 안 줄바꿈", _r_heading_break),
    ("줄바꿈 뒤 빈 줄", _r_blank),
    ("줄 머리 ##", _r_head_hash),
    ("줄 머리 그 밖 표지", _r_head_other),
    ("줄바꿈 뒤 블록 표지", _r_after_break),
    ("링크 주소 꼴", _r_url),
    ("줄바꿈 둘레 공백", _r_edge_space),
    ("항목 둘째 블록", _r_second_block),
    ("강조 표지의 짝", _r_emphasis),
    ("항목 안 이음 줄", _r_item_lines),
    ("글자 표지 오독", _r_misread),
)
NEIGHBOR = "이웃 목록 합침"
FRONT = "머리글"
OUTSIDE = "갈래 밖"
NAMES = tuple(name for name, _ in RULES) + (NEIGHBOR, FRONT)


def classify(want, got):
    """어긋난 단위 하나 → (갈래, 수). 맞는 갈래가 없으면 (갈래 밖, 1)."""
    for name, rule in RULES:
        count = rule(want, got)
        if count:
            return name, count
    return OUTSIDE, 1


def _kind(item) -> str:
    """목록 종류 — 글머리표면 그 글자, 순서 목록이면 구분자."""
    marker = item[1]
    return marker[-1] if marker[:-1].isdigit() else marker


def _merged(blocks):
    """이웃한 같은 종류 목록을 합친다 — GFM 이 빈 줄 너머로 그렇게 읽는다.
    순서 목록은 앞 목록의 첫 번호부터 다시 센다. (합친 열, 합친 쌍 수)."""
    out, pairs = [], 0
    for block in blocks:
        prev = out[-1] if out else None
        if (block[0] == "List" and prev is not None and prev[0] == "List"
                and block[1] and prev[1] and block[1][0][0] == "Item"
                and prev[1][0][0] == "Item"
                and _kind(block[1][0]) == _kind(prev[1][0])):
            items = prev[1] + block[1]
            if prev[1][0][1][:-1].isdigit():
                start = int(prev[1][0][1][:-1])
                items = tuple(("Item", "%d%s" % (start + k, one[1][-1]),
                               one[2]) for k, one in enumerate(items))
            out[-1] = ("List", items)
            pairs += 1
        else:
            out.append(block)
    return tuple(out), pairs


class Tally:
    """갈래별 수와 그 분모. 갈래 밖은 자리를 함께 든다."""

    def __init__(self):
        self.count = collections.Counter()
        self.units = 0
        self.bad = 0
        self.docs = 0
        self.outside = []
        self.broken = []

    def add(self, other: "Tally"):
        self.count.update(other.count)
        self.units += other.units
        self.bad += other.bad
        self.docs += other.docs
        self.outside.extend(other.outside)
        self.broken.extend(other.broken)


def tally(document: ir2.Document, markdown: str, name: str) -> Tally:
    """문서 하나를 견준다. `markdown` 은 E 가 그 문서를 찍은 글자다."""
    out = Tally()
    out.docs = 1
    head = printed(document.front, None)
    texts = [printed(document.front, block) for block in document.blocks]
    shown = [text for text in texts if text.strip()]
    if markdown != head + ("\n\n" + "\n\n".join(shown) if shown else "") + "\n":
        out.broken.append("%s — 블록 글자를 이은 것이 E 의 문서 출력과 다르다"
                          % name)
        return out
    front, whole = document_of(markdown)
    labels = labels_of(markdown.split("\n"))
    parts = []
    for block, text in zip(document.blocks, texts):
        got = blocks_of(text, labels)
        parts.extend(got)
        units = ([ir2.List(items=(entry,)) for entry in block.items]
                 if isinstance(block, ir2.List) else [block])
        out.units += len(units)
        if got == (shape_block(block),):
            continue
        missed = 0
        for unit in units:
            want = shape_block(unit)
            mine = (got if unit is block
                    else blocks_of(printed(document.front, unit), labels))
            if mine == (want,):
                continue
            missed += 1
            kind, count = classify(want, mine)
            out.count[kind] += count
            if kind == OUTSIDE:
                out.outside.append((name, block.src,
                                    printed(document.front, unit)[:120]))
        if not missed:
            # 항목은 따로 왕복하는데 목록 전체가 어긋난다 — 갈래가 없다
            out.count[OUTSIDE] += 1
            out.outside.append((name, block.src, "항목 사이: " + text[:100]))
        out.bad += max(missed, 1)
    if tuple(parts) != whole:
        joined, pairs = _merged(tuple(parts))
        if joined == whole and pairs:
            out.count[NEIGHBOR] += pairs
        else:
            out.count[OUTSIDE] += 1
            out.outside.append((name, "", "블록 사이"))
    want_front = ("Front", document.front.source_file, document.front.doc_title,
                  document.front.page_header, document.front.page_footer)
    if front != want_front:
        out.count[FRONT] += 1
    return out


# ══ 절 트리 — **출력을 다시 읽은 절 트리 = IR₁ 절 트리** (D-132 · Q-92) ══
#
# 지시문 4-2 의 검사다. 하강이 판단 없이 깊이를 옮기므로(`#` 개수 = 1 + 절
# 깊이) 출력을 되읽으면 IR₁ 의 절 트리가 나와야 한다.
#
#     IR₁    문서 제목(`title` 잎)과 절(`section` 묶음). 절의 깊이는 그 절을
#            담은 절의 수 + 1, 부모는 가장 가까이 담은 절이다 (`outline_of`)
#     출력   G 로 되읽은 블록 열의 맨 위 제목. `#` 하나는 문서 제목이고 `#`
#            k 개(k ≥ 2)는 깊이 k − 1 의 절이다. 부모는 앞의 제목 가운데
#            `#` 이 2 개 이상이면서 더 적은 가장 가까운 것이다
#
# 두 쪽의 제목은 IR₂ 맨 위 제목의 `src` 로 짝짓는다 — 차례가 같다. **수준과
# 부모는 되읽은 글자에서** 읽는다.
#
# 견주는 것은 **제목의 나무**(제목 · 수준 · 부모)다. 블록이 어느 절에 드는지는
# 견주지 않는다. 표 칸 안에는 절이 없다 — 표로 남는 표의 칸 안 제목은 절을
# 열지 않는 잎이고(D-129), 풀리는 표(D-145)와 꺼낸 가장자리 행(D-146)의 제목은
# 본문 절이다. 그 문법은 `invariants` 의 I6(문서 문법)이 본다.
#
# 갈래 — 어긋난 제목(또는 절) 하나에 하나를 센다
#
#     수준              `#` 개수 ≠ 1 + 깊이 (문서 제목은 1 · 6 을 넘으면 6 — D-124)
#     부모              되읽은 부모 ≠ IR₁ 부모. 6 을 넘어 접힌 절은 보지 않는다
#     절 아닌 제목       출력의 제목이 IR₁ 의 문서 제목도 절 머리도 아니다
#     내보내지 않은 절   본문 흐름의 절(글자 있음)이나 문서 제목이 출력에 없다
#     글자 없는 제목의 절 IR₁ 에서 글자 없는 제목이 절을 열었다 (D-132)
#     문서 제목 둘       IR₁ 에 문서 제목이 둘 이상이다 (D-133)
#     짝 없음           되읽은 맨 위 제목의 수 ≠ IR₂ 맨 위 제목의 수 (문서 하나)
#     접힘 기록         접힌 절의 기록(`folded`) ≠ (경로, 1 + 깊이) 의 열

OUTLINE = ("수준", "부모", "절 아닌 제목", "내보내지 않은 절",
           "글자 없는 제목의 절", "문서 제목 둘", "짝 없음", "접힘 기록")


def outline_tally(entries, document: ir2.Document, markdown: str,
                  folded=()) -> collections.Counter:
    """절 트리를 견준다. `entries` 는 `outline_of` 의 열이다.

    한 줄 = (경로, 종류 `title`|`section`, 깊이, 부모 경로, 본문 흐름, 글자 있음).
    """
    count = collections.Counter()
    where = {entry[0]: entry for entry in entries}
    if sum(1 for entry in entries if entry[1] == "title") > 1:
        count["문서 제목 둘"] += 1
    for entry in entries:
        if entry[1] == "section" and not entry[5]:
            count["글자 없는 제목의 절"] += 1
    _, blocks = document_of(markdown)
    seen = [block[1] for block in blocks if block[0] == "Heading"]
    srcs = [block.src for block in document.blocks
            if isinstance(block, ir2.Heading)]
    if len(seen) != len(srcs):
        count["짝 없음"] += 1
        return count
    folds = []
    for index, (level, src) in enumerate(zip(seen, srcs)):
        entry = where.get(src)
        if entry is None:
            count["절 아닌 제목"] += 1
            continue
        raw = 1 if entry[1] == "title" else 1 + entry[2]
        if level != min(6, raw):
            count["수준"] += 1
        if raw > 6:
            folds.append((src, raw))
            continue
        if entry[1] != "section":
            continue
        parent = ""
        for back in range(index - 1, -1, -1):
            if 2 <= seen[back] < level:
                parent = srcs[back]
                break
        if parent != entry[3]:
            count["부모"] += 1
    shown = set(srcs)
    for entry in entries:
        if entry[5] and (entry[1] == "title" or entry[4]) \
                and entry[0] not in shown:
            count["내보내지 않은 절"] += 1
    if tuple(folds) != tuple(folded):
        count["접힘 기록"] += 1
    return count


# ══ 구동부 — 제품을 부르는 곳은 여기뿐이다 ═════════════════════════════════


def outline_of(root):
    """IR₁ 쪽 — 문서 제목과 절을 문서 순서로 (`outline_tally` 의 `entries`).

    깊이는 **절만** 센다 — 표 · 행 · 그림 묶음은 세지 않는다. 그런 묶음 안에는
    절이 없다(문서 문법 · `invariants` I6 · D-129 · D-145) — 문법이 깨져 그런
    절이 생기면 본문 흐름이 아닌 것(`flow` 거짓)으로 적는다. 파트는 내보내지
    않으므로 보지 않는다.
    """
    from word2md.ir1 import tree
    out = []

    def walk(group, depth, parent, flow):
        for member in group.members:
            if not isinstance(member, tree.Group):
                if member.tag == "title":
                    out.append((member.path, "title", 0, "", flow,
                                bool(member.text.strip())))
                continue
            if member.kind == "part":
                continue
            if member.kind == "section":
                head = member.members[0]
                out.append((member.head, "section", depth + 1, parent, flow,
                            bool(head.text.strip())))
                walk(member, depth + 1, member.head, flow)
            else:
                walk(member, depth, parent, False)

    walk(root, 0, "", True)
    return tuple(out)


def printed(front: ir2.Front, block) -> str:
    """E 가 블록 하나를 찍은 글자. `block` 이 None 이면 머리글만 (끝 줄바꿈 뺌)."""
    from word2md import emit
    head = emit._write(ir2.Document(front=front, blocks=()))[:-1]
    if block is None:
        return head
    whole = emit._write(ir2.Document(front=front, blocks=(block,)))
    if whole == head + "\n":
        return ""
    return whole[len(head) + 2:-1]


def written(document: ir2.Document) -> str:
    """E 가 문서 하나를 찍은 글자."""
    from word2md import emit
    return emit._write(document)


def render(path: str):
    """문서 하나 → (IR₂, E(IR₂), IR₁ 트리, 접힘 기록).

    CLI 의 변환을 그대로 부르고 ℓ 이 받은 것(IR₁ 트리 · ℓ 의 상태)과 낸 것
    (IR₂)을 받아 둔다. 접힘 기록은 ℓ 이 걷고 난 뒤의 상태다.
    """
    from word2md import lower
    from word2md.__main__ import convert
    seen = []
    plain = lower.lower

    def keep(*args, **kwargs):
        made = plain(*args, **kwargs)
        seen.append((made, args[1].tree, args[2]))
        return made

    lower.lower = keep
    try:
        markdown, _ = convert(path)
    finally:
        lower.lower = plain
    made, root, pen = seen[-1]
    return made, markdown, root, tuple(pen.folded)


# ══ 합성 증인 ══════════════════════════════════════════════════════════
#
# IR₂ 를 손으로 만들어 같은 셈(`tally`)에 넣는다. 기댓값은 글자로 적는다.

_T, _P = ir2.Text, ir2.Paragraph


def _doc(*blocks, title=""):
    return ir2.Document(front=ir2.Front(source_file="witness.docx",
                                        doc_title=title),
                        blocks=tuple(blocks))


def _entry(marker, *blocks):
    return ir2.ListItem(marker=marker, blocks=tuple(blocks))


CANON = _doc(
    ir2.Heading(level=2, inlines=(_T(text="제목"),)),
    _P(inlines=(_T(text="1. 줄 머리 표지는 피한다"),)),
    _P(inlines=(_T(text="보통 "), ir2.Strong(inlines=(_T(text="굵게"),)),
               _T(text=" · "), ir2.Emph(inlines=(_T(text="기울임"),)),
               _T(text=" · "), ir2.Code(text="코드"), _T(text=" · "),
               ir2.Link(url="https://example.com/a",
                        inlines=(_T(text="링크"),)),
               _T(text=" · 5 * 3 · "), ir2.MathInline(tex="a+b"),
               _T(text=" 수식"))),
    ir2.List(items=(_entry("-", _P(inlines=(_T(text="가"),))),
                    _entry("-", _P(inlines=(_T(text="나"),)),
                          ir2.List(items=(_entry("1.", _P(
                              inlines=(_T(text="다"),))),))))),
    ir2.BlockQuote(blocks=(_P(inlines=(_T(text="인용"),)),)),
    ir2.Table(align=("", "center"),
              head=ir2.Row(cells=(ir2.Cell(inlines=(_T(text="a"),)),
                                  ir2.Cell(inlines=(_T(text="b|c"),)))),
              rows=(ir2.Row(cells=(
                  ir2.Cell(inlines=(_T(text="1"),)),
                  ir2.Cell(inlines=(_T(text="x"), ir2.RawInline(html="<br>"),
                                    _T(text="y"))))),)),
    ir2.PageMark(first=3, last=4),
    ir2.MathBlock(tex="x = 1", tag="1"),
    _P(inlines=(_T(text="각주 "), ir2.FootnoteRef(label="1"))),
    _P(inlines=(ir2.Image(url="media/img001.png", alt="그림"),)),
    ir2.FootnoteDef(label="1", text="각주 글"))

# (이름, IR₂, 기대하는 갈래별 수)
WITNESSES = (
    ("정준 꼴", CANON, {}),
    ("임시 노드", _doc(_P(inlines=(ir2.UnloweredInline(text="x"),))),
     {"임시 노드": 1}),
    ("비-GFM 목록 표지",
     _doc(ir2.List(items=(_entry("가.", _P(inlines=(_T(text="항목"),))),))),
     {"비-GFM 목록 표지": 1}),
    ("제목 안 줄바꿈",
     _doc(ir2.Heading(level=2, inlines=(_T(text="위\n아래"),))),
     {"제목 안 줄바꿈": 1}),
    ("줄바꿈 뒤 빈 줄", _doc(_P(inlines=(_T(text="위\n\n아래"),))),
     {"줄바꿈 뒤 빈 줄": 1}),
    ("줄 머리 ##", _doc(_P(inlines=(_T(text="## 제목 아님"),))),
     {"줄 머리 ##": 1}),
    ("줄 머리 그 밖 표지", _doc(_P(inlines=(_T(text="1)"),))),
     {"줄 머리 그 밖 표지": 1}),
    ("줄바꿈 뒤 블록 표지", _doc(_P(inlines=(_T(text="위\n- 아래"),))),
     {"줄바꿈 뒤 블록 표지": 1}),
    ("링크 주소 꼴",
     _doc(_P(inlines=(ir2.Link(url="#a)b", inlines=(_T(text="링크"),)),))),
     {"링크 주소 꼴": 1}),
    ("줄바꿈 둘레 공백", _doc(_P(inlines=(_T(text="위 \n아래"),))),
     {"줄바꿈 둘레 공백": 1}),
    ("강조 표지의 짝",
     _doc(_P(inlines=(_T(text="a"), ir2.Emph(inlines=(_T(text="."),)),
                     _T(text="b")))),
     {"강조 표지의 짝": 1}),
    ("글자 표지 오독", _doc(_P(inlines=(_T(text="a <b> c"),))),
     {"글자 표지 오독": 1}),
    ("이웃 목록 합침",
     _doc(ir2.List(items=(_entry("-", _P(inlines=(_T(text="가"),))),)),
          ir2.List(items=(_entry("-", _P(inlines=(_T(text="나"),))),))),
     {"이웃 목록 합침": 1}),
    # 줄 머리 YAML 표지로 시작하는 값은 큰따옴표로 감싼다 (Q-97 — 전에는 이
    # 꼴이 이 갈래의 증인이었다). 목록 값은 언제나 감싸고 안의 `"` · `\` 를
    # 피한다 (D-140)
    ("머리글 · 줄 머리 표지", _doc(_P(inlines=(_T(text="본문"),)),
                             title="[제목]"), {}),
    ("머리글 · 목록",
     ir2.Document(front=ir2.Front(source_file="witness.docx",
                                  page_header=('a "b"', "c\\d"),
                                  page_footer=("[e]",)),
                  blocks=(_P(inlines=(_T(text="본문"),)),)), {}),
    # E 는 값 안의 줄바꿈을 피하지 않는다 — 머리글이 줄로 갈라진다
    ("머리글", _doc(_P(inlines=(_T(text="본문"),)), title="위\n아래"),
     {"머리글": 1}),
    ("갈래 밖", _doc(_P(inlines=(ir2.Code(text="a`b"),))), {OUTSIDE: 1}),
)

# D-148 — 항목 안에서 문단 바로 뒤의 하위 목록이 순서 목록이고 첫 번호가 1 이
# 아니면 E 가 그 앞에 빈 줄 하나를 둔다. CommonMark 에서 1 이 아닌 번호로
# 시작하는 목록은 문단을 끊지 못해, 빈 줄이 없으면 앞 문단의 이어짐으로
# 읽힌다. `1.` 로 시작하면 빈 줄을 두지 않는다. 찍은 글자와 G 의 되읽기를
# 함께 본다.
def _late(start: int):
    return _doc(ir2.List(items=(
        _entry("-", _P(inlines=(_T(text="x"),)), ir2.List(items=(
            _entry("%d." % start, _P(inlines=(_T(text="y"),))),
            _entry("%d." % (start + 1), _P(inlines=(_T(text="z"),)))))),
        _entry("-", _P(inlines=(_T(text="w"),))))))


# (이름, IR₂, E 가 찍을 글자)
LATE = (
    ("D-148 (가) 3 으로 시작", _late(3), "- x\n\n  3. y\n  4. z\n- w"),
    ("D-148 (나) 1 로 시작", _late(1), "- x\n  1. y\n  2. z\n- w"),
)

# D-149 — 항목의 둘째 블록부터(하위 목록 제외) E 가 앞에 빈 줄 하나를 두고
# 그 블록의 모든 줄을 표지 폭만큼 들여 쓴다. 빈 줄이 없으면 둘째 문단이 첫
# 문단의 이어짐으로 읽혀 한 문단이 되고, 표는 둘째 줄부터 항목 밖으로
# 떨어진다. 첫 블록과 하위 목록은 지금 꼴이다 — 첫 블록이 문단이면 이음
# 줄은 CommonMark 가 같은 문단의 이어짐으로 읽으므로 들여 쓰지 않는다 (라).
# **첫 블록이 문단도 목록도 아니면(표 등) 둘째 줄부터 들여 쓴다** (마 · D-149
# 보강) — 표의 둘째 줄은 이어짐으로 읽히지 않는다. 찍은 글자와 G 의 되읽기를
# 함께 본다.
_TABLE = ir2.Table(align=("",),
                   head=ir2.Row(cells=(ir2.Cell(inlines=(_T(text="a"),)),)),
                   rows=(ir2.Row(cells=(ir2.Cell(inlines=(_T(text="1"),)),)),))
SECOND = (
    ("D-149 (가) 문단 둘",
     _doc(ir2.List(items=(_entry("-", _P(inlines=(_T(text="첫"),)),
                                _P(inlines=(_T(text="둘"),))),))),
     "- 첫\n\n  둘"),
    ("D-149 (나) 둘째 블록이 표",
     _doc(ir2.List(items=(_entry("-", _P(inlines=(_T(text="첫"),)),
                                _TABLE),))),
     "- 첫\n\n  | a |\n  | --- |\n  | 1 |"),
    ("D-149 (다) 순서 표지 · 하위 목록 뒤 문단",
     _doc(ir2.List(items=(_entry(
         "1.", _P(inlines=(_T(text="x"),)),
         ir2.List(items=(_entry("-", _P(inlines=(_T(text="y"),))),)),
         _P(inlines=(_T(text="z"),))),))),
     "1. x\n   - y\n\n   z"),
    ("D-149 (라) 첫 블록의 이음 줄은 들여 쓰지 않는다",
     _doc(ir2.List(items=(_entry("-", _P(inlines=(_T(text="위\n아래"),))),))),
     "- 위\n아래"),
    ("D-149 (마) 첫 블록이 표 — 둘째 줄부터 들여쓰기 (보강)",
     _doc(ir2.List(items=(_entry("-", _TABLE),))),
     "- | a |\n  | --- |\n  | 1 |"),
)

# 인용 가드 (F-79 순서). 넣는 글자와 기댓값을 **따로 글자로 적는다**
GUARD_HEAD = "머리 문단이다. 이 문서는 별표와 공백으로만 된 인용 줄을 담는다."
GUARD_LINE = "* * * *"
GUARD_OUT = ("머리 문단이다. 이 문서는 별표와 공백으로만 된 인용 줄을 담는다.",
             "> \\* * * *")
_PACKAGE = (
    ("[Content_Types].xml",
     '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns='
     '"http://schemas.openxmlformats.org/package/2006/content-types">'
     '<Default Extension="xml" ContentType="application/xml"/><Override '
     'PartName="/word/document.xml" ContentType="application/vnd.'
     'openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
     '</Types>'),
    ("_rels/.rels",
     '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships '
     'xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
     '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
     'officeDocument/2006/relationships/officeDocument" Target="word/'
     'document.xml"/></Relationships>'),
)


def _guard_docx() -> str:
    """머리 문단 하나와 **들여 쓴**(인용이 되는) 문단 하나. 저장소 밖에 쓴다."""
    body = ('<w:p><w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>'
            '<w:p><w:pPr><w:ind w:left="800"/></w:pPr><w:r>'
            '<w:t xml:space="preserve">%s</w:t></w:r></w:p>'
            % (GUARD_HEAD, GUARD_LINE))
    where = _scratch()
    path = os.path.join(where, "guard.docx")
    with zipfile.ZipFile(path, "w") as handle:
        for name, data in _PACKAGE:
            handle.writestr(name, data)
        handle.writestr(
            "word/document.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/'
            'wordprocessingml/2006/main"><w:body>%s</w:body></w:document>'
            % body)
    return path


# 절 트리 — 제품 증인 (D-128 · D-132 · D-124 · D-133). 넣는 문단과 기댓값을
# **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     (스타일, 글자)                `#` 개수 = 1 + 절 깊이 · 문서 제목은 `#`
#     Title     문서 제목           → `#`
#     heading 1 가                  → `##`   깊이 1
#     (본문)    가 본문
#     heading 3 나                  → `###`  깊이 2 — 수준을 건너뛰어도 깊이다
#     heading 1 (글자 없음)          → 줄 없음 · **절을 열지 않는다** — 닫지도
#                                      않으므로 다음 `다` 는 `가` 아래에 남는다
#     heading 2 다                  → `###`  깊이 2
#     heading 1 라 … heading 6 자   → `##` … `######` · 깊이 6 의 `자` 는 6 으로
#                                      접히고 접힘 기록에 (경로, 7) 로 남는다
OUTLINE_IN = (("Title", "문서 제목"), ("Heading1", "가"), ("", "가 본문"),
              ("Heading3", "나"), ("Heading1", ""), ("Heading2", "다"),
              ("Heading1", "라"), ("Heading2", "마"), ("Heading3", "바"),
              ("Heading4", "사"), ("Heading5", "아"), ("Heading6", "자"))
OUTLINE_OUT = ("# 문서 제목", "## 가", "가 본문", "### 나", "### 다", "## 라",
               "### 마", "#### 바", "##### 사", "###### 아", "###### 자")
OUTLINE_FOLDED = (("body[11]", 7),)
# 머리글 — 문서 속성 제목이 없으면 글자 있는 첫 제목이다. 문서 제목도 제목으로
# 센다 (대체 채우기는 그대로 — Q-92 카드 §5 · 회의록 열린 질문 8)
OUTLINE_FRONT = ("Front", "outline.docx", "문서 제목", (), ())
_OUTLINE_STYLES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles '
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    '<w:style w:styleId="Title"><w:name w:val="Title"/></w:style>'
    + "".join('<w:style w:styleId="Heading%d"><w:name w:val="heading %d"/>'
              '</w:style>' % (n, n) for n in range(1, 7))
    + "</w:styles>")


def _outline_docx() -> str:
    """절 트리 제품 증인의 `.docx`. 저장소 밖에 쓴다."""
    body = ""
    for style, text in OUTLINE_IN:
        ppr = ('<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style) if style else ""
        run = ('<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % text
               if text else "")
        body += "<w:p>%s%s</w:p>" % (ppr, run)
    where = _scratch()
    path = os.path.join(where, "outline.docx")
    with zipfile.ZipFile(path, "w") as handle:
        for name, data in _PACKAGE:
            handle.writestr(name, data)
        handle.writestr("word/styles.xml", _OUTLINE_STYLES)
        handle.writestr(
            "word/document.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/'
            'wordprocessingml/2006/main"><w:body>%s</w:body></w:document>'
            % body)
    return path


def _outline_witnesses():
    """절 트리 셈의 증인 — 손으로 만든 IR₁ 트리와 IR₂.

    (이름, IR₁ 뿌리, IR₂, 글자(없으면 E 로 찍는다), 접힘 기록, 기대 갈래별 수).
    트리는 정제 열을 `tree.build` 에 넣어 만든다 — 글자 없는 제목이 연 절만
    손으로 묶는다 (지금 `tree.build` 는 그런 절을 만들지 않는다).
    """
    from word2md.dla import refined
    from word2md.ir1 import tree

    def node(index, tag, level, text):
        return refined.Node(path="body[%d]" % index, tag=tag,
                            detail=str(level), parent="body", text=text)

    def head(level, text, index):
        return ir2.Heading(level=level, inlines=(_T(text=text),),
                           src="body[%d]" % index)

    # 뿌리 [문서 제목 T · 절 A [A · 절 B [B]]] — B 는 수준을 건너뛴 h4
    base = tree.build((node(0, "title", 1, "T"), node(1, "heading", 2, "A"),
                       node(2, "heading", 4, "B")))
    good = (head(1, "T", 0), head(2, "A", 1), head(3, "B", 2))
    # 뿌리 [절 A [A · 절 B [B]] · 절 C [C]]
    side = tree.build((node(1, "heading", 2, "A"), node(2, "heading", 3, "B"),
                       node(3, "heading", 2, "C")))
    empty = tree.Group(kind="root", members=(tree.Group(
        kind="section", head="body[1]", level=2,
        members=(node(1, "heading", 2, ""),)),))
    twice = tree.build((node(0, "title", 1, "T"), node(1, "title", 1, "U")))
    deep = tree.build(tuple(node(k, "heading", k + 1, "D%d" % k)
                            for k in range(7)))
    return (
        ("절 트리 · 정준", base, _doc(*good), None, (), {}),
        ("절 트리 · 수준", base,
         _doc(head(1, "T", 0), head(2, "A", 1), head(4, "B", 2)), None, (),
         {"수준": 1}),
        ("절 트리 · 부모", side,
         _doc(head(2, "A", 1), head(2, "C", 3), head(3, "B", 2)), None, (),
         {"부모": 1}),
        ("절 트리 · 내보내지 않은 절", base, _doc(*good[:2]), None, (),
         {"내보내지 않은 절": 1}),
        ("절 트리 · 절 아닌 제목", base, _doc(*(good + (head(2, "X", 9),))),
         None, (), {"절 아닌 제목": 1}),
        ("절 트리 · 글자 없는 제목의 절", empty, _doc(), None, (),
         {"글자 없는 제목의 절": 1}),
        ("절 트리 · 문서 제목 둘", twice,
         _doc(head(1, "T", 0), head(1, "U", 1)), None, (),
         {"문서 제목 둘": 1}),
        ("절 트리 · 짝 없음", base, _doc(*good),
         "# T\n\n## A\n\n### B\n\n## 본문이 제목으로 읽힌다\n", (),
         {"짝 없음": 1}),
        ("절 트리 · 접힘 기록", deep,
         _doc(*(head(min(6, k + 2), "D%d" % k, k) for k in range(7))), None,
         (), {"접힘 기록": 1}),
    )


# 머리말·꼬리말 → 머리글 — 제품 증인 (D-140 · Q-97). 넣는 글자와 기댓값을
# **따로 글자로 적는다** (AGENTS.md §6-5).
#
#     header1  문단 `문서번호 A-1` · 1×2 표 (`개정 "2"` · `C:\d`) · 같은 문단
#     header2  같은 문단 · 글자 없는 닻 문단의 글상자 `상자 글`
#     footer1  `- {PAGE 3} -` · `{NUMPAGES 9}` 하나뿐 · 인라인 `w:sdt` 안의
#              `쪽 {PAGE 7}` · `회사⇥⇥{STYLEREF 1장}` ·
#              `{IF {DOCPROPERTY Final} = … 최종}`
#
# 기대 — 파트는 경로 순서 · 파트 안은 문서 순서(표 칸 · 글상자 포함) · 같은
# 글자는 한 번 · 쪽 번호 필드(PAGE · NUMPAGES · SECTIONPAGES)의 결과와 모든
# 필드의 코드 범위를 뺀다(인라인 `w:sdt` 안도) · 공백을 접는다 · 비면 내지
# 않는다 · 값은 언제나 큰따옴표이고 안의 `"` · `\` 를 피한다
HF_FRONT = ("Front", "hf.docx", "",
            ("문서번호 A-1", '개정 "2"', "C:\\d", "상자 글"),
            ("- -", "쪽", "회사 1장", "최종"))
HF_LINES = ("---", "source_file: hf.docx",
            "page_header:", '  - "문서번호 A-1"', '  - "개정 \\"2\\""',
            '  - "C:\\\\d"', '  - "상자 글"',
            "page_footer:", '  - "- -"', '  - "쪽"', '  - "회사 1장"',
            '  - "최종"',
            "---")
_HF_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"


def _hf_field(code: str, result: str) -> str:
    """복합 필드 하나 — 코드와 결과 글자."""
    return ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            '<w:r><w:instrText xml:space="preserve"> %s </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            '<w:r><w:t xml:space="preserve">%s</w:t></w:r>'
            '<w:r><w:fldChar w:fldCharType="end"/></w:r>' % (code, result))


def _hf_docx() -> str:
    """머리말·꼬리말 제품 증인의 `.docx`. 저장소 밖에 쓴다."""
    w = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/'
         'main"')
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'

    def para(*runs):
        return "<w:p>%s</w:p>" % "".join(runs)

    def text(body):
        return '<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % body

    header1 = (para(text("문서번호 A-1"))
               + "<w:tbl><w:tr><w:tc>%s</w:tc><w:tc>%s</w:tc></w:tr></w:tbl>"
               % (para(text('개정 "2"')), para(text("C:\\d")))
               + para(text("문서번호 A-1")))
    header2 = (para(text("문서번호 A-1"))
               + para("<w:r><w:drawing><w:txbxContent>%s</w:txbxContent>"
                      "</w:drawing></w:r>" % para(text("상자 글"))))
    footer1 = (para(text("- "), _hf_field("PAGE", "3"), text(" -"))
               + para('<w:fldSimple w:instr=" NUMPAGES ">%s</w:fldSimple>'
                      % text("9"))
               + para("<w:sdt><w:sdtContent>%s%s</w:sdtContent></w:sdt>"
                      % (text("쪽 "), _hf_field("PAGE", "7")))
               + para(text("회사"), "<w:r><w:tab/></w:r><w:r><w:tab/></w:r>",
                      _hf_field("STYLEREF 1", "1장"))
               + para('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
                      '<w:r><w:instrText xml:space="preserve"> IF '
                      '</w:instrText></w:r>'
                      + _hf_field("DOCPROPERTY Status", "Final")
                      + '<w:r><w:instrText xml:space="preserve"> = "Final" '
                      '"최종" "초안" </w:instrText></w:r>'
                      '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
                      + text("최종")
                      + '<w:r><w:fldChar w:fldCharType="end"/></w:r>'))
    rels = "".join('<Relationship Id="rId%d" Type="%s%s" Target="%s.xml"/>'
                   % (n, _HF_REL, kind, name) for n, kind, name in
                   ((1, "header", "header1"), (2, "header", "header2"),
                    (3, "footer", "footer1")))
    where = _scratch()
    path = os.path.join(where, "hf.docx")
    with zipfile.ZipFile(path, "w") as handle:
        for name, data in _PACKAGE:
            handle.writestr(name, data)
        handle.writestr(
            "word/_rels/document.xml.rels",
            head + '<Relationships xmlns="http://schemas.openxmlformats.org/'
            'package/2006/relationships">%s</Relationships>' % rels)
        handle.writestr(
            "word/document.xml",
            head + "<w:document %s><w:body>%s</w:body></w:document>"
            % (w, para(text("본문 문단이다."))))
        handle.writestr("word/header1.xml",
                        head + "<w:hdr %s>%s</w:hdr>" % (w, header1))
        handle.writestr("word/header2.xml",
                        head + "<w:hdr %s>%s</w:hdr>" % (w, header2))
        handle.writestr("word/footer1.xml",
                        head + "<w:ftr %s>%s</w:ftr>" % (w, footer1))
    return path


def witness():
    """합성 증인 — 어긋남을 글로 돌려준다 (없으면 빈 목록)."""
    bad = []
    for name, document, want in WITNESSES:
        got = tally(document, written(document), name)
        seen = {k: v for k, v in got.count.items() if v}
        if got.broken or seen != want:
            bad.append("%s — %s (기대 %s)" % (name, seen or got.broken, want))
    for name, document, want in LATE + SECOND:
        shown = printed(document.front, document.blocks[0])
        if shown != want:
            bad.append("%s — E 가 %r 를 찍는다 (기대 %r)" % (name, shown, want))
        got = tally(document, written(document), name)
        if got.broken or +got.count:
            bad.append("%s — 왕복이 어긋난다 %s"
                       % (name, got.broken or dict(+got.count)))
    for name, root, document, markdown, folded, want in _outline_witnesses():
        got = outline_tally(outline_of(root), document,
                            markdown or written(document), folded)
        seen = {k: v for k, v in got.items() if v}
        if seen != want:
            bad.append("%s — %s (기대 %s)" % (name, seen, want))
    document, markdown, root, folded = render(_outline_docx())
    lines = tuple(line for line in markdown.split("---", 2)[-1].split("\n")
                  if line.strip() and not line.startswith("[Page_"))
    if lines != OUTLINE_OUT:
        bad.append("절 트리 제품 증인 — 본문 줄이 %s (기대 %s)"
                   % (list(lines), list(OUTLINE_OUT)))
    if folded != OUTLINE_FOLDED:
        bad.append("절 트리 제품 증인 — 접힘 기록이 %s (기대 %s)"
                   % (list(folded), list(OUTLINE_FOLDED)))
    front = document_of(markdown)[0]
    if front != OUTLINE_FRONT:
        bad.append("절 트리 제품 증인 — 머리글이 %s (기대 %s)"
                   % (front, OUTLINE_FRONT))
    seen = dict(+outline_tally(outline_of(root), document, markdown, folded))
    if seen:
        bad.append("절 트리 제품 증인 — 절 트리가 어긋난다 %s" % seen)
    got = tally(document, markdown, "절 트리 제품 증인")
    if got.broken or +got.count:
        bad.append("절 트리 제품 증인 — 왕복이 어긋난다 %s" % dict(+got.count))
    document, markdown, _, _ = render(_guard_docx())
    lines = tuple(line for line in markdown.split("---", 2)[-1].split("\n")
                  if line.strip() and not line.startswith("[Page_"))
    if lines != GUARD_OUT:
        bad.append("인용 가드 — 본문 줄이 %s (기대 %s)"
                   % (list(lines), list(GUARD_OUT)))
    got = tally(document, markdown, "인용 가드")
    if got.broken or +got.count:
        bad.append("인용 가드 — 왕복이 어긋난다 %s" % dict(+got.count))
    document, markdown, _, _ = render(_hf_docx())
    lines = markdown.split("\n")
    lines = tuple(lines[:lines.index("---", 1) + 1])
    if lines != HF_LINES:
        bad.append("머리말·꼬리말 제품 증인 — 머리글 줄이 %s (기대 %s)"
                   % (list(lines), list(HF_LINES)))
    front = document_of(markdown)[0]
    if front != HF_FRONT:
        bad.append("머리말·꼬리말 제품 증인 — 되읽은 머리글이 %s (기대 %s)"
                   % (front, HF_FRONT))
    got = tally(document, markdown, "머리말·꼬리말 제품 증인")
    if got.broken or +got.count:
        bad.append("머리말·꼬리말 제품 증인 — 왕복이 어긋난다 %s"
                   % dict(+got.count))
    return bad


def main(argv=()) -> int:
    paths = (sorted(argv) if argv else sorted(
        p for p in glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                             recursive=True)
        if not os.path.basename(p).startswith("~$")))
    total = Tally()
    failed = []
    # 절 트리 — 갈래별 수 · 견준 제목과 절의 수 · 어긋난 문서
    shape = collections.Counter()
    heads = sections = 0
    off = []
    for path in paths:
        try:
            document, markdown, root, folded = render(path)
        except Exception as exc:                      # noqa: BLE001
            failed.append("%s (%s)" % (os.path.basename(path),
                                       type(exc).__name__))
            continue
        total.add(tally(document, markdown, os.path.basename(path)))
        entries = outline_of(root)
        got = outline_tally(entries, document, markdown, folded)
        shape.update(got)
        heads += sum(1 for block in document.blocks
                     if isinstance(block, ir2.Heading))
        sections += sum(1 for entry in entries if entry[1] == "section")
        if +got:
            off.append((os.path.basename(path), dict(+got)))
    print("── 왕복 G(E(IR₂)) = IR₂ — %s ──"
          % ("인자로 준 문서" if argv else "상시 00_test"))
    print("문서 %d · 변환 실패 %d · 견준 단위 %d (블록 · 목록 항목) · 어긋난 "
          "단위 %d" % (total.docs, len(failed), total.units, total.bad))
    rc = 0
    print("  %-20s %5s %5s  %s" % ("갈래", "기준", "지금", "판정"))
    for name in NAMES:
        now = total.count.get(name, 0)
        if argv:
            print("  %-20s %5s %5d" % (name, "—", now))
            continue
        base = BASE.get(name, 0)
        verdict = ("늘었다 — 빨간불" if now > base
                   else "줄었다 — 기준을 내려라" if now < base else "같다")
        rc |= now > base
        print("  %-20s %5d %5d  %s" % (name, base, now, verdict))
    outside = total.count.get(OUTSIDE, 0)
    print("  %-20s %5s %5d  %s" % (OUTSIDE, 0 if not argv else "—", outside,
                                    "빨간불" if outside else "없다"))
    for one in total.outside[:20]:
        print("     %s · %s · %r" % one)
    rc |= bool(outside)
    for line in total.broken:
        print("  전제 — %s" % line)
    for one in failed:
        print("  변환 실패 — %s%s" % (one, "" if argv else " — 빨간불"))
    # 상시 묶음에서 문서를 하나라도 못 보면 수가 줄어 초록으로 보인다
    rc |= bool(total.broken) or (bool(failed) and not argv)
    print()
    print("── 절 트리 — 출력을 다시 읽은 절 트리 = IR₁ 절 트리 (D-132) — %s ──"
          % ("인자로 준 문서" if argv else "상시 00_test"))
    print("문서 %d · IR₂ 맨 위 제목 %d · IR₁ 절 %d · 어긋난 문서 %d"
          % (total.docs, heads, sections, len(off)))
    for name in OUTLINE:
        print("  %-20s %5d" % (name, shape.get(name, 0)))
    for name, got in off[:20]:
        print("     %s · %s" % (name, got))
    # 경로를 주면 수만 찍는다 (위 왕복과 같은 규약). 상시 묶음은 0 이어야 한다
    rc |= bool(+shape) and not argv
    print()
    print("── 합성 증인 (코퍼스 수에 넣지 않는다) — %d개 + D-148 %d개 + D-149 %d개 "
          "+ 절 트리 %d개 + 절 트리 제품 증인 + 인용 가드 + 머리말·꼬리말 "
          "제품 증인 ──"
          % (len(WITNESSES), len(LATE), len(SECOND),
             len(_outline_witnesses())))
    bad = witness()
    for line in bad:
        print("   %s" % line)
    if not bad:
        print("합성 증인 통과 — 정준 꼴 0 · 갈래 꼴은 그 갈래 하나 · 갈래 밖 꼴은 "
              "갈래 밖 · D-148 하위 목록 앞 빈 줄과 왕복 · D-149 둘째 블록 앞 "
              "빈 줄 · 들여쓰기 · 첫 블록의 표 들여쓰기와 왕복 · 절 트리 갈래는 그 갈래 "
              "하나 · 제품 증인의 제목 줄 · 머리글 · 인용 줄 `> \\* * * *` · "
              "머리말·꼬리말 머리글 줄과 왕복")
    return 1 if rc or bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
