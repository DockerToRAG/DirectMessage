# -*- coding: utf-8 -*-
"""I8 — **Emitter 가 글자를 잃지 않는지** 본다.

[I1′](../02_docs/spec/invariants.md#i1)은 IR₀ 와 IR₁ 을 맞댄다. 거기까지는
글자가 보존되는 것이 증명되지만 **Emitter 가 버리면 아무도 모른다** — Markdown
은 IR 이 아니므로 어떤 불변식도 보지 않는다.

```text
I8    IR₁ 의 비-artifact 잎 글자가 MD 안에 **같은 순서로 모두** 나타난다
```

## 부분열이고 같음이 아니다

Emitter 는 글자를 **더한다** — `(중첩 표 6-1 참조)` · 그림의 alt · 각주 번호 ·
frontmatter 의 제목. 그래서 "같다" 로 비교할 수 없고, IR₁ 의 글자가 MD 의
**부분열**인지를 본다. 순서를 지키므로 자리가 뒤바뀌면 걸린다.

## 비교 전에 정규화한다

```text
**굵게** · *기울임* · `코드`    표식을 벗긴다
\\| · \\# · 1\\. 등               이스케이프를 되돌린다
<br>                           줄바꿈으로 되돌린다 (다중 문단 셀)
공백                            전부 지운다
```

표식을 벗기는 이유: IR₁ 의 `text` 는 원문이고 MD 는 서식을 입힌 것이라 글자가
다르다. 벗기지 않으면 **서식 때문에 보존 실패로 보인다.**

## 증인 — **U-2 규칙 ②** (퇴화 표의 행 이음)

I8 은 글자가 **있는지**만 본다. 한 줄로 이었는지 칸마다 끊었는지는 보지
않으므로 규칙 ② 를 지키지 못한다. 그래서 기댓값을 **글자로 적은** 합성
증인을 둔다 (AGENTS.md §6.5). 코퍼스 증인(`table_one_row` ·
`07eecf7ad737 body[6]`)은 둘 다 **상시 집합 밖**의 문서다 (아래 §범위).

    표 ①  1행 × 3칸 · 칸마다 블록 **하나**   → `One | Row | Table`
    표 ②  1행 × 2칸 · 칸마다 블록 **셋**     → **안 잇는다** (칸 순서대로)

② 가 변이를 잡는다 — "퇴화 표면 무조건 잇는다" 로 바꾸면 여섯 블록이
`가1 가2 가3 | 나1 나2 나3` 한 줄로 뭉쳐 ② 가 깨진다.

## 증인 — **F-30** (꺼낸 전폭 행의 선언 제목)

`emit._data_table` 이 꺼낸 전폭 행을 **평문**으로 내므로 그 행이 선언한
제목의 `#` 이 사라진다. 규모는 꺼낸 행 181문단 중 선언 제목 **5개 ·
2문서**이고 출력 `#` 은 **0개**였다. 둘 다 외부 문서이므로 합성한다.

    표 ③  3행 × 2열 `data` · 맨 앞 행이 **선언된 전폭 행**(`heading 3`)
          → `### Standard B – 선언된 전폭 제목`

**`#` 개수가 절 깊이인 것을 함께 못박는다** (D-132) — 문서에 `heading 1`
을 하나 두어 그 절(깊이 1 · `##`) 안의 표에서 꺼낸 행이 깊이 2 · `###` 이
되게 했다. 문서 제목(Title 스타일)이 없으므로 `#` 줄은 없다 (D-133).
`#` 을 하드코딩하면 깨진다.

## 증인 — **F-79** (줄 머리 이스케이프가 빠진 두 자리)

줄 머리가 블록 표지(`1.` · `*` · `-` · `+` · `#` · `>`)인 글자는 문장부호 앞에 `\` 를
붙여 **본문으로** 낸다 (`emit._lead_escape`). 안 붙이면 GFM 이 목록 항목이나
제목으로 읽는다. 그 피하기를 거치지 못한 자리가 둘이었고, 바뀐 자리가 상시
집합 밖의 문서에만 있었으므로 합성한다 (`05_external/DEFECTS.md` F-79).

    표 ④  3행 × 2열 `data` · 맨 앞 행이 **선언 없는** 전폭 행 `1. …`
          → `1\. 꺼낸 전폭 행`      꺼낸 행은 평문으로 나간다
    인용  줄 전체가 굵은 `* 굵은 인용`
          → `> \* 굵은 인용`        강조를 벗기면 줄 머리가 새로 드러난다
    인용  굵지 않은 `* * * *`
          → `> \* * * *`            벗긴 **뒤 한 번 더** 피한다. 순서만
                                    뒤집으면(벗기기 → 피하기) 이 줄이
                                    강조로 읽혀 벗겨지고 `*` 둘이 사라진다

## 파트는 대상이 아니다

머리말·꼬리말은 **내보내지 않기로** 정했다 (`emitter.md` §2-13). IR₁ 에는
남아 있으므로 I1′ 은 만족하고, I8 은 그것을 빼고 본다. 각주는 본문 뒤에
정의로 나오므로 **대상에 넣는다.**

## 범위 — **상시와 전수를 가른다** (D-25)

인자가 없으면 `00_test/**` 를 찾는다. 목록을 손으로 적지 않는 것은 그대로다
(D-25). **인자를 주면 그 집합을 겨눈다** — 파일이면 그 파일, 디렉터리면 그
아래를 재귀로 찾는다. `04_check/invariants.py` 가 같은 꼴이다.

이 가름이 필요한 까닭: Emitter 가 글자를 떨어뜨려도 **상시 집합에 그 모양이
없으면 분모에 들어오지 않는다.** 분모 밖에서 난 손실은 이 검사가 통과하는
동안에도 남는다 — 그것을 보려면 **같은 검사를 다른 집합에 겨눌 수** 있어야
한다. 받은 코퍼스는 저장소에 두지 않으므로(D-26) 상시 목록에 넣을 수 없고,
그래서 인자로 겨눈다.

**합성 증인은 문서 집합과 따로 센다.** 어느 집합을 겨눠도 증인은 돈다 —
증인이 지키는 것은 문서가 아니라 규칙이다.

사용법:

    PYTHONPATH=03_src python3 04_check/emitted.py                 # 상시
    PYTHONPATH=03_src python3 04_check/emitted.py 05_external/data # 전수
    PYTHONPATH=03_src python3 04_check/emitted.py a.docx b.docx    # 겨눔
"""

