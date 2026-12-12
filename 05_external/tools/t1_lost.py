# -*- coding: utf-8 -*-
"""③ 표를 풀 때 **내용이 사라지는가** — 전수.

표가 `data` 가 아니면 포장을 벗겨 셀을 블록으로 낸다. 그 과정에서 글자가
출력에 나오지 않는 자리를 찾는다.

## 어떻게 재는가

표 칸의 문단마다 IR₀ 의 글자를 가지고 **출력에 그 글자가 있는지** 본다.
제품이 출력에서 하는 문자 정규화(`emit.NORMALIZE`)와 공백 접기를 **같게**
한 뒤 비교한다 — 안 그러면 멀쩡한 글자가 사라진 것으로 잡힌다 (N-2 에서
실제로 겪었다).

**부분 문자열로 본다.** 셀 글자는 표 행으로 이어 붙여지거나(`' | '`)
문단으로 풀리거나 하므로 줄 전체가 같을 수 없다.

## 무엇을 분모에서 빼는가

    빈 글자          셀 수가 맞아도 글자가 없으면 잴 것이 없다
    `r1_drop` 행     D-50 이 **버리기로 한** 가장자리 빈 행이다

    python3 05_external/tools/t1_lost.py <문서...>

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

0번(손실)은 센다. 1번과 **2번 이상(중복)은 세지 않는다** — 같은 자리에서
글자가 두 번 나가도 이 도구의 어느 칸에도 나타나지 않는다. 이 도구의 수로
말할 수 있는 것은 손실뿐이다.
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import emit, ir0, materialize, parse           # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

# **Q-90b 부터 이 계측은 눈이 먼다 — 멈춘다.** 제품이 표 밖 문단과 목록
# 항목을 ℓ(`lower.paragraph`)에서 직접 내리고 `emit._paragraph` 를 지나지
# 않는다. 감싸 두면 일부만 보면서 오류를 내지 않는다. 새 자리를 가로채게
# 고치면 값을 다시 내야 하므로 고치지 않는다 (Q-90b 카드 §3-2)
try:
    from word2md import lower as _lower                     # noqa: E402
except ImportError:                                         # Q-90a 이전 제품
    _lower = None
if _lower is not None and hasattr(_lower, "paragraph"):
    raise SystemExit(
        "t1_lost 멈춤 — 표 안 목록 항목이 `lower.paragraph` 에서 바로 "
        "내려가 `emit._paragraph` 를 지나지 않는다 (Q-90b). 들여다본 "
        "경로로 재는 이 도구는 그 문단을 '사라짐' 으로 센다")

import h1_decl as H1                                        # noqa: E402

_SPACE = re.compile(r"\s+")
_CELL = re.compile(r"^(body\[\d+\])\.r(\d+)c(\d+)")


# 출력에만 있는 표기. 글자가 살아남았는지만 묻는 비교이므로 **전부 지운다**.
# 실측으로 겪었다 — IR₀ 의 `text` 는 줄바꿈을 빈 문자열로 잇는데 출력은
# `<br>` 를 넣어, 멀쩡한 `20X1‑X2target` 이 사라진 것으로 잡혔다
_NOISE = re.compile(r"<br>|[*\\|`_\[\]()\s]")


def norm(text):
    """제품이 출력에서 하는 정규화와 **같게** 한다 (`emit.NORMALIZE`)."""
    text = text or ""
    for old, new in emit.NORMALIZE.items():
        text = text.replace(old, new)
    return _SPACE.sub(" ", text).strip()


def squash(text):
    """표기를 지운 글자만. **보존 여부만** 묻는다."""
    return _NOISE.sub("", norm(text))


# 닻의 길이. 짧으면 아무 데나 걸리고 길면 삽입에 걸려 끊긴다
ANCHOR = 16


def present(text, md):
    """그 글자가 출력에 **남아 있는가**.

    부분 문자열로 보면 안 된다 — 출력이 글자 **사이에** 끼워 넣는 것이
    있다. 링크 주소(`[글자](주소)`), `(중첩 표 N 참조)`, `**[차트]**`,
    `![](media/…)` 가 그렇다. 실측으로 겪었다: `…refer back to the DTF
    website for the most…` 가 링크 주소 때문에 167자에서 끊겼다.

    그래서 **앞·가운데·뒤 세 자리의 닻**을 보고 하나라도 있으면 남은
    것으로 본다. "통째로 사라졌는가" 를 묻는 비교이고, 가운데가 잘린
    **부분 손실은 잡지 못한다** — 그 사실을 결과에 적는다.
    """
    if len(text) <= ANCHOR:
        return text in md
    mid = (len(text) - ANCHOR) // 2
    for at in (0, mid, len(text) - ANCHOR):
        if text[at:at + ANCHOR] in md:
            return True
    return False


def visited(doc, labels, result):
    """Emit 이 **실제로 들여다본** 블록 경로.

    글자 비교로는 한계가 뚜렷하다 — 출력이 글자 **사이에** 링크 주소와
    각주 표식을 끼워 넣어, 멀쩡한 문단이 사라진 것처럼 보인다 (실측으로
    네 번 겪었다). 그래서 글자를 견주지 않고 **Emit 의 두 입구를 가로채
    경로를 적는다**. 제품 코드는 건드리지 않는다 — 함수를 잠시 감쌌다가
    `finally` 로 되돌린다.

        `_cell_text(paths, pen)`   표 칸의 문단들
        `_paragraph(node, pen, …)` 그 밖의 블록
    """
    seen = set()
    thin = []                 # 들여다봤는데 **글자가 안 나온** 칸
    cell_text, paragraph = emit._cell_text, emit._paragraph

    def spy_cell(paths, pen):
        seen.update(paths)
        got = cell_text(paths, pen)
        # **`_cell_text` 는 렌더 결과가 비면 조용히 버린다**
        # (`if body: out.append(body)`). 들여다본 것과 나온 것의 수를
        # 견주면 그 자리가 보인다
        live = sum(1 for one in paths
                   if (pen.source.get(one) is not None
                       and pen.source[one].text.strip()))
        pieces = len([x for x in got.split("<br>") if x.strip()])
        if live > pieces:
            thin.append((paths[0] if paths else "", live, pieces))
        return got

    def spy_para(node, pen, *args, **kw):
        seen.add(getattr(node, "path", ""))
        return paragraph(node, pen, *args, **kw)

    emit._cell_text, emit._paragraph = spy_cell, spy_para
    try:
        emit.render(doc, labels, result)
    finally:
        emit._cell_text, emit._paragraph = cell_text, paragraph
    return seen, thin


def measure(path):
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               _walk.tables(doc), pages=labels.pages1)
    md = squash(emit.render(doc, labels, result).markdown)
    looked, thin = visited(doc, labels, result)
    kind = {item.path: item.kind for item in labels.tables}
    # 버리기로 한 행
    dropped = collections.defaultdict(set)
    for node in result.nodes:
        for key, value in node.attrs:
            if key == "r1_drop" and value:
                for one in value.split(","):
                    dropped[node.path].add(int(one))

    lost, seen = [], collections.Counter()
    for site in _walk.paragraphs(doc):
        if not site.in_table:
            continue
        text = squash(site.text)
        if not text:
            continue
        found = _CELL.match(site.path)
        owner = found.group(1) if found else ""
        row = int(found.group(2)) if found else -1
        if row in dropped.get(owner, ()):
            continue
        here = kind.get(owner, "?")
        seen[here] += 1
        if site.path not in looked:
            lost.append((site.path, here, len(text), site.text.strip()[:54]))
    return dict(path=path, group=H1.group_of(path), lost=lost,
                seen=seen, thin=thin)


def report(rows, broke, args):
    print("# ③ 표를 풀 때 내용이 사라지는가")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(rows), len(broke)))
    print()
    print("표 칸의 문단 글자가 **출력에 있는가**를 본다. 제품의 문자")
    print("정규화를 같게 하고 **표기를 지운 뒤** 부분 문자열로 찾는다.")
    print("`<br>`·`*`·`\\`·`|`·공백은 출력에만 있는 표기라 양쪽에서 지운다 —")
    print("Emit 이 **들여다본 경로**로 잰다 — 글자를 견주지 않는다.")
    print("출력이 글자 사이에 링크 주소와 각주 표식을 끼워 넣어 글자")
    print("비교로는 멀쩡한 문단이 사라진 것처럼 보였다 (네 번 겪었다).")
    print("빈 글자와 `r1_drop`")

    print("(버리기로 한 가장자리 빈 행)은 분모에서 뺀다.")
    print()
    seen, lost = collections.Counter(), collections.Counter()
    chars = collections.Counter()
    docs = collections.Counter()
    for got in rows:
        seen.update(got["seen"])
        for _, here, size, _ in got["lost"]:
            lost[here] += 1
            chars[here] += size
        if got["lost"]:
            docs[got["group"]] += 1
    print("## 1. 표 종류별")
    print()
    print("%-18s %10s %10s %8s %12s"
          % ("표 종류", "칸 문단", "사라짐", "비율", "사라진 글자"))
    for here in sorted(seen, key=lambda k: -lost[k]):
        rate = (100.0 * lost[here] / seen[here]) if seen[here] else 0.0
        print("%-18s %10d %10d %7.1f%% %12d"
              % (here, seen[here], lost[here], rate, chars[here]))
    print("%-18s %10d %10d %7.1f%% %12d"
          % ("합계", sum(seen.values()), sum(lost.values()),
             100.0 * sum(lost.values()) / (sum(seen.values()) or 1),
             sum(chars.values())))
    print()
    print("사라진 문단이 있는 문서 — %s"
          % (" · ".join("%s %d" % (k, v) for k, v in sorted(docs.items()))
             or "없다"))
    print()
    print("## 2. 들여다봤으나 **글자가 안 나온** 칸")
    print()
    thin = [(g, one) for g in rows for one in g["thin"]]
    gone = sum(one[1] - one[2] for _, one in thin)
    print("칸 **%d개** · 사라진 문단 **%d개**" % (len(thin), gone))
    print("`_cell_text` 가 렌더 결과가 비면 조용히 버리는 자리다 "
          "(`if body:`).")
    for got, one in H1._sample(thin, args.examples, args.seed):
        print("   %-26s %-20s 문단 %d → 조각 %d"
              % (os.path.basename(got["path"])[:26], one[0], one[1], one[2]))
    print()

    print("## 3. 예시 %d개" % args.examples)
    print()
    pool = [(g, one) for g in rows for one in g["lost"]]
    for got, one in H1._sample(pool, args.examples, args.seed):
        print("   %-26s %-18s %-16s %d자"
              % (os.path.basename(got["path"])[:26], one[0], one[1], one[2]))
        print("      %r" % one[3])
    print()
    for path, why in broke:
        print("실패 %s — %s" % (path, why))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="t1_lost")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--examples", type=int, default=10)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)
    rows, broke = [], []
    for path in args.paths:
        try:
            rows.append(measure(path))
        except Exception as exc:                            # noqa: BLE001
            broke.append((path, "%s: %s" % (type(exc).__name__, exc)))
    report(rows, broke, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
