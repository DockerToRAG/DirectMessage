# -*- coding: utf-8 -*-
"""DC-2 집계. 일꾼은 `dc2_worker.py` 다. **측정 전용.**

    python3 05_external/tools/dc2.py <출력.json> <경로...>
    python3 05_external/tools/dc2.py --show <출력.json>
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
WORKER = os.path.join(HERE, "dc2_worker.py")
ENV = dict(os.environ, W2M_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1")
ELEVEN = (("08c4879d", "body[5]"), ("097e02ee", "body[3]"),
          ("1f2668ba", "body[0]"), ("5b68e498", "body[3]"),
          ("70539a6c", "body[0]"), ("75edd908", "body[172]"),
          ("ab1e9a3d", "body[211]"), ("dbd695fe", "body[11]"),
          ("dbd695fe", "body[14]"), ("dbd695fe", "body[19]"),
          ("dbd695fe", "body[7]"))
FORMS = (("a57732c3", "body[45]"), ("a57732c3", "body[48]"),
         ("a57732c3", "body[54]"))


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


def nfc(text):
    """맥은 파일 이름을 **NFD** 로 적는다. `startswith("이력서")` 가 빗나간다."""
    return unicodedata.normalize("NFC", text)


def brief(seq, keep=10):
    got = list(seq)
    if len(got) <= keep:
        return str(got)
    return "%s … (%d개)" % (got[:keep], len(got))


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

    say("## 1. 보정 1 — 숨은 병합의 내용 조건")
    for name, label in (("plain", "보정 전"), ("fixed", "보정 후")):
        hit = [(r, t) for r, t in tabs if t[name]["hv"] or t[name]["hh"]]
        say("   %s — 표 **%d개 · 문서 %d개** · ⇠ **%d칸** · ⇡ **%d칸**"
            % (label, len(hit), len({r["src"] for r, _ in hit}),
               sum(t[name]["hv"] for _, t in hit),
               sum(t[name]["hh"] for _, t in hit)))
    say("   내용 조건으로 막힌 묶음 **%d개 · %d표**"
        % (sum(t["fixed"]["heavy"] for _r, t in tabs),
           sum(1 for _r, t in tabs if t["fixed"]["heavy"])))
    say("   직사각형 조건으로 막힌 묶음 %d개 · %d표"
        % (sum(t["fixed"]["boxy"] for _r, t in tabs),
           sum(1 for _r, t in tabs if t["fixed"]["boxy"])))
    say("")
    say("   표당 구간 수 — 보정 전 → 후")
    say("   %-10s %8s %8s" % ("구간 수", "전", "후"))
    one = collections.Counter(len(t["plain"]["segs"]) for _r, t in tabs)
    two = collections.Counter(len(t["fixed"]["segs"]) for _r, t in tabs)
    for key in sorted(set(one) | set(two)):
        say("   %-10d %8d %8d" % (key, one[key], two[key]))
    say("")
    for r, t in tabs:
        if r["src"].startswith("eb1eea3a") and t["path"] == "body[4]":
            say("   `eb1eea3a body[4]` — 구간 **%d개 → %d개** · ⇠ %d → %d"
                % (len(t["plain"]["segs"]), len(t["fixed"]["segs"]),
                   t["plain"]["hv"], t["fixed"]["hv"]))
    say("")
    say("   ### 보정으로 사라진 숨은 병합 — 예시 3개")
    gone = [(r, t) for r, t in tabs if t["fixed"]["heavy_at"]]
    for r, t in sorted(gone, key=lambda x: -x[1]["fixed"]["heavy"])[:3]:
        say("   %s %s — 내용으로 막힌 묶음 %d개"
            % (r["src"][:40], t["path"], t["fixed"]["heavy"]))
        for _key, cells, count, text in t["fixed"]["heavy_at"]:
            say("      칸 %s · 내용 있는 원점 %d개 · %s"
                % (brief(cells, 6), count, text))
    say("")
    say("   ### 남은 숨은 병합 — 예시 5개 (테두리 포함 격자)")
    left = [(r, t) for r, t in tabs
            if (t["fixed"]["hv"] or t["fixed"]["hh"])
            and t["fixed"].get("picture")]
    step = max(1, len(left) // 5)
    for r, t in [left[n] for n in range(0, min(len(left), 5 * step),
                                        step)][:5]:
        say("")
        say("   #### %s %s — %d행 × 격자 %d열 · ⇠%d ⇡%d"
            % (r["src"][:40], t["path"], t["rows"], t["width"],
               t["fixed"]["hv"], t["fixed"]["hh"]))
        for line in t["fixed"]["picture"][:2 * 12 + 1]:
            say("   %s" % line)
        if t["rows"] > 12:
            say("   … 격자 %d행 더" % (t["rows"] - 12))
    say("")

    say("## 2. 보정 2 — 구간 단위 머리 판정의 기준")
    data = [(r, t) for r, t in tabs
            if t["d1"] == "data" and t["table_grade"]]
    for name, key in (("DC-1 (구간 안의 행이 기준)", "grade_old"),
                      ("보정 2 (표 전체의 머리 후보 아닌 본문 행)", "grade"),
                      ("민감도 — 기준을 **그 행들 전부**로 집계", "wide")):
        cross = collections.Counter()
        for _r, t in data:
            got = []
            for seg in t["fixed"]["segs"]:
                if key == "wide":
                    got.append(seg["grade"].get("wide", 4))
                else:
                    got.append(seg[key]["row"])
            cross[(t["table_grade"]["row"], min(got or [4]))] += 1
        say("")
        say("   ### %s" % name)
        say("   %-16s %s" % ("표 단위 ↓ / 구간 최선 →",
                             "".join("%8d" % g for g in (1, 2, 3, 4))))
        for a in (1, 2, 3, 4):
            if not any(cross[(a, b)] for b in (1, 2, 3, 4)):
                continue
            say("   %-16d %s" % (a, "".join("%8d" % cross[(a, b)]
                                            for b in (1, 2, 3, 4))))
        gain = sum(n for (a, b), n in cross.items() if a == 4 and b <= 3)
        lose = sum(n for (a, b), n in cross.items() if a in (2, 3) and b == 4)
        say("   표 단위 4 → 구간 1~3 **%d표** · 표 단위 2·3 → 구간 4 **%d표**"
            % (gain, lose))
    say("")
    say("   ### 표 단위 4 인 표 가운데 구간 최선이 1~3 인 것 — **이름으로**")
    say("   집계는 보정 2 와 민감도가 **4표씩으로 같지만 구성이 다르다**")
    say("   %-14s %-12s %6s %6s %6s"
        % ("문서", "표", "DC-1", "보정2", "민감도"))

    def best(t, key):
        segs = t["fixed"]["segs"]
        if key == "wide":
            return min([x["grade"].get("wide", 4) for x in segs] or [4])
        return min([x[key]["row"] for x in segs] or [4])
    for r, t in sorted(data, key=lambda x: (x[0]["src"], x[1]["path"])):
        if t["table_grade"]["row"] != 4:
            continue
        a, b, c = (best(t, "grade_old"), best(t, "grade"), best(t, "wide"))
        if min(a, b, c) <= 3:
            say("   %-14s %-12s %6d %6d %6d"
                % (r["src"][:14], t["path"], a, b, c))
    say("")
    say("   보정 2 와 민감도가 **다른** 표")
    for r, t in sorted(data, key=lambda x: (x[0]["src"], x[1]["path"])):
        b, c = best(t, "grade"), best(t, "wide")
        if b != c:
            say("      %-14s %-12s 보정2 %d · 민감도 %d"
                % (r["src"][:14], t["path"], b, c))
    say("")
    say("   ### 표 단위 2·3 → 구간 4 였던 11표의 변화")
    say("   DC-1 칸은 **보정 1 을 적용한 구간**에서 다시 낸 값이다 — 보정 1")
    say("   만으로 `dbd695fe` 4표와 `08c4879d` 가 돌아온다")
    say("   %-14s %-12s %6s %6s %6s %6s %s"
        % ("문서", "표", "표단위", "DC-1", "보정2", "민감도", "구간"))
    for head, path in ELEVEN:
        for r, t in tabs:
            if not r["src"].startswith(head) or t["path"] != path:
                continue
            segs = t["fixed"]["segs"]
            say("   %-14s %-12s %6d %6d %6d %6d %s"
                % (r["src"][:14], path, t["table_grade"]["row"],
                   min([s["grade_old"]["row"] for s in segs] or [4]),
                   min([s["grade"]["row"] for s in segs] or [4]),
                   min([s["grade"].get("wide", 4) for s in segs] or [4]),
                   brief([s["n"] for s in segs], 6)))
    say("")
    say("   ### `a57732c3 body[45]·[48]·[54]` 의 변화")
    for head, path in FORMS:
        for r, t in tabs:
            if not r["src"].startswith(head) or t["path"] != path:
                continue
            segs = t["fixed"]["segs"]
            say("   %-12s 표단위 등급%d · 구간 %d개 %s"
                % (path, t["table_grade"]["row"], len(segs),
                   [(s["rows"][0], s["rows"][-1]) for s in segs]))
            for index, seg in enumerate(segs, 1):
                say("      S%d DC-1 등급%d(%d행) · 보정2 등급%d(%d행) ·"
                    " 민감도 등급%d · 띠 제목 %r"
                    % (index, seg["grade_old"]["row"],
                       seg["grade_old"]["head_rows"], seg["grade"]["row"],
                       seg["grade"]["head_rows"],
                       seg["grade"].get("wide", 4),
                       (seg["title"] or {}).get("text", "")[:24]))
    say("")

    say("## 3. 보정 3 — 띠 제목")
    segs = [(r, t, s) for r, t in tabs for s in t["fixed"]["segs"]]
    titled = [x for x in segs if x[2]["title"]
              and x[2]["title"]["text"].strip()]
    say("   구간 **%d개** 가운데 띠 제목이 붙은 구간 **%d개 · %d표 · %d문서**"
        % (len(segs), len(titled),
           len({(r["src"], t["path"]) for r, t, _ in titled}),
           len({r["src"] for r, _, _ in titled})))
    say("   제목 글자 길이 분포 (중위 %d · 최대 %d)"
        % (sorted(len(s["title"]["text"]) for _r, _t, s in titled)
           [len(titled) // 2] if titled else 0,
           max([len(s["title"]["text"]) for _r, _t, s in titled] or [0])))
    say("")
    say("   ### 이력서_작성본의 구간별 띠 제목")
    for r, t in tabs:
        if not nfc(r["src"]).startswith("이력서"):
            continue
        for index, seg in enumerate(t["fixed"]["segs"], 1):
            got = seg["title"]
            say("   S%d r%d~r%-3d 띠 %s · 제목 %r"
                % (index, seg["rows"][0], seg["rows"][-1],
                   (got or {}).get("rows"), (got or {}).get("text", "")))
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