from __future__ import annotations

import glob
import os
import re
import sys
import tempfile
import unicodedata
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, materialize, parse                # noqa: E402
from word2md.__main__ import convert                        # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402

# 내보내지 않는 컨테이너 (`emitter.md` §2-13)
SKIP = ("header", "footer")

# 각주 계열. **본문 순서 밖**이다 — 파트는 자기 파일에 있고 본문 흐름에
# 들어 있지 않다. 어디에 낼지는 출력 선택이고 보존의 문제가 아니다.
NOTES = ("footnotes", "endnotes", "comments")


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
# 그 자리 밖의 `\.` · `\)` 는 Emitter 가 더하지 않으므로 글자로 둔다 (F-86)
_ESCAPED = re.compile(r"\\([|#>*+\-\[\]])|(?<=\d)\\([.)])")
# Emitter 가 **더한** 문법. 글자가 아니라 표기이므로 비교 전에 걷어낸다
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_NOTE = re.compile(r"\[\^[^\]]+\]")
_MATH = re.compile(r"\$\$.*?\$\$|\$[^$\n]*\$", re.S)
# `\tag{1}` 은 LaTeX 가 `(1)` 로 렌더한다. **글자가 바뀐 것이 아니라 표기가
# 바뀐 것**이므로 되돌려 비교한다 — 안 되돌리면 식 번호가 사라진 것으로 보인다
_TAG = re.compile(r"\\tag\{([^}]*)\}")


