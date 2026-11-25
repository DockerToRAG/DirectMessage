# -*- coding: utf-8 -*-
"""T1a-2 — T1a 결과 확인. **측정 전용.** 격자는 `canon_worker` 의 것을 쓴다.

    python3 05_external/tools/canon_detail.py <출력.json> <경로...>
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "canon_detail_worker.py")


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

    say("## 1. 퇴화 × data")
    here = [(r, t) for r, t in tabs
            if t["kind"] == "퇴화" and t["d1"] == "data"]
    say("   **%d표 · %d문서**" % (len(here), len({r["src"] for r, _ in here})))
    say("   퇴화가 걸린 **자리**")
    say("   %-18s %5s" % ("자리", "표"))
    for key, n in sorted(collections.Counter(t["why"] for _, t in here)
                         .items(), key=lambda kv: -kv[1]):
        say("   %-18s %5d" % (key, n))
    say("")
    for r, t in sorted(here, key=lambda x: (x[0]["src"], x[1]["path"])):
        say("   %s %s — %d행 × %d열 · 퇴화 자리 **%s** · 논리 열 %d · 정답지 %s"
            % (r["src"], t["path"], t["rows"], t["width"], t["why"],
               t["logical"], "있음" if t["golden"] else "없음"))
        if t["why"] == "논리 열 1개":
            say("      논리 열이 1개가 된 이유: **%s**" % t["one_why"])
        for n, line in enumerate(t["grid"]):
            say("      r%-3d %s  %s" % (n, line, t["sigs"][n]))

    say("")
    say("## 2. 서식 후보 70표의 분해 (c′)")
    form = [(r, t) for r, t in tabs if t["kind"] == "서식 후보"]
    seg = [(r, t) for r, t in form if t["cprime"] is not None
           and t["cprime"] <= 1]
    sheet = [(r, t) for r, t in form if t["cprime"] is not None
             and t["cprime"] >= 2]
    none = [(r, t) for r, t in form if t["cprime"] is None]
    say("   서식 후보 **%d표**" % len(form))
    say("   %-14s %6s %6s" % ("분류", "표", "문서"))
    say("   %-14s %6d %6d" % ("구간 레코드 (c′≤1)", len(seg),
                              len({r["src"] for r, _ in seg})))
    say("   %-14s %6d %6d" % ("양식 (c′≥2)", len(sheet),
                              len({r["src"] for r, _ in sheet})))
    if none:
        say("   %-14s %6d  (전폭 행을 빼면 남는 행이 없다)"
            % ("판정 불가", len(none)))
    say("   c′ 분포 %s"
        % dict(sorted(collections.Counter(t["cprime"] for _, t in form
                                          if t["cprime"] is not None)
                      .items())))
    mid = [(r, t) for r, t in form if t["mid_full"]]
    say("   70표 가운데 **중간 전폭 행이 하나라도 있는 표 %d개** · 중간 전폭 행 %d행"
        % (len(mid), sum(t["mid_full"] for _, t in mid)))
    for name, pool in (("구간 레코드", seg), ("양식", sheet)):
        say("")
        say("   ### %s 예시 %d표" % (name, min(3, len(pool))))
        for r, t in sorted(pool, key=lambda x: (x[0]["src"], x[1]["path"]))[:3]:
            say("   %s %s — %d행 × %d열 · c=%s · c′=%s · 중간 전폭 %d"
                % (r["src"], t["path"], t["rows"], t["width"], t["change"],
                   t["cprime"], t["mid_full"]))
            for n, line in enumerate(t["grid"]):
                say("      r%-3d %s  %s" % (n, line, t["sigs"][n]))

    say("")
    say("## 3. 떼어 낸 가장자리 91표")
    edge = [(r, t) for r, t in tabs
            if t["head"] or t["tail"] or t["left"] or t["right"]]
    say("   **%d표 · %d문서**" % (len(edge), len({r["src"] for r, _ in edge})))
    say("   **앞선 보고의 좌·우 전폭 열 분포는 `격자 열` 단위였다.** 둘을 함께 적는다")
    for name, a, b in (("좌 전폭 열", "left", "left_logical"),
                       ("우 전폭 열", "right", "right_logical")):
        say("   %-12s 격자 열 %s" % (name, dict(sorted(
            collections.Counter(t[a] for _, t in tabs).items()))))
        say("   %-12s 논리 열 %s" % ("", dict(sorted(
            collections.Counter(t[b] for _, t in tabs).items()))))
    say("")
    say("   떼어 낸 조각의 내용 종류 (조각 하나 = 떼어 낸 행 하나 또는 열 구간 하나)")
    kinds = collections.Counter()
    for _, t in edge:
        for piece in t["pieces"]:
            kinds[(piece["side"], piece["kind"])] += 1
    say("   %-10s %-14s %6s" % ("자리", "내용", "조각"))
    for (side, kind), n in sorted(kinds.items(),
                                  key=lambda kv: (kv[0][0], -kv[1])):
        say("   %-10s %-14s %6d" % (side, kind, n))
    say("")
    say("   오른쪽 전폭 열이 있는 표")
    right = [(r, t) for r, t in tabs if t["right"]]
    say("   **%d표**" % len(right))
    for r, t in sorted(right, key=lambda x: (x[0]["src"], x[1]["path"])):
        say("   %s %s — %d행 × %d열 · 우 %d격자열(%d논리열) · 분류 %s"
            % (r["src"], t["path"], t["rows"], t["width"], t["right"],
               t["right_logical"], t["kind"]))
        for n, line in enumerate(t["grid"]):
            say("      r%-3d %s  %s" % (n, line, t["sigs"][n]))

    say("")
    say("## 4. 행 밖 칸 (`·`)")
    dots = [(r, t) for r, t in tabs if t["dots"]]
    say("   `·` 가 나온 표 **%d개 · %d문서** · 칸 **%d개**"
        % (len(dots), len({r["src"] for r, _ in dots}),
           sum(t["dots"] for _, t in dots)))
    for r, t in sorted(dots, key=lambda x: -x[1]["dots"])[:12]:
        say("   %-40s %-12s %d칸 (%d행 × %d열)"
            % (r["src"][:40], t["path"], t["dots"], t["rows"], t["width"]))
    return "\n".join(out)


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: canon_detail.py <출력.json> <경로...>")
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
