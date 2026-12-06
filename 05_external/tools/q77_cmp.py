# -*- coding: utf-8 -*-
"""Q-77 · `q77_shape` 의 자리 셈을 **제품의 셈과 견준다** — 계측기 검사.

## 왜 있는가

`q77_shape.py` 는 제품을 import 하지 않고 `document.xml`·`styles.xml`·
`numbering.xml` 을 **다시 읽는다**. 그 읽기가 틀리면 본문 목록 자리 수가
통째로 틀린다 (F-38 — 측정 결과가 이상하면 제품보다 먼저 계측기를
의심한다). 그래서 **같은 것을 재는 두 구현**을 대본다.

**이 도구는 제품을 import 한다** — 그것이 이 도구의 일이다.

견주는 것은 문서마다 `(numId, ilvl)` 의 **다중집합**이다. 세는 대상은
양쪽에서 같게 둔다 — 실효 `numPr` 이 있고 그 수준의 `w:numFmt` 가
`bullet`·`none` 이 아닌 문단.

경로가 다르므로(제품은 `body[N]`, 측정 쪽은 문단 차례) **경로는 견주지
않는다.** 수와 `(numId, ilvl)` 분포만 본다.

## `--src` — 제품을 **작업 트리에서 읽지 않는다**

같은 가지에서 남이 제품을 고치고 있으면 작업 트리를 읽는 측정이 그 사람의
미커밋 변경을 우리 수로 적는다. `--src <경로>` 로 `git archive` 사본을
겨눈다. 그 인자는 **`argparse` 보다 먼저** `sys.argv` 에서 꺼낸다 — 뒤에서
넣으면 작업 트리가 `sys.path` 앞에 온다.

    python3 -I 05_external/tools/q77_cmp.py --src <사본>/03_src \\
        --paths <목록 파일>

끝값은 어긋난 문서가 있으면 1 이다 — **계측기 검사이므로 판정한다.**
"""

from __future__ import annotations

import argparse
import collections
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def _src():
    """`--src` 를 `argparse` 보다 먼저 꺼낸다. 없으면 작업 트리다."""
    for seat, one in enumerate(sys.argv):
        if one == "--src" and seat + 1 < len(sys.argv):
            return os.path.abspath(sys.argv[seat + 1])
        if one.startswith("--src="):
            return os.path.abspath(one.split("=", 1)[1])
    return os.path.join(ROOT, "03_src")


SRC = _src()
sys.path.insert(0, SRC)
sys.path.insert(0, HERE)

from word2md import parse                                   # noqa: E402
from word2md.dla import numbers as _numbers                 # noqa: E402
from word2md.dla import walk as _walk                        # noqa: E402

import q77_shape as Q77                                     # noqa: E402


def product(docx):
    """제품의 눈으로 센 `(numId, ilvl)` 다중집합."""
    doc = parse.parse(docx)
    decl = {}
    for one in doc.numbering_defs:
        decl[one.num_id] = {lvl.ilvl: lvl for lvl in one.levels}
    seat = collections.Counter()
    for site in _walk.paragraphs(doc) + _walk.parts(doc):
        got = _numbers.effective(site.para)
        if got is None or got[0] in ("", "0"):
            continue
        num_id, ilvl = got[0], got[1]
        lvl = decl.get(num_id, {}).get(ilvl)
        if lvl is None or lvl.fmt in ("bullet", "none", ""):
            continue
        seat[(num_id, ilvl)] += 1
    return seat


def mine(docx):
    one = Q77.read(docx)
    if one.note:
        return None
    seat = collections.Counter()
    for site in one.seats:
        seat[(site.num_id, site.ilvl)] += 1
    return seat


def run(paths):
    out = []
    same = 0
    diff = []
    broke = []
    total_p = total_m = 0
    for docx in paths:
        try:
            a = product(docx)
        except Exception as exc:                          # noqa: BLE001
            broke.append((docx, "제품: %s: %s" % (type(exc).__name__, exc)))
            continue
        b = mine(docx)
        if b is None:
            broke.append((docx, "측정 쪽이 읽지 못함"))
            continue
        total_p += sum(a.values())
        total_m += sum(b.values())
        if a == b:
            same += 1
        else:
            diff.append((docx, a, b))
    out.append("# Q-77 · 자리 셈 두 구현 대조 (계측기 검사)")
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---:|")
    # **절대 경로를 찍지 않는다** — 결과 파일에 박히면 남이 바이트로 다시
    # 낼 수 없다. 사본의 신원은 묶음 해시로 적고 그것은 결과 파일의 몫이다
    out.append("| 제품을 작업 트리에서 읽었는가 | %s |"
               % ("예" if SRC == os.path.join(ROOT, "03_src") else "아니다"))
    out.append("| 받은 경로 | %d |" % len(paths))
    out.append("| 대본 문서 | %d |" % (same + len(diff)))
    out.append("| 한쪽이 읽지 못함 | %d |" % len(broke))
    out.append("| 같다 | %d |" % same)
    out.append("| **다르다** | %d |" % len(diff))
    out.append("| 제품 쪽 자리 합 | %d |" % total_p)
    out.append("| 측정 쪽 자리 합 | %d |" % total_m)
    for docx, why in broke:
        out.append("")
        out.append("- 못 읽음: `%s` — %s" % (docx, why))
    for docx, a, b in diff:
        out.append("")
        out.append("## 다름 — `%s`" % docx)
        out.append("")
        out.append("| `(numId, ilvl)` | 제품 | 측정 쪽 |")
        out.append("|---|---:|---:|")
        for key in sorted(set(a) | set(b)):
            if a.get(key, 0) == b.get(key, 0):
                continue
            out.append("| `%s` | %d | %d |"
                       % (str(key), a.get(key, 0), b.get(key, 0)))
    return "\n".join(out) + "\n", 1 if diff else 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", help="제품 사본의 `03_src`. 기본은 작업 트리")
    ap.add_argument("--paths")
    ap.add_argument("--docx", action="append", default=[])
    args = ap.parse_args(argv)
    paths = list(args.docx)
    if args.paths:
        with io.open(args.paths, encoding="utf-8") as handle:
            paths += [x.rstrip("\n") for x in handle if x.strip()]
    text, code = run(paths)
    sys.stdout.write(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