def _flat(text: str) -> str:
    """비교용 정규형. **Emitter 가 더한 표기와 서식을 지운다.**

    지우는 것이 글자를 숨기지 않는 이유를 하나씩 적는다.

        [글자](url)   →  글자        링크 글자는 남는다
        [^1]         →  지움        각주 번호는 IR₁ 의 글자가 아니다
        $…$ · $$…$$  →  지움        수식 노드의 `text` 는 비어 있다
        \tag{1}      →  (1)         식 번호는 표기가 바뀐 것이다
        **…** · `…`  →  표식만      원문 글자는 남는다
        \| · \#      →  되돌림      이스케이프는 표기다
        1\. · 1\)    →  1. · 1)    줄 머리 번호 표지의 막음도 표기다
        <br>         →  줄바꿈      다중 문단 셀의 이음새
        문자 정규화    →  Emitter 와 **같은 표**를 쓴다

    문자 정규화를 같이 하는 이유: Emitter 가 U+2212 를 `-` 로, 둥근 따옴표를
    직선으로 바꾼다. 여기서 안 하면 **정규화가 보존 실패로 보인다.**
    """
    out = unicodedata.normalize("NFC", text)
    for old, new in emit.NORMALIZE.items():
        out = out.replace(old, new)
    out = out.replace("<br>", "\n")
    out = _MATH.sub(lambda m: " ".join(_TAG.findall(m.group(0))
                                       and ["(%s)" % x for x in
                                            _TAG.findall(m.group(0))]
                                       or []), out)
    out = _LINK.sub(r"\1", out)
    out = _NOTE.sub("", out)
    out = _ESCAPED.sub(r"\1\2", out)
    out = _MARK.sub("", out)
    return "".join(out.split())


def _leaves(doc):
    labels = pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc))
    out = []
    for node in result.tree.nodes():
        if node.tag == "artifact" or node.container in SKIP:
            continue
        body = _flat(node.text)
        if body:
            out.append((_family(node.container), node.path, body))
    return doc, labels, result, out


def _check(case: str, src: str, markdown: str):
    doc, labels, result, leaves = _leaves(parse.parse(src))
    del labels, result
    page = _flat(markdown)
    cursor = {"body": 0, "notes": 0}
    lost = []
    for family, path, body in leaves:
        where = page.find(body, cursor[family])
        if where < 0:
            lost.append((path, body))
            continue
        cursor[family] = where + len(body)
    print("%-28s 잎 %4d개   %s"
          % (case[:28], len(leaves),
             "보존" if not lost else "**%d개 어긋남**" % len(lost)))
    for path, body in lost[:4]:
        print("     %-24s %r" % (path, body[:46]))
    return len(leaves), len(lost)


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


# ── 증인의 기댓값. **글자로 적는다** ─────────────────────────────────
#
# frontmatter 와 쪽 표식을 뺀 뒤의 **빈 줄 아닌 줄** 전부다
RULE2 = (
    "머리 문단이다. 이 문서는 퇴화 표 둘을 담는다.",
    "One | Row | Table",
    "사이 문단.",
    "가1", "가2", "가3", "나1", "나2", "나3",
)

_W_TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
            'content-types"><Default Extension="xml" ContentType='
            '"application/xml"/><Override PartName="/word/document.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.'
            'wordprocessingml.document.main+xml"/></Types>')
_W_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
           '2006/relationships"><Relationship Id="rId1" Type="http://schemas.'
           'openxmlformats.org/officeDocument/2006/relationships/'
           'officeDocument" Target="word/document.xml"/></Relationships>')
_W_STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
             'wordprocessingml/2006/main">'
             '<w:style w:styleId="Heading1"><w:name w:val="heading 1"/>'
             '</w:style>'
             '<w:style w:styleId="Heading3"><w:name w:val="heading 3"/>'
             '</w:style></w:styles>')
_W_HEAD = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/'
           'wordprocessingml/2006/main"><w:body>')
_W_TAIL = "</w:body></w:document>"


def _w_para(body: str) -> str:
    return ('<w:p><w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>'
            % body)


def _w_cell(*paras: str) -> str:
    return "<w:tc>" + "".join(paras) + "</w:tc>"


def _witness_doc() -> str:
    """증인 문서 — 퇴화 표 둘. **칸마다의 블록 수**만 다르다."""
    body = "".join((
        _w_para("머리 문단이다. 이 문서는 퇴화 표 둘을 담는다."),
        "<w:tbl><w:tr>" + _w_cell(_w_para("One"))
        + _w_cell(_w_para("Row")) + _w_cell(_w_para("Table"))
        + "</w:tr></w:tbl>",
        _w_para("사이 문단."),
        "<w:tbl><w:tr>"
        + _w_cell(_w_para("가1"), _w_para("가2"), _w_para("가3"))
        + _w_cell(_w_para("나1"), _w_para("나2"), _w_para("나3"))
        + "</w:tr></w:tbl>",
    ))
    where = os.path.join(tempfile.gettempdir(), "w2m_emitted")
    os.makedirs(where, exist_ok=True)
    path = os.path.join(where, "u2_rule2.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", _W_TYPES)
        zf.writestr("_rels/.rels", _W_RELS)
        zf.writestr("word/document.xml", _W_HEAD + body + _W_TAIL)
    return path


