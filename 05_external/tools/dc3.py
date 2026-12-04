# -*- coding: utf-8 -*-
"""DC-3 집계. 일꾼은 `dc3_worker.py` 다. **측정 전용.**

    python3 05_external/tools/dc3.py <출력.json> <경로...>
    python3 05_external/tools/dc3.py --show <출력.json>
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "dc3_worker.py")
ENV = dict(os.environ, W2M_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1")
# `70389ae` 가 낸 표 단위 분포
BASE = {1: 87, 2: 150, 3: 25, 4: 195}
WAYS = (("DC-1 (구간 안의 행이 기준)", "old"),
        ("보정 2 — `rest0` (기준 행 가운데 첫 행)", "rest0"),
        ("표 전체 집계 — `wide` (기준 행 전부의 **칸** 최빈)", "wide"),
        ("최빈 기준 — `mode` (기준 행마다의 최빈을 모아 **행** 최빈)", "mode"))


def nfc(text):
    return unicodedata.normalize("NFC", text)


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


def best(t, way):
    segs = t["segs"]
    if not segs:
        return 4
    if way == "old":
        return min(s["grade_old"]["row"] for s in segs)
    return min(s["each"].get(way, {"row": 4})["row"] for s in segs)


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

    say("## 1. 기준 넷의 뜻")
    say("   `_g2_row` 의 조건식은 넷 다 같다. 다른 것은 기준 벡터 `base` 를")
    say("   **어디서 얻는가**뿐이다")
    say("")
    say("   %-8s %s" % ("rest0", "기준 행 가운데 **첫 행**의 칸들을 세어 최빈"
                        " (= `70389ae` 원본)"))
    say("   %-8s %s" % ("wide", "기준 행 **전부의 칸**을 한 자루에 넣고 세어"
                        " 최빈 — **칸 단위**"))
    say("   %-8s %s" % ("mode", "기준 행마다 그 행의 최빈 칸 벡터를 뽑고, 그"
                        " **행 벡터들**을 세어 최빈 — **행 단위**"))
    say("")
    say("   DC-2 에서 \"표 전체 집계\" 라고 적은 것이 `wide` 다. 칸이 많은 행")
    say("   하나가 `wide` 를 끌고 갈 수 있고, `mode` 는 행마다 한 표씩 준다")
    say("")
    say("   ### 이력서_작성본")
    for r, t in tabs:
        if not nfc(r["src"]).startswith("이력서"):
            continue
        for index, seg in enumerate(t["segs"], 1):
            each = seg["each"]
            say("   S%d r%d~r%-3d DC-1 %d(%d행) · rest0 %d(%d행) ·"
                " wide %d(%d행) · **mode %d(%d행)**"
                % (index, seg["rows"][0], seg["rows"][-1],
                   seg["grade_old"]["row"], seg["grade_old"]["head_rows"],
                   each["rest0"]["row"], each["rest0"]["head_rows"],
                   each["wide"]["row"], each["wide"]["head_rows"],
                   each["mode"]["row"], each["mode"]["head_rows"]))
    say("")

    say("## 2. §6 교차표 — 네 판 (`data` 표만)")
    data = [(r, t) for r, t in tabs if t["d1"] == "data" and t["table_grade"]]
    say("   분모 %d표" % len(data))
    for name, way in WAYS:
        cross = collections.Counter()
        for _r, t in data:
            cross[(t["table_grade"]["row"], best(t, way))] += 1
        say("")
        say("   ### %s" % name)
        say("   %-16s %s" % ("표 단위 ↓ / 구간 최선 →",
                             "".join("%8d" % g for g in (1, 2, 3, 4))))
        for a in (1, 2, 3, 4):
            if not any(cross[(a, b)] for b in (1, 2, 3, 4)):
                continue
            say("   %-16d %s" % (a, "".join("%8d" % cross[(a, b)]
                                            for b in (1, 2, 3, 4))))
        say("   표 단위 4 → 구간 1~3 **%d표** · 표 단위 2·3 → 구간 4 **%d표**"
            % (sum(n for (a, b), n in cross.items() if a == 4 and b <= 3),
               sum(n for (a, b), n in cross.items()
                   if a in (2, 3) and b == 4)))
    say("")
    say("   ### 네 판에서 구간 최선이 서로 다른 표")
    diff = [(r, t) for r, t in data
            if len({best(t, w) for _n, w in WAYS}) > 1]
    say("   **%d표**" % len(diff))
    say("   %-14s %-12s %6s %6s %6s %6s %s"
        % ("문서", "표", "표단위", "DC-1", "wide", "mode", "rest0"))
    for r, t in sorted(diff, key=lambda x: (x[0]["src"], x[1]["path"])):
        say("   %-14s %-12s %6d %6d %6d %6d %6d"
            % (nfc(r["src"])[:14], t["path"], t["table_grade"]["row"],
               best(t, "old"), best(t, "wide"), best(t, "mode"),
               best(t, "rest0")))
    say("")

    say("## 3. 표 단위 등급을 **최빈 기준**으로 다시 잰다")
    say("   `70389ae` 의 분포와 견준다. 판정 함수는 바꾸지 않았다 —")
    say("   `_g1_row`·`_g3_row` 는 그대로 쓰고 `_g2_row` 의 기준만 갈았다")
    say("")
    one = collections.Counter(t["table_grade"]["row"] for _r, t in data)
    two = collections.Counter(t["table_mode"]["row"] for _r, t in data)
    three = collections.Counter(t["table_wide"]["row"] for _r, t in data)
    say("   %-8s %10s %10s %10s %10s"
        % ("등급", "70389ae", "다시 센 값", "wide", "mode"))
    for grade in (1, 2, 3, 4):
        say("   %-8d %10d %10d %10d %10d"
            % (grade, BASE[grade], one[grade], three[grade], two[grade]))
    say("")
    if one != collections.Counter(BASE):
        say("   **다시 센 `70389ae` 값이 기록과 다르다** — %s vs %s"
            % (dict(sorted(one.items())), BASE))
    else:
        say("   다시 센 `70389ae` 값이 기록과 **같다**")
    moved = [(r, t) for r, t in data
             if t["table_grade"]["row"] != t["table_mode"]["row"]]
    say("")
    say("   최빈 기준에서 **등급이 바뀐 표 %d개 · %d문서**"
        % (len(moved), len({r["src"] for r, _ in moved})))
    say("   방향 %s"
        % dict(collections.Counter("%d→%d" % (t["table_grade"]["row"],
                                              t["table_mode"]["row"])
                                   for _r, t in moved)))
    say("")
    say("   %-14s %-12s %-18s %s" % ("문서", "표", "70389ae", "최빈 기준"))
    for r, t in sorted(moved, key=lambda x: (x[0]["src"], x[1]["path"]))[:20]:
        say("   %-14s %-12s %-18s %s"
            % (nfc(r["src"])[:14], t["path"],
               "등급%d(%d행) %s" % (t["table_grade"]["row"],
                                    t["table_grade"]["head_rows"],
                                    t["table_grade"]["why"][:14]),
               "등급%d(%d행) %s" % (t["table_mode"]["row"],
                                    t["table_mode"]["head_rows"],
                                    t["table_mode"]["why"][:22])))
    if len(moved) > 20:
        say("   … %d표 더" % (len(moved) - 20))
    say("")

    say("## 4. 띠 제목 — 제목 행 규칙")
    segs = [(r, t, s) for r, t in tabs for s in t["segs"]]
    titled = [x for x in segs if x[2]["title"]
              and x[2]["title"]["text"].strip()]
    say("   구간 %d개 가운데 띠 제목이 붙은 구간 **%d개 · %d표 · %d문서**"
        % (len(segs), len(titled),
           len({(r["src"], t["path"]) for r, t, _ in titled}),
           len({r["src"] for r, _, _ in titled})))
    multi = [x for x in titled if len(x[2]["title"]["band"]) > 1]
    say("   그중 띠가 **여러 행**인 구간 %d개" % len(multi))
    say("   제목 행이 띠의 **첫 행이 아닌** 구간 **%d개**"
        % sum(1 for x in multi
              if x[2]["title"]["row"] != x[2]["title"]["band"][0]))
    say("   사유 분포 %s"
        % dict(collections.Counter(x[2]["title"]["why"].split("%")[0]
                                   .split("[")[0].strip()
                                   for x in titled)))
    say("   제목 글자 길이 — 중위 %d · 최대 %d"
        % (sorted(len(s["title"]["text"]) for _r, _t, s in titled)
           [len(titled) // 2] if titled else 0,
           max([len(s["title"]["text"]) for _r, _t, s in titled] or [0])))
    say("")
    say("   ### 이력서_작성본의 구간별 띠 제목")
    for r, t in tabs:
        if not nfc(r["src"]).startswith("이력서"):
            continue
        for index, seg in enumerate(t["segs"], 1):
            got = seg["title"]
            say("   S%d r%d~r%-3d 띠 %s · 제목 행 r%s · %s"
                % (index, seg["rows"][0], seg["rows"][-1],
                   (got or {}).get("band"), (got or {}).get("row"),
                   (got or {}).get("why", "")))
            say("        %r" % (got or {}).get("text", ""))
    say("")
    say("   ### 제목 행이 띠의 첫 행이 아닌 예시")
    for r, t, s in multi[:6]:
        if s["title"]["row"] == s["title"]["band"][0]:
            continue
        say("   %-14s %-12s 구간 r%d~r%d · 띠 %s → 제목 행 r%d"
            % (nfc(r["src"])[:14], t["path"], s["rows"][0], s["rows"][-1],
               s["title"]["band"], s["title"]["row"]))
        say("        %r" % s["title"]["text"][:70])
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
