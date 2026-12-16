# -*- coding: utf-8 -*-
"""I8 — **Emitter 가 글자를 잃지 않는지** 본다.

[I1′](../02_docs/spec/invariants.md#i1)은 IR₀ 와 IR₁ 을 맞댄다. 거기까지는
글자가 보존되는 것이 증명되지만 **Emitter 가 버리면 아무도 모른다** — Markdown
은 IR 이 아니므로 어떤 불변식도 보지 않는다.

```text
I8    IR₁ 의 비-artifact 잎 글자가 MD 안에 **같은 순서로 모두** 나타난다
```

## 부분열이고 같음이 아니다

Emitter 는 글자를 **더한다** — `(중첩 표 6-1 참조)` · 그림의 alt · 각주
번호. 그래서 "같다" 로 비교할 수 없고, IR₁ 의 글자가 MD 의 **부분열**인지를
본다. 순서를 지키므로 자리가 뒤바뀌면 걸린다.

**걸린 잎은 두 갈래로 찍는다** (Q-31 · F-39) — 출력 어디에도 없는 잎
(**없음** · 손실)과 출력에 있는데 차례가 다른 잎(**차례**)이다. 둘 다 I8
위반이지만 손실은 앞의 것뿐이다. 한 칸에 세면 차례가 바뀐 잎이 손실로
읽힌다 (`_split`).

## 비교 전에 정규화한다

```text
**굵게** · *기울임* · `코드`    표식을 벗긴다
\\| · \\# · 1\\. · 1\\) 등        이스케이프를 되돌린다
\\\\ (뒤가 ASCII 문장부호)        글자 `\\` 로 — 출력 쪽만 (D-170 보탬 ① · `_page`)
<br>                           줄바꿈으로 되돌린다 (다중 문단 셀)
수식 · 인용 표지 `> `            E 가 낸 자리만 걷어낸다 — IR₂ 의 노드가 안다
공백                            전부 지운다
```

표식을 벗기는 이유: IR₁ 의 `text` 는 원문이고 MD 는 서식을 입힌 것이라 글자가
다르다. 벗기지 않으면 **서식 때문에 보존 실패로 보인다.**

**수식과 인용 표지는 출력 글자의 꼴로 가르지 않는다** (F-46 M1 · M4 · Q-50).
E 는 블록 안 줄바꿈 뒤의 `>` 를 피하지 않으므로 인용 표지 `> ` 와 줄 머리의
글자 `>` 가 출력에서 같은 꼴이다. 글자 `$` 는 D-170 뒤로 `\\$` 로 막지만, 수식
`$x$` 와 막은 글자 `\\$5 … \\$10` 의 사이도 `$` 사이의 꼴이다. 꼴로 지우면 글자를
지우고(M1 — 달러 금액 사이를 수식으로 보고 지웠다) 꼴로 안 지우면 표기가 잎을
끊는다(M4 — 여러 줄 인용 문단). 그래서 같은 출력을 **E 의 수식 · 인용 규칙에
표를 달고** 다시 찍어 그 노드가 낸 자리만 걷어낸다 (`_marked` · `_page`).

## 합성 증인

이 검사는 상시 집합에서 빨간불이었다 (F-75 — 머리말·꼬리말 안의 표 칸이
아래 거름을 빠져나갔다). 빨간 검사 안의 증인은 어긋나도 **종료 코드를 바꾸지
못하므로**(F-82) 여기 있던 증인 셋 — U-2 규칙 ② · F-30 · F-79 — 은 초록
검사기 `invariants.py` 의 증인 ⑥⑦⑧ 로 옮겼다 (Q-109). 거름을 파트 머리로
바꾼 뒤(Q-97) 이 검사가 초록이 됐고, 그 거름을 지키는 증인 하나를 여기 둔다
(`witness`). 수식 · 인용 표지를 E 가 낸 자리로만 걷어내는 것은 증인
`witness_marks` 가 지킨다 (Q-50). 링크 주소 안의 막은 괄호(`\)`)까지 주소로
걷어내는 것은 증인 `witness_links` 가 지킨다 (F-122 · Q-138).

## 머리말·꼬리말·메모는 대상이 아니다 — **의도한 손실이다** (D-140)

머리말·꼬리말은 본문에서 **뺀다** — 그 글자는 출력 어디에도 없다 (D-151 —
머리글을 없앴다). 메모(검토 코멘트)는 버린다. IR₁ 에는 남아 있으므로 I1′ 은
만족하고, I8 은 그것을 빼고 본다. 각주·미주는 본문 뒤에 정의로 나오므로
**대상에 넣는다.**

**견주는 글은 본문뿐이다** — 출력에 머리글이 없다 (D-151). 머리글이 있던
때는 머리글 값과 같은 글자의 본문 잎을 잃어도 찾은 것으로 셀 수 있었다
(F-90).

**거름은 잎 경로의 파트 머리로 한다** — `word/header1.xml[0].r0c0[0]` 의
머리는 `word/header1.xml` 이고, 그 파트의 종류(`ir0.Part.kind` — 관계에서
온다)로 가른다. `container` 로 가르면 파트 안 **표 칸**이 빠져나간다 — 표 칸
문단의 `container` 는 파트 종류가 아니라 `cell` 이다 (F-75 ·
`ir1/tree._part_head` 머리말이 적은 함정). 상시 빨간 잎 6개가 전부 그것이었다.

## 표 칸 — 원점 칸의 출력 횟수 · 세 갈래 (D-123 · D-136 · Q-98)

I8 은 부분열 비교라 **글자가 몇 번 나갔는지 세지 않는다** (F-48). 병합 칸의
값은 덮는 칸마다 되풀이되고(D-123) 그 되풀이는 의도한 것이므로, 표 칸만은
**원점 칸 단위로** 출력 횟수를 센다 — ℓ 이 되풀이한 칸에 같은 `Cell.src`
(원점 칸 경로)를 달므로(D-136) **같은 `src` 의 되풀이는 한 원점의 출력**이다.
`Cell.src` 를 읽는 자리가 여기다.

    0번       손실 — 빨간불
    1번       정상
    2번 이상   같은 원점의 되풀이 — 가로 · 세로로 가른다

`src` 는 이 검사기가 IR₀ 선언에서 **따로 유도한 원점**과 견주고(`_origins`)
다르면 빨간불이다. 같은 행에서 원점이 다른데 찍힌 글자가 같은 칸(결함 후보)과
같은 원점인데 찍힌 글자가 다른 칸(굵게 벗기기가 열 단위 — 결정에 없다)은
**진단**이고 종료 코드에 넣지 않는다. 합성 증인 하나(가로 · 세로 · 전폭 행 ·
그림 칸 · 같은 글자)는 그 수를 위 분모에 넣지 않고 따로 찍는다.

## 범위 — **상시와 전수를 가른다** (D-25)

인자가 없으면 `00_test/**` 를 찾는다. 목록을 손으로 적지 않는 것은 그대로다
(D-25). **인자를 주면 그 집합을 겨눈다** — 파일이면 그 파일, 디렉터리면 그
아래를 재귀로 찾는다. `04_check/invariants.py` 가 같은 꼴이다.

이 가름이 필요한 까닭: Emitter 가 글자를 떨어뜨려도 **상시 집합에 그 모양이
없으면 분모에 들어오지 않는다.** 분모 밖에서 난 손실은 이 검사가 통과하는
동안에도 남는다 — 그것을 보려면 **같은 검사를 다른 집합에 겨눌 수** 있어야
한다. 받은 코퍼스는 저장소에 두지 않으므로(D-26) 상시 목록에 넣을 수 없고,
그래서 인자로 겨눈다.

사용법:

    PYTHONPATH=03_src python3 04_check/emitted.py                 # 상시
    PYTHONPATH=03_src python3 04_check/emitted.py 05_external/data # 전수
    PYTHONPATH=03_src python3 04_check/emitted.py a.docx b.docx    # 겨눔
"""

