# -*- coding: utf-8 -*-
"""표 처리 1단계 — 측정 (구현 전). 기준은 `TABLE_STAGE1_CRITERION.md` 다.

**제품 코드를 바꾸지 않는다.** `data` 라벨 표에 R1…R4 를 적용했을 때를
재기만 한다. 일꾼은 `table_stage1_worker.py` 이고 문서마다 격리 실행한다 —
문서 하나가 터져도 나머지를 잃지 않는다.

    python3 05_external/tools/table_stage1.py <출력.json> <경로...>

경로 목록은 `PAGE_CENSUS.md` 와 같은 외부 305개 + 우리 코퍼스다.
"""

from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "table_stage1_worker.py")


def run(paths):
    rows = []
    env = dict(os.environ, W2M_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1")
    for index, src in enumerate(paths, 1):
        done = subprocess.run([sys.executable, "-I", WORKER, src],
                              capture_output=True, text=True, timeout=300,
                              env=env)
        try:
            rows.append(json.loads(done.stdout.strip().splitlines()[-1]))
        except (ValueError, IndexError):
            rows.append({"src": os.path.basename(src),
                         "error": "worker: " + done.stderr.strip()[-120:]})
        if index % 50 == 0:
            print("  … %d/%d" % (index, len(paths)))
    return rows


def dist(values):
    """값 → 개수. 작은 값부터."""
    return dict(sorted(collections.Counter(values).items()))


def quantiles(values):
    got = sorted(values)
    if not got:
        return ()
    def at(frac):
        return got[min(len(got) - 1, int(len(got) * frac))]
    return (got[0], at(.25), at(.5), at(.75), at(.90), got[-1])


def report(rows):
    ok = [r for r in rows if "error" not in r]
    bad = [r for r in rows if "error" in r]
    tables = [(r["src"], t) for r in ok for t in r["tables"]]
    pieces = [(src, p) for src, t in tables for p in t["pieces"]]
    out = []
    say = out.append

    say("경로 %d개 · 잰 것 %d개 · 실패 %d개" % (len(rows), len(ok), len(bad)))
    for r in bad:
        say("   실패 %s — %s" % (r["src"], r["error"]))
    say("`data` 표 %d개 · 조각 %d개" % (len(tables), len(pieces)))

    say("")
    say("## 1. 포장")
    wrap = collections.Counter()
    docs = collections.Counter()
    for r in ok:
        for key in ("sdt_tr", "sdt_tc", "cx_tr", "cx_tc", "binding"):
            wrap[key] += r["wrap"][key]
            if r["wrap"][key]:
                docs[key] += 1
    for key in ("sdt_tr", "sdt_tc", "cx_tr", "cx_tc", "binding"):
        say("   %-9s %5d개 · %3d문서" % (key, wrap[key], docs[key]))
    xp = collections.Counter(x for r in ok for x in r["wrap"]["xpath"])
    say("   xpath 대상 %d종" % len(xp))
    for path, n in sorted(xp.items(), key=lambda kv: (-kv[1], kv[0]))[:10]:
        say("      ×%-4d %s" % (n, path[:92]))

    say("")
    say("## 2. 논리 열")
    span = sum(t["span_gt1"] for _, t in tables)
    fake = sum(t["fake"] for _, t in tables)
    say("   gridSpan>1 셀 %d개 · 그중 가짜 병합(ℓ=1) **%d개 (%.1f%%)**"
        % (span, fake, 100.0 * fake / span if span else 0.0))
    say("   가짜 병합이 되풀이한 글자 **%d자**"
        % sum(t["fake_chars"] for _, t in tables))
    say("   가짜 병합을 가진 표 %d개 · %d문서"
        % (sum(1 for _, t in tables if t["fake"]),
           len({src for src, t in tables if t["fake"]})))
    narrow = [(src, t) for src, t in tables
              if t["pieces"] and max(p["cols"] for p in t["pieces"])
              < t["grid_width"]]
    say("   논리 열 < 격자 열 인 표 %d개" % len(narrow))
    say("   (격자 열, 논리 열 최대) 상위")
    pair = collections.Counter(
        (t["grid_width"], max((p["cols"] for p in t["pieces"]), default=0))
        for _, t in tables)
    for (g, l), n in sorted(pair.items(), key=lambda kv: (-kv[1], kv[0]))[:8]:
        say("      %2d → %2d  ×%d" % (g, l, n))
    mism = [(src, t) for src, t in tables if t["declared"] != t["extent"]]
    say("   tblGrid 선언 ≠ 실측 extent 인 표 %d개" % len(mism))
    for src, t in mism[:3]:
        say("      %-34s %s 선언%d 실측%d"
            % (src[:34], t["path"], t["declared"], t["extent"]))

    say("")
    say("## 3. 조각")
    say("   표당 조각 수 %s" % dist(len(t["pieces"]) for _, t in tables))
    say("   전폭 행 %d행 · 그중 빈 전폭 행 **%d행**"
        % (sum(t["full"] for _, t in tables),
           sum(t["full_empty"] for _, t in tables)))
    say("   전폭 행을 가진 표 %d개 · %d문서"
        % (sum(1 for _, t in tables if t["full"]),
           len({src for src, t in tables if t["full"]})))
    say("   빈 행 %d행 · 그것을 가진 표 %d개"
        % (sum(t["empty_rows"] for _, t in tables),
           sum(1 for _, t in tables if t["empty_rows"])))

    say("")
    say("## 4. 판정 분포")
    def buckets(t):
        r1 = t["full"] > 0
        r2 = any(not p["meaning"] for p in t["pieces"])
        r3 = any(p["meaning"] and (p["head"] >= 2 or p["tail"] >= 1)
                 for p in t["pieces"])
        none = (not r1 and not r2 and not r3 and not t["fake"]
                and not t["empty_rows"] and not t["pic"]["extra"])
        return r1, r2, r3, none
    cross = collections.Counter()
    for _, t in tables:
        r1, r2, r3, none = buckets(t)
        cross[(r1, r2, r3)] += 1
    say("   R1 발화 %d표 · R2 발화 %d표 · R3 발화 %d표 · 변화 없음 %d표"
        % (sum(1 for _, t in tables if buckets(t)[0]),
           sum(1 for _, t in tables if buckets(t)[1]),
           sum(1 for _, t in tables if buckets(t)[2]),
           sum(1 for _, t in tables if buckets(t)[3])))
    say("   교차표 (R1, R2, R3) → 표 수")
    for key, n in sorted(cross.items(), key=lambda kv: -kv[1]):
        say("      %-18s %d" % (str(key), n))
    say("   글자 보존 — 잃은 칸 %d · 늘어난 칸 %d"
        % (sum(t["lost"] for _, t in tables),
           sum(t["gained"] for _, t in tables)))
    for src, t in tables:
        if t["lost"] or t["gained"]:
            say("      %-30s %s 잃음%d %s 늘어남%d %s"
                % (src[:30], t["path"], t["lost"], t["lost_text"],
                   t["gained"], t["gained_text"]))
    say("   칸 수 %d → %d · 글자 %d → %d (−%d자)"
        % (sum(t["cur_cells"] for _, t in tables),
           sum(t["new_cells"] for _, t in tables),
           sum(t["cur_chars"] for _, t in tables),
           sum(t["new_chars"] for _, t in tables),
           sum(t["cur_chars"] - t["new_chars"] for _, t in tables)))

    say("")
    say("## 5. 머리")
    say("   현행 header_row 참 **%d표**"
        % sum(1 for _, t in tables if t["header_row"]))
    say("   새 정의로 머리가 잡힌 조각 **%d개** (전체 %d조각)"
        % (sum(1 for _, p in pieces if p["head"]), len(pieces)))
    say("   그중 2행 이상 **%d조각** · 빈 모서리로 잡힌 것 **%d조각**"
        % (sum(1 for _, p in pieces if p["head"] >= 2),
           sum(1 for _, p in pieces if p["corner"])))
    say("   머리 행 수 분포 %s" % dist(p["head"] for _, p in pieces))
    say("   현행 거짓인데 새 정의가 머리를 잡은 표 %d개"
        % sum(1 for _, t in tables
              if not t["header_row"] and any(p["head"] for p in t["pieces"])))

    say("")
    say("## 6. 꼬리")
    say("   꼬리 행 %d행 · 꼬리가 있는 조각 %d개"
        % (sum(p["tail"] for _, p in pieces),
           sum(1 for _, p in pieces if p["tail"])))
    first = collections.Counter(x for _, p in pieces for x in p["tail_text"]
                                if x)
    say("   꼬리 첫 칸 글자 상위 20 (**관찰용. 판정에 쓰지 않는다**)")
    for text, n in sorted(first.items(), key=lambda kv: (-kv[1], kv[0]))[:20]:
        say("      ×%-3d %s" % (n, text[:72]))

    say("")
    say("## 7. 그림 칸")
    say("   세로 병합된 그림 칸(restart) %d개 · 그림을 가진 표 %d개"
        % (sum(t["pic"]["vmerge_src"] for _, t in tables),
           sum(1 for _, t in tables if t["pic"]["cells"])))
    say("   그림 셀 %d개가 격자 슬롯 %d개를 차지한다 → 되풀이 **%d칸**"
        % (sum(t["pic"]["cells"] for _, t in tables),
           sum(t["pic"]["slots"] for _, t in tables),
           sum(t["pic"]["extra"] for _, t in tables)))

    say("")
    say("## 8. 문서 전체가 표인 문서")
    share = [(r["src"], 1.0 * r["table_chars"] / r["body_chars"])
             for r in ok if r["body_chars"]]
    say("   본문 글자 중 표 안 글자 비율 — 분위 %s"
        % " · ".join("%.3f" % v for v in quantiles([s for _, s in share])))
    say("   0.9 이상 %d문서 · 0.5 이상 %d문서 · 0 인 문서 %d개"
        % (sum(1 for _, s in share if s >= 0.9),
           sum(1 for _, s in share if s >= 0.5),
           sum(1 for _, s in share if s == 0)))
    say("   상위 10문서")
    for src, s in sorted(share, key=lambda kv: (-kv[1], kv[0]))[:10]:
        say("      %.4f  %s" % (s, src[:62]))
    return "\n".join(out)


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: table_stage1.py <출력.json> <경로...>")
        return 2
    dest, paths = argv[0], sorted(argv[1:])
    rows = run(paths)
    with open(dest, "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)
    text = report(rows)
    print()
    print(text)
    with open(os.path.splitext(dest)[0] + ".txt", "w", encoding="utf-8") as out:
        out.write(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
