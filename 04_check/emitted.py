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

## 합성 증인

이 검사는 상시 집합에서 빨간불이었다 (F-75 — 머리말·꼬리말 안의 표 칸이
아래 거름을 빠져나갔다). 빨간 검사 안의 증인은 어긋나도 **종료 코드를 바꾸지
못하므로**(F-82) 여기 있던 증인 셋 — U-2 규칙 ② · F-30 · F-79 — 은 초록
검사기 `invariants.py` 의 증인 ⑥⑦⑧ 로 옮겼다 (Q-109). 거름을 파트 머리로
바꾼 뒤(Q-97) 이 검사가 초록이 됐고, 그 거름을 지키는 증인 하나를 여기 둔다
(`witness`).

## 머리말·꼬리말·메모는 대상이 아니다 — **의도한 손실이다** (D-140)

머리말·꼬리말은 본문에서 **뺀다** — 그 글자는 머리글(frontmatter)의
`page_header` · `page_footer` 가 쓴다. 머리글에 바르게 실렸는지는 이 검사가
보지 않는다 (`reparse` 의 머리말·꼬리말 제품 증인이 본다). 메모(검토
코멘트)는 버린다. IR₁ 에는 남아 있으므로 I1′ 은 만족하고, I8 은 그것을 빼고
본다. 각주·미주는 본문 뒤에 정의로 나오므로 **대상에 넣는다.**

**머리글도 견주는 글에 든다** — Markdown 전체를 펴서 찾으므로, 본문 잎의
글자가 머리글 값(`doc_title` · `page_header` · `page_footer`)과 같으면 본문에서
잃어도 찾은 것으로 셀 수 있다. `doc_title` 부터 있던 한계이고 Q-97 ② 가
머리글에 머리말 글자를 실으면서 넓어졌다.

**거름은 잎 경로의 파트 머리로 한다** — `word/header1.xml[0].r0c0[0]` 의
머리는 `word/header1.xml` 이고, 그 파트의 종류(`ir0.Part.kind` — 관계에서
온다)로 가른다. `container` 로 가르면 파트 안 **표 칸**이 빠져나간다 — 표 칸
문단의 `container` 는 파트 종류가 아니라 `cell` 이다 (F-75 ·
`ir1/tree._part_head` 머리말이 적은 함정). 상시 빨간 잎 6개가 전부 그것이었다.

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
    return doc, labels, result, out


def _lost(leaves, markdown: str):
    """잎 가운데 Markdown 에서 **찾지 못한 것** — `(경로, 글자)` 의 열."""
    page = _flat(markdown)
    cursor = {"body": 0, "notes": 0}
    lost = []
    for family, path, body in leaves:
        where = page.find(body, cursor[family])
        if where < 0:
            lost.append((path, body))
            continue
        cursor[family] = where + len(body)
    return lost


def _check(case: str, src: str, markdown: str):
    doc, labels, result, leaves = _leaves(parse.parse(src))
    del labels, result
    lost = _lost(leaves, markdown)
    print("%-28s 잎 %4d개   %s"
          % (case[:28], len(leaves),
             "보존" if not lost else "**%d개 어긋남**" % len(lost)))
    for path, body in lost[:4]:
        print("     %-24s %r" % (path, body[:46]))
    return len(leaves), len(lost)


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
    where = os.path.join(tempfile.gettempdir(), "w2m_emitted")
    os.makedirs(where, exist_ok=True)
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
    lost = tuple(_lost(leaves, WITNESS_KEEP))
    if lost:
        bad.append("본문을 다 담은 글에서 잃은 잎이 %s 다 (기대 없음)"
                   % list(lost))
    lost = tuple(_lost(leaves, WITNESS_DROP))
    if lost != WITNESS_DROP_LOST:
        bad.append("본문 표 칸을 뺀 글에서 잃은 잎이 %s 다 (기대 %s)"
                   % (list(lost), list(WITNESS_DROP_LOST)))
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
    # **분모를 가려 찍는다** — 어느 집합을 겨눴는지와 문서 수를 함께 찍는다
    print("I8 — %s · 문서 %d개 · 잎 %d개 중 %s%s"
          % ("겨눈 집합" if argv else "상시 집합", len(docs), total,
             "전부 보존" if not bad else "**%d개 어긋남**" % bad,
             "" if not broken else "  (변환 실패 %d개)" % broken))
    # 증인의 수는 위 분모에 넣지 않는다 — 따로 찍는다
    print()
    print("── 합성 증인 (위 수에 넣지 않는다) — 머리말 표 칸 · 메모 · 본문 표 칸"
          " (D-140 · F-75) ──")
    missed = witness()
    for line in missed:
        print("   **증인** %s" % line)
    if not missed:
        print("   증인 통과 — 잎은 본문 둘 · 머리말칸 · 메모글이 없어도 잃지 않음 ·"
              " 본문칸이 없으면 잃음 1")
    return 1 if bad or broken or missed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
