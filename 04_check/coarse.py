# -*- coding: utf-8 -*-
"""개략 기준 대조 — **줄 단위로 재지 않는 답안**을 쓰는 방법.

`00_test/sample/sample.md` 는 문서와 함께 들어온 답안이고 손으로 쓴
`*.golden.md` 네 개와 **성격이 다르다.** 원문과 어긋나는 자리가 있고
(DECISIONS 의 측정표), 표기 관례도 `gold_guide.md` 와 다르다. 줄 단위로 대면
그 차이가 전부 우리 결함으로 세어진다.

그래서 **줄 단위 대조에서 빼고**(`04_check/golden.py` 는 `*.golden.md` 만
본다) 여기서 **구조만** 본다. 세 가지다.

```text
상대 계층    제목 간 부모-자식 관계      절대 수준 · 뿌리 제목 · 끝 구두점 무시
블록 종류    제목·본문·표·목록·그림·캡션   글자 무시
캡션 귀속    캡션과 대상의 짝            캡션 글자 · 위(아래) 무시
```

## 왜 이 셋인가

청킹에 필요한 것이 이 셋이다. **어느 절에 속하는가**(상대 계층), **무엇으로
읽히는가**(블록 종류), **그림·표가 자기 설명을 가지는가**(캡션 귀속).
글자와 공백과 절대 수준은 청킹을 바꾸지 않는다.

## 빈 줄 관례를 지운다

블록을 빈 줄로 끊되 **제목·본문·캡션은 줄 하나를 블록 하나로** 센다. 답안은
문단 사이 빈 줄을 두지 않은 자리가 둘 있고(`gold_guide §3` 은 두라고 한다),
그것은 개략 기준이 묻는 것이 아니다. 표·목록·그림은 덩어리로 센다.

## 제외 목록

답안이 **원문과 어긋난 자리**는 비교에서 뺀다. 빼는 자리와 사유를 매번
출력한다 — 숨기면 제외 목록이 자란다.

    PYTHONPATH=03_src python3 04_check/coarse.py
"""

from __future__ import annotations

import collections
import difflib
import glob
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, materialize, parse            # noqa: E402
from word2md.dla import pipeline, walk                  # noqa: E402
from word2md.ir1 import tree                            # noqa: E402

_HEAD = re.compile(r"^(#{1,6})\s+(.*)$")
_MARK = re.compile(r"\*{1,3}|`|~~")
# 캡션 접두어. `dla/captions.py` 의 `_PATTERN` 과 같은 것을 쓴다 — 다른 목록을
# 적으면 두 곳이 갈린다
_CAPTION = re.compile(r"^\s*(표|그림|Table|Figure|도|사진)\s*\d")
_LIST = re.compile(r"^\s*([-*+]|\d+\.)\s")
# 그림 참조. 우리는 Markdown 표기, 답안은 다른 도구의 표기를 쓴다. **둘 다
# 그림으로 센다** — 표기는 개략 기준이 묻는 것이 아니다
_IMAGE = re.compile(r"^\s*(!\[[^\]]*\]\([^)]*\)|\[img\([^)]*\)\])\s*$")
_MATH = re.compile(r"^\s*\$\$?.*\$\$?\s*$")


def _flat(text: str) -> str:
    return "".join(_MARK.sub("", unicodedata.normalize("NFC", text)).split())


def _bare(text: str) -> str:
    """제목 글자의 **끝 구두점을 지운다.** `Abstract :` 와 `Abstract` 가 같다."""
    body = _flat(text)
    while body and unicodedata.category(body[-1]).startswith("P"):
        body = body[:-1]
    return body


class Block:
    """블록 하나. 종류와 글자와 어디서 왔는지."""

    def __init__(self, kind, text, line, level=0, math=False):
        self.kind = kind
        self.text = text
        self.line = line
        self.level = level
        self.math = math
        self.ident = ""         # 노드 id (있으면)

    def __repr__(self):
        return "%s %r" % (self.kind, self.text[:24])


