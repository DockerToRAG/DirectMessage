# -*- coding: utf-8 -*-
"""Q-111 곁 — `P₁` 이 연 쪽 번호가 출력 `[Page_n]` 에 **나오는가**. 측정 전용.

    python3 -B q111_marks.py --src <사본/03_src> --tree <해시> <경로 목록> <출력 .txt>

문서마다 `materialize._carry_pages` 와 같은 규칙으로 **쪽을 여는 블록**의 쪽
번호 집합(`q111_pages.carry` 의 `page`)을 내고, 출력 Markdown 에서
`[Page_n]` · `[Page_a-b]` 의 시작 번호 집합을 낸다. 세 갈래로 센다
(AGENTS §6.6) — 열린 쪽이 출력에 **0번**(빠짐) · 1번 · **2번 이상**(겹침) —
그리고 **열리지 않은 번호**가 출력에 나온 수도 센다.

분모: 목록에서 `parse` 가 읽는 문서 · 그 문서들에서 `page` 를 받은 블록 수
(열린 쪽). 범위 표식 `[Page_a-b]` 는 **시작 번호만** 센다 — 범위 안쪽 번호는
여는 블록이 없으므로 열린 쪽에 들지 않는다(D-108).

본문의 글자 `[Page_7]` 처럼 원문에 같은 꼴이 있으면 넘치게 센다 —
`PAGE_CRITERION.md` §8 이 그런 문서를 0 으로 쟀다.
"""
import sys

from q111_common import take_src

SRC, TREE, ARGV = take_src(sys.argv)

import collections  # noqa: E402
import re  # noqa: E402

import q111_common as C  # noqa: E402

C.check_import(SRC)

from word2md import __main__ as MAIN  # noqa: E402
from word2md import parse  # noqa: E402
from word2md.dla import pipeline as PL  # noqa: E402

import q111_pages as QP  # noqa: E402

MARK = re.compile(r"\[Page_(\d+)(?:-(\d+))?\]")


def main():
    paths = C.read_paths(ARGV[1])
    tally = collections.Counter()
    docs = collections.Counter()
    lost_where = collections.Counter()
    examples = []
    for path in paths:
        try:
            doc = parse.parse(path)
        except Exception:                  # noqa: BLE001
            continue
        labels = PL.run(doc)
        opens = QP.carry(labels.pages1)
        want = {}
        for block, extra in opens.items():
            for key, value in extra:
                if key == "page":
                    want[int(value)] = block
        text = MAIN.convert(path)[0]
        seen = collections.Counter(int(m.group(1)) for m in MARK.finditer(text))
        miss = [n for n in want if seen[n] == 0]
        dup = [n for n in want if seen[n] >= 2]
        tally["열린 쪽"] += len(want)
        tally["0번"] += len(miss)
        tally["1번"] += sum(1 for n in want if seen[n] == 1)
        tally["2번 이상"] += len(dup)
        tally["열리지 않은 번호가 출력에"] += sum(1 for n in seen if n not in want)
        docs["문서"] += 1
        docs["빠짐 있는 문서"] += bool(miss)
        docs["겹침 있는 문서"] += bool(dup)
        for n in miss:
            block = doc.body[int(want[n][5:-1])]
            lost_where[type(block).__name__ + ("·번호" if getattr(block, "numbering", None) else "")
                       + ("·글상자" if getattr(block, "origin", "") == "textbox" else "")
                       + ("·빈 문단" if hasattr(block, "text") and not block.text.strip() else "")] += 1
            if len(examples) < 8:
                examples.append("%s %s Page_%d" % (doc.source[:14], want[n], n))
    lines = ["# Q-111 쪽 표식 대조 — 묶음 해시 %s" % TREE,
             "문서 %d · 빠짐 있는 문서 %d · 겹침 있는 문서 %d"
             % (docs["문서"], docs["빠짐 있는 문서"], docs["겹침 있는 문서"]),
             "열린 쪽 %d — 출력 0번 %d · 1번 %d · 2번 이상 %d · 열리지 않은 번호가 출력에 %d"
             % (tally["열린 쪽"], tally["0번"], tally["1번"], tally["2번 이상"],
                tally["열리지 않은 번호가 출력에"]),
             "빠진 자리의 블록: " + " · ".join("%s %d" % kv for kv in sorted(lost_where.items(), key=lambda kv: (-kv[1], kv[0]))),
             "예: " + " · ".join(examples)]
    with open(ARGV[2], "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