def check_witness() -> int:
    """규칙 ② — 칸마다 블록이 하나뿐일 때만 `' | '` 로 잇는다."""
    markdown, _ = convert(_witness_doc())
    body = markdown.split("---", 2)[-1]
    got = tuple(line for line in body.split("\n")
                if line.strip() and not line.startswith("[Page_"))
    print()
    print("## 증인 — U-2 규칙 ② (퇴화 표의 행 이음)")
    for line in got:
        print("   %s" % line)
    if got != RULE2:
        print()
        print("실패 — 줄이 %s 다 (기대 %s)" % (list(got), list(RULE2)))
        return 1
    return 0


# ── F-30 증인의 기댓값. **글자로 적는다** ────────────────────────────
F30 = (
    "## 문서 제목",
    "머리 문단이다. 이 문서는 데이터 표 하나를 담는다.",
    "### Standard B – 선언된 전폭 제목",
    "| A | B |",
    "| --- | --- |",
    "| C | D |",
)


def _w_styled(body: str, style: str) -> str:
    return ('<w:p><w:pPr><w:pStyle w:val="%s"/></w:pPr><w:r>' % style
            + '<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % body)


def _w_span(span: int, *paras: str) -> str:
    return ('<w:tc><w:tcPr><w:gridSpan w:val="%d"/></w:tcPr>' % span
            + "".join(paras) + "</w:tc>")


def _f30_doc() -> str:
    """F-30 증인 — 맨 앞이 **선언된 전폭 행**인 데이터 표."""
    grid = ('<w:tblGrid><w:gridCol w:w="2000"/><w:gridCol w:w="2000"/>'
            "</w:tblGrid>")
    body = "".join((
        _w_styled("문서 제목", "Heading1"),
        _w_para("머리 문단이다. 이 문서는 데이터 표 하나를 담는다."),
        "<w:tbl>" + grid
        + "<w:tr>" + _w_span(2, _w_styled("Standard B – 선언된 전폭 제목",
                                          "Heading3")) + "</w:tr>"
        + "<w:tr>" + _w_cell(_w_para("A")) + _w_cell(_w_para("B"))
        + "</w:tr>"
        + "<w:tr>" + _w_cell(_w_para("C")) + _w_cell(_w_para("D"))
        + "</w:tr></w:tbl>",
    ))
    where = os.path.join(tempfile.gettempdir(), "w2m_emitted")
    os.makedirs(where, exist_ok=True)
    path = os.path.join(where, "f30.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", _W_TYPES)
        zf.writestr("_rels/.rels", _W_RELS)
        zf.writestr("word/styles.xml", _W_STYLES)
        zf.writestr("word/document.xml", _W_HEAD + body + _W_TAIL)
    return path


def _lines(path: str):
    markdown, _ = convert(path)
    body = markdown.split("---", 2)[-1]
    return tuple(line for line in body.split("\n")
                 if line.strip() and not line.startswith("[Page_"))


def check_f30() -> int:
    """F-30 — 꺼낸 전폭 행의 **선언** 제목이 `#` 으로 나간다."""
    got = _lines(_f30_doc())
    print()
    print("## 증인 — F-30 (꺼낸 전폭 행의 선언 제목)")
    for line in got:
        print("   %s" % line)
    if got != F30:
        print()
        print("실패 — 줄이 %s 다 (기대 %s)" % (list(got), list(F30)))
        return 1
    return 0


# ── F-79 증인의 기댓값. **글자로 적는다** ────────────────────────────
F79 = (
    "머리 문단이다. 이 문서는 데이터 표 하나와 인용 둘을 담는다.",
    "1\\. 꺼낸 전폭 행",
    "| A | B |",
    "| --- | --- |",
    "| C | D |",
    "> \\* 굵은 인용",
    "> \\* * * *",
)

_W_QUOTE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:styles xmlns:w="http://schemas.openxmlformats.org/'
            'wordprocessingml/2006/main">'
            '<w:style w:styleId="Quote"><w:name w:val="Quote"/></w:style>'
            '</w:styles>')