def _blocks(page: str):
    """Markdown → 블록 열. **빈 줄 관례를 지운다** (모듈 설명 참조)."""
    lines = page.splitlines()
    out = []
    index = 0
    # frontmatter 는 블록이 아니다 — 메타데이터이고 답안에는 없다
    if lines and lines[0].strip() == "---":
        for cut in range(1, len(lines)):
            if lines[cut].strip() == "---":
                index = cut + 1
                break
    while index < len(lines):
        raw = lines[index]
        body = raw.strip()
        if not body:
            index += 1
            continue
        found = _HEAD.match(body)
        if found:
            out.append(Block("제목", found.group(2), index + 1,
                             level=len(found.group(1))))
            index += 1
            continue
        if body.startswith("|"):
            start = index
            while index < len(lines) and lines[index].strip().startswith("|"):
                index += 1
            out.append(Block("표", "\n".join(lines[start:index]), start + 1))
            continue
        if _LIST.match(raw):
            start = index
            while index < len(lines) and _LIST.match(lines[index]):
                index += 1
            out.append(Block("목록", "\n".join(lines[start:index]), start + 1))
            continue
        if _IMAGE.match(body):
            out.append(Block("그림", body, index + 1))
            index += 1
            continue
        kind = "캡션" if _CAPTION.match(_MARK.sub("", body)) else "본문"
        out.append(Block(kind, body, index + 1,
                         math=bool(_MATH.match(body))))
        index += 1
    return out


# **답안이 원문과 어긋난 자리.** 비교에서 뺀다 — 사유와 함께 매번 출력한다.
# DECISIONS 의 측정표(`sample 답안은 채점 오라클이 아니다`)와 같은 목록이고,
# 7 번은 이 검사를 쓰면서 **새로 측정된** 것이다.
EXCLUDE = (
    ("답안", "4. `Table 2.` 는 원문에서 **그림**이다. 답안이 그림 속 표를 "
             "글자로 옮겨 적었다",
     lambda b: b.kind == "표" and "현용U00" in _flat(b.text)),
    ("답안", "4. 같은 그림의 참조를 답안이 **다른 자리**에 뒀다 "
             "(원문 `body[19]` — `Table 2.` 캡션 뒤)",
     lambda b: b.kind == "그림" and "image2.png" in b.text),
    ("우리", "4. 위와 짝. 자리가 답안 쪽 문제이므로 **양쪽을 뺀다**",
     lambda b: b.kind == "그림" and "img002.png" in b.text),
    ("우리", "6. 답안이 문서 끝 설명 1 줄을 적지 않았다",
     lambda b: b.kind == "본문" and "다음과같이계산할수있다" in _flat(b.text)),
    ("우리", "6. 답안이 문서 끝 수식 2 개를 적지 않았다",
     lambda b: b.math),
    ("우리", "7. **새로 측정됨** — 답안이 결재란 셀 글자를 적지 않았다",
     lambda b: b.kind == "본문" and _flat(b.text) in ("팀장", "담당임원")),
)

# 글자를 비교하지 않으므로 **영향이 없는** 답안 오류. 적어만 둔다.
NO_EFFECT = (
    "1. `Table 1.` 캡션 글자가 원문과 다르다 — 캡션 글자를 비교하지 않는다",
    "2. `Figure 1.` 캡션 글자가 원문과 다르다 — 같은 이유",
    "3. `Table 1.` 첫 머리칸에 없는 글자(`구분`)를 적었다 — 칸을 비교하지 않는다",
    "5. 비고 셀의 오기(`Can 등` / 원문 `Can 통`) — 글자를 비교하지 않는다",
)


def _sift(blocks, side: str):
    """제외 목록을 적용한다. `(남은 블록, 뺀 것의 사유별 수)`."""
    kept = []
    dropped = collections.Counter()
    for block in blocks:
        why = next((w for s, w, hit in EXCLUDE if s == side and hit(block)),
                   None)
        if why is None:
            kept.append(block)
        else:
            dropped[why] += 1
    return kept, dropped


def _parent(blocks):
    """제목마다 **부모 제목의 글자**. 뿌리는 `None`.

    절대 수준을 쓰지 않는다 — 수준은 부모를 찾는 데만 쓰고 비교에는 **부모가
    누구인가**만 쓴다. 그래서 문서 전체가 한 단 깊어도 결과가 같다.
    """
    stack = []
    out = {}
    for block in blocks:
        if block.kind != "제목":
            continue
        while stack and stack[-1][0] >= block.level:
            stack.pop()
        out[_bare(block.text)] = stack[-1][1] if stack else None
        stack.append((block.level, _bare(block.text)))
    return out


def _unroot(want, got):
    """**뿌리 제목을 무시한다.**

    답안은 파일 이름을 `#` 로 쓰고 그 아래를 전부 `##` 로 둔다. 우리는 표지
    제목을 frontmatter 에 두므로 그 제목이 없다. 한쪽에만 있는 **뿌리**는
    비교에서 빼고, 그것을 부모로 가리키던 제목은 부모가 `None` 이 된다.
    """
    roots = [k for k, v in want.items() if v is None]
    only = [k for k in roots if k not in got]
    if len(roots) == 1 and len(only) == 1:
        gone = only[0]
        want = {k: (None if v == gone else v)
                for k, v in want.items() if k != gone}
    return want, got


