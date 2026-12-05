# -*- coding: utf-8 -*-
"""`DN` 카운터 — 형제 `numId` 가 올려 둔 **앞 수준**을 잇는가 (D-76 · B-08).

## 왜 합성 증인인가

`w:lvlText` 가 `%1.%3` 처럼 **자기보다 얕은 수준**을 가리키는데 그 수준을
같은 `abstractNumId` 의 **다른 `numId`** 가 올려 둔 모양이, `00_test` 20문서에
**0건**이다. 그래서 코퍼스 동결이 변이를 잡지 못한다. 기댓값을 **글자로
적은** 증인이 Red 를 만든다 (§6.5 · `once`·`fields` 와 같은 방식).

판정은 `dla/numbers.label` 한 곳이고 이 검사는 그 라벨만 읽는다.

## 증인 — 기댓값의 근거를 하나씩 적는다

| | 보는 것 | 기댓값의 근거 |
|---|---|---|
| ① | 형제가 앞 수준을 들고 있다 → **잇는다** | Word 평문 정답 — `pc_productivity_vol3 body[344]` 이 `2.1` 이다 |
| ② | `abstractNumId` 가 다르다 → **잇지 않는다** | 추상 정의가 다르면 같은 목록이 아니다 (ECMA-376 `w:abstractNum`) |
| ③ | 형제가 `w:startOverride` 를 선언했다 → **다시 시작한다** | pandoc 정답 `lists_restart_8367.native` — 두 번째 `OrderedList` 의 start 가 1 이다 |
| ④ | 형제의 **깊은** 수준도 다시 시작한다 | Word 평문 정답 — `pc_productivity_vol3 body[551]` 이 `3.1` 이다 (`3.5` 가 아니다) |
| ⑥ | `w:startOverride` 의 **값**으로 시작한다 | 아래에 **셋으로 갈라** 적는다 — 한 오라클이 세 값을 다 떠받치지 않는다 |
| ⑦ | **글자 없는 문단은 번호를 받지 않는다** — 카운터도 올리지 않는다 | Word 의 `TOC` 결과 캐시 — `dtf_annual_2024-25` 가 글자 없는 번호 문단 9개를 목차에 **담지 않고** 제목 번호가 끊김 없이 이어진다 (Q-64) |
| ⑧ | 글자 없는 문단은 **깊은 수준을 다시 시작시키지도** 않는다 | ⑦ **과 같은 정책의 따름**이다 — 번호를 받지 않은 문단은 아무 수준도 시작하지 않았다. **이 자리를 따로 말하는 오라클은 없다** |
| ⑨ | 자기 `numId` 의 `w:startOverride` 선언이 **형제가 올려 둔 값을 이긴다** | 아래에 따로 적는다 |

②③ 은 **고친 규칙이 넘치지 않는지**를 지킨다. ①④ 만 두면 카운터를
`numId` 가 아니라 `abstractNumId` 마다 두는 규칙으로도 초록이 되는데,
그 규칙은 ③ 에서 틀린다 — `w:startOverride` 는 "이 실례는 처음부터" 라는
선언이고, 카운터를 추상 정의마다 두면 그 선언이 묻힌다.

**③ 은 그 선언을 *읽는가*를 묻지 못한다.** ③ 의 `w:startOverride` 값이
`w:start` 와 **같아서**, 선언을 아예 무시해도 라벨이 같다. 그래서 ⑥ 은
값을 `w:start` 와 **다르게** 둔다 — 선언을 읽지 않으면 그 자리에서
`w:start` 가 나와 어긋난다. ③ 과 ⑥ 은 **다른 물음**이다: ③ 은 형제가
이어받지 않는가, ⑥ 은 선언된 값이 그대로 나가는가.

### ⑥ 의 기댓값은 셋이고 **근거가 셋이다**

| 값 | 묻는 것 | 근거 |
|---|---|---|
| `7.` | 덮어쓴 **시작 값**이 그대로 나간다 | pandoc 정답 `lists_level_override.native` — 여섯 `OrderedList` 의 start 가 선언된 `w:startOverride` 값 그대로다 |
| `7.1` | **깊은 수준의 `%1`** 이 그 덮어쓴 값을 쓴다 | **①·②·④** 가 고정한 `%n` 규칙(D-76) — `%n` 은 그 수준의 **현재 카운터**다. **위 `.native` 는 이 자리를 말하지 않는다**: 그 문서의 `w:lvlText` 가 `%1.`·`%2.`·`%3.` 이라 깊은 수준이 얕은 수준을 **가리키지 않는다** |
| `8.` | 그 값에서 **하나씩** 오른다 | ① 과 같은 규칙 — 같은 수준이 다시 나오면 카운터가 1 오른다 |

갈라 적는 까닭: 한 오라클로 셋을 묶으면 **그 오라클을 고치는 사람이
`7.1` 도 같이 바꾼다.** 둘은 다른 사실이다.

**⑤ 는 비워 둔다** — "자기 `numId` 가 그 수준을 올린 적이 있으면 형제보다
자기 것이 이긴다" 를 묻는 자리이고, 그 기댓값이 **B-08 (나)** 에 걸려
있다 (Q-61).

### ⑨ 는 ③ 과 다른 물음이고, **증인이 없으면 지키는 검사가 0종이다**

③ 은 자기 `numId` 가 **그 수준을 올린 뒤**를 묻는다. ⑨ 는 **올린 적이
없는데** `%n` 이 그 수준을 가리키는 자리다 — 거기서 전에는 형제가 올려 둔
값을 썼고, 자기 선언이 묻혔다 (`1.1.2` 앞자리 소실 · F-51).

기댓값의 근거는 **선언이 추측보다 세다**는 것이다 (D-101 이 그 선언을
IR₀ 에 사실로 들고 있다). pandoc 정답 `lists_level_override.native` 가
"선언된 값에서 시작한다" 를 말하지만 **그 문서는 이 모양이 아니다** — 거기
`w:lvlText` 는 `%1.` 꼴이라 깊은 수준이 얕은 수준을 가리키지 않는다.

**코퍼스에 이 모양이 0자리다** — 331경로에서 `%n` 사슬을 타는 자리가 66,
그 가운데 형제 값이 있는 자리가 10, 자기 선언이 **함께** 있는 자리가 **0**
이다 (Q-69 측정). 그러므로 코퍼스 동결로는 이 정책을 지킬 수 없다.

### ⑦⑧ 의 "글자가 없다"

**런 글자를 이어 붙인 평문에 공백 아닌 글자가 하나도 없는 것**이다
(`ir0.Paragraph.text`). 그림·차트·필드만 든 번호 문단이 어느 쪽인지는
**재서 정했다** — 코퍼스 331경로의 번호 붙은 문단에서 그 세 모양이 전부
0개여서 가를 필요가 없었다 (Q-69 측정). 수는 보고에 적는다.

    PYTHONPATH=03_src python3 04_check/numcount.py

끝값: 어긋남이 없으면 0, 있으면 1.
"""

