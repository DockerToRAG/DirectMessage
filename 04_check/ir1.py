# -*- coding: utf-8 -*-
"""IR₁ 동결 — **최종 순서와 묶음 구조가 조용히 바뀌지 않는지 본다.**

`04_check/labels.py` 가 DLA 의 라벨을 지키고, 이 검사는 **Materialize 를
거친 뒤의 트리**를 지킨다. 층이 다르고 바뀌는 이유도 다르다.

```
labels.py   case | path | tag | detail | attrs        DLA 산출물
ir1.py      case | 깊이 | 종류 | path | attrs          **순서와 구조**
```

## 담는 것과 담지 않는 것

**담는다** — 트리 순회 순서, 묶음 깊이, 묶음 종류, 경로, 그리고 Materialize 가
붙인 `attrs`.

**담지 않는다** — `tag`·`detail`·DLA 가 붙인 `attrs`. 그것은 `labels.py` 의
일이다. 여기 넣으면 DLA 가 바뀔 때마다 이 스냅샷이 같이 흔들려 **무엇이
바뀌었는지** 가 흐려진다. `labels.py` 가 `text` 를 뺀 것과 같은 이유다.

글자도 담지 않는다 — 보존은 [I1′](../02_docs/spec/invariants.md#i1)의 일이다.

## 이 검사가 잡는 것

I1′ 은 "기록된 이동만큼만 순서가 달라졌다" 를 본다. 기록을 **함께** 바꾸면
I1′ 은 통과한다. 이 스냅샷은 그때 **결과가 달라졌다는 사실**을 보여 준다.

실측으로 그 자리가 있었다 — 묶음이 캡션을 셀보다 앞으로 끼워 넣던 결함은
글자 수가 같아서 개수 비교로 보이지 않았다. 순서를 전문으로 들고 있으면
`git diff` 가 한 줄씩 보여 준다.

## 합성 증인 — 목록 깊이 (D-142)

스냅샷은 `00_test` 에 있는 꼴만 지키고 묶음의 `level` 은 담지 않는다.
거기 있는 목록에서 `ilvl` 그대로 중첩한 트리와 깊이로 중첩한 트리의 모양이
같으면, 중첩 규칙이 바뀌어도 스냅샷은 초록이다. 그래서 `ilvl` 열과 기대
깊이 열을 **글자로 적은** 증인을 함께 둔다 — 제품 코드에서 유도하지
않는다 (AGENTS §6.5). 깊이는 그 항목을 담은 `list` 묶음의 수에서 1 을 뺀
값이다.

## 갱신

    PYTHONPATH=03_src python3 04_check/ir1.py --update

**갱신할 때는 어느 규칙이 왜 바뀌었는지 커밋 메시지에 적는다.** 적지 못하면
바꾸지 않는다.

사용법:

    PYTHONPATH=03_src python3 04_check/ir1.py
"""

from __future__ import annotations

import glob
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import materialize, parse                  # noqa: E402
from word2md.dla import pipeline, refined, walk         # noqa: E402
from word2md.ir1 import tree                            # noqa: E402

FROZEN = os.path.join(ROOT, "04_check", "snapshots", "ir1.order.txt")

# Materialize 가 붙이는 `attrs`. DLA 의 것은 `labels.py` 가 지킨다.
MINE = ("anchor", "origin_number", "origin_seq", "origin_row", "origin_col",
        "ref_to")

# 목록 깊이 증인 (D-142) — `(ilvl 열, 기대 깊이 열)`. **글자로 적는다.**
# 셋째 줄이 기각된 읽기(앞 항목 깊이 + 1 로만 자르기)를 가른다 — 그 읽기는
# 둘째 항목을 첫째의 자식으로 만든다
DEPTH_WITNESS = (
    ((1, 0, 1), (0, 0, 1)),
    ((0, 2, 1), (0, 1, 1)),
    ((1, 1, 0), (0, 0, 0)),
)


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def _case(path: str) -> str:
    return unicodedata.normalize("NFC",
                                 os.path.basename(path)[:-len(".docx")])


