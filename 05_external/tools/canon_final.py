# -*- coding: utf-8 -*-
"""T1a-5 — 정규형 분류 확정. 일꾼은 `canon_final_worker.py` 다.

    python3 05_external/tools/canon_final.py <출력.json> <경로...>
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "canon_final_worker.py")
D1 = ("data", "degenerate_row", "degenerate_col", "grid", "key_value")
KIND = ("퇴화", "레코드 후보", "서식 후보")
NAME = {"a": "(a) 가장자리 정의", "b": "(b) 행 밖 칸 + 전폭 정의",
        "c": "(c) 되풀이", "d": "(d) 퇴화 정의"}


def run(paths):
    rows, env = [], dict(os.environ, W2M_ROOT=ROOT,
                         PYTHONDONTWRITEBYTECODE="1")
    for index, src in enumerate(paths, 1):
        done = subprocess.run([sys.executable, "-I", WORKER, src],
                              capture_output=True, text=True, timeout=900,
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
    tabs = [(r, t) for r in ok for t in r["tables"] if not t["bad"]]
    out = []
    say = out.append

    say("## 2. 원인 분리 — T1a-3 대비 분류가 바뀐 표")
    moved = [(r, t) for r, t in tabs if t["base"] != t["kind"]]
    say("   바뀐 표 **%d개 · %d문서**"
        % (len(moved), len({r["src"] for r, _ in moved})))
    say("   토글을 **하나만** 켰을 때 그 변화를 재현하는가")
    tally = collections.Counter()
    for r, t in moved:
        hit = tuple(sorted(k for k in ("a", "b", "c", "d")
                           if t["only"][k] == t["kind"]))
        tally[hit] += 1
    say("   %-40s %6s" % ("재현하는 토글", "표"))
    for key, n in sorted(tally.items(), key=lambda kv: -kv[1]):
        label = " + ".join(NAME[k] for k in key) or "**하나만으로는 재현 안 됨**"
        say("   %-40s %6d" % (label, n))
    say("")
    say("   토글별 단독 재현 수 (겹침 포함)")
    for key in ("a", "b", "c", "d"):
        say("   %-24s %d표" % (NAME[key],
                               sum(1 for _, t in moved
                                   if t["only"][key] == t["kind"])))
    say("")
    say("   (b) 로 바뀌었고 `·` 가 **없는** 표")
    nob = [(r, t) for r, t in moved
           if t["only"]["b"] == t["kind"] and not t["dots"]]
    say("   **%d표 · %d문서**" % (len(nob), len({r["src"] for r, _ in nob})))
    for r, t in sorted(nob, key=lambda x: (x[0]["src"], x[1]["path"]))[:8]:
        say("   %-34s %-12s %s → %s · 격자 %d열 · 논리 %d열 · 전폭 행 %s"
            % (r["src"][:34], t["path"], t["base"], t["kind"], t["width"],
               t["logical"], t["full"][:6]))

    say("")
    say("## 3. 확정 분포")
    say("   %-12s %8s %8s" % ("분류", "표", "문서"))
    for kind in KIND:
        here = [(r, t) for r, t in tabs if t["kind"] == kind]
        say("   %-12s %8d %8d" % (kind, len(here),
                                  len({r["src"] for r, _ in here})))
    say("")
    say("   확정 분류 × D1 라벨")
    say("   %-12s %s" % ("", " ".join("%14s" % k for k in D1)))
    for kind in KIND:
        say("   %-12s %s"
            % (kind, " ".join("%14d" % sum(1 for r, t in tabs
                                           if t["kind"] == kind
                                           and t["d1"] == k) for k in D1)))
    scope = [(r, t) for r, t in tabs if t["a4_scope"]]
    same = [(r, t) for r, t in scope if t["cut"] == t["a4"]]
    say("")
    say("   A-4 와의 일치 **%d / %d**" % (len(same), len(scope)))

    say("")
    say("## 4. 서식 후보 전수")
    form = [(r, t) for r, t in tabs if t["kind"] == "서식 후보"]
    say("   **%d표 · %d문서**" % (len(form),
                                len({r["src"] for r, _ in form})))
    for r, t in sorted(form, key=lambda x: (-(x[1]["cprime"] or 0),
                                            x[0]["src"], x[1]["path"])):
        say("   %s %s — %d행 · 격자 %d열 · 논리 %d열 · c′=%s"
            % (r["src"], t["path"], t["rows"], t["width"], t["logical"],
               t["cprime"]))
        say("      %s" % t["flow"])
        for line in t["book"]:
            say("         %s" % line)

    say("")
    say("## 5. T2 사전 점검 — 가장자리가 A-4 와 다른 표 가운데 정답지 문서")
    diff = [(r, t) for r, t in scope if t["cut"] != t["a4"]]
    say("   가장자리가 다른 표 **%d개** · 그중 정답지가 있는 문서의 표 **%d개**"
        % (len(diff), sum(1 for r, _ in diff if r["golden"])))
    for r, t in sorted(diff, key=lambda x: (x[0]["src"], x[1]["path"])):
        if not r["golden"]:
            continue
        extra = sorted(set(t["cut"]) - set(t["a4"]))
        say("   %-22s %-12s 격자 %s · A-4 %s · 격자만 뗀 행 %s"
            % (r["src"], t["path"], t["cut"], t["a4"], extra))
        for place, text in t["edge_text"]:
            if place in extra:
                say("      r%-3d 첫 칸 %r · %s" % (
                    place, text,
                    "빈 행" if place in t["blank"] else
                    "전폭 행" if place in t["full"] else "그 밖"))
    return "\n".join(out)


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: canon_final.py <출력.json> <경로...>")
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
