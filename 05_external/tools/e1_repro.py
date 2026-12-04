# -*- coding: utf-8 -*-
"""E-1 · 재현 검사 — C0 이 현행 IR₁ 트리를 블록 단위로 재현하는가.

E-DFS 계획 §4 의 관문이다. **불일치가 0 이 아니면 멈춘다** — 재현이 안
되는 기준선 위에서는 구성끼리의 비교가 성립하지 않는다.

## C0 의 정의

> 현행 재현: 현행 `label` 의 수준으로 비교한다 (기준선)

그래서 `rel(h, t)` 는 수준의 대소다. 스택은 계획 §1.1 의 그대로다.

    for h in 제목들(문서 순서):
        while stack and rel(h, stack[-1]) in {위, 같음}:
            stack.pop()
        parent(h) = stack[-1] if stack else 문서
        stack.append(h)

## **독립 구현이어야 한다**

제품의 `ir1/tree.py:_nest` 가 같은 알고리즘을 담고 있다. 그 함수를 불러
쓰면 재현이 자동으로 성립해 **검사가 아무것도 묻지 않는다.** 그래서
입력은 E-0 표(`E0_blocks.tsv.gz`)의 `현행제목`·`현행수준` 두 열만 쓰고
스택은 여기서 다시 쓴다 (계획 §4 "모든 구성은 이 표만 읽는다").

## 컨테이너는 **절을 닫는 범위**이고 부모의 뿌리가 아니다

첫 판에서 불일치 109건이 났는데 **도구 쪽이 틀렸다.** 컨테이너마다
스택을 따로 두고 **스택이 비면 부모를 `(문서)` 로** 뒀더니, 표 칸 안
제목의 부모가 제품에서는 바깥 절(`body[293]`)인데 도구에서는 `(문서)`
로 나왔다.

제품은 셀 컨테이너에서 `_nest` 를 돌려 셀 안 계층을 만들고, 그 결과를
`cells[owner]` 로 올려 **본문 흐름의 멤버로 넣는다** (`tree.build`).
셀 그룹은 `Group` 이라 바깥 `_nest` 의 눈에 제목이 아니므로, 셀 안 절은
통째로 **그 자리에 열려 있던 바깥 절** 밑에 놓인다.

그래서 C0 도 그렇게 한다 — 컨테이너 안에서 계층을 만들고, 컨테이너
스택이 비면 **그 자리의 본문 흐름 스택 최상위**를 부모로 한다.

**`w:sdt` 는 본문 흐름이다** (D-56 · `tree._FLOW`). `body[15]sdt[0]` 의
컨테이너 `body[15]sdt` 를 따로 두면 `body[18]` 과 갈라져 부모가 어긋난다
— 첫 판에서 실제로 났다.

## 분모는 **317경로**다 · 조회 키는 **파일 내용의 SHA-256**

처음에는 E-0 표의 문서 키가 **파일 이름**이어서
`pandoc/repo/test/docx/golden/` 하위의 **같은 이름 다른 문서** 26개와
구별되지 않았다. 그 디렉터리를 넣고 돌리면 불일치 49건이 났는데 **전부
키 충돌**이고 21문서가 모두 중복 이름이었다.

지금은 **키가 내용 해시**다 (사용자 결정 2026-12-03). 이름이 겹쳐도
섞이지 않는다. 코퍼스는 317경로로 고정하고 `golden/` 하위는 제외한다
(같은 결정 §4) — 그 둘을 빼면 357 → 317 로 딱 맞는다.

**내용이 같은 경로는 한 번만 센다.** 317경로 가운데
`compact-style-removal.docx` 와 `lists-compact.docx` 가 바이트 동일이라
문서는 **316개**이고, 그중 `alternate_document_path.docx` 가 파싱되지
않아 표에는 **315개**가 있다.

**파트(머리말·꼬리말·각주)는 분모 밖이다** — 제품이 그 컨테이너에서
절을 세우지 않고(`_PART_CONTAINERS`), E-0 표에도 들어 있지 않다
(위치는 본문·표 칸·글상자 셋뿐이다).

    python3 -I 05_external/tools/e1_repro.py <문서...> [--table <표>]
"""

from __future__ import annotations

import argparse
import collections
import gzip
import os
import hashlib
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import materialize, parse                      # noqa: E402
from word2md.dla import pipeline as _pipeline                # noqa: E402
from word2md.dla import walk as _walk                        # noqa: E402
from word2md.ir1 import tree as _tree                        # noqa: E402