def _mine(node) -> str:
    found = [(key, value) for key, value in node.attrs if key in MINE]
    return ",".join("%s=%s" % kv for kv in found) or "-"


def _walk(group, depth, case, out):
    for member in group.members:
        if isinstance(member, tree.Group):
            out.append("%s | %d | [%s] | %s | -"
                       % (case, depth, member.kind, member.head))
            _walk(member, depth + 1, case, out)
        else:
            out.append("%s | %d | node | %s | %s"
                       % (case, depth, member.path, _mine(member)))


def _depths(group, inside, out):
    """목록 항목마다 **담은 `list` 묶음의 수 − 1** 을 문서 순서로."""
    for member in group.members:
        if isinstance(member, tree.Group):
            _depths(member, inside + (member.kind == "list"), out)
        elif member.tag == "list_item":
            out.append(inside - 1)
    return out


def _witness():
    """목록 깊이 증인 (D-142). 어긋난 줄을 돌려준다.

    한 목록(`numId` 하나)의 본문 항목 열을 `tree.build` 에 넣고, 나온
    트리에서 항목마다 깊이를 읽는다.
    """
    bad = []
    for ilvl, want in DEPTH_WITNESS:
        nodes = tuple(
            refined.Node(path="body[%d]" % index, tag="list_item",
                         detail="ordered", parent="body",
                         attrs=(("lvl", str(level)), ("num_id", "1")))
            for index, level in enumerate(ilvl))
        got = tuple(_depths(tree.build(nodes), 0, []))
        if got != want:
            bad.append("ilvl %s → 깊이 %s (기대 %s)"
                       % (list(ilvl), list(got), list(want)))
    return bad


def _render() -> str:
    out = []
    for path in _docs():
        case = _case(path)
        doc = parse.parse(path)
        labels = pipeline.run(doc)
        done = materialize.apply(labels.refined, labels.tables,
                                 walk.tables(doc),
                                 pages=labels.pages1)
        for move in done.moves:
            out.append("%s | move | %s | %d → %d | %s"
                       % (case, move.id, move.before, move.after,
                          move.reason))
        _walk(done.tree, 0, case, out)
    return "\n".join(out) + "\n"


def _update() -> int:
    text = _render()
    with open(FROZEN, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print("IR₁ 스냅샷 갱신 — %d줄" % len(text.splitlines()))
    print("**어느 규칙이 왜 바뀌었는지 커밋 메시지에 적는다.**")
    return 0


def main(argv) -> int:
    if "--update" in argv:
        return _update()
    bad = _witness()
    if bad:
        print("목록 깊이 증인 (D-142) — **어긋남 %d/%d줄**"
              % (len(bad), len(DEPTH_WITNESS)))
        for line in bad:
            print("   " + line)
    else:
        print("목록 깊이 증인 (D-142) — 맞음 %d/%d줄"
              % (len(DEPTH_WITNESS), len(DEPTH_WITNESS)))
    if not os.path.exists(FROZEN):
        print("IR₁ 스냅샷이 없다. --update 로 만든다")
        return 1
    with open(FROZEN, "r", encoding="utf-8") as handle:
        old = handle.read().splitlines()
    new = _render().splitlines()
    if old == new:
        print("IR₁ 동결 — 같음 (%d줄, %d문서)" % (len(new), len(_docs())))
        return 1 if bad else 0

    print("IR₁ 동결 — **다름** (%d줄 → %d줄)" % (len(old), len(new)))
    shown = 0
    for index in range(max(len(old), len(new))):
        left = old[index] if index < len(old) else "(없음)"
        right = new[index] if index < len(new) else "(없음)"
        if left == right:
            continue
        shown += 1
        if shown <= 12:
            print("   %d행" % (index + 1))
            print("      전 %s" % left)
            print("      후 %s" % right)
    if shown > 12:
        print("   … 외 %d행" % (shown - 12))
    print()
    print("다른 줄 %d개" % shown)
    print("**어느 규칙이 왜 바뀌었는지 적는다.** 적지 못하면 바꾸지 않는다.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
