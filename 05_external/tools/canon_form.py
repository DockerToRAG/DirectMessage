# -*- coding: utf-8 -*-
"""T1a-4 — 보정된 판별 재측정. 일꾼은 `canon_form_worker.py` 다.

    python3 05_external/tools/canon_form.py <출력.json> <T1a-3.json> <경로...>
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "canon_form_worker.py")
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


def show(rows, before):
    ok = [r for r in rows if "error" not in r]
    tabs = [(r, t) for r in ok for t in r["tables"] if not t["bad"]]
    old = {(r["src"], t["path"]): t for r in before if "error" not in r
           for t in r["tables"] if not t["bad"]}
    out = []
    say = out.append

    say("## 1. 새 분포")
    say("   표 %d" % len(tabs))
    say("   %-12s %8s %8s" % ("분류", "표", "문서"))
    for kind in KIND:
        here = [(r, t) for r, t in tabs if t["kind"] == kind]
        say("   %-12s %8d %8d" % (kind, len(here),
                                  len({r["src"] for r, _ in here})))
    say("")
    say("   새 분류 × D1 라벨")
    say("   %-12s %s" % ("", " ".join("%14s" % k for k in D1)))
    for kind in KIND:
        say("   %-12s %s"
            % (kind, " ".join("%14d" % sum(1 for r, t in tabs
                                           if t["kind"] == kind
                                           and t["d1"] == k) for k in D1)))
    say("")
    say("   보정 2 — 모든 행에서 `·` 인 격자 열을 뺀 표 **%d개** (뺀 열 %s)"
        % (sum(1 for _, t in tabs if t["dropped"]),
           dict(sorted(collections.Counter(t["dropped"]
                                           for _, t in tabs).items()))))
    say("   논리 열 < 격자 열 인 표 %d개"
        % sum(1 for _, t in tabs if t["logical"] < t["width"]))
    say("   되풀이가 있는 표 %d · 없는 표 %d · 판정 못한 표(퇴화) %d"
        % (sum(1 for _, t in tabs if t["repeat"] is True),
           sum(1 for _, t in tabs if t["repeat"] is False),
           sum(1 for _, t in tabs if t["repeat"] is None)))
    say("   c′ 분포 %s"
        % dict(sorted(collections.Counter(t["cprime"] for _, t in tabs
                                          if t["cprime"] is not None)
                      .items())))

    say("")
    say("## 2. A-4 와의 일치")
    scope = [(r, t) for r, t in tabs if t["a4_scope"]]
    same = [(r, t) for r, t in scope if t["cut"] == t["a4"]]
    diff = [(r, t) for r, t in scope if t["cut"] != t["a4"]]
    say("   `data` 표 **%d개** — 일치 **%d** · 불일치 **%d**"
        % (len(scope), len(same), len(diff)))
    for r, t in sorted(diff, key=lambda x: (x[0]["src"], x[1]["path"])):
        say("   %-36s %-12s 격자 %s · A-4 %s"
            % (r["src"][:36], t["path"], t["cut"][:8], t["a4"][:8]))

    say("")
    say("## 3. T1a-3 대비 분류가 바뀐 표")
    moved = [(r, t) for r, t in tabs
             if (r["src"], t["path"]) in old
             and old[(r["src"], t["path"])]["kind"] != t["kind"]]
    say("   **%d개 · %d문서**" % (len(moved),
                                len({r["src"] for r, _ in moved})))
    way = collections.Counter((old[(r["src"], t["path"])]["kind"], t["kind"])
                              for r, t in moved)
    for key, n in sorted(way.items(), key=lambda kv: -kv[1]):
        say("      %s → %s  %d표" % (key[0], key[1], n))
    say("")
    say("   표마다 바뀐 원인 (보정 1 가장자리 / 2 서명 단위 / 3 양식 판정)")
    for r, t in sorted(moved, key=lambda x: (x[0]["src"], x[1]["path"])):
        was = old[(r["src"], t["path"])]
        cause = []
        if was["cut"] != t["cut"]:
            cause.append("1 가장자리 (%s → %s)" % (was["cut"][:5],
                                                t["cut"][:5]))
        if t["dropped"] or t["logical"] < t["width"]:
            cause.append("2 서명 단위 (뺀 열 %d · 논리 %d < 격자 %d)"
                         % (t["dropped"], t["logical"], t["width"]))
        if was["kind"] == "서식 후보" and t["kind"] == "레코드 후보" \
                and t["repeat"]:
            cause.append("3 되풀이")
        if not cause:
            cause.append("2 서명 단위 (전폭 행의 재정의)")
        say("   %-34s %-12s %s → %s · %s"
            % (r["src"][:34], t["path"], was["kind"], t["kind"],
               " + ".join(cause)))

    say("")
    say("## 4. 서식 후보로 남은 표 전수")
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
    return "\n".join(out)


def main(argv) -> int:
    if len(argv) < 3:
        print("사용: canon_form.py <출력.json> <T1a-3.json> <경로...>")
        return 2
    dest, prev, paths = argv[0], argv[1], sorted(argv[2:])
    rows = run(paths)
    with open(dest, "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)
    body = show(rows, json.load(open(prev, encoding="utf-8")))
    print()
    print(body)
    with open(os.path.splitext(dest)[0] + ".txt", "w",
              encoding="utf-8") as out:
        out.write(body + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
