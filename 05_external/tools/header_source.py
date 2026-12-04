# -*- coding: utf-8 -*-
"""선언된 머리 행의 **근거 분포** (M1) · 서식의 **출처** (M3).

기준과 판정 함수는 `HEADER_CRITERION.md` 와 `header_worker.py` 의 것을
**그대로** 쓴다 — `_g2_row`·`_g3_row` 에 `head` 를 넘겨 머리를 선언으로
고정하고 **조건만** 본다. 새 기준을 만들지 않는다.

    python3 05_external/tools/header_source.py <출력.json> <경로...>
"""

from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "header_source_worker.py")


def run(paths):
    rows, env = [], dict(os.environ, W2M_ROOT=ROOT,
                         PYTHONDONTWRITEBYTECODE="1")
    for index, src in enumerate(paths, 1):
        done = subprocess.run([sys.executable, "-I", WORKER, src],
                              capture_output=True, text=True, timeout=600,
                              env=env)
        try:
            rows.append(json.loads(done.stdout.strip().splitlines()[-1]))
        except (ValueError, IndexError):
            rows.append({"src": os.path.basename(src),
                         "error": "worker: " + done.stderr.strip()[-110:]})
        if index % 50 == 0:
            print("  … %d/%d" % (index, len(paths)), flush=True)
    return rows


def show(rows):
    ok = [r for r in rows if "error" not in r]
    out = []
    say = out.append
    decl = [(r, t) for r in ok for t in r["declared"]]
    say("경로 %d · 잰 것 %d · 실패 %d"
        % (len(rows), len(ok), len(rows) - len(ok)))
    say("`w:tblHeader` 가 있는 표 **%d개 · %d문서**"
        % (len(decl), len({r["src"] for r, _ in decl})))

    say("")
    say("## M1. 선언된 머리 행의 근거")
    four = collections.Counter()
    for _, t in decl:
        four[(bool(t["a"]), bool(t["b"]))] += 1
    name = {(True, True): "(a)와 (b) 둘 다", (True, False): "(a)만",
            (False, True): "(b)만", (False, False): "**둘 다 아님**"}
    say("   %-18s %6s" % ("분할", "표"))
    for key in ((True, True), (True, False), (False, True), (False, False)):
        say("   %-18s %6d" % (name[key], four[key]))

    say("")
    say("   문서 단위 — 한 문서가 수를 독점하는가")
    per = collections.defaultdict(collections.Counter)
    for r, t in decl:
        per[r["src"]][(bool(t["a"]), bool(t["b"]))] += 1
    say("   %-36s %5s %5s %5s %5s" % ("문서", "둘다", "a만", "b만", "둘다아님"))
    for src in sorted(per, key=lambda s: (-sum(per[s].values()), s)):
        got = per[src]
        say("   %-36s %5d %5d %5d %5d"
            % (src[:36], got[(True, True)], got[(True, False)],
               got[(False, True)], got[(False, False)]))

    say("")
    say("   **둘 다 아님** 전수")
    for r, t in decl:
        if t["a"] or t["b"]:
            continue
        say("   %-36s %-11s 머리 %d행" % (r["src"][:36], t["path"],
                                        t["head_n"]))
        say("      %s" % t["head_text"][:80])
        say("      사유 a=%s · b=%s" % (t["a_why"], t["b_why"]))

    say("")
    say("## M3. 서식의 출처 — 실효 정렬로 등급 2 를 다시 계산")
    tabs = [(r, t) for r in ok for t in r["tables"]]
    moved = [(r, t) for r, t in tabs if t["g2"] != t["g2_eff"]]
    say("   `data` 표 %d개 · **등급이 바뀐 표 %d개**" % (len(tabs), len(moved)))
    way = collections.Counter()
    for _, t in moved:
        before = 2 if t["g2"] else 4
        after = 2 if t["g2_eff"] else 4
        way[(before, after)] += 1
    for key, n in sorted(way.items()):
        say("      %d → %d  %d표" % (key[0], key[1], n))
    for r, t in moved:
        say("   %-36s %-11s g2 %d → %d · 정렬 출처 %s"
            % (r["src"][:36], t["path"], t["g2"], t["g2_eff"],
               ",".join(sorted(t["jc_from"])) or "(없음)"))
    say("")
    say("   정렬 출처의 전체 분포 (`data` 표의 모든 칸)")
    src_tally = collections.Counter()
    for _, t in tabs:
        for key, n in t["jc_tally"].items():
            src_tally[key] += n
    for key, n in sorted(src_tally.items(), key=lambda kv: (-kv[1], kv[0])):
        say("      %-14s %d칸" % (key, n))
    return "\n".join(out)


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: header_source.py <출력.json> <경로...>")
        return 2
    dest, paths = argv[0], sorted(argv[1:])
    rows = run(paths)
    with open(dest, "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)
    body = show(rows)
    print()
    print(body)
    with open(os.path.splitext(dest)[0] + ".txt", "w",
              encoding="utf-8") as out:
        out.write(body + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
