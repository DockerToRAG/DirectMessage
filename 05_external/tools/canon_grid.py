# -*- coding: utf-8 -*-
"""정규형 격자 (T1a) — 측정. 일꾼은 `canon_worker.py` 다.

    python3 05_external/tools/canon_grid.py <출력.json> <경로...>
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "canon_worker.py")
D1 = ("data", "degenerate_row", "degenerate_col", "grid", "key_value")
KIND = ("퇴화", "레코드 후보", "서식 후보")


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
    tabs = [(r, t) for r in ok for t in r["tables"]]
    good = [(r, t) for r, t in tabs if not t["bad"]]
    fail = [(r, t) for r, t in tabs if t["bad"]]
    out = []
    say = out.append
    say("경로 %d · 잰 것 %d · 실패 %d · 표 %d (격자 검사 통과 %d · 실패 %d)"
        % (len(rows), len(ok), len(rows) - len(ok), len(tabs), len(good),
           len(fail)))

    say("")
    say("## 분류별 표 수와 문서 수")
    say("   %-12s %8s %8s" % ("분류", "표", "문서"))
    for kind in KIND:
        here = [(r, t) for r, t in good if t["kind"] == kind]
        say("   %-12s %8d %8d" % (kind, len(here),
                                  len({r["src"] for r, _ in here})))

    say("")
    say("## 새 분류 × D1 라벨 교차표")
    say("   %-12s %s" % ("", " ".join("%14s" % k for k in D1)))
    for kind in KIND:
        line = []
        for d1 in D1:
            line.append("%14d" % sum(1 for r, t in good
                                     if t["kind"] == kind and t["d1"] == d1))
        say("   %-12s %s" % (kind, " ".join(line)))

    say("")
    say("## 떼어 낸 가장자리의 분포")
    for name, key in (("앞 전폭 행", "head"), ("뒤 전폭 행", "tail"),
                      ("좌 전폭 열", "left"), ("우 전폭 열", "right")):
        tally = collections.Counter(t[key] for _, t in good)
        say("   %-12s %s" % (name, dict(sorted(tally.items()))))
    stripped = [(r, t) for r, t in good
                if t["head"] or t["tail"] or t["left"] or t["right"]]
    say("   가장자리를 떼어 낸 표 **%d개 · %d문서**"
        % (len(stripped), len({r["src"] for r, _ in stripped})))

    say("")
    say("## 격자 검사에 실패한 표")
    say("   **%d개 · %d문서**" % (len(fail), len({r["src"] for r, _ in fail})))
    for r, t in fail:
        say("   %-36s %-12s %d행 × %d열 · %s"
            % (r["src"][:36], t["path"], t["rows"], t["width"],
               "; ".join(t["bad"])[:70]))
    note = [(r, t) for r, t in tabs if t["note"]]
    say("   `tblGrid` 와 실측 폭이 어긋난 표 **%d개**" % len(note))
    for r, t in note[:10]:
        say("   %-36s %-12s %s" % (r["src"][:36], t["path"],
                                   "; ".join(t["note"])))
    return "\n".join(out)


def cells(rows):
    ok = [r for r in rows if "error" not in r]
    good = [(r, t) for r in ok for t in r["tables"] if not t["bad"]]
    out = []
    say = out.append
    for kind in KIND:
        for d1 in D1:
            here = [(r, t) for r, t in good
                    if t["kind"] == kind and t["d1"] == d1]
            if not here:
                continue
            say("")
            say("### %s × %s — %d표 (예시 %d)"
                % (kind, d1, len(here), min(3, len(here))))
            here.sort(key=lambda x: (x[0]["src"], x[1]["path"]))
            for r, t in here[:3]:
                say("   %s %s — %d행 × %d열 · c=%s · 떼어냄 앞%d 뒤%d 좌%d 우%d"
                    % (r["src"], t["path"], t["rows"], t["width"],
                       t["change"], t["head"], t["tail"], t["left"],
                       t["right"]))
                for n, line in enumerate(t["grid"]):
                    say("      r%-3d %s  %s" % (n, line, t["sigs"][n]))
    return "\n".join(out)


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: canon_grid.py <출력.json> <경로...>")
        return 2
    dest, paths = argv[0], sorted(argv[1:])
    rows = run(paths)
    with open(dest, "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)
    body = show(rows)
    print()
    print(body)
    stem = os.path.splitext(dest)[0]
    with open(stem + ".txt", "w", encoding="utf-8") as out:
        out.write(body + "\n")
    with open(stem + "_cells.txt", "w", encoding="utf-8") as out:
        out.write(cells(rows) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