from __future__ import annotations

import atexit
import collections
import glob
import os
import re
import shutil
import sys
import tempfile
import unicodedata
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, ir0, ir2, lower, materialize, parse  # noqa: E402
from word2md.__main__ import convert                        # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리(`w2m_*`)에 쓰면 검사 모음 두 벌을 함께 돌릴 때
    서로의 파일을 덮어 거짓 빨간불이 난다 (Q-59a C1)."""
    where = tempfile.mkdtemp(prefix="w2m_emitted_")
    atexit.register(shutil.rmtree, where, True)
    return where


# 글자 보존에서 **뺀다** — 의도한 손실 (D-140). **파트 종류**다 — 잎의
# 경로 머리가 가리키는 파트의 `Part.kind` 와 견준다 (`_leaves`)
SKIP = ("header", "footer", "comments")

# 각주 계열. **본문 순서 밖**이다 — 파트는 자기 파일에 있고 본문 흐름에
# 들어 있지 않다. 어디에 낼지는 출력 선택이고 보존의 문제가 아니다.
NOTES = ("footnotes", "endnotes")


def _family(container: str) -> str:
    """컨테이너 계열. [I1′](../02_docs/spec/invariants.md#i1)과 같은 가름이다.

    I1′ 이 컨테이너별로 비교하는 것과 같은 이유다 — 컨테이너 **사이**의 순서는
    출력 선택이고, 컨테이너 **안**의 순서가 보존의 문제다. 실측으로 이 가름이
    필요했다: 각주 정의를 그 각주를 쓴 **절 끝**에 두므로(정답지가 그렇다)
    한 줄로 이어 보면 파트가 본문 뒤라는 IR₁ 순서와 어긋난다.
    """
    return "notes" if container in NOTES else "body"

_MARK = re.compile(r"\*{1,3}|`|~~")
# 둘째 갈래는 줄 머리 번호 표지의 막음이다 — `1\.` · `1\)`. Emitter 는 `\` 를
# 표지의 **문장부호 앞**에 둔다 (F-81 · D-143). 숫자 뒤의 것만 되돌린다 —
# 그 자리 밖의 `\.` · `\)` 는 Emitter 가 더하지 않으므로 글자로 둔다 (F-86).
# 첫 갈래의 `$` · `_` 는 본문 글자의 막음이다 (D-170 — `*` 는 전부터 있었다).
# CommonMark 의 역슬래시 이스케이프대로 막은 글자를 글자로 읽는다
_ESCAPED = re.compile(r"\\([|#>*+\-\[\]$_])|(?<=\d)\\([.)])")
# Emitter 가 **더한** 문법. 글자가 아니라 표기이므로 비교 전에 걷어낸다.
# 주소 안의 `\(` · `\)` 는 Emitter 의 막음이고 주소의 일부다 (F-122) — 그
# `)` 에서 끊으면 주소의 꼬리가 본문 글자로 남는다
_LINK = re.compile(r"\[([^\]]*)\]\((?:\\[()]|[^)])*\)")
_NOTE = re.compile(r"\[\^[^\]]+\]")
# `\tag{1}` 은 LaTeX 가 `(1)` 로 렌더한다. **글자가 바뀐 것이 아니라 표기가
# 바뀐 것**이므로 되돌려 비교한다 — 안 되돌리면 식 번호가 사라진 것으로 보인다
_TAG = re.compile(r"\\tag\{([^}]*)\}")
# E 가 글자 `\` 를 막은 자리 — `\\` 바로 뒤가 ASCII 문장부호다 (D-170 보탬 ①).
# CommonMark 는 그 `\\` 를 글자 `\` 하나로 읽는다. **출력 쪽에서만** 되돌린다
# (`_page`) — 원문 잎의 `\\` 는 글자 둘이다. 뒤가 문장부호가 아닌 `\\` 는
# 되돌리지 않는다 — E 의 글자 노드는 그 꼴을 내지 않는다. 수식은 그 전에
# 걷어낸다. 코드는 가르지 않는다 — 코드 안 글자 그대로의 `\\` + 문장부호도
# `\` 하나로 읽으므로 그 꼴이 원문 코드에 있으면 어긋남으로 보인다
_PUNCT = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
_DOUBLED = re.compile(r"\\\\(?=[%s])" % re.escape(_PUNCT))
# E 가 낸 수식 · 인용 표지에 다는 표 (`_marked`). 문자가 아닌 코드 포인트
# (noncharacter)라 원문 글자와 겹치지 않는다 — 출력에 있으면 멈춘다 (`_page`)
_QUOTE = chr(0xFDD0)          # 인용이 줄마다 붙인 `> ` 하나
_MATH_OPEN = chr(0xFDD1)      # 수식 노드 하나가 낸 글자의 시작
_MATH_CLOSE = chr(0xFDD2)     # 그 끝
_MARKED_MATH = re.compile("%s(.*?)%s" % (_MATH_OPEN, _MATH_CLOSE), re.S)


def _flat(text: str) -> str:
    """비교용 정규형. **Emitter 가 더한 표기와 서식을 지운다.**

    지우는 것이 글자를 숨기지 않는 이유를 하나씩 적는다.

        [글자](url)   →  글자        링크 글자는 남는다
        [^1]         →  지움        각주 번호는 IR₁ 의 글자가 아니다
        **…** · `…`  →  표식만      원문 글자는 남는다
        \| · \# · \\$ →  되돌림     이스케이프는 표기다 (\\$ · \\_ · \\* — D-170)
        1\. · 1\)    →  1. · 1)    줄 머리 번호 표지의 막음도 표기다
        <br>         →  줄바꿈      다중 문단 셀의 이음새
        문자 정규화    →  Emitter 와 **같은 표**를 쓴다

    문자 정규화를 같이 하는 이유: Emitter 가 U+2212 를 `-` 로, 둥근 따옴표를
    직선으로 바꾼다. 여기서 안 하면 **정규화가 보존 실패로 보인다.**

    수식과 인용 표지는 여기서 지우지 않는다 — 출력 쪽에서 `_page` 가 E 가 낸
    자리만 걷어낸다. 잎의 `$` · `>` 는 글자다.
    """
    out = unicodedata.normalize("NFC", text)
    for old, new in lower.NORMALIZE.items():
        out = out.replace(old, new)
    out = out.replace("<br>", "\n")
    out = _LINK.sub(r"\1", out)
    out = _NOTE.sub("", out)
    out = _ESCAPED.sub(r"\1\2", out)
    out = _MARK.sub("", out)
    return "".join(out.split())


class Unmarked(ValueError):
    """표를 단 출력이 출력과 다르다 — 표의 자리가 그 출력의 자리가 아니다."""


def _marked(run):
    """`run()` 을 **E 의 수식 · 인용 규칙에 표를 달고** 부른다 — 값 그대로.

    원래 규칙을 부르고 낸 글자 바깥에 표만 더한다 — 무엇을 찍는지는 E 가
    정한다. 인용은 원래 규칙이 줄마다 붙인 `> ` 를 표 하나로 바꾼다. 행 한 줄
    (`lower._printed`)도 이 규칙으로 찍으므로 그 안의 수식 · 인용에도 표가
    붙는다.
    """
    inline = emit._INLINE[ir2.MathInline]
    block = emit._BLOCK[ir2.MathBlock]
    entry = emit._BLOCK[ir2.BlockQuote]
    quote = emit._quote

    def quoted(node, head=True):
        lines = quote(node, head).split("\n")
        if not all(line.startswith("> ") for line in lines):
            raise Unmarked("인용 줄이 `> ` 로 시작하지 않는다 — E 의 인용 "
                           "규칙이 이 표의 전제와 다르다")
        return "\n".join(_QUOTE + line[2:] for line in lines)

    emit._INLINE[ir2.MathInline] = (
        lambda node, cell: _MATH_OPEN + inline(node, cell) + _MATH_CLOSE)
    emit._BLOCK[ir2.MathBlock] = (
        lambda node: _MATH_OPEN + block(node) + _MATH_CLOSE)
    emit._BLOCK[ir2.BlockQuote] = quoted
    emit._quote = quoted
    try:
        return run()
    finally:
        emit._INLINE[ir2.MathInline] = inline
        emit._BLOCK[ir2.MathBlock] = block
        emit._BLOCK[ir2.BlockQuote] = entry
        emit._quote = quote


def _page(markdown: str, marked: str) -> str:
    """비교용 출력 글 — **E 가 낸 수식 · 인용 표지를 걷어낸** 뒤의 `_flat`.

    `marked` 는 같은 출력을 `_marked` 로 다시 찍은 글이다. 표를 지운 글이
    `markdown` 과 같을 때만 쓴다 — 다르면 표의 자리가 이 출력의 자리가
    아니므로 멈춘다(`Unmarked`). 수식은 통째로 걷어내고 식 번호(`\\tag{N}`)만
    `(N)` 으로 남긴다. 인용 표지는 지운다 — 표가 없는 `$` · `>` 는 글자다.
    E 가 글자 `\\` 를 막은 `\\\\` 는 `\\` 로 되돌린다 (`_DOUBLED` · D-170 보탬 ①).
    """
    if any(mark in markdown for mark in (_QUOTE, _MATH_OPEN, _MATH_CLOSE)):
        raise Unmarked("출력에 표 글자가 있다")
    if (marked.replace(_QUOTE, "> ").replace(_MATH_OPEN, "")
            .replace(_MATH_CLOSE, "")) != markdown:
        raise Unmarked("표를 단 출력이 출력과 다르다")
    bare = _MARKED_MATH.sub(
        lambda found: " ".join("(%s)" % tag
                               for tag in _TAG.findall(found.group(1))),
        marked)
    return _flat(_DOUBLED.sub(r"\\", bare.replace(_QUOTE, "")))


def _leaves(doc):
    labels = pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc))
    return doc, labels, result, _leaves_of(doc, result)


def _leaves_of(doc, result):
    """I8 이 견주는 잎 — `(계열, 경로, 비교용 글자)` 의 열.

    `robust` 도 이 함수로 고른다 — 거름이 두 벌이면 한쪽만 고쳐진다
    (F-75 · `robust` 가 `container` 로 거르다 파트 안 표 칸을 셌다).
    """
    # 파트 머리 → 파트 종류. 본문 잎의 머리(`body`)는 여기 없다
    kinds = {part.name: part.kind for part in doc.parts}
    out = []
    for node in result.tree.nodes():
        if (node.tag == "artifact"
                or kinds.get(node.path.split("[", 1)[0]) in SKIP):
            continue
        body = _flat(node.text)
        if body:
            out.append((_family(node.container), node.path, body))
    return out


def _lost(leaves, page: str):
    """잎 가운데 비교용 출력 글(`_page`)에서 **찾지 못한 것** — `(경로, 글자)` 의 열."""
    cursor = {"body": 0, "notes": 0}
    lost = []
    for family, path, body in leaves:
        where = page.find(body, cursor[family])
        if where < 0:
            lost.append((path, body))
            continue
        cursor[family] = where + len(body)
    return lost


def _split(lost, page: str):
    """`_lost` 가 낸 잎을 **없음**과 **차례**로 가른다 — `(없음, 차례)` (Q-31).

    `_lost` 의 커서는 앞 잎이 맞은 자리 **뒤**에서만 찾는다. I8 은 "같은
    순서로 모두" 이므로 그것이 맞다 — 그런데 그 실패에는 두 가지가 섞인다.
    글자가 출력 **어디에도 없는** 잎(0번 · 손실)과, 있는데 **차례가 다른**
    잎이다. 한 칸에 세면 차례가 바뀐 잎이 손실로 읽힌다 — F-39 의 둘째 결함이
    그 꼴이었다(머리말 표 칸 잎이 열의 맨 뒤에 와서 본문에 있는 글자도 잃은
    것으로 셌다). 둘 다 I8 위반이다 — 끝값은 가르기 전과 같다.
    """
    absent = [(path, body) for path, body in lost if page.find(body) < 0]
    moved = [(path, body) for path, body in lost if page.find(body) >= 0]
    return absent, moved


def _check(case: str, src: str, markdown: str):
    """문서 하나의 I8 — `(잎 수, 어긋난 잎 수)`. `invariants` 의 증인도 부른다."""
    seen, lost, _ = _check_split(case, src, markdown)
    return seen, lost


def _check_split(case: str, src: str, markdown: str):
    """`_check` 에 **없음**의 수를 더한 것 — `(잎 수, 어긋난 잎 수, 없음)`."""
    doc, labels, result, leaves = _leaves(parse.parse(src))
    del labels, result
    page = _page(markdown, _marked(lambda: convert(src))[0])
    lost = _lost(leaves, page)
    absent, moved = _split(lost, page)
    print("%-28s 잎 %4d개   %s"
          % (case[:28], len(leaves),
             "보존" if not lost else "**%d개 어긋남** (없음 %d · 차례 %d)"
             % (len(lost), len(absent), len(moved))))
    for path, body in lost[:4]:
        print("     %-24s %r" % (path, body[:46]))
    return len(leaves), len(lost), len(absent)


# ── 합성 증인 — **머리말 표 칸은 빼고 본문 표 칸은 센다** (D-140 · F-75) ──
#
# 머리말에 1×1 표 하나(`머리말칸`), 메모 하나(`메모글`), 본문에 문단 하나와
# 1×1 표 하나(`본문칸`)를 둔다. 견줄 Markdown 은 **손으로 적는다** — 제품
# 출력에 기대지 않는다. 기댓값을 글자로 적는다 (AGENTS.md §6-5).
#
#     잎                    본문 둘만 — 머리말 표 칸과 메모는 잎이 아니다
#     본문 문단 + 본문칸       잃은 잎 없음 (머리말칸 · 메모글이 없어도)
#     본문 문단만             잃은 잎 `본문칸` 하나 — 본문 표 칸은 센다
WITNESS_LEAVES = (("body", "body[0]", "본문문단이다."),
                  ("body", "body[1].r0c0[0]", "본문칸"))
WITNESS_KEEP = "본문 문단이다.\n\n| 본문칸 |\n| --- |\n"
WITNESS_DROP = "본문 문단이다.\n"
WITNESS_DROP_LOST = (("body[1].r0c0[0]", "본문칸"),)
# 차례 증인 (Q-31) — 표를 문단 **앞**에 둔 글. 본문칸은 출력에 있지만 문단
# 뒤에서 찾는 커서가 못 찾는다 — **없음이 아니라 차례**다. 위 `WITNESS_DROP`
# 의 잃은 잎은 **없음**이다
WITNESS_SWAP = "| 본문칸 |\n| --- |\n\n본문 문단이다.\n"
WITNESS_SWAP_MOVED = (("body[1].r0c0[0]", "본문칸"),)

_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"


def _w_table(body: str) -> str:
    return ('<w:tbl><w:tr><w:tc><w:p><w:r><w:t>%s</w:t></w:r></w:p></w:tc>'
            '</w:tr></w:tbl>' % body)


def _witness_docx() -> str:
    """증인 문서. 저장소 밖 임시 자리에 쓴다."""
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    files = (
        ("[Content_Types].xml",
         head + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
         'content-types"><Default Extension="xml" ContentType="application/'
         'xml"/></Types>'),
        ("_rels/.rels",
         head + '<Relationships xmlns="http://schemas.openxmlformats.org/'
         'package/2006/relationships"><Relationship Id="rId1" Type="%s'
         'officeDocument" Target="word/document.xml"/></Relationships>'
         % _REL),
        ("word/_rels/document.xml.rels",
         head + '<Relationships xmlns="http://schemas.openxmlformats.org/'
         'package/2006/relationships"><Relationship Id="rId1" Type="%sheader"'
         ' Target="header1.xml"/><Relationship Id="rId2" Type="%scomments"'
         ' Target="comments.xml"/></Relationships>' % (_REL, _REL)),
        ("word/document.xml",
         head + '<w:document xmlns:w="%s"><w:body><w:p><w:r><w:t>본문 '
         '문단이다.</w:t></w:r></w:p>%s</w:body></w:document>'
         % (_W, _w_table("본문칸"))),
        ("word/header1.xml",
         head + '<w:hdr xmlns:w="%s">%s</w:hdr>' % (_W, _w_table("머리말칸"))),
        ("word/comments.xml",
         head + '<w:comments xmlns:w="%s"><w:comment w:id="0"><w:p><w:r>'
         '<w:t>메모글</w:t></w:r></w:p></w:comment></w:comments>' % _W),
    )
    where = _scratch()
    path = os.path.join(where, "parts.docx")
    with zipfile.ZipFile(path, "w") as handle:
        for name, data in files:
            handle.writestr(name, data)
    return path


def witness():
    """합성 증인 — 어긋남을 글로 돌려준다 (없으면 빈 목록)."""
    leaves = tuple(_leaves(parse.parse(_witness_docx()))[3])
    if leaves != WITNESS_LEAVES:
        return ["잎이 %s 다 (기대 %s)" % (list(leaves), list(WITNESS_LEAVES))]
    bad = []
    # 손으로 적은 글에는 수식 · 인용이 없다 — 표를 단 글이 그 글 자신이다
    keep, drop, swap = (_page(text, text) for text in
                        (WITNESS_KEEP, WITNESS_DROP, WITNESS_SWAP))
    lost = tuple(_lost(leaves, keep))
    if lost:
        bad.append("본문을 다 담은 글에서 잃은 잎이 %s 다 (기대 없음)"
                   % list(lost))
    lost = tuple(_lost(leaves, drop))
    if lost != WITNESS_DROP_LOST:
        bad.append("본문 표 칸을 뺀 글에서 잃은 잎이 %s 다 (기대 %s)"
                   % (list(lost), list(WITNESS_DROP_LOST)))
    absent, moved = (tuple(one) for one in _split(lost, drop))
    if (absent, moved) != (WITNESS_DROP_LOST, ()):
        bad.append("본문 표 칸을 뺀 글에서 없음 %s · 차례 %s 다 (기대 없음 %s"
                   " · 차례 없음)" % (list(absent), list(moved),
                                     list(WITNESS_DROP_LOST)))
    lost = tuple(_lost(leaves, swap))
    absent, moved = (tuple(one) for one in _split(lost, swap))
    if (absent, moved) != ((), WITNESS_SWAP_MOVED):
        bad.append("표를 문단 앞에 둔 글에서 없음 %s · 차례 %s 다 (기대 없음"
                   " 없음 · 차례 %s)" % (list(absent), list(moved),
                                         list(WITNESS_SWAP_MOVED)))
    return bad


# ── 합성 증인 — **E 가 낸 수식 · 인용 표지만 걷어낸다** (F-46 M1 · M4 · Q-50) ──
#
# 문단 넷 — 머리 문단 · 달러 금액 둘 사이에 진짜 수식 하나가 든 문단 · 줄바꿈
# 뒤가 글자 `>` 로 시작하는 문단 · Quote 스타일로 인용이 된 문단(줄바꿈 셋 —
# 빈 줄 하나 · 글자 `>` 로 시작하는 줄 하나 · 인용은 선언만 — D-169). 견줄
# 값은 **손으로 적는다** — 제품 출력에 기대지 않는다 (AGENTS.md §6-5).
#
#     잎          달러 금액과 그 사이 글자가 남는다
#     출력 줄      E 는 글자 속 `$` 를 `\$` 로 막고(D-170) 줄바꿈 뒤 `>` 는 피하지
#                 않는다 — 막은 글자 `\$5 … \$10` 사이와 인용 표지가 수식 ·
#                 인용 표지와 같은 꼴이다. 이 증인의 전제다
#     비교용 글    수식과 인용 표지만 빠진다 — 글자 `$` · `>` 는 남는다
#     잃은 잎      없음
MARK_LEAVES = ("머리문단이다.", "값은$5이고다음은$10이다.", "앞줄>뒷줄",
               "인용첫줄인용둘째줄>인용속글자")
MARK_LINES = ("머리 문단이다.", "값은 \\$5 이고 $x$ 다음은 \\$10 이다.", "앞 줄",
              "> 뒷 줄", "> 인용 첫 줄", "> ", "> 인용 둘째 줄",
              "> > 인용 속 글자")
MARK_PAGE = ("[Page_1]머리문단이다.값은$5이고다음은$10이다.앞줄>뒷줄"
             "인용첫줄인용둘째줄>인용속글자")

_M = "http://schemas.openxmlformats.org/officeDocument/2006/math"


def _w_run(text: str) -> str:
    return '<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % text


def _marks_docx() -> str:
    """수식 · 인용 증인 문서. 저장소 밖 임시 자리에 쓴다."""
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    br = "<w:r><w:br/></w:r>"
    body = ("<w:p>%s</w:p>" % _w_run("머리 문단이다.")
            + "<w:p>%s<m:oMath><m:r><m:t>x</m:t></m:r></m:oMath>%s</w:p>"
            % (_w_run("값은 $5 이고 "), _w_run(" 다음은 $10 이다."))
            + "<w:p>%s%s%s</w:p>" % (_w_run("앞 줄"), br,
                                     _w_run("&gt; 뒷 줄"))
            + '<w:p><w:pPr><w:pStyle w:val="Quote"/></w:pPr>%s</w:p>'
            % (_w_run("인용 첫 줄") + br + br + _w_run("인용 둘째 줄") + br
               + _w_run("&gt; 인용 속 글자")))
    files = (
        ("[Content_Types].xml",
         head + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
         'content-types"><Default Extension="xml" ContentType="application/'
         'xml"/></Types>'),
        ("_rels/.rels",
         head + '<Relationships xmlns="http://schemas.openxmlformats.org/'
         'package/2006/relationships"><Relationship Id="rId1" Type="%s'
         'officeDocument" Target="word/document.xml"/></Relationships>'
         % _REL),
        ("word/styles.xml",
         head + '<w:styles xmlns:w="%s"><w:style w:styleId="Quote">'
         '<w:name w:val="Quote"/></w:style></w:styles>' % _W),
        ("word/document.xml",
         head + '<w:document xmlns:w="%s" xmlns:m="%s"><w:body>%s</w:body>'
         '</w:document>' % (_W, _M, body)),
    )
    path = os.path.join(_scratch(), "marks.docx")
    with zipfile.ZipFile(path, "w") as handle:
        for name, data in files:
            handle.writestr(name, data)
    return path


def witness_marks():
    """수식 · 인용 표지 증인 — 어긋남을 글로 돌려준다 (없으면 빈 목록)."""
    path = _marks_docx()
    leaves = _leaves(parse.parse(path))[3]
    got = tuple(body for _, _, body in leaves)
    if got != MARK_LEAVES:
        return ["잎이 %s 다 (기대 %s)" % (list(got), list(MARK_LEAVES))]
    markdown, _ = convert(path)
    bad = []
    lines = tuple(line for line in markdown.split("\n")
                  if line.strip() and not line.startswith("[Page_"))
    if lines != MARK_LINES:
        bad.append("출력 줄이 %s 다 (기대 %s)" % (list(lines),
                                              list(MARK_LINES)))
    page = _page(markdown, _marked(lambda: convert(path))[0])
    if page != MARK_PAGE:
        bad.append("비교용 글이 %r 다 (기대 %r)" % (page, MARK_PAGE))
    lost = _lost(leaves, page)
    if lost:
        bad.append("잃은 잎이 %s 다 (기대 없음)" % list(lost))
    return bad


# ── 합성 증인 — **링크 주소 안의 막은 괄호도 주소다** (F-122 · Q-138) ──────
#
# 문단 하나 — 책갈피 이름(`w:anchor`)에 짝 없는 `)` 가 든 링크와 그 앞뒤 글자.
# E 는 링크 주소의 `(` · `)` 를 `\(` · `\)` 로 막는다. 비교용 글에서 링크는
# 글자만 남아야 한다 — 주소를 `\)` 에서 끊으면 주소의 꼬리가 본문 글자로 남아
# 잎을 잃는다. 견줄 값은 **손으로 적는다** — 제품 출력에 기대지 않는다
# (AGENTS.md §6-5).
#
#     출력 줄      주소의 `)` 앞에 `\` 가 있다 — 이 증인의 전제다
#     비교용 글    링크 글자와 앞뒤 글자만 남고 주소는 통째로 빠진다
#     잃은 잎      없음
LINK_LEAVES = ("앞1단계)절차(p.7)뒤",)
LINK_LINES = ("앞 [1단계) 절차](#_1단계\\)_절차)(p. 7) 뒤",)
LINK_PAGE = "[Page_1]앞1단계)절차(p.7)뒤"


def _links_docx() -> str:
    """링크 주소 증인 문서. 저장소 밖 임시 자리에 쓴다."""
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    body = ('<w:p>%s<w:hyperlink w:anchor="_1단계)_절차">%s</w:hyperlink>%s'
            '</w:p>' % (_w_run("앞 "), _w_run("1단계) 절차"),
                        _w_run("(p. 7) 뒤")))
    files = (
        ("[Content_Types].xml",
         head + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
         'content-types"><Default Extension="xml" ContentType="application/'
         'xml"/></Types>'),
        ("_rels/.rels",
         head + '<Relationships xmlns="http://schemas.openxmlformats.org/'
         'package/2006/relationships"><Relationship Id="rId1" Type="%s'
         'officeDocument" Target="word/document.xml"/></Relationships>'
         % _REL),
        ("word/document.xml",
         head + '<w:document xmlns:w="%s"><w:body>%s</w:body></w:document>'
         % (_W, body)),
    )
    path = os.path.join(_scratch(), "links.docx")
    with zipfile.ZipFile(path, "w") as handle:
        for name, data in files:
            handle.writestr(name, data)
    return path


def witness_links():
    """링크 주소 증인 — 어긋남을 글로 돌려준다 (없으면 빈 목록)."""
    path = _links_docx()
    leaves = _leaves(parse.parse(path))[3]
    got = tuple(body for _, _, body in leaves)
    if got != LINK_LEAVES:
        return ["잎이 %s 다 (기대 %s)" % (list(got), list(LINK_LEAVES))]
    markdown, _ = convert(path)
    bad = []
    lines = tuple(line for line in markdown.split("\n")
                  if line.strip() and not line.startswith("[Page_"))
    if lines != LINK_LINES:
        bad.append("출력 줄이 %s 다 (기대 %s)" % (list(lines),
                                              list(LINK_LINES)))
    page = _page(markdown, _marked(lambda: convert(path))[0])
    if page != LINK_PAGE:
        bad.append("비교용 글이 %r 다 (기대 %r)" % (page, LINK_PAGE))
    lost = _lost(leaves, page)
    if lost:
        bad.append("잃은 잎이 %s 다 (기대 없음)" % list(lost))
    return bad


# ── 표 칸 — 원점 칸의 출력 횟수 · 세 갈래 (D-123 · D-136 · Q-98) ───────────
#
# 뜻은 머리말 "표 칸" 절에 있다. 여기는 단위다.
#
#     원점 칸    표로 낸 행(원형의 `lines`)의 IR₀ 칸 가운데 직속 문단에 글자가
#               있거나 내보낼 그림 · 차트가 있는 것
#     출력 횟수  그 원점을 `src` 로 단 IR₂ 칸 가운데 비지 않은 칸의 수
#
# 표로 낼 행은 원형에서 받는다 — 어느 행을 낼지는 R1 계획(D-48)과
# 나누기(D-130)의 일이고 그 검사가 따로 있다. 원점은 IR₀ 선언(`gridBefore` ·
# `gridSpan` · `vMerge`)에서 따로 유도한다 — 제품의 `grid` 를 부르지 않는다.
CELL_KEYS = ("원점 칸", "0번", "1번", "2번 이상", "2번 이상 · 가로만",
             "2번 이상 · 세로만", "2번 이상 · 가로 + 세로", "src 어긋남",
             "표 짝 어긋남", "진단 · 원점 다름 · 글자 같음 묶음",
             "진단 · 같은 원점 · 찍힌 글자 다름")


def _caught(run):
    """`run()` 이 부르는 ℓ 을 감싸 `(값, (낸 IR₂, 받은 IR₁ 트리, 표))` 를 낸다.

    `reparse.render` 와 같은 꼴이다 — ℓ 의 입력과 출력을 받아 둔다.
    """
    seen = []
    plain = lower.lower

    def keep(*args, **kwargs):
        made = plain(*args, **kwargs)
        seen.append((made, args[1].tree, args[2].tables))
        return made

    lower.lower = keep
    try:
        value = run()
    finally:
        lower.lower = plain
    return value, seen[-1]


def _ir2_tables(blocks):
    """IR₂ 블록 열의 표를 문서 순서로 — 인용 · 목록 · 이은 블록 안도 본다."""
    for block in blocks:
        if isinstance(block, ir2.Table):
            yield block
        elif isinstance(block, (ir2.BlockQuote, ir2.UnloweredGlue,
                                ir2.ListItem)):
            yield from _ir2_tables(block.blocks)
        elif isinstance(block, ir2.List):
            yield from _ir2_tables(block.items)
        elif isinstance(block, ir2.UnloweredNest):
            yield from _ir2_tables((block.inner,))


def _before(row) -> int:
    prop = row.props.get("trPr/gridBefore")
    try:
        return max(int(prop.val or "0"), 0) if prop is not None else 0
    except (TypeError, ValueError):
        return 0


def _origins(table, lines, owner):
    """자리마다 원점 칸 경로 — **이 검사기의 유도**다. 덮는 칸이 없으면 빈 값.

    논리 열은 그 행들이 실제로 쓴 격자 경계다 (D-39) — 행마다 `gridBefore`
    에서 시작해 `gridSpan` 만큼 나아간다. 이어짐 칸(`vMerge=continue`)은 바로
    위 행의 같은 자리를 잇고, 첫 행의 이어짐 칸은 위가 없으므로 자기 자신이다.
    """
    marks = set()
    for r in lines:
        cursor = _before(table.rows[r])
        for cell in table.rows[r].cells:
            wide = max(cell.grid_span, 1)
            marks.update((cursor, cursor + wide))
            cursor += wide
    at = {mark: k for k, mark in enumerate(sorted(marks))}
    out = []
    for i, r in enumerate(lines):
        line = [""] * max(0, len(marks) - 1)
        cursor = _before(table.rows[r])
        for c, cell in enumerate(table.rows[r].cells):
            wide = max(cell.grid_span, 1)
            for j in range(at[cursor], at[cursor + wide]):
                line[j] = (out[i - 1][j] if cell.v_merge == "continue" and i
                           else "%s.r%dc%d" % (owner, r, c))
            cursor += wide
        out.append(line)
    return out


def _content(cell) -> bool:
    """원점 칸이 될 내용 — 직속 문단의 글자, 또는 내보낼 그림 · 차트.

    `target` 이 빈 `Drawing`(선 · 화살표 같은 도형)은 미디어가 아니다 —
    ℓ 도 내지 않는다 (`lower._pictures`).
    """
    for block in cell.blocks:
        if not isinstance(block, ir0.Paragraph):
            continue
        if block.text.strip():
            return True
        if any(isinstance(item, ir0.Chart)
               or (isinstance(item, ir0.Drawing) and item.target)
               for item in block.inlines):
            return True
    return False


def _cell_tally(made, root, tables, tally, notes, case):
    """한 문서의 GFM 표 칸을 센다 — `tally` 에 더하고 어긋난 자리는 `notes`."""
    groups = {}
    for group in root.walk():
        layout = group.layout
        if group.kind != "table" or layout is None or group.head not in tables:
            continue
        if layout.lines and layout.width:
            groups.setdefault(group.head, []).append(group)
    printed = {}
    for one in _ir2_tables(made.blocks):
        if one.src in groups:
            printed.setdefault(one.src, []).append(one)
    for head, mine in groups.items():
        theirs = printed.get(head, [])
        if len(mine) != len(theirs):
            tally["표 짝 어긋남"] += 1
            notes.append("%s %s — 표 묶음 %d ≠ IR₂ 표 %d"
                         % (case, head, len(mine), len(theirs)))
            continue
        for group, one in zip(mine, theirs):
            _cell_one(group, one, tables[head], tally, notes, case)


def _cell_one(group, one, table, tally, notes, case):
    """표 묶음 하나와 그것이 낸 IR₂ 표 하나."""
    lines = list(group.layout.lines)
    rows = [one.head] + list(one.rows)
    if len(rows) == len(lines) + 1:
        # 빈 머리 행 (D-92) — IR₀ 행이 아니므로 가리킬 원점이 없다
        for cell in rows[0].cells:
            if cell.src:
                tally["src 어긋남"] += 1
                notes.append("%s %s 빈 머리 행 — src %r (기대 빈 값)"
                             % (case, group.head, cell.src))
        rows = rows[1:]
    want = _origins(table, lines, group.head)
    if len(rows) != len(lines) or any(len(row.cells) != len(expect)
                                      for row, expect in zip(rows, want)):
        tally["표 짝 어긋남"] += 1
        notes.append("%s %s — 행 · 열이 유도와 다르다" % (case, group.head))
        return
    hits = {}                          # src → 비지 않은 칸이 놓인 행 자리
    shown = {}                         # src → 찍힌 글자
    for i, (row, expect) in enumerate(zip(rows, want)):
        texts = {}
        for j, (cell, origin) in enumerate(zip(row.cells, expect)):
            if cell.src != origin:
                tally["src 어긋남"] += 1
                if len(notes) < 40:
                    notes.append("%s %s r%d 자리 %d — src %r (유도 %r)"
                                 % (case, group.head, lines[i], j, cell.src,
                                    origin))
            if not cell.inlines:
                continue
            text = emit._inlines(cell.inlines, True)
            hits.setdefault(cell.src, []).append(i)
            shown.setdefault(cell.src, set()).add(text)
            texts.setdefault(text, set()).add(cell.src)
        tally["진단 · 원점 다름 · 글자 같음 묶음"] += sum(
            1 for srcs in texts.values() if len(srcs) >= 2)
    for i, r in enumerate(lines):
        for c, cell in enumerate(table.rows[r].cells):
            if not _content(cell):
                continue
            path = "%s.r%dc%d" % (group.head, r, c)
            got = hits.get(path, [])
            tally["원점 칸"] += 1
            if not got:
                tally["0번"] += 1
                notes.append("%s %s — 0번 (손실)" % (case, path))
                continue
            if len(got) == 1:
                tally["1번"] += 1
                continue
            tally["2번 이상"] += 1
            wide = len(set(got)) < len(got)
            tall = len(set(got)) >= 2
            tally["2번 이상 · %s" % ("가로 + 세로" if wide and tall
                                     else "가로만" if wide else "세로만")] += 1
            if len(shown[path]) >= 2:
                tally["진단 · 같은 원점 · 찍힌 글자 다름"] += 1


def _cell_report(tally) -> str:
    return ("원점 칸 %d · 0번 %d · 1번 %d · 2번 이상 %d (가로만 %d · 세로만 %d "
            "· 가로 + 세로 %d) · src 어긋남 %d · 표 짝 어긋남 %d"
            % tuple(tally[key] for key in CELL_KEYS[:9]))


# ── 합성 증인 — **표 칸의 `src` 와 세 갈래** (D-123 · D-136 · D-141 · D-39) ──
#
# 머리 문단 하나와 격자 3열 표 하나를 IR₀ 로 짓는다. `(글자, gridSpan,
# vMerge, 그림)` 이다. 견줄 기댓값은 **손으로 적는다** — 제품 출력에 기대지
# 않는다 (AGENTS.md §6-5).
#
#     r0  이름 | 값 | 비고
#     r1  가(2칸) | 나              가로 병합 — 가 가 두 자리 · src 둘 다 r1c0
#     r2  다(시작) | 라 | 마          세로 병합 — 다 가 r3 에도 · src r2c0
#     r3  (이어짐) | 바 | 사
#     r4  구획(3칸)                 사이 전폭 행 — 글자 한 번 (D-141) · src 셋
#     r5  (그림 · 시작) | 아 | 자      그림 칸 아래 — 비운다 (D-39) · src r5c0
#     r6  (이어짐) | 차 | 카
#     r7  같음 | 같음 | 타            원점이 다른 같은 글자 — 진단 1묶음
CELL_ROWS = (
    (("이름", 1, "", False), ("값", 1, "", False), ("비고", 1, "", False)),
    (("가", 2, "", False), ("나", 1, "", False)),
    (("다", 1, "restart", False), ("라", 1, "", False), ("마", 1, "", False)),
    (("", 1, "continue", False), ("바", 1, "", False), ("사", 1, "", False)),
    (("구획", 3, "", False),),
    (("", 1, "restart", True), ("아", 1, "", False), ("자", 1, "", False)),
    (("", 1, "continue", False), ("차", 1, "", False), ("카", 1, "", False)),
    (("같음", 1, "", False), ("같음", 1, "", False), ("타", 1, "", False)),
)
CELL_LINES = (
    "| 이름 | 값 | 비고 |",
    "| --- | --- | --- |",
    "| 가 | 가 | 나 |",
    "| 다 | 라 | 마 |",
    "| 다 | 바 | 사 |",
    "| 구획 |  |  |",
    "| ![](media/img001.png) | 아 | 자 |",
    "|  | 차 | 카 |",
    "| 같음 | 같음 | 타 |",
)
CELL_SRC = (
    ("body[1].r0c0", "body[1].r0c1", "body[1].r0c2"),
    ("body[1].r1c0", "body[1].r1c0", "body[1].r1c1"),
    ("body[1].r2c0", "body[1].r2c1", "body[1].r2c2"),
    ("body[1].r2c0", "body[1].r3c1", "body[1].r3c2"),
    ("body[1].r4c0", "body[1].r4c0", "body[1].r4c0"),
    ("body[1].r5c0", "body[1].r5c1", "body[1].r5c2"),
    ("body[1].r5c0", "body[1].r6c1", "body[1].r6c2"),
    ("body[1].r7c0", "body[1].r7c1", "body[1].r7c2"),
)
# 원점 칸 19 = 8행의 글자 · 그림 칸 (이어짐 칸 둘은 비어 있다)
CELL_COUNT = (("원점 칸", 19), ("0번", 0), ("1번", 17), ("2번 이상", 2),
              ("2번 이상 · 가로만", 1), ("2번 이상 · 세로만", 1),
              ("2번 이상 · 가로 + 세로", 0), ("src 어긋남", 0),
              ("표 짝 어긋남", 0), ("진단 · 원점 다름 · 글자 같음 묶음", 1),
              ("진단 · 같은 원점 · 찍힌 글자 다름", 0))


def witness_cells():
    """표 칸 합성 증인 — 어긋남을 글로 돌려준다 (없으면 빈 목록)."""
    rows = []
    for line in CELL_ROWS:
        cells = []
        for text, span, merge, picture in line:
            inlines = (ir0.Run(text=text),) if text else ()
            if picture:
                inlines += (ir0.Drawing(rid="rId1",
                                        target="word/media/image1.png"),)
            cells.append(ir0.Cell(blocks=(ir0.Paragraph(inlines=inlines),),
                                  grid_span=span, v_merge=merge))
        rows.append(ir0.Row(cells=tuple(cells)))
    doc = ir0.Document(body=(
        ir0.Paragraph(inlines=(ir0.Run(text="머리 문단이다."),)),
        ir0.Table(rows=tuple(rows),
                  grid=tuple(ir0.Length() for _ in range(3)))),
        source="witness")

    def run():
        labels = pipeline.run(doc)
        done = materialize.apply(labels.refined, labels.tables,
                                 walk.tables(doc), pages=labels.pages1)
        return emit.render(doc, labels, done).markdown

    markdown, (made, root, tables) = _caught(run)
    bad = []
    lines = tuple(line for line in markdown.split("\n")
                  if line.startswith("|"))
    if lines != CELL_LINES:
        bad.append("표 줄이 %s 다 (기대 %s)" % (list(lines), list(CELL_LINES)))
    got = tuple(tuple(cell.src for cell in row.cells)
                for one in _ir2_tables(made.blocks)
                for row in (one.head,) + tuple(one.rows))
    if got != CELL_SRC:
        bad.append("칸 src 가 %s 다 (기대 %s)" % (got, CELL_SRC))
    tally = collections.Counter()
    _cell_tally(made, root, tables, tally, [], "증인")
    counted = tuple((key, tally[key]) for key, _ in CELL_COUNT)
    if counted != CELL_COUNT:
        bad.append("세 갈래가 %s 다 (기대 %s)" % (counted, CELL_COUNT))
    return bad


def _docs(argv=()):
    """검사할 문서. 인자가 없으면 상시 집합이다 (docstring §범위).

    디렉터리를 받으면 그 아래를 재귀로 찾는다. 찾은 것을 정렬해 돌려주므로
    파일시스템 순회 순서가 출력에 들어가지 않는다 (AGENTS.md §2-3).
    """
    found = []
    for item in (list(argv) or [os.path.join(ROOT, "00_test")]):
        if os.path.isdir(item):
            found.extend(glob.glob(os.path.join(item, "**", "*.docx"),
                                   recursive=True))
        else:
            found.append(item)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def main(argv=()) -> int:
    total = bad = absent = broken = unmarked = 0
    docs = _docs(argv)
    cells = collections.Counter()
    cell_notes = []
    for src in docs:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(src))[:-len(".docx")]
        # **검사 입력을 산출물에서 끊는다** (D-23)
        #
        # 변환이 터지면 그 문서만 **실패로 세고 넘어간다.** 터진 자리에서
        # 멈추면 뒤의 문서를 아무도 재지 않는다 — 겨눈 집합이 믿을 수 없는
        # 입력일 때 그렇다. 판정은 바뀌지 않는다 (터짐 → 여전히 빨간불)
        try:
            (markdown, _), (made, root, tables) = _caught(
                lambda: convert(src))
        except Exception as exc:                            # noqa: BLE001
            broken += 1
            # 예외 메시지도 찍는다 — 다시 돌리지 않고 원인을 읽는다 (Q-53)
            print("%-28s **변환 실패** %s: %s"
                  % (case[:28], type(exc).__name__, exc))
            continue
        try:
            seen, lost, gone = _check_split(case, src, markdown)
        except Unmarked as exc:
            # E 표기의 자리를 모르면 이 문서의 I8 을 셀 수 없다 — 실패로 센다
            unmarked += 1
            print("%-28s **표기 자리 모름** %s" % (case[:28], exc))
        else:
            total += seen
            bad += lost
            absent += gone
        _cell_tally(made, root, tables, cells, cell_notes, case[:24])
    print()
    # **분모를 가려 찍는다** — 어느 집합을 겨눴는지와 문서 수를 함께 찍는다
    print("I8 — %s · 문서 %d개 · 잎 %d개 중 %s%s%s"
          % ("겨눈 집합" if argv else "상시 집합", len(docs), total,
             "전부 보존" if not bad else "**%d개 어긋남** (없음 %d · 차례 %d)"
             % (bad, absent, bad - absent),
             "" if not broken else "  (변환 실패 %d개)" % broken,
             "" if not unmarked else "  (표기 자리 모름 %d개)" % unmarked))
    # 증인의 수는 위 분모에 넣지 않는다 — 따로 찍는다
    print()
    print("── 합성 증인 (위 수에 넣지 않는다) — 머리말 표 칸 · 메모 · 본문 표 칸"
          " (D-140 · F-75) ──")
    missed = witness()
    for line in missed:
        print("   **증인** %s" % line)
    if not missed:
        print("   증인 통과 — 잎은 본문 둘 · 머리말칸 · 메모글이 없어도 잃지 않음 ·"
              " 본문칸이 없으면 잃음 1(없음) · 표가 문단 앞이면 어긋남 1(차례)")
    print()
    print("── 합성 증인 (위 수에 넣지 않는다) — 수식 · 인용 표지 (F-46 M1 · M4)"
          " ──")
    mark_missed = witness_marks()
    for line in mark_missed:
        print("   **증인** %s" % line)
    if not mark_missed:
        print("   증인 통과 — 잎 4 · 달러 금액 둘과 그 사이 글자 · 줄 머리의 글자"
              " `>` 가 남고 수식과 인용 표지만 빠짐 · 잃은 잎 없음")
    print()
    print("── 합성 증인 (위 수에 넣지 않는다) — 링크 주소의 막은 괄호 (F-122) ──")
    link_missed = witness_links()
    for line in link_missed:
        print("   **증인** %s" % line)
    if not link_missed:
        print("   증인 통과 — 잎 1 · 출력 줄의 주소 `\\)` · 비교용 글에서 주소가"
              " 통째로 빠짐 · 잃은 잎 없음")

    # ── 표 칸 — 원점 칸의 출력 횟수 · 세 갈래 (`Cell.src`) ──
    print()
    print("표 칸 — 원점 칸의 출력 횟수 · 세 갈래 (D-123 · D-136 · `Cell.src`) — "
          "%s · 문서 %d개" % ("겨눈 집합" if argv else "상시 집합",
                             len(docs) - broken))
    print("   " + _cell_report(cells))
    print("   진단 (종료 코드에 넣지 않는다) — 같은 행 · 원점 다름 · 글자 같음 "
          "%d묶음 · 같은 원점 · 찍힌 글자 다름 %d"
          % (cells[CELL_KEYS[9]], cells[CELL_KEYS[10]]))
    for line in cell_notes[:12]:
        print("   **어긋남** %s" % line)
    if len(cell_notes) > 12:
        print("   … 외 %d줄" % (len(cell_notes) - 12))
    print()
    print("── 합성 증인 (위 수에 넣지 않는다) — 표 칸 src · 세 갈래 (가로 · 세로 · "
          "전폭 행 · 그림 칸 · 같은 글자) ──")
    cell_missed = witness_cells()
    for line in cell_missed:
        print("   **증인** %s" % line)
    if not cell_missed:
        print("   증인 통과 — 되풀이한 칸은 원점 src · 전폭 행 글자 한 번 · 그림 "
              "칸 아래 빈 칸 · 원점 칸 19 = 0번 0 · 1번 17 · 2번 이상 2")
    cell_bad = cells["src 어긋남"] + cells["0번"] + cells["표 짝 어긋남"]
    return (1 if bad or broken or unmarked or missed or mark_missed
            or link_missed or cell_bad or cell_missed else 0)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
