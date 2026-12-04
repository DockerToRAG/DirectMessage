# -*- coding: utf-8 -*-
"""DC-1 집계. 일꾼은 `dc1_worker.py` 다. **측정 전용.**

    python3 05_external/tools/dc1.py <출력.json> <경로...>
    python3 05_external/tools/dc1.py --show <출력.json>
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "dc1_worker.py")
ENV = dict(os.environ, W2M_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1")
PICK = (("a57732c3", ("body[45]", "body[48]", "body[54]", "body[35]")),
        ("14908a53", ("body[3]",)))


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


def tree(say, r, t, cap=14):
    """구간 나무 하나."""
    say("   ### %s %s — %d행 × 격자 %d열 · d1=%s · 격자 분류 %s"
        % (r["src"][:40], t["path"], t["rows"], t["width"], t["d1"],
           t["canon"]))
    say("   가장자리 %s · 띠 %s · 빈 행 %s"
        % (brief(t["edge"], 8), brief(t["bands"], 6), brief(t["blank"], 8)))
    if t["hv"] or t["hh"]:
        say("   숨은 병합 ⇠%d ⇡%d 반영" % (t["hv"], t["hh"]))
    if t["table_grade"]:
        say("   (표 단위) 머리 행 등급 %d · %d행 · %s / 머리 열 등급 %d"
            % (t["table_grade"]["row"], t["table_grade"]["head_rows"],
               t["table_grade"]["why"][:28], t["table_grade"]["col"]))
    if not t["segs"]:
        say("   구간 없음")
        return
    for index, seg in enumerate(t["segs"][:cap], 1):
        got = seg["grade"]
        say("   S%-2d r%d~r%-3d %2d행 × %2d열  c′=%d 되풀이=%-5s %-10s"
            " 머리행 등급%d(%d행) 머리열 등급%d"
            % (index, seg["rows"][0], seg["rows"][-1], seg["n"],
               seg["logical"], seg["cprime"], seg["repeat"], seg["kind"],
               got["row"], got["head_rows"], got["col"]))
        if seg["col_cut"]:
            say("        열 자르기 %s c%d~c%d" % tuple(seg["col_cut"]))
        if seg["contrast"] and seg["contrast"]["differs"]:
            say("        괘선 대비 **다름** — 머리 아래 %s / 본문 %s"
                % (brief(seg["contrast"]["under"], 6),
                   brief(seg["contrast"]["body"], 6)))
        say("        서명 연속 구간 %s"
            % brief(["%sx%d" % (v, n) for v, n in seg["runs"]], 6))
    if len(t["segs"]) > cap:
        say("   … 구간 %d개 더" % (len(t["segs"]) - cap))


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

    say("## 1. 이력서_작성본과 `sample body[5]` 의 구간 나무")
    for r, t in tabs:
        if r["src"].startswith("이력서") or (r["src"].startswith("sample")
                                            and t["path"] == "body[5]"):
            tree(say, r, t, cap=20)
            say("")

    say("## 2. 구간 수")
    many = [(r, t) for r, t in tabs if len(t["segs"]) >= 2]
    say("   구간이 **2개 이상**인 표 **%d개 · %d문서** / %d표"
        % (len(many), len({r["src"] for r, _ in many}), len(tabs)))
    tally = collections.Counter(len(t["segs"]) for _r, t in tabs)
    say("   %-10s %s" % ("표당 구간 수", "표"))
    for key in sorted(tally):
        say("   %-10d %d" % (key, tally[key]))
    say("")
    say("   구간 0개인 %d표는 **퇴화**다 (가장자리가 모든 행을 가져간다)"
        % tally[0])
    top = max(tabs, key=lambda x: len(x[1]["segs"]))
    say("   가장 많이 나뉜 표는 `%s %s` 로 **구간 %d개**다. 그 표는 T1b-1 의"
        % (top[0]["src"][:14], top[1]["path"], len(top[1]["segs"])))
    say("   `선 있는 구간 1개뿐` 꼴이고 숨은 병합 ⇠%d 가 거의 모든 행을 전폭"
        % top[1]["hv"])
    say("   행으로 만든다 — **구조가 아니라 그 실패 모드의 결과다**")
    say("")
    say("## 3. 빈 행에서도 잘랐을 때")
    say("   **양방향으로 센다.** 빈 행에서도 자르면 구간이 늘기도 하고,")
    say("   **빈 행만으로 된 구간이 사라져** 줄기도 한다. 합만 내면 음수가 되어")
    say("   뜻을 잃는다")
    hit = [(r, t) for r, t in tabs if t["wide_segs"] > len(t["segs"])]
    down = [(r, t) for r, t in tabs if t["wide_segs"] < len(t["segs"])]
    say("   늘어나는 표 **%d개 · %d문서** · 구간 **+%d개**"
        % (len(hit), len({r["src"] for r, _ in hit}),
           sum(t["wide_segs"] - len(t["segs"]) for _r, t in hit)))
    say("   줄어드는 표 **%d개** · 구간 **%d개**"
        % (len(down), sum(t["wide_segs"] - len(t["segs"])
                          for _r, t in down)))
    for r, t in sorted(down, key=lambda x: x[1]["wide_segs"]
                       - len(x[1]["segs"])):
        say("      %-14s %-12s %d → %d구간 (빈 행 %d개 / %d행)"
            % (r["src"][:14], t["path"], len(t["segs"]), t["wide_segs"],
               len(t["blank"]), t["rows"]))
    say("")
    say("   늘어나는 쪽의 큰 것")
    for r, t in sorted(hit, key=lambda x: -(x[1]["wide_segs"]
                                            - len(x[1]["segs"])))[:10]:
        say("      %-14s %-12s %d → %d구간 (빈 행 %s)"
            % (r["src"][:14], t["path"], len(t["segs"]), t["wide_segs"],
               brief(t["blank"], 6)))
    say("")

    say("## 4. 서식 후보 전부의 구간 나무")
    form = [(r, t) for r, t in tabs if t["canon"] == "서식 후보"]
    say("   **%d표**" % len(form))
    all_rec = [(r, t) for r, t in form
               if t["segs"] and all(s["kind"] == "레코드 후보"
                                    for s in t["segs"])]
    some = [(r, t) for r, t in form
            if any(s["kind"] == "레코드 후보" for s in t["segs"])]
    say("   구간으로 나눈 뒤 **모든 구간이 레코드 후보**인 표 **%d개**"
        % len(all_rec))
    say("   **일부 구간이** 레코드 후보인 표 %d개 · 구간이 하나뿐인 표 %d개"
        % (len(some), sum(1 for _r, t in form if len(t["segs"]) == 1)))
    say("   구간 분류의 분포 %s"
        % dict(collections.Counter(s["kind"] for _r, t in form
                                   for s in t["segs"])))
    say("")
    for r, t in sorted(form, key=lambda x: (x[0]["src"], x[1]["path"])):
        tree(say, r, t, cap=8)
        say("")

    say("## 5. `a57732c3` 이력서 양식과 `14908a53 body[3]`")
    for head, paths in PICK:
        for r, t in sorted(tabs, key=lambda x: (x[0]["src"], x[1]["path"])):
            if r["src"].startswith(head) and t["path"] in paths:
                tree(say, r, t, cap=10)
                say("")

    say("## 6. 머리 근거 — 표 단위와 구간 단위의 교차표")
    say("   `data` 표만 본다 (`70389ae` 의 측정 분모와 같게)")
    data = [(r, t) for r, t in tabs
            if t["d1"] == "data" and t["table_grade"]]
    cross = collections.Counter()
    for _r, t in data:
        best = min([s["grade"]["row"] for s in t["segs"]] or [4])
        cross[(t["table_grade"]["row"], best)] += 1
    say("   %-12s %s" % ("표 단위 ↓ / 구간 최선 →",
                         "".join("%8d" % g for g in (1, 2, 3, 4))))
    for one in (1, 2, 3, 4):
        if not any(cross[(one, two)] for two in (1, 2, 3, 4)):
            continue
        say("   %-12d %s" % (one, "".join("%8d" % cross[(one, two)]
                                          for two in (1, 2, 3, 4))))
    say("")
    gain = [(r, t) for r, t in data
            if t["table_grade"]["row"] == 4
            and any(s["grade"]["row"] <= 3 for s in t["segs"])]
    say("   표 단위 **등급 4** 인데 구간 단위에서 **등급 1~3** 인 구간이")
    say("   생긴 표 **%d개 · %d문서**"
        % (len(gain), len({r["src"] for r, _ in gain})))
    for r, t in sorted(gain, key=lambda x: -len(x[1]["segs"]))[:5]:
        got = [s for s in t["segs"] if s["grade"]["row"] <= 3]
        say("      %-14s %-12s 구간 %d개 · 그중 등급 1~3 이 %d개"
            % (r["src"][:14], t["path"], len(t["segs"]), len(got)))
        for seg in got[:3]:
            say("         r%d~r%d 등급%d (%d행) %s"
                % (seg["rows"][0], seg["rows"][-1], seg["grade"]["row"],
                   seg["grade"]["head_rows"], seg["grade"]["why"][:34]))
    say("")
    say("   구간 단위 머리 행 등급의 분포 (구간 %d개)"
        % sum(len(t["segs"]) for _r, t in tabs))
    say("   %s" % dict(sorted(collections.Counter(
        s["grade"]["row"] for _r, t in tabs for s in t["segs"]).items())))
    say("   구간 단위 머리 **열** 등급의 분포")
    say("   %s" % dict(sorted(collections.Counter(
        s["grade"]["col"] for _r, t in tabs for s in t["segs"]).items())))
    say("   괘선 대비가 **다른** 구간 %d개 / 잴 수 있던 구간 %d개"
        % (sum(1 for _r, t in tabs for s in t["segs"]
               if s["contrast"] and s["contrast"]["differs"]),
           sum(1 for _r, t in tabs for s in t["segs"] if s["contrast"])))
    say("")

    say("## 7. 열 자르기")
    cut = [(r, t, s) for r, t in tabs for s in t["segs"] if s["col_cut"]]
    say("   일어난 구간 **%d개** · 표 %d개 · %d문서"
        % (len(cut), len({(r["src"], t["path"]) for r, t, _ in cut}),
           len({r["src"] for r, _, _ in cut})))
    say("   구간의 행 수 분포 %s"
        % dict(sorted(collections.Counter(s["n"] for _r, _t, s
                                          in cut).items())))
    say("")
    say("   **1행 구간에서는 조건이 공허하게 성립한다** — 행이 하나면 어떤")
    say("   칸이든 \"그 구간의 모든 행\"을 덮는다. 그래서 둘로 가른다")
    lone = [x for x in cut if x[2]["n"] == 1]
    multi = [x for x in cut if x[2]["n"] >= 2]
    say("   1행 구간 **%d개** — 표별 %s"
        % (len(lone),
           dict(collections.Counter("%s %s" % (r["src"][:12], t["path"])
                                    for r, t, _s in lone).most_common(3))))
    say("   **행 2개 이상인 구간 %d개 · 표 %d개 · %d문서** · 방향 %s"
        % (len(multi), len({(r["src"], t["path"]) for r, t, _ in multi}),
           len({r["src"] for r, _, _ in multi}),
           dict(collections.Counter(s["col_cut"][0] for _r, _t, s
                                    in multi))))
    for r, t, s in sorted(multi, key=lambda x: (x[0]["src"], x[1]["path"])):
        say("      %-14s %-12s r%d~r%d (%d행) %s c%d~c%d"
            % (r["src"][:14], t["path"], s["rows"][0], s["rows"][-1],
               s["n"], s["col_cut"][0], s["col_cut"][1], s["col_cut"][2]))
    for r, t, s in sorted(multi, key=lambda x: (x[0]["src"],
                                                x[1]["path"]))[:3]:
        say("")
        say("   ### %s %s S(r%d~r%d) — 열 자르기 %s c%d~c%d"
            % (r["src"][:40], t["path"], s["rows"][0], s["rows"][-1],
               s["col_cut"][0], s["col_cut"][1], s["col_cut"][2]))
        say("   격자 %s" % brief([t["grid"][x] for x in s["rows"]], 8))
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