TABLE = os.path.join(ROOT, "05_external", "results", "E0_blocks.tsv.gz")


def group_of(path):
    """집단. `textbox_sample` 은 따로 센다 (계획 §6)."""
    name = os.path.basename(path)
    if name == WITNESS:
        return "증인"
    if name in GOLDEN:
        return "골든"
    return "우리" if path.startswith("00_test") else "외부"


def key(path):
    """조회 키 — 파일 **내용**의 SHA-256 (E-0 과 같은 값).

    전에는 파일 이름이었고 NFC 로 못박아야 했다 (맥은 NFD 로 준다).
    내용 해시는 그 문제와 동명 문서 충돌을 **둘 다** 없앤다.
    """
    got = hashlib.sha256()
    with open(path, "rb") as box:
        for chunk in iter(lambda: box.read(1 << 20), b""):
            got.update(chunk)
    return got.hexdigest()
_LAST = re.compile(r"\[\d+\]$")
ROOT_NAME = "(문서)"
# 집단. `h1_decl.group_of` 와 **같은 꼴을 글자로 적는다** (AGENTS §6.5)
GOLDEN = ("L1_naive_spec.docx", "L1_spec02.docx",
          "L2_complex_spec.docx", "L2_math_spec.docx")
WITNESS = "textbox_sample.docx"
GROUPS = ("골든", "우리", "외부", "증인")
# 본문 흐름의 컨테이너. `tree._FLOW` 와 **같은 꼴을 글자로 적는다** —
# 제품 상수를 읽으면 그것이 바뀔 때 기대도 같이 움직여 변이를 못 잡는다
# (AGENTS §6.5)
_FLOW = re.compile(r"^body(\[\d+\]sdt)*$")


def container(path):
    """경로가 놓인 컨테이너. 마지막 `[N]` 을 뗀다."""
    return _LAST.sub("", path)


def read_table(path=TABLE):
    """`{문서 해시: [(블록, 제목인가, 수준), …]}`. 줄 순서를 그대로 둔다.

    `{문서 해시: 파일 이름}` 도 함께 돌려준다 — 보고에 이름을 쓴다.
    """
    out = collections.defaultdict(list)
    names = {}
    with gzip.open(path, "rt", encoding="utf-8") as box:
        head = box.readline().rstrip("\n").split("\t")
        at = {name: i for i, name in enumerate(head)}
        for line in box:
            cell = line.rstrip("\n").split("\t")
            if len(cell) < len(head):
                cell += [""] * (len(head) - len(cell))
            level = cell[at["현행수준"]]
            names.setdefault(cell[at["문서"]], cell[at["파일이름"]])
            out[cell[at["문서"]]].append(
                (cell[at["블록"]], cell[at["현행제목"]] == "1",
                 int(level) if level.strip() else 0))
    return out, names


def c0_parents(rows):
    """C0 이 매긴 `{제목 경로: 부모 경로}`.

    본문 흐름에 스택 하나, 컨테이너(셀·글상자)마다 스택 하나다.
    컨테이너 스택이 비면 **그 자리의 본문 흐름 최상위**가 부모다.
    """
    flow = []
    stacks = collections.defaultdict(list)
    out = {}
    for path, is_head, level in rows:
        if not is_head:
            continue
        here = container(path)
        if _FLOW.match(here):
            while flow and flow[-1][0] >= level:
                flow.pop()
            out[path] = flow[-1][1] if flow else ROOT_NAME
            flow.append((level, path))
            continue
        stack = stacks[here]
        while stack and stack[-1][0] >= level:
            stack.pop()
        if stack:
            out[path] = stack[-1][1]
        else:
            out[path] = flow[-1][1] if flow else ROOT_NAME
        stack.append((level, path))
    return out