from __future__ import annotations

import os
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                              # noqa: E402
from word2md.dla import numbers as _numbers            # noqa: E402
from word2md.dla import walk as _walk                   # noqa: E402

# ── 기댓값. **글자로 적는다** — 제품 상수에서 유도하지 않는다 ──────────
#
# 증인 ① — `numId` 1 과 2 가 같은 `abstractNumId` 0 을 가리킨다.
# 1 이 얕은 수준을 두 번 올린 뒤 2 가 깊은 수준을 쓴다.
KIN = ("1.", "1.1", "2.", "2.1")
# 증인 ② — `numId` 3 은 `abstractNumId` 1 이다. 앞 수준을 못 봤으므로
# 자기 선언의 `w:start`(= 1)로 채운다
ALIEN = ("1.", "1.1", "2.", "1.1")
# 증인 ③ — `numId` 4 는 `abstractNumId` 0 인데 `w:startOverride` 가 1 이다.
# 형제가 2 까지 올라가 있어도 **처음부터** 센다
RESTART = ("1.", "1.1", "2.", "1.", "1.1")
# 증인 ④ — 형제가 얕은 수준을 올리면 **깊은 수준도** 처음부터다
DEEP = ("1.", "1.1", "2.", "2.1")
# 증인 ⑥ — `numId` 5 는 `abstractNumId` 0 이고 `w:startOverride` 가 **7** 이다.
# 선언된 값에서 시작하고 거기서부터 하나씩 올라간다. 깊은 수준의 `%1` 도
# 그 값을 쓴다. **7 은 `w:start`(= 1)와 다른 수여야 한다** — 같으면 선언을
# 읽지 않아도 라벨이 같아져서 묻는 것이 사라진다
VALUE = ("7.", "7.1", "8.")
# 증인 ⑦ — 가운데 문단에 글자가 없다. 그 문단은 번호를 **받지 않고**
# 라벨이 두 개만 나온다. 카운터를 올렸다면 뒤 문단이 `3.` 이 된다
BLANK = ("1.", "2.")
# 증인 ⑧ — 글자 없는 얕은 수준 문단이 깊은 수준을 다시 시작시키지 않는다.
# 시작시켰다면 마지막이 `1.1` 이 된다
BLANK_DEEP = ("1.", "1.1", "1.2")
# 증인 ⑨ — `numId` 5 가 얕은 수준을 **한 번도 올리지 않은 채** 깊은 수준을
# 쓴다. 그 수준에 `w:startOverride` 가 **7** 로 선언돼 있으므로 `%1` 은 7 이다.
# 형제(`numId` 1)가 그 수준을 2 까지 올려 두었어도 **선언이 이긴다** —
# 형제 값을 쓰면 `2.1` 이 된다
DECLARED = ("1.", "2.", "7.1")

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
HEAD = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document %s><w:body>' % W)
TAIL = "</w:body></w:document>"
TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
         '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
         'content-types"><Default Extension="xml" ContentType='
         '"application/xml"/><Override PartName="/word/document.xml" '
         'ContentType="application/vnd.openxmlformats-officedocument.'
         'wordprocessingml.document.main+xml"/></Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
        '2006/relationships"><Relationship Id="rId1" Type="http://schemas.'
        'openxmlformats.org/officeDocument/2006/relationships/'
        'officeDocument" Target="word/document.xml"/></Relationships>')

