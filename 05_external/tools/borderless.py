# -*- coding: utf-8 -*-
"""L-1 — 선 없는 표 측정. 일꾼은 `border_worker.py`·`border_diff_worker.py` 다.

    python3 05_external/tools/borderless.py <출력.json> <경로...>
    python3 05_external/tools/borderless.py --show <출력.json>
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "border_worker.py")
DIFFER = os.path.join(HERE, "border_diff_worker.py")
D1 = ("data", "degenerate_row", "degenerate_col", "grid", "key_value")
KIND = ("퇴화", "레코드 후보", "서식 후보")
ENV = dict(os.environ, W2M_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1")


def one(args, timeout=900):
    done = subprocess.run([sys.executable, "-I"] + args, env=ENV,
                          capture_output=True, text=True, timeout=timeout)
    try:
        return json.loads(done.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"error": "worker: " + done.stderr.strip()[-200:]}


def run(paths):
    rows = []
    for index, src in enumerate(paths, 1):
        got = one([WORKER, src])
        got.setdefault("src", os.path.basename(src))
        got.setdefault("path", src)
        rows.append(got)
        if index % 50 == 0:
            print("  … %d/%d" % (index, len(paths)), flush=True)
    return rows


def tabulate(pairs, key, cols, name):
    """(문서, 표) 쌍을 `key` × `cols` 로 교차 집계한다."""
    out = []
    tally = collections.Counter((t[name], t[key]) for _, t in pairs)
    out.append("   %-14s %s" % ("", "".join("%15s" % c for c in cols)))
    for row in KIND:
        if not any(tally[(row, c)] for c in cols):
            continue
        out.append("   %-14s %s" % (row, "".join("%15d" % tally[(row, c)]
                                                 for c in cols)))
    return out


def show(rows):
    out, say = [], None
    out = []
    say = out.append
    ok = [r for r in rows if "error" not in r]
    bad = [r for r in rows if "error" in r]
    pairs = [(r, t) for r in ok for t in r["tables"]]
    say("경로 %d · 잰 것 %d · 실패 %d · 본문 표 %d"
        % (len(rows), len(ok), len(bad), len(pairs)))
    for r in bad:
        say("   실패 %s — %s" % (r["src"], r["error"][:90]))
    say("")

    none = [(r, t) for r, t in pairs if not t["visible"]]
    seen = [(r, t) for r, t in pairs if t["visible"]]
    say("## 2. 보이는 선 없는 표")
    say("   보이는 선 **없음  %d표 · %d문서**"
        % (len(none), len({r["src"] for r, _ in none})))
    say("   보이는 선  있음  %d표 · %d문서"
        % (len(seen), len({r["src"] for r, _ in seen})))
    say("")
    say("   선을 준 층 (선 있는 표)")
    for key, n in sorted(collections.Counter(
            tuple(t["where"]) for _, t in seen).items(), key=lambda kv: -kv[1]):
        say("   %-24s %4d표" % (" + ".join(key) or "(없음)", n))
    say("")
    say("   변의 `val` (선 있는 표. `dotted`·`dashed` 는 실제 점선 테두리다)")
    tally = collections.Counter()
    for _, t in seen:
        tally.update(t["vals"])
    for key, n in sorted(tally.items(), key=lambda kv: -kv[1]):
        say("   %-24s %4d표" % (key, n))
    say("")
    say("   선 없는 표의 격자 분류 × D1 라벨")
    out.extend(tabulate(none, "d1", D1, "canon"))
    say("")
    say("   (대조) 선 있는 표의 격자 분류 × D1 라벨")
    out.extend(tabulate(seen, "d1", D1, "canon"))
    say("")
    say("   정의의 사각 — `w:tblStylePr`(조건 서식)이 선을 주는 스타일을 쓴 표")
    say("   선 없음으로 때린 %d표 가운데 **%d표**"
        % (len(none), sum(1 for _, t in none if t["cond"])))
    say("   선 있음으로 때린 %d표 가운데 %d표"
        % (len(seen), sum(1 for _, t in seen if t["cond"])))
    say("")

    say("## 3. D-52 의 반례 — 본문 행 ≤ 1 인 `data` 표")
    low = [(r, t) for r, t in pairs
           if t["d1"] == "data" and len(t["body"]) <= 1
           and t["canon"] != "퇴화" and not t["bad"]]
    one_ = [(r, t) for r, t in low if len(t["body"]) == 1]
    zero = [(r, t) for r, t in pairs
            if t["d1"] == "data" and not t["body"] and t["canon"] == "퇴화"
            and not t["bad"]]
    say("   본문 1개 · 퇴화 아님 (D-52 의 23표에 대응)  **%d표**" % len(one_))
    say("   그중 보이는 선 **없음**                     **%d표**"
        % sum(1 for _, t in one_ if not t["visible"]))
    say("   본문 0개 · 퇴화 (D-52 의 남는 퇴화 2표)      %d표" % len(zero))
    say("   그중 보이는 선 없음                        %d표"
        % sum(1 for _, t in zero if not t["visible"]))
    say("")
    say("   21/2 의 재현 — D-52 는 `빈칸 양식 20` 과 `나뉜 표의 머리 1` 로 갈랐다.")
    say("   기계로 가르면 **빈 행이 있는가**가 그 선이다 (빈 행 = 전폭도 본문도")
    say("   아닌 행). 20 / 3 으로 갈리고, 빈 행 없는 3표 가운데 하나가 D-52 가")
    say("   이름을 적은 `14908a53 body[3]` 이다")
    blanks = {}
    for _, t in one_:
        blanks[id(t)] = [n for n in range(t["rows"])
                         if n not in t["full"] and n not in t["body"]]
    say("   빈 행 **있음  %d표** (D-52 의 `빈칸 양식 20`)"
        % sum(1 for _, t in one_ if blanks[id(t)]))
    say("   빈 행  없음  %d표" % sum(1 for _, t in one_ if not blanks[id(t)]))
    say("")
    say("   본문 1개 표의 전수 (선 · 격자 분류 · 전폭 · 빈 행 · 머리 글자)")
    for r, t in sorted(one_, key=lambda p: (p[0]["src"], p[1]["path"])):
        head = " | ".join(x for x in (t["head"][0] if t["head"] else []))
        say("   %-12s %-10s 선=%-5s %-8s 전폭%-10s 빈행%-10s %s"
            % (r["src"][:12], t["path"], t["visible"], t["canon"],
               t["full"], blanks[id(t)], head[:40]))
    say("")

    say("## 4. 퇴화 정의에 `보이는 선 없음 ∧ 본문 행 ≤ 1` 을 더하면")
    fresh = [(r, t) for r, t in pairs
             if t["canon"] != "퇴화" and not t["visible"]
             and len(t["body"]) <= 1 and not t["bad"]]
    say("   새로 퇴화가 되는 표 **%d표 · %d문서**"
        % (len(fresh), len({r["src"] for r, _ in fresh})))
    for r, t in sorted(fresh, key=lambda p: (p[0]["src"], p[1]["path"])):
        say("   %-12s %-10s d1=%-12s 행%d 본문%s %s"
            % (r["src"][:12], t["path"], t["d1"], t["rows"], t["body"],
               t["canon"]))
        say("      격자 %s" % " ".join(t["grid"]))
    say("")
    say("   그중 **출력이 실제로 바뀌는 것**은 D1 이 `data` 인 표뿐이다")
    data = [(r, t) for r, t in fresh if t["d1"] == "data"]
    say("   `data` %d표 · 그 밖 %d표 (이미 풀려 나온다)"
        % (len(data), len(fresh) - len(data)))
    say("")
    jobs = collections.defaultdict(list)
    for r, t in data:
        jobs[r["path"]].append(t["path"])
    for src in sorted(jobs):
        got = one([DIFFER, src] + sorted(jobs[src]))
        if "error" in got:
            say("   %s — 실패 %s" % (os.path.basename(src), got["error"][:90]))
            continue
        say("   ### %s  %s" % (got["src"], ", ".join(got["targets"])))
        if got["same"]:
            say("   출력 변화 **없음**")
            continue
        for line in got["diff"]:
            say("   %s" % line)
        say("")

    say("## 5. 선 없음 ∧ 본문 행 ≥ 2 인 표 — 예시 5개")
    many = sorted([(r, t) for r, t in none if len(t["body"]) >= 2
                   and not t["bad"]],
                  key=lambda p: (p[0]["src"], p[1]["path"]))
    say("   해당 표 **%d개 · %d문서**"
        % (len(many), len({r["src"] for r, _ in many})))
    step = max(1, len(many) // 5)
    for r, t in [many[n] for n in range(0, min(len(many), 5 * step), step)][:5]:
        say("")
        say("   ### %s %s — d1=%s · %s · 행%d · 논리%d열 · 본문%s"
            % (r["src"][:40], t["path"], t["d1"], t["canon"], t["rows"],
               t["logical"], t["body"]))
        say("   스타일 %r · 조건서식선=%s" % (t["style"], t["cond"]))
        for n, (line, sig) in enumerate(zip(t["grid"], t["sigs"])):
            say("   r%-2d %-14s %s" % (n, line, sig))
        for n, row in enumerate(t["head"]):
            say("   r%-2d  %s" % (n, " | ".join(row)[:96]))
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
