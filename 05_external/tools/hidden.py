# -*- coding: utf-8 -*-
"""T1b — 선 기준 숨은 병합 집계. 일꾼은 `hidden_worker.py` 다. **측정 전용.**

    python3 05_external/tools/hidden.py <출력.json> <경로...>
    python3 05_external/tools/hidden.py --show <출력.json>
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "hidden_worker.py")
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


def brief(seq, keep=12):
    """긴 행 목록을 자른다. 600행 표의 전수를 그대로 찍으면 읽을 수 없다."""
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
    good = [(r, t) for r, t in tabs if not t["bad"]]
    say("경로 %d · 잰 것 %d · 실패 %d · 본문 표 %d (격자 검사 통과 %d)"
        % (len(rows), len(ok), len(bad), len(tabs), len(good)))
    for r in bad:
        say("   실패 %s — %s" % (r["src"], r["error"][:90]))
    say("")
    say("## 1. 숨은 병합이 있는 표")
    for pick in ("or", "and"):
        hit = [(r, t) for r, t in good
               if t[pick]["hv"] or t[pick]["hh"]]
        say("   `%s` 규칙 — 표 **%d개 · 문서 %d개** · ⇠ **%d칸** · ⇡ **%d칸**"
            % (pick.upper(), len(hit), len({r["src"] for r, _ in hit}),
               sum(t[pick]["hv"] for _, t in hit),
               sum(t[pick]["hh"] for _, t in hit)))
    say("")
    say("   두 규칙이 갈리는 표 **%d개**"
        % sum(1 for r, t in good
              if (t["or"]["hv"], t["or"]["hh"])
              != (t["and"]["hv"], t["and"]["hh"])))
    say("   맞댄 두 칸의 선언이 **어긋난 경계** %d개 · %d표 (`or` 로 셌다)"
        % (sum(t["or"]["clash"] for _, t in good),
           sum(1 for _, t in good if t["or"]["clash"])))
    say("")
    say("   직사각형이 아니라 **되돌린 묶음** %d개 · %d표"
        % (sum(len(t[mode]["reverted"]) for _, t in good),
           sum(1 for _, t in good if t[mode]["reverted"])))
    raw = sum(t[mode]["raw_hv"] + t[mode]["raw_hh"] for _, t in good)
    kept = sum(t[mode]["hv"] + t[mode]["hh"] for _, t in good)
    say("   숨은 구간 %d개 가운데 **%d개를 접었다** (나머지는 직사각형 조건)"
        % (raw, kept))
    say("")

    hit = [(r, t) for r, t in good if t[mode]["hv"] or t[mode]["hh"]]
    say("## 1-b. 격자선의 정보량 — **선 있는 구간이 1개뿐**인 격자선")
    say("   정의가 \"다른 구간에는 선이 있는데 이 구간에만 없다\" 이므로,")
    say("   격자선의 **한 구간에만** 선이 있으면 나머지 전부가 숨은 병합이 된다.")
    say("   머리 행만 세로선을 가진 표가 그 꼴이고, 표가 **통째로 1열로 접힌다.**")
    say("")
    tally, cells = collections.Counter(), collections.Counter()
    for r, t in hit:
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
    say("")
    lone = [(r, t) for r, t in hit
            if any(on == 1 and tot > 2 for _d, _n, tot, on in t[mode]["lines"])]
    rest = [(r, t) for r, t in hit if (r, t) not in lone]
    say("   그 꼴의 격자선을 가진 표 **%d개 · %d문서** · ⇠+⇡ **%d칸**"
        % (len(lone), len({r["src"] for r, _ in lone}),
           sum(t[mode]["hv"] + t[mode]["hh"] for _, t in lone)))
    for r, t in sorted(lone, key=lambda x: -(x[1][mode]["hv"]
                                             + x[1][mode]["hh"])):
        say("      %-14s %-12s %3d행 x %-3d열  ⇠%-5d ⇡%d"
            % (r["src"][:14], t["path"], t["rows"], t["width"],
               t[mode]["hv"], t[mode]["hh"]))
    say("")
    say("   그 꼴을 **뺀** 표 **%d개 · %d문서** · ⇠+⇡ **%d칸**"
        % (len(rest), len({r["src"] for r, _ in rest}),
           sum(t[mode]["hv"] + t[mode]["hh"] for _, t in rest)))
    say("   이 %d표에서 새 전폭 행 %d개 · 새 가장자리 %d개 · 분류 변화 %d표"
        % (len(rest),
           sum(len(set(t[mode]["after"]["full"]) - set(t["before"]["full"]))
               for _, t in rest),
           sum(len(set(t[mode]["after"].get("edge", []))
                   - set(t["before"].get("edge", []))) for _, t in rest),
           sum(1 for _, t in rest
               if t["before"]["kind"] != t[mode]["after"]["kind"])))
    say("")

    say("## 2. 반영했을 때 바뀌는 것 (`%s` 규칙)" % mode.upper())
    newfull = [(r, t, sorted(set(t[mode]["after"]["full"])
                             - set(t["before"]["full"])))
               for r, t in hit]
    newfull = [x for x in newfull if x[2]]
    say("   **새 전폭 행** — 표 %d개 · 행 %d개"
        % (len(newfull), sum(len(x[2]) for x in newfull)))
    for r, t, got in sorted(newfull, key=lambda x: (x[0]["src"], x[1]["path"])):
        say("      %-14s %-12s 새 %s"
            % (r["src"][:14], t["path"], brief(got, 8)))
        say("         전폭 %s → %s" % (brief(t["before"]["full"], 8),
                                       brief(t[mode]["after"]["full"], 8)))
    say("")
    newedge = [(r, t, sorted(set(t[mode]["after"].get("edge", []))
                             - set(t["before"].get("edge", []))))
               for r, t in hit]
    newedge = [x for x in newedge if x[2]]
    say("   **새 가장자리** — 표 %d개 · 행 %d개"
        % (len(newedge), sum(len(x[2]) for x in newedge)))
    for r, t, got in sorted(newedge, key=lambda x: (x[0]["src"], x[1]["path"])):
        say("      %-14s %-12s 새 %s"
            % (r["src"][:14], t["path"], brief(got, 8)))
        say("         가장자리 %s → %s"
            % (brief(t["before"].get("edge", []), 8),
               brief(t[mode]["after"].get("edge", []), 8)))
    say("")
    moved = [(r, t) for r, t in hit
             if t["before"]["kind"] != t[mode]["after"]["kind"]]
    say("   **격자 분류가 바뀌는 표** %d개" % len(moved))
    tally = collections.Counter((t["before"]["kind"], t[mode]["after"]["kind"])
                                for _, t in moved)
    for key, n in sorted(tally.items(), key=lambda kv: -kv[1]):
        say("      %-12s → %-12s %d표" % (key[0], key[1], n))
    for r, t in sorted(moved, key=lambda x: (x[0]["src"], x[1]["path"])):
        say("      %-14s %-12s %s → %s (c′ %s → %s · 되풀이 %s → %s)"
            % (r["src"][:14], t["path"], t["before"]["kind"],
               t[mode]["after"]["kind"], t["before"]["cprime"],
               t[mode]["after"]["cprime"], t["before"]["repeat"],
               t[mode]["after"]["repeat"]))
    say("")
    form = [(r, t) for r, t in good if t["before"]["kind"] == "서식 후보"]
    say("   **서식 후보 %d표** 가운데" % len(form))
    say("      숨은 병합이 있는 것 %d표"
        % sum(1 for _, t in form if t[mode]["hv"] or t[mode]["hh"]))
    say("      분류가 바뀌는 것   %d표 %s"
        % (sum(1 for _, t in form
               if t[mode]["after"]["kind"] != "서식 후보"),
           dict(collections.Counter(t[mode]["after"]["kind"]
                                    for _, t in form
                                    if t[mode]["after"]["kind"]
                                    != "서식 후보"))))
    for r, t in sorted(form, key=lambda x: (x[0]["src"], x[1]["path"])):
        if t[mode]["after"]["kind"] == "서식 후보":
            continue
        say("      %-14s %-12s → %s" % (r["src"][:14], t["path"],
                                        t[mode]["after"]["kind"]))
    say("")

    say("## 3. 예시 — ⇠ ⇡ 를 포함한 기호 격자 (`%s` 규칙)" % mode.upper())
    say("   **1-b 의 꼴을 뺀 24표**에서 고른다. 그 꼴의 표는 격자가 수백 행이고")
    say("   전부가 접히므로 예시로 쓸 수 없다 — 아래 3-b 에 따로 둔다")

    def sheet(r, t, cap=16):
        say("")
        say("   ### %s %s — d1=%s · %d행 × 격자 %d열 · ⇠%d ⇡%d"
            % (r["src"][:40], t["path"], t["d1"], t["rows"], t["width"],
               t[mode]["hv"], t[mode]["hh"]))
        say("   분류 %s → %s" % (t["before"]["kind"],
                                 t[mode]["after"]["kind"]))
        say("   전폭 %s → %s" % (brief(t["before"]["full"], 8),
                                 brief(t[mode]["after"]["full"], 8)))
        say("   가장자리 %s → %s" % (brief(t["before"].get("edge", []), 8),
                                     brief(t[mode]["after"].get("edge", []), 8)))
        say("   %-4s %-24s %-24s %s" % ("행", "선언만", "숨은 병합 반영",
                                        "서명(후)"))
        for n in range(min(t["rows"], cap)):
            say("   r%-3d %-24s %-24s %s"
                % (n, t["before"]["grid"][n], t[mode]["after"]["grid"][n],
                   t[mode]["after"]["sigs"][n]))
        if t["rows"] > cap:
            say("   … %d행 더" % (t["rows"] - cap))

    pick = sorted(rest, key=lambda x: -(x[1][mode]["hv"]
                                        + x[1][mode]["hh"]))
    step = max(1, len(pick) // 5)
    for r, t in [pick[n] for n in range(0, min(len(pick), 5 * step),
                                        step)][:5]:
        sheet(r, t)
    say("")
    say("## 3-b. 1-b 의 꼴 — 표가 통째로 접히는 모양 (앞 10행만)")
    for r, t in sorted(lone, key=lambda x: -(x[1][mode]["hv"]
                                             + x[1][mode]["hh"]))[:2]:
        sheet(r, t, cap=10)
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
