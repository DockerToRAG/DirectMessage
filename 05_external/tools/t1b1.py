# -*- coding: utf-8 -*-
"""T1b-1 집계. 일꾼은 `t1b1_worker.py` 다. **측정 전용.**

    python3 05_external/tools/t1b1.py <출력.json> <경로...>
    python3 05_external/tools/t1b1.py --show <출력.json> [or|and]
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "t1b1_worker.py")
ENV = dict(os.environ, W2M_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1")
KIND = ("퇴화", "레코드 후보", "서식 후보")


def run(paths):
    rows = []
    for index, src in enumerate(paths, 1):
        done = subprocess.run([sys.executable, "-I", WORKER, src], env=ENV,
                              capture_output=True, text=True, timeout=1800)
        try:
            rows.append(json.loads(done.stdout.strip().splitlines()[-1]))
        except (ValueError, IndexError):
            rows.append({"src": os.path.basename(src), "path": src,
                         "error": "worker: " + done.stderr.strip()[-200:]})
        if index % 50 == 0:
            print("  … %d/%d" % (index, len(paths)), flush=True)
    return rows


def brief(seq, keep=10):
    got = list(seq)
    if len(got) <= keep:
        return str(got)
    return "%s … (%d개)" % (got[:keep], len(got))


def show(rows, mode="or"):
    out = []
    say = out.append
    ok = [r for r in rows if "error" not in r]
    bad = [r for r in rows if "error" in r]
    tabs = [(r, t) for r in ok for t in r["tables"]]
    say("경로 %d · 잰 것 %d · 실패 %d · 본문 표 %d"
        % (len(rows), len(ok), len(bad), len(tabs)))
    for r in bad:
        say("   실패 %s — %s" % (r["src"], r["error"][:90]))
    say("")

    say("## 1. 숨은 병합이 있는 표")
    for pick in ("or", "and"):
        hit = [(r, t) for r, t in tabs if t[pick]["hv"] or t[pick]["hh"]]
        say("   `%s` — 표 **%d개 · 문서 %d개** · ⇠ **%d칸** · ⇡ **%d칸**"
            % (pick.upper(), len(hit), len({r["src"] for r, _ in hit}),
               sum(t[pick]["hv"] for _, t in hit),
               sum(t[pick]["hh"] for _, t in hit)))
    say("   두 규칙이 갈리는 표 %d개"
        % sum(1 for _r, t in tabs
              if (t["or"]["hv"], t["or"]["hh"])
              != (t["and"]["hv"], t["and"]["hh"])))
    say("")
    hit = [(r, t) for r, t in tabs if t[mode]["hv"] or t[mode]["hh"]]
    say("   격자선의 정보량 (숨은 구간이 있는 격자선만)")
    tally, cells = collections.Counter(), collections.Counter()
    for _r, t in hit:
        for _d, _n, tot, on in t[mode]["lines"]:
            if tot == on:
                continue
            key = ("선 있는 구간 1개뿐" if on == 1
                   else "절반 미만" if on * 2 < tot else "절반 이상")
            tally[key] += 1
            cells[key] += tot - on
    say("   %-18s %8s %10s" % ("격자선의 꼴", "격자선", "숨은 구간"))
    for key in ("선 있는 구간 1개뿐", "절반 미만", "절반 이상"):
        say("   %-18s %8d %10d" % (key, tally[key], cells[key]))
    lone = [(r, t) for r, t in hit
            if any(on == 1 and tot > 2 for _d, _n, tot, on in t[mode]["lines"])]
    rest = [(r, t) for r, t in hit if (r, t) not in lone]
    say("")
    say("   `선 있는 구간 1개뿐 ∧ 구간 3개 이상` 인 격자선을 가진 표"
        " **%d개 · %d문서** · ⇠+⇡ **%d칸**"
        % (len(lone), len({r["src"] for r, _ in lone}),
           sum(t[mode]["hv"] + t[mode]["hh"] for _, t in lone)))
    for r, t in sorted(lone, key=lambda x: -(x[1][mode]["hv"]
                                             + x[1][mode]["hh"])):
        say("      %-14s %-12s %3d행 x %-3d열  ⇠%-5d ⇡%d"
            % (r["src"][:14], t["path"], t[mode]["rows"], t[mode]["width"],
               t[mode]["hv"], t[mode]["hh"]))
    say("   그 꼴을 **뺀** 표 **%d개 · %d문서** · ⇠+⇡ **%d칸**"
        % (len(rest), len({r["src"] for r, _ in rest}),
           sum(t[mode]["hv"] + t[mode]["hh"] for _, t in rest)))
    say("")

    say("## 2. 직사각형이 아니어서 합치지 않은 묶음")
    rev = [(r, t) for r, t in tabs if t[mode]["reverted"]]
    say("   **%d묶음 · %d표 · %d문서**"
        % (sum(len(t[mode]["reverted"]) for _r, t in rev), len(rev),
           len({r["src"] for r, _ in rev})))
    say("   접지 못한 숨은 구간 %d개 / 숨은 구간 %d개"
        % (sum(t[mode]["raw_hv"] + t[mode]["raw_hh"] - t[mode]["hv"]
               - t[mode]["hh"] for _r, t in tabs),
           sum(t[mode]["raw_hv"] + t[mode]["raw_hh"] for _r, t in tabs)))
    for r, t in sorted(rev, key=lambda x: -len(x[1][mode]["reverted"]))[:12]:
        say("      %-14s %-12s 묶음 %d개 · 첫 묶음의 칸 %s"
            % (r["src"][:14], t["path"], len(t[mode]["reverted"]),
               brief(t[mode]["reverted"][0][1], 8)))
    say("")

    say("## 3. 반영 후 바뀌는 것 (`%s`)" % mode.upper())
    newfull = [(r, t, sorted(set(t[mode]["after"]["full"])
                             - set(t["before"]["full"]))) for r, t in hit]
    newfull = [x for x in newfull if x[2]]
    say("   **새 전폭 행** — 표 %d개 · 행 %d개"
        % (len(newfull), sum(len(x[2]) for x in newfull)))
    for r, t, got in sorted(newfull, key=lambda x: (x[0]["src"],
                                                    x[1]["path"])):
        say("      %-14s %-12s 새 %s" % (r["src"][:14], t["path"],
                                         brief(got, 8)))
    say("")
    newedge = [(r, t, sorted(set(t[mode]["after"].get("edge", []))
                             - set(t["before"].get("edge", []))))
               for r, t in hit]
    newedge = [x for x in newedge if x[2]]
    say("   **새 가장자리** — 표 %d개 · 행 %d개"
        % (len(newedge), sum(len(x[2]) for x in newedge)))
    for r, t, got in sorted(newedge, key=lambda x: (x[0]["src"],
                                                    x[1]["path"])):
        say("      %-14s %-12s 새 %s" % (r["src"][:14], t["path"],
                                         brief(got, 8)))
    say("")
    moved = [(r, t) for r, t in hit
             if t["before"]["kind"] != t[mode]["after"]["kind"]]
    say("   **격자 분류가 바뀌는 표 %d개**" % len(moved))
    for r, t in sorted(moved, key=lambda x: (x[0]["src"], x[1]["path"])):
        say("      %-14s %-12s %s → %s" % (r["src"][:14], t["path"],
                                           t["before"]["kind"],
                                           t[mode]["after"]["kind"]))
    form = [(r, t) for r, t in tabs if t["before"]["kind"] == "서식 후보"]
    say("")
    say("   **서식 후보 %d표** 가운데 숨은 병합이 있는 것 %d표 · 분류가"
        " 바뀌는 것 %d표"
        % (len(form),
           sum(1 for _r, t in form if t[mode]["hv"] or t[mode]["hh"]),
           sum(1 for _r, t in form
               if t[mode]["after"]["kind"] != "서식 후보")))
    say("")

    say("## 4. 예시 5개 — ⇠ ⇡ 를 포함한 **테두리 포함** 격자 그림")
    say("   1 의 `선 있는 구간 1개뿐` 꼴을 뺀 표에서 고른다")
    pick = sorted([x for x in rest if x[1][mode].get("picture")],
                  key=lambda x: -(x[1][mode]["hv"] + x[1][mode]["hh"]))
    step = max(1, len(pick) // 5)
    for r, t in [pick[n] for n in range(0, min(len(pick), 5 * step),
                                        step)][:5]:
        say("")
        say("   ### %s %s — d1=%s · %d행 × 격자 %d열 · ⇠%d ⇡%d"
            % (r["src"][:40], t["path"], t["d1"], t[mode]["rows"],
               t[mode]["width"], t[mode]["hv"], t[mode]["hh"]))
        say("   분류 %s → %s · 전폭 %s → %s · 가장자리 %s → %s"
            % (t["before"]["kind"], t[mode]["after"]["kind"],
               brief(t["before"]["full"], 8),
               brief(t[mode]["after"]["full"], 8),
               brief(t["before"].get("edge", []), 8),
               brief(t[mode]["after"].get("edge", []), 8)))
        cap = 2 * 14 + 1          # 격자 14행까지
        for line in t[mode]["picture"][:cap]:
            say("   %s" % line)
        if len(t[mode]["picture"]) > cap:
            say("   … 격자 %d행 더" % (t[mode]["rows"] - 14))
    return "\n".join(out)


def main() -> int:
    if sys.argv[1] == "--show":
        with open(sys.argv[2], encoding="utf-8") as fp:
            print(show(json.load(fp),
                       sys.argv[3] if len(sys.argv) > 3 else "or"))
        return 0
    dest, paths = sys.argv[1], sys.argv[2:]
    rows = run(paths)
    with open(dest, "w", encoding="utf-8") as fp:
        json.dump(rows, fp, ensure_ascii=False)
    print(show(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