# 두 수준만 선언한다. 얕은 수준은 `%1.`, 깊은 수준은 `%1.%2` —
# **깊은 수준이 얕은 수준을 가리키는 것**이 이 검사가 보는 모양이다
LEVELS = ('<w:lvl w:ilvl="0"><w:start w:val="1"/>'
          '<w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/></w:lvl>'
          '<w:lvl w:ilvl="1"><w:start w:val="1"/>'
          '<w:numFmt w:val="decimal"/><w:lvlText w:val="%1.%2"/></w:lvl>')
NUMBERING = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<w:numbering %s>'
             '<w:abstractNum w:abstractNumId="0">%s</w:abstractNum>'
             '<w:abstractNum w:abstractNumId="1">%s</w:abstractNum>'
             '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
             '<w:num w:numId="2"><w:abstractNumId w:val="0"/></w:num>'
             '<w:num w:numId="3"><w:abstractNumId w:val="1"/></w:num>'
             '<w:num w:numId="4"><w:abstractNumId w:val="0"/>'
             '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/>'
             '</w:lvlOverride></w:num>'
             '<w:num w:numId="5"><w:abstractNumId w:val="0"/>'
             '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="7"/>'
             '</w:lvlOverride></w:num>'
             '</w:numbering>' % (W, LEVELS, LEVELS))