def _w_quote(body: str, bold: bool) -> str:
    rpr = "<w:rPr><w:b/></w:rPr>" if bold else ""
    return ('<w:p><w:pPr><w:pStyle w:val="Quote"/></w:pPr><w:r>' + rpr
            + '<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % body)


def _f79_doc() -> str:
    """F-79 증인 — 꺼낸 전폭 행 하나와 인용 둘. 셋 다 줄 머리가 블록 표지다."""
    grid = ('<w:tblGrid><w:gridCol w:w="2000"/><w:gridCol w:w="2000"/>'
            "</w:tblGrid>")
    body = "".join((
        _w_para("머리 문단이다. 이 문서는 데이터 표 하나와 인용 둘을 담는다."),
        "<w:tbl>" + grid
        + "<w:tr>" + _w_span(2, _w_para("1. 꺼낸 전폭 행")) + "</w:tr>"
        + "<w:tr>" + _w_cell(_w_para("A")) + _w_cell(_w_para("B"))
        + "</w:tr>"
        + "<w:tr>" + _w_cell(_w_para("C")) + _w_cell(_w_para("D"))
        + "</w:tr></w:tbl>",
        _w_quote("* 굵은 인용", bold=True),
        _w_quote("* * * *", bold=False),
    ))
    where = os.path.join(tempfile.gettempdir(), "w2m_emitted")
    os.makedirs(where, exist_ok=True)
    path = os.path.join(where, "f79.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", _W_TYPES)
        zf.writestr("_rels/.rels", _W_RELS)
        zf.writestr("word/styles.xml", _W_QUOTE)
        zf.writestr("word/document.xml", _W_HEAD + body + _W_TAIL)
    return path


def check_f79() -> int:
    """F-79 — 줄 머리가 블록 표지인 글자가 **본문으로** 나간다."""
    got = _lines(_f79_doc())
    print()
    print("## 증인 — F-79 (줄 머리 이스케이프)")
    for line in got:
        print("   %s" % line)
    if got != F79:
        print()
        print("실패 — 줄이 %s 다 (기대 %s)" % (list(got), list(F79)))
        return 1
    return 0


def main(argv=()) -> int:
    total = bad = broken = 0
    docs = _docs(argv)
    for src in docs:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(src))[:-len(".docx")]
        # **검사 입력을 산출물에서 끊는다** (D-23)
        #
        # 변환이 터지면 그 문서만 **실패로 세고 넘어간다.** 터진 자리에서
        # 멈추면 뒤의 문서를 아무도 재지 않는다 — 겨눈 집합이 믿을 수 없는
        # 입력일 때 그렇다. 판정은 바뀌지 않는다 (터짐 → 여전히 빨간불)
        try:
            markdown, _ = convert(src)
        except Exception as exc:                            # noqa: BLE001
            broken += 1
            print("%-28s **변환 실패** %s" % (case[:28], type(exc).__name__))
            continue
        seen, lost = _check(case, src, markdown)
        total += seen
        bad += lost
    print()
    # **분모를 가려 찍는다** — 문서 집합의 셈과 합성 증인의 셈을 한 수로
    # 뭉치면 보고가 어긋난다
    print("I8 — %s · 문서 %d개 · 잎 %d개 중 %s%s"
          % ("겨눈 집합" if argv else "상시 집합", len(docs), total,
             "전부 보존" if not bad else "**%d개 어긋남**" % bad,
             "" if not broken else "  (변환 실패 %d개)" % broken))
    # **증인을 `or` 뒤에 두지 않는다.** 앞의 셈이 0 이 아니면 `or` 가
    # 증인을 **부르지도 않는다** — 문서 집합에 거짓 경보가 하나라도 있는
    # 동안 증인은 아무것도 지키지 못하고, 그 사이 증인이 겨눈 규칙이
    # 깨져도 이 검사는 같은 줄만 찍는다. 둘을 각각 부른 뒤 합친다
    witness = check_witness() + check_f30() + check_f79()
    print()
    print("합성 증인 3종 — %s"
          % ("전부 통과" if not witness else "**%d종 어긋남**" % witness))
    return 1 if bad or broken or witness else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
