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

## 합성 증인은 여기 두지 않는다 (F-82 · Q-109)

이 검사는 상시 집합에서 **이미 빨간불**이다 (F-75 — 머리말·꼬리말 안의
표 칸). 그 안에 둔 합성 증인은 어긋나도 **종료 코드를 바꾸지 못한다** —
이빨이 없다 (F-82). 그래서 여기 있던 증인 셋 — U-2 규칙 ② · F-30 · F-79 —
을 초록 검사기 `invariants.py` 의 증인 ⑥⑦⑧ 로 옮겼다. 입력 문서와 기댓값은
그대로다.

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
import unicodedata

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
    return 1 if bad or broken else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