def product_parents(docx):
    """제품 IR₁ 트리의 `{제목 경로: 부모 제목 경로}`."""
    doc = parse.parse(docx)
    labels = _pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               _walk.tables(doc), pages=labels.pages1)
    built = _tree.build(result.nodes)
    out = {}

    def descend(group, parent):
        for item in group.members:
            if isinstance(item, _tree.Group):
                if item.kind == "section":
                    # 절의 머리 노드가 그 절의 제목이다. 그 제목의 부모는
                    # **감싸는** 절의 머리이고 자기 자신이 아니다
                    out[item.head] = parent
                    descend(item, item.head)
                else:
                    descend(item, parent)

    descend(built, ROOT_NAME)
    return out, built


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    ap.add_argument("--table", default=TABLE)
    ap.add_argument("--examples", type=int, default=10)
    args = ap.parse_args(argv)

    table, names = read_table(args.table)
    gaps = []
    missing_doc = []
    twins = []
    bad = []
    totals = collections.Counter()
    by_group = collections.defaultdict(collections.Counter)
    per_doc = []
    done = set()
    for path in sorted(args.docs):
        ident = key(path)
        if ident in done:
            twins.append(path)
            continue
        done.add(ident)
        name = names.get(ident, os.path.basename(path))
        rows = table.get(ident)
        if rows is None:
            missing_doc.append(name)
            continue
        try:
            got, _built = product_parents(path)
        except Exception as why:                            # noqa: BLE001
            bad.append((name, "%s: %s" % (type(why).__name__, why)))
            continue
        mine = c0_parents(rows)
        totals["제목 C0"] += len(mine)
        totals["제목 제품"] += len(got)
        only_c0 = sorted(set(mine) - set(got))
        only_pr = sorted(set(got) - set(mine))
        same = both = 0
        for one in sorted(set(mine) & set(got)):
            both += 1
            if mine[one] == got[one]:
                same += 1
            else:
                gaps.append((name, one, mine[one], got[one]))
        totals["짝지은 제목"] += both
        totals["부모 같음"] += same
        totals["C0 에만"] += len(only_c0)
        totals["제품에만"] += len(only_pr)
        for one in only_c0:
            gaps.append((name, one, mine[one], "(제품에 제목 아님)"))
        for one in only_pr:
            gaps.append((name, one, "(C0 에 제목 아님)", got[one]))
        band = group_of(path)
        by_group[band]["문서"] += 1
        by_group[band]["제목"] += both
        by_group[band]["부모 같음"] += same
        by_group[band]["불일치"] += (both - same) + len(only_c0) + len(only_pr)
        per_doc.append((name, both, same, len(only_c0), len(only_pr)))

    print("# E-1 · 재현 검사 — C0 과 현행 IR₁ 트리")
    print()
    print("경로 %d개 → 문서 %d개 (내용이 같아 건너뜀 %d · "
          "입력표에 없음 %d · 파싱 실패 %d)"
          % (len(args.docs), len(args.docs) - len(twins),
             len(twins), len(missing_doc), len(bad)))
    print()
    print("%-16s %8d" % ("C0 제목", totals["제목 C0"]))
    print("%-16s %8d" % ("제품 제목", totals["제목 제품"]))
    print("%-16s %8d" % ("짝지은 제목", totals["짝지은 제목"]))
    print("%-16s %8d" % ("부모 같음", totals["부모 같음"]))
    print("%-16s %8d" % ("부모 다름",
                         totals["짝지은 제목"] - totals["부모 같음"]))
    print("%-16s %8d" % ("C0 에만 있는 제목", totals["C0 에만"]))
    print("%-16s %8d" % ("제품에만 있는 제목", totals["제품에만"]))
    print()
    total_gap = len(gaps)
    print("**불일치 %d건**" % total_gap)
    print()
    print("## 집단별")
    print()
    print("%-6s %6s %8s %10s %8s" % ("집단", "문서", "제목", "부모 같음", "불일치"))
    for band in GROUPS:
        if not by_group[band]["문서"]:
            continue
        got = by_group[band]
        print("%-6s %6d %8d %10d %8d"
              % (band, got["문서"], got["제목"], got["부모 같음"],
                 got["불일치"]))
    print()
    if gaps:
        print("## 불일치 — 앞 %d건" % args.examples)
        print()
        for name, one, mine, got in gaps[:args.examples]:
            print("   %-34s %-22s C0=%-22s 제품=%s"
                  % (name[:34], one, mine, got))
        print()
        worst = collections.Counter(one[0] for one in gaps)
        print("## 불일치가 난 문서 — %d개" % len(worst))
        print()
        for name, count in worst.most_common(20):
            print("   %-50s %d" % (name[:50], count))
        print()
    for path in twins:
        print("내용이 같아 건너뜀 %s" % path)
    for name in missing_doc:
        print("입력표에 없음 %s" % name)
    for name, why in bad:
        print("실패 %s — %s" % (name, why))
    return 1 if total_gap else 0


if __name__ == "__main__":
    sys.exit(main())