def _reach(blocks):
    """블록마다 **자기 위쪽 제목의 경로**. 제목 하나가 어긋나면 그 아래가 전부
    어긋나므로, 어긋남의 **도달 범위**를 재는 데 쓴다.

    기준 1(상대 계층)은 제목 간 관계를 **한 번** 센다. 이 값은 같은 어긋남이
    **몇 문단에 미치는가**이고, 청킹에서 실제로 손해가 나는 양이다. 둘은 다른
    것을 재므로 함께 낸다 — 기준 1 의 합계에는 넣지 않는다.
    """
    stack = []
    out = {}
    for block in blocks:
        if block.kind == "제목":
            while stack and stack[-1][0] >= block.level:
                stack.pop()
            stack.append((block.level, _bare(block.text)))
            continue
        key = _flat(block.text)
        if key and key not in out:
            out[key] = tuple(name for _, name in stack)
    return out


def _captions(blocks):
    """대상마다 **인접 캡션이 있는가**. `(종류, 순번) → 참/거짓`.

    위인지 아래인지 묻지 않는다 — 자리는 관례이고(`gold_guide §6`) 개략
    기준이 묻는 것은 **짝이 있는가**다. 캡션 글자도 보지 않는다.
    """
    out = {}
    count = collections.Counter()
    for index, block in enumerate(blocks):
        if block.kind not in ("표", "그림"):
            continue
        count[block.kind] += 1
        near = [blocks[i] for i in (index - 1, index + 1)
                if 0 <= i < len(blocks)]
        out[(block.kind, count[block.kind])] = any(b.kind == "캡션"
                                                   for b in near)
    return out


def _ids(case: str):
    """우리 출력의 블록에 **IR₁ 노드 경로**를 붙이기 위한 글자 → 경로."""
    src = os.path.join(ROOT, "00_test", case, case + ".docx")
    if not os.path.exists(src):
        return {}
    doc = parse.parse(src)
    out = pipeline.run(doc)
    done = materialize.apply(out.refined, out.tables, walk.tables(doc))
    emit.render(doc, out, done)          # 미디어 번호를 매기는 쪽과 같은 경로
    found = {}
    for node in tree.build(done.nodes).nodes():
        key = _flat(node.text)
        if key and key not in found:
            found[key] = node.path
    return found


def _mark(blocks, ids):
    for block in blocks:
        block.ident = ids.get(_flat(block.text), "md:%d" % block.line)


