# -*- coding: utf-8 -*-
"""T1b-0 집계. 일꾼은 `t1b0_worker.py` 다. **측정 전용.**

    python3 05_external/tools/t1b0.py <출력.json> <경로...>
    python3 05_external/tools/t1b0.py --show <출력.json>
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "t1b0_worker.py")
ENV = dict(os.environ, W2M_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1")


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


def show(rows):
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

    say("## 1. 크기")
    say("   %-22s %8s %8s %8s" % ("", "중위", "최대", "합"))

    def stat(name, seq):
        got = sorted(seq)
        mid = got[len(got) // 2] if got else 0
        say("   %-22s %8s %8s %8s" % (name, mid, max(got or [0]), sum(got)))
    stat("원본 행 n", [t["n"] for _r, t in tabs])
    stat("원본 열 m (gridCol)", [t["m"] for _r, t in tabs])
    stat("격자 폭 (실측 보정 후)", [t["width"] for _r, t in tabs])
    stat("논리 열 (D-39)", [t["logical"] for _r, t in tabs])
    stat("가장자리 뗀 뒤 본문 행", [t["body_rows"] for _r, t in tabs])
    say("")
    say("   `m` 과 격자 폭이 다른 표 %d개 (tblGrid 가 비거나 실측이 더 넓다)"
        % sum(1 for _r, t in tabs if t["m"] != t["width"]))
    say("   논리 열 < 격자 폭 인 표 %d개 (가짜 병합이 있다)"
        % sum(1 for _r, t in tabs if t["logical"] < t["width"]))
    say("")

    say("## 2. 구간 값 분포와 층별 기여")
    segs = collections.Counter()
    for _r, t in tabs:
        segs.update(t["segs"])
    total = sum(segs.values())
    for key in ("선", "없음", "병합 안쪽"):
        say("   %-10s %8d  %5.1f%%"
            % (key, segs[key], 100.0 * segs[key] / total if total else 0))
    say("   합         %8d" % total)
    say("")
    say("   `선` 의 값을 **정한 층**")
    layers = collections.Counter()
    for _r, t in tabs:
        layers.update(t["layers"])
    for key, n in sorted(layers.items(), key=lambda kv: -kv[1]):
        say("   %-14s %8d  %5.1f%%"
            % (key or "(없음)", n, 100.0 * n / segs["선"] if segs["선"] else 0))
    say("")
    say("   그중 **스타일 조건부**의 종류별")
    kinds = collections.Counter()
    for _r, t in tabs:
        kinds.update(t["cond_kinds"])
    if not kinds:
        say("   없음 — 조건부가 최종 값을 정한 구간이 **0개**다")
    for key, n in sorted(kinds.items(), key=lambda kv: -kv[1]):
        say("   %-14s %8d" % (key, n))
    say("")
    say("   `선` 의 종류 (`val`)")
    vals = collections.Counter()
    for _r, t in tabs:
        vals.update(t["vals"])
    for key, n in sorted(vals.items(), key=lambda kv: -kv[1])[:10]:
        say("   %-14s %8d" % (key, n))
    say("")
    say("   맞댄 선언이 **어긋난 구간** — OR %d개 · AND %d개 · %d표"
        % (sum(t["clash"] for _r, t in tabs),
           sum(t["clash_and"] for _r, t in tabs),
           sum(1 for _r, t in tabs if t["clash"])))
    say("   `선` 구간 수가 OR 과 AND 에서 다른 표 %d개"
        % sum(1 for _r, t in tabs if t["line_or"] != t["line_and"]))
    say("")

    say("## 3. 조건부 서식과 L-1 판정")
    seen = [(r, t) for r, t in tabs if t["cond_seen"]]
    say("   `tblStylePr` 를 **가진 스타일**을 쓴 표 %d개 · %d문서"
        % (len(seen), len({r["src"] for r, _ in seen})))
    gave = [(r, t) for r, t in tabs if t["cond_kinds"]]
    say("   조건부가 **선을 준** 표 **%d개 · %d문서**"
        % (len(gave), len({r["src"] for r, _ in gave})))
    for r, t in sorted(gave, key=lambda x: (x[0]["src"], x[1]["path"]))[:12]:
        say("      %-14s %-12s %s" % (r["src"][:14], t["path"],
                                      t["cond_kinds"]))
    say("")
    none_layer = [(r, t) for r, t in tabs if not t["line_or"]]
    none_l1 = [(r, t) for r, t in tabs if not t["l1_visible"]]
    say("   보이는 선 없음 — 테두리 층 **%d표** · L-1 %d표"
        % (len(none_layer), len(none_l1)))
    key_layer = {(r["src"], t["path"]) for r, t in none_layer}
    key_l1 = {(r["src"], t["path"]) for r, t in none_l1}
    say("   **판정이 바뀐 표 %d개**" % len(key_layer ^ key_l1))
    for one in sorted(key_layer - key_l1):
        say("      %-14s %-12s L-1 선있음 → 층 선없음" % (one[0][:14], one[1]))
    for one in sorted(key_l1 - key_layer):
        say("      %-14s %-12s L-1 선없음 → 층 선있음" % (one[0][:14], one[1]))
    say("")

    say("## 4. `w:tblCellSpacing` 이 0 이 아닌 표")
    gap = [(r, t) for r, t in tabs if t["spacing"]]
    say("   **%d표 · %d문서** (충돌 해소를 하지 않는다)"
        % (len(gap), len({r["src"] for r, _ in gap})))
    for r, t in sorted(gap, key=lambda x: (x[0]["src"], x[1]["path"]))[:10]:
        say("      %-14s %-12s spacing=%d" % (r["src"][:14], t["path"],
                                              t["spacing"]))
    say("")

    say("## 5. 대응표 검사에 실패한 표")
    miss = [(r, t) for r, t in tabs if t["map_bad_n"]]
    say("   **%d표 · %d문서** · 어긋난 칸 %d개"
        % (len(miss), len({r["src"] for r, _ in miss}),
           sum(t["map_bad_n"] for _r, t in miss)))
    for r, t in sorted(miss, key=lambda x: -x[1]["map_bad_n"])[:12]:
        say("      %-14s %-12s %d개 · %s"
            % (r["src"][:14], t["path"], t["map_bad_n"], t["map_bad"][:2]))
    say("")

    say("## 6. 칸 안쪽 여백 (기록만)")
    odd = [(r, t) for r, t in tabs if t["odd_mar"]]
    say("   표 기본값과 **다른 칸이 있는 표 %d개 · %d문서** · 칸 %d개"
        % (len(odd), len({r["src"] for r, _ in odd}),
           sum(t["odd_mar"] for _r, t in odd)))
    say("   `gridBefore` 가 있는 표 %d개 · `gridAfter` 가 있는 표 %d개"
        % (sum(1 for _r, t in tabs if any(t["before"])),
           sum(1 for _r, t in tabs if any(t["after"]))))
    return "\n".join(out)


def main() -> int:
    if sys.argv[1] == "--show":
        with open(sys.argv[2], encoding="utf-8") as fp:
            print(show(json.load(fp)))
        return 0
    dest, paths = sys.argv[1], sys.argv[2:]
    rows = run(paths)
    with open(dest, "w", encoding="utf-8") as fp:
        json.dump(rows, fp, ensure_ascii=False)
    print(show(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