def para(num_id: str, ilvl: int, body: str) -> str:
    return ('<w:p><w:pPr><w:numPr><w:ilvl w:val="%d"/>'
            '<w:numId w:val="%s"/></w:numPr></w:pPr>'
            '<w:r><w:t xml:space="preserve">%s</w:t></w:r></w:p>'
            % (ilvl, num_id, body))


def made(name: str, body: str) -> str:
    """최소 `.docx` 를 임시 자리에 쓴다. 저장소에 파일을 넣지 않는다."""
    where = os.path.join(tempfile.gettempdir(), "w2m_numcount")
    os.makedirs(where, exist_ok=True)
    path = os.path.join(where, name + ".docx")
    with zipfile.ZipFile(path, "w") as handle:
        handle.writestr("[Content_Types].xml", TYPES)
        handle.writestr("_rels/.rels", RELS)
        handle.writestr("word/document.xml", HEAD + body + TAIL)
        handle.writestr("word/numbering.xml", NUMBERING)
    return path


def labels(path: str):
    """그 문서의 `DN` 라벨 글자를 문서 순서로."""
    doc = parse.parse(path)
    sites = _walk.paragraphs(doc) + _walk.parts(doc)
    return tuple(one.text for one in _numbers.label(doc, sites))


def witness(bad: list, name: str, plan: tuple, want: tuple) -> None:
    got = labels(made(name, "".join(para(n, i, t) for n, i, t in plan)))
    print("%-28s 라벨 %s" % ("증인 " + name, list(got)))
    if got != want:
        bad.append("증인 %s — 라벨이 %s 다 (기대 %s)"
                   % (name, list(got), list(want)))


def main() -> int:
    bad: list = []
    print("%-28s %s" % ("증인", "결과"))
    # ① 형제가 앞 수준을 들고 있다
    witness(bad, "① 형제 이어짐",
            (("1", 0, "A"), ("1", 1, "B"), ("1", 0, "C"), ("2", 1, "D")),
            KIN)
    # ② 다른 추상 정의는 잇지 않는다
    witness(bad, "② 다른 추상 정의",
            (("1", 0, "A"), ("1", 1, "B"), ("1", 0, "C"), ("3", 1, "D")),
            ALIEN)
    # ③ `w:startOverride` 를 선언한 형제는 다시 시작한다
    witness(bad, "③ 재시작 선언",
            (("1", 0, "A"), ("1", 1, "B"), ("1", 0, "C"),
             ("4", 0, "D"), ("4", 1, "E")),
            RESTART)
    # ④ 형제의 깊은 수준도 다시 시작한다
    witness(bad, "④ 깊은 수준 재시작",
            (("1", 0, "A"), ("2", 1, "B"), ("1", 0, "C"), ("2", 1, "D")),
            DEEP)
    # ⑥ `w:startOverride` 의 **값**으로 시작한다
    witness(bad, "⑥ 재시작 값",
            (("5", 0, "A"), ("5", 1, "B"), ("5", 0, "C")),
            VALUE)
    # ⑦ 글자 없는 문단은 번호를 받지 않는다
    witness(bad, "⑦ 글자 없는 문단",
            (("1", 0, "A"), ("1", 0, ""), ("1", 0, "C")),
            BLANK)
    # ⑧ 글자 없는 문단은 깊은 수준을 다시 시작시키지 않는다
    witness(bad, "⑧ 글자 없음 · 깊은 수준",
            (("1", 0, "A"), ("1", 1, "B"), ("1", 0, ""), ("1", 1, "C")),
            BLANK_DEEP)
    # ⑨ 자기 `numId` 의 선언이 형제가 올려 둔 값을 이긴다
    witness(bad, "⑨ 선언이 형제를 이긴다",
            (("1", 0, "A"), ("1", 0, "B"), ("5", 1, "C")),
            DECLARED)

    print()
    if bad:
        for one in bad:
            print("  " + one)
        print("증인 8 · 어긋남 %d건" % len(bad))
        return 1
    print("증인 8 · 어긋남 0건")
    return 0


if __name__ == "__main__":
    sys.exit(main())