def _report(case: str, want_page: str, got_page: str) -> int:
    want_all, got_all = _blocks(want_page), _blocks(got_page)
    want, lost_w = _sift(want_all, "답안")
    got, lost_g = _sift(got_all, "우리")
    _mark(got, _ids(case))

    print("══ %s — 개략 기준" % case)
    print("   블록 %d(답안) · %d(우리). 제외 뒤 %d · %d"
          % (len(want_all), len(got_all), len(want), len(got)))
    print()
    print("   ── 제외한 자리 (답안이 원문과 어긋난 곳) ──")
    for side, book in (("답안", lost_w), ("우리", lost_g)):
        for why in sorted(book):
            print("      %s %d블록  %s" % (side, book[why], why))
    for line in NO_EFFECT:
        print("      영향 없음     %s" % line)
    print()

    bad = 0

    # 1. 상대 계층
    pw, pg = _unroot(_parent(want), _parent(got))
    same = sorted(set(pw) & set(pg))
    hit = [k for k in same if pw[k] == pg[k]]
    wrong = [k for k in same if pw[k] != pg[k]]
    extra = sorted(set(pg) - set(pw))
    missing = sorted(set(pw) - set(pg))
    print("   ── 상대 계층 (제목 간 부모-자식) ──")
    print("      일치 %d · 부모 다름 %d · 우리만 있는 제목 %d · "
          "답안만 있는 제목 %d"
          % (len(hit), len(wrong), len(extra), len(missing)))
    place = {_bare(b.text): b for b in got if b.kind == "제목"}
    for key in wrong:
        node = place.get(key)
        print("      **부모 다름** %-22s 답안 %r / 우리 %r   %s"
              % (key[:22], pw[key], pg[key],
                 node.ident if node else "?"))
    for key in extra:
        node = place.get(key)
        print("      **우리만** %-25s 부모 %r   %s"
              % (key[:25], pg[key], node.ident if node else "?"))
    for key in missing:
        print("      **답안만** %-25s 부모 %r" % (key[:25], pw[key]))
    bad += len(wrong) + len(extra) + len(missing)

    # 참고 — 같은 어긋남의 **도달 범위**. 뿌리 한 단은 빼고 센다
    rw, rg = _reach(want), _reach(got)
    pairs = [k for k in rg if k in rw]
    far = [k for k in pairs
           if rg[k] != rw[k] and rw[k][-len(rg[k]):] != rg[k]]
    print("      참고 — 문단 기준 도달 범위: 짝지은 블록 %d 중 **%d 블록**이 "
          "다른 절에 든다 (뿌리 단수만 다른 것은 뺐다)"
          % (len(pairs), len(far)))
    for key in far[:6]:
        node = next((b for b in got if _flat(b.text) == key), None)
        print("           %-26r 답안 %s / 우리 %s   %s"
              % (key[:26], " / ".join(rw[key]) or "(뿌리)",
                 " / ".join(rg[key]) or "(뿌리)",
                 node.ident if node else "?"))

    # 2. 블록 종류
    print()
    print("   ── 블록 종류 ──")
    kinds_w = [b.kind for b in want]
    kinds_g = [b.kind for b in got]
    rows = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(
            None, kinds_w, kinds_g).get_opcodes():
        if tag == "equal":
            continue
        rows.append((tag, want[i1:i2], got[j1:j2]))
    agree = sum(1 for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(
        None, kinds_w, kinds_g).get_opcodes()
        if tag == "equal" for _ in range(i2 - i1))
    print("      일치 %d / %d · 불일치 덩어리 %d"
          % (agree, max(len(kinds_w), len(kinds_g)), len(rows)))
    for tag, left, right in rows:
        print("      **%s** 답안 %s / 우리 %s"
              % (tag, [b.kind for b in left] or "없음",
                 [b.kind for b in right] or "없음"))
        for block in right:
            print("           우리 %-6s %-28r %s"
                  % (block.kind, _flat(block.text)[:28], block.ident))
        for block in left:
            print("           답안 %-6s %-28r md:%d"
                  % (block.kind, _flat(block.text)[:28], block.line))
    bad += sum(max(len(l), len(r)) for _, l, r in rows)

    # 3. 캡션 귀속
    print()
    print("   ── 캡션 귀속 ──")
    cw, cg = _captions(want), _captions(got)
    keys = sorted(set(cw) | set(cg))
    hit = [k for k in keys if cw.get(k) == cg.get(k)]
    print("      일치 %d / %d" % (len(hit), len(keys)))
    for key in keys:
        if cw.get(key) == cg.get(key):
            continue
        print("      **다름** %s %d번째 — 답안 %s / 우리 %s"
              % (key[0], key[1],
                 "짝 있음" if cw.get(key) else "짝 없음",
                 "짝 있음" if cg.get(key) else "짝 없음"))
    bad += len(keys) - len(hit)

    print()
    print("   불일치 합 %d건" % bad)
    return bad


def _cases():
    """개략 기준으로만 보는 답안 — `00_test/<이름>/<이름>.md`."""
    out = []
    for here in sorted(glob.glob(os.path.join(ROOT, "00_test", "*", "*.md"))):
        case = os.path.basename(os.path.dirname(here))
        if os.path.basename(here) != case + ".md":
            continue
        if not os.path.exists(os.path.join(os.path.dirname(here),
                                           case + ".docx")):
            continue
        out.append((case, here))
    return out


def main(argv=()) -> int:
    cases = _cases()
    if not cases:
        print("개략 기준 답안이 없다")
        return 0
    bad = 0
    for case, key in cases:
        mine = os.path.join(ROOT, "08_output", "md", case, case + ".md")
        if not os.path.exists(mine):
            print("%-20s 출력 없음 — 08_output/regen_md.sh 를 돌린다" % case)
            return 1
        with open(key, encoding="utf-8") as handle:
            want = handle.read()
        with open(mine, encoding="utf-8") as handle:
            got = handle.read()
        bad += _report(case, want, got)
        print()
    print("**개략 기준이다.** 글자·공백·절대 수준·표기 관례를 묻지 않는다 —")
    print("그것을 묻는 것은 `*.golden.md` 를 보는 `04_check/golden.py` 다.")
    print("불일치 %d건" % bad)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
