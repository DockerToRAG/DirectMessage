# -*- coding: utf-8 -*-
"""IR₀ 의 모든 블록이 **IR₁ 트리에 정확히 한 번** 나타난다 (F-29).

## 왜 I8 과 I1′ 로 모자랐나

`I8`(`emitted.py`)은 분모가 **트리 잎**이다 — 트리에 들어오지 못한 블록은
잎이 아니므로 **분모에서 빠진다.** `I2` 도 같은 분모를 쓰고(`invariants.py`),
그래서 `라벨 없음` 이라고 말한다 — 라벨은 있고 트리에 없는 것인데 메시지가
라벨 탓으로 읽혔다. 그것이 `F-15` 의 증상 기술이 된 경위다.

`I1′` 의 `(c)` 는 `최종 열 ↔ 트리 잎` 을 본다. 그것이 F-29 를 잡지만 외부
문서에서 `invariants.py` 가 상시 빨간불이라 **새 위반이 가려져** 있었다.

## 왜 합성 증인이 필요한가

우리 11 문서는 `w:sdt` 로 감싼 본문 블록이 **0 건**이다. `04_check` 는
`00_test/**/*.docx` 만 보므로 (D-25) 코퍼스 전수만으로는 **초록**이고 변이를
잡지 못한다. 그래서 기댓값을 **글자로 적은** 증인을 함께 둔다 (§6.5).

    PYTHONPATH=03_src python3 04_check/once.py
"""

from __future__ import annotations

import collections
import glob
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, materialize, parse          # noqa: E402
from word2md.ir1 import tree                         # noqa: E402
from word2md.dla import pipeline, walk               # noqa: E402

# 증인의 기댓값. **글자로 적는다** — 제품 코드에서 유도하지 않는다
WITNESS = ("body[0]", "body[1]sdt[0]")
# 순서 증인 (F-31). `sdt` 가 본문 사이에 끼어도 **문서 순서**여야 한다
ORDER = ("body[0]sdt[0]", "body[0]sdt[1]sdt[0]", "body[0]sdt[2]", "body[1]")


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def leaves(group, out):
    for member in group.members:
        if hasattr(member, "members"):
            leaves(member, out)
        else:
            out.append(member.path)
    return out


def once(doc):
    """`(최종 열 경로, 트리 잎 경로)`."""
    labels = pipeline.run(doc)
    done = materialize.apply(labels.refined, labels.tables,
                             walk.tables(doc), pages=labels.pages1)
    return ([node.path for node in done.nodes],
            leaves(tree.build(done.nodes), []))


def witness(bad: list) -> None:
    """`w:sdt` 로 감싼 문단 하나. 기대는 **잎 둘, 각각 한 번**이다.

        body = ( Paragraph("바깥"), Sdt(blocks=(Paragraph("안쪽"),)) )

    고치기 전에는 트리 잎이 `['body[0]']` 하나였다 — `tree.build` 가
    `by_parent["body"]` 만 거두고 `Sdt` 안 블록의 부모는 `body[1]sdt` 다.
    """
    doc = ir0.Document(body=(
        ir0.Paragraph(inlines=(ir0.Run(text="바깥"),)),
        ir0.Sdt(blocks=(ir0.Paragraph(inlines=(ir0.Run(text="안쪽"),)),)),
    ), source="witness")
    seq, got = once(doc)
    print("%-28s 최종 열 %d · 트리 잎 %d" % ("증인 sdt", len(seq), len(got)))
    for path in WITNESS:
        if got.count(path) != 1:
            bad.append("증인 — %r 가 트리 잎에 %d 번 있다 (기대 1). 잎 %s"
                       % (path, got.count(path), got))
    extra = [p for p in got if p not in WITNESS]
    if extra:
        bad.append("증인 — 기대에 없는 잎 %s" % extra)


