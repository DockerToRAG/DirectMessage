# -*- coding: utf-8 -*-
"""U-2 — 두 규칙의 영향 집계. 일꾼은 `u2_worker.py` 다. **측정 전용.**

    python3 05_external/tools/u2.py <출력.json> <경로...>
    python3 05_external/tools/u2.py --show <출력.json>
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "u2_worker.py")
ENV = dict(os.environ, W2M_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1")
DEGEN = ("degenerate_row", "degenerate_col")
GOLDEN = ("L1_naive_spec", "L1_spec02", "L2_complex_spec", "L2_math_spec")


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
        if index % 25 == 0:
            print("  … %d/%d" % (index, len(paths)), flush=True)
    return rows


def show(rows):
    out = []
    say = out.append
    ok = [r for r in rows if "error" not in r]
    bad = [r for r in rows if "error" in r]
    say("경로 %d · 잰 것 %d · 실패 %d" % (len(rows), len(ok), len(bad)))
    for r in bad:
        say("   실패 %s — %s" % (r["src"], r["error"][:90]))
    say("")

    say("## 규칙 ① — 풀려 나온 블록은 선언된 제목만")
    lost, kept = [], []
    for r in ok:
        after = {h["path"] for h in (r["1a"]["heads"] or [])}
        for h in r["base_heads"]:
            (kept if h["path"] in after else lost).append((r, h))
    say("   사라지는 제목 **%d개 · %d문서**"
        % (len(lost), len({r["src"] for r, _ in lost})))
    say("   출처 %s" % dict(collections.Counter(h["source"]
                                                for _, h in lost)))
    say("   소유 표의 D1 %s"
        % dict(collections.Counter(h["d1"] or "(표 밖)" for _, h in lost)))
    say("   계층 %s" % dict(sorted(collections.Counter(
        h["level"] for _, h in lost).items())))
    say("")
    say("   남는 제목 %d개 · 그중 표 안 %d개"
        % (len(kept), sum(1 for _, h in kept if h["table"])))
    say("")
    solo, multi = [], []
    for r, h in lost:
        tab = r["tables"].get(h["table"], {})
        (solo if tab.get("rows") == 1 else multi).append((r, h, tab))
    say("   출력에 `#` 으로 **보이는** 것 %d개 / 라벨만 있고 안 보이는 것 %d개"
        % (sum(1 for _, h in lost
               if h["d1"] in ("degenerate_row", "degenerate_col", "grid")),
           sum(1 for _, h in lost
               if h["d1"] not in ("degenerate_row", "degenerate_col",
                                  "grid"))))
    say("   안 보이는 것은 **중첩 `data` 표의 칸**이다 — 바깥 표가 풀리는")
    say("   표이면 `is_candidate` 의 `layout` 관문이 통과시키지만, 그 칸은")
    say("   `_segment` 가 GFM 칸으로 내므로 `#` 이 붙지 않는다 (F-30 과 같은 꼴)")
    say("")
    bag = collections.defaultdict(list)
    for r, h in lost:
        bag[(r["src"][:14], h["table"])].append((r, h))
    say("   ### 소유 표마다의 제목 수 — **표 %d개**" % len(bag))
    say("   한 표가 제목을 여럿 내면 그것은 제목 목록이 아니라 **라벨 목록**이다")
    say("   %-14s %-26s %-14s %4s  %s"
        % ("문서", "표", "D1/행", "제목", "첫 글자 셋"))
    for key in sorted(bag, key=lambda k: (-len(bag[k]), k)):
        got = bag[key]
        tab = got[0][0]["tables"].get(key[1], {})
        say("   %-14s %-26s %-14s %4d  %s"
            % (key[0], key[1][:26],
               "%s/%s행" % (str(tab.get("d1", "?"))[:10],
                            tab.get("rows", "?")),
               len(got),
               " · ".join(h["text"][:20] for _, h in got[:3])))
    say("")
    say("   제목 1~2개를 낸 표 %d개 · 제목 %d개"
        % (sum(1 for k in bag if len(bag[k]) <= 2),
           sum(len(bag[k]) for k in bag if len(bag[k]) <= 2)))
    say("   제목 3개 이상인 표 %d개 · 제목 %d개"
        % (sum(1 for k in bag if len(bag[k]) > 2),
           sum(len(bag[k]) for k in bag if len(bag[k]) > 2)))
    say("")
    say("   ### 사라지는 제목 전수 — (1행) 은 1행 표의 제목이다")
    say("   %-14s %-26s %-3s %-9s %-13s %s"
        % ("문서", "경로", "h", "출처", "소유 표", "글자"))
    for r, h, tab in sorted(lost and solo + multi,
                            key=lambda x: (x[0]["src"], x[1]["path"])):
        say("   %-14s %-26s h%-2d %-9s %-13s %s%r"
            % (r["src"][:14], h["path"][:26], h["level"], h["source"],
               "%s/%d행" % (h["d1"][:9], tab.get("rows", -1)),
               "(1행) " if tab.get("rows") == 1 else "", h["text"][:40]))
    say("")

    say("## 규칙 ① — 새로 제목이 되는 **선언** 제목 (F-30 수정 쪽)")
    flat = [(r, x) for r in ok for x in r["1b"]["flat"]]
    say("   **%d개 · %d문서**"
        % (len(flat), len({r["src"] for r, _ in flat})))
    for r, x in sorted(flat, key=lambda p: (p[0]["src"], p[1][0])):
        say("   %-14s %-12s r%-3s h%d %r"
            % (r["src"][:14], x[0], x[1], x[2], x[3][:48]))
    say("")

    say("## 규칙 ② — 한 줄로 합쳐지는 행")
    join = [(r, x) for r in ok for x in r["2"]["joined"]]
    say("   **%d행 · %d표 · %d문서**"
        % (len(join), len({(r["src"], x[0]) for r, x in join}),
           len({r["src"] for r, _ in join})))
    say("   칸 수 분포 %s"
        % dict(sorted(collections.Counter(x[2] for _, x in join).items())))
    tabs = collections.Counter((r["src"], x[0]) for r, x in join)
    say("   표마다 이어진 행 수 분포 %s"
        % dict(sorted(collections.Counter(tabs.values()).items())))
    say("")
    say("   예시 (문서마다 하나)")
    seen = set()
    for r, x in sorted(join, key=lambda p: (p[0]["src"], p[1][0], p[1][1])):
        if r["src"] in seen:
            continue
        seen.add(r["src"])
        say("   %-14s %-12s r%-3s 칸%d" % (r["src"][:14], x[0], x[1], x[2]))
        say("      %r" % x[3][:88])
    say("")

    say("## 출력이 바뀌는 문서")
    for name in ("1a", "1b", "2", "all"):
        changed = [r for r in ok if not r[name]["same"]]
        say("   %-4s **%d문서** / %d" % (name, len(changed), len(ok)))
    say("")
    say("   규칙별 겹침")
    tally = collections.Counter(
        tuple(n for n in ("1a", "1b", "2") if not r[n]["same"]) for r in ok)
    for key, n in sorted(tally.items(), key=lambda kv: -kv[1]):
        say("   %-20s %d문서" % (" + ".join(key) or "(변화 없음)", n))
    say("")

    say("## 정답지 변화")
    for r in ok:
        if not any(r["src"].startswith(g) for g in GOLDEN):
            continue
        say("   %-20s 1a=%-5s 1b=%-5s 2=%-5s all=%-5s"
            % (r["src"], r["1a"]["same"], r["1b"]["same"],
               r["2"]["same"], r["all"]["same"]))
    mine = [r for r in ok
            if any(r["src"].startswith(g) for g in GOLDEN)]
    say("   골든 문서 %d개 가운데 출력이 바뀌는 것 **%d개**"
        % (len(mine), sum(1 for r in mine if not r["all"]["same"])))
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