def order(bad: list) -> None:
    """`sdt` 가 본문 사이에 끼었을 때 **문서 순서**인가 (F-31).

        body = ( Sdt(( "A", Sdt(("B",)), "C" )), "D" )

    고치기 전에는 `refined._sort_key` 가 `body[0]sdt[0]` 의 머리를
    `bodysdt` 로 만들어 `head == "body"` 가 아니게 했고, 그래서 **rank 99**
    로 본문 전체 뒤로 밀렸다. 중첩은 `bodysdtsdt` 가 되어 또 뒤로 갔다.
    `I1′ (a)` 가 잡는 것과 같은 어긋남이다.
    """
    doc = ir0.Document(body=(
        ir0.Sdt(blocks=(
            ir0.Paragraph(inlines=(ir0.Run(text="A"),)),
            ir0.Sdt(blocks=(ir0.Paragraph(inlines=(ir0.Run(text="B"),)),)),
            ir0.Paragraph(inlines=(ir0.Run(text="C"),)),
        )),
        ir0.Paragraph(inlines=(ir0.Run(text="D"),)),
    ), source="witness")
    seq, got = once(doc)
    print("%-28s 최종 열 %d · 트리 잎 %d" % ("증인 sdt 순서", len(seq),
                                             len(got)))
    if tuple(got) != ORDER:
        bad.append("증인 순서 — 트리 잎이 %s 다 (기대 %s)"
                   % (list(got), list(ORDER)))
    if tuple(seq) != ORDER:
        bad.append("증인 순서 — 최종 열이 %s 다 (기대 %s)"
                   % (list(seq), list(ORDER)))


# **알려진 실패** (D-61 과 같은 꼴). `(문서, 경로 조각, 건수, F 번호)` 이고
# **그 건수까지만** 봐준다 — 넘으면 빨간불이다. 목록에 **없는** 어긋남만
# 빨간불이 되게 하는 것이 이 장치의 뜻이고, 고친 뒤 지우는 것을 잊으면
# `stale` 이 드러낸다.
KNOWN = (
    # 파트 안 표의 칸 문단이 IR₁ 트리에 없다 (F-37)
    # `tree.build` 의 파트 그룹이 **직속 자식만** 담는다
    # **21건이다.** 처음에 14 로 적었는데 그것은 `bad` 에 들어간 **줄 수**
    # 였다 — `miss[:6]` 와 "N 개 더" 로 접은 결과이고 어긋난 경로 수가
    # 아니다. 실측 `miss` 21 · `stray` 0
    ("tdf81345", "word/", 21, "F-37"),
    ("60329", "word/", 25, "F-37"),
)


def known_as(case: str, hits: list) -> str:
    """그 문서의 어긋남이 **알려진 실패**인가. 맞으면 F 번호.

    경로 조각이 전부 그 꼴이고 **건수가 목록과 같을 때만** 봐준다.
    하나라도 다른 자리가 섞이면 빈 글자다 — 다른 원인을 숨기지 않는다.
    """
    for want_case, piece, count, code in KNOWN:
        if case != want_case or len(hits) != count:
            continue
        if all(piece in one for one in hits):
            return code
    return ""


def stale_known(fired) -> list:
    """발화하지 않은 `KNOWN` 항목 — **낡은 항목** (D-61)."""
    return [one for one in KNOWN if one[:3] not in fired]


def check(case: str, path: str, bad: list, fired: set) -> None:
    doc = parse.parse(path)
    seq, got = once(doc)
    want = collections.Counter(seq)
    have = collections.Counter(got)
    miss = sorted(p for p in want if have[p] != want[p])
    stray = sorted(p for p in have if p not in want)
    code = known_as(case, miss + stray)
    print("%-28s 최종 열 %4d · 트리 잎 %4d%s"
          % (case, len(seq), len(got),
             "   KNOWN %s (%d건)" % (code, len(miss) + len(stray))
             if code else ""))
    if code:
        for want_case, piece, count, got_code in KNOWN:
            if got_code == code and want_case == case:
                fired.add((want_case, piece, count))
        return
    for one in miss[:6]:
        bad.append("%s — %s 가 최종 열에 %d 번 · 트리 잎에 %d 번"
                   % (case, one, want[one], have[one]))
    if len(miss) > 6:
        bad.append("%s — 어긋난 경로 %d 개 더" % (case, len(miss) - 6))
    for one in stray[:4]:
        bad.append("%s — %s 가 최종 열에 없는데 트리 잎에 있다" % (case, one))


def main(argv=()) -> int:
    bad: list = []
    fired: set = set()
    print("%-28s %s" % ("문서", "블록 수"))
    print("-" * 64)
    witness(bad)
    order(bad)
    found = _docs()
    for path in found:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(path))[:-len(".docx")]
        check(case, path, bad, fired)
    print()
    stale = stale_known(fired)
    for one in stale:
        bad.append("낡은 KNOWN — 발화하지 않았다: %s %s %d건 %s" % one)
    if not bad:
        print("문서 %d개 + 증인 2 · **목록 밖** 어긋남 0건 · "
              "KNOWN 발화 %d건" % (len(found), len(fired)))
        return 0
    print("── 어긋남 ──")
    for line in bad:
        print("   %s" % line)
    print()
    print("어긋남 %d건" % len(bad))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
