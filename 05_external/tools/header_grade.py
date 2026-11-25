# -*- coding: utf-8 -*-
"""머리 판정의 근거 등급 — 측정. 기준은 `HEADER_CRITERION.md` 다.

    python3 05_external/tools/header_grade.py <출력.json> <경로...>

일꾼(`header_worker.py`)을 문서마다 **격리 실행**한다. 표본은 씨앗을
고정한다 (`SEED`) — 같은 코퍼스면 같은 표본이 나온다.
"""

from __future__ import annotations

import collections
import json
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "header_worker.py")
SEED = 20261125

BUCKET = (("없음", 0.0, 0.0), ("낮음", 0.0, 0.1), ("중간", 0.1, 0.5),
          ("높음", 0.5, 0.9), ("한국어", 0.9, 1.01))


def bucket(ratio: float) -> str:
    if ratio <= 0.0:
        return "없음"
    for name, low, high in BUCKET[1:]:
        if low <= ratio < high:
            return name
    return "한국어"


def run(paths):
    rows, env = [], dict(os.environ, W2M_ROOT=ROOT,
                         PYTHONDONTWRITEBYTECODE="1")
    for index, src in enumerate(paths, 1):
        done = subprocess.run([sys.executable, "-I", WORKER, src],
                              capture_output=True, text=True, timeout=600,
                              env=env)
        try:
            rows.append(json.loads(done.stdout.strip().splitlines()[-1]))
        except (ValueError, IndexError):
            rows.append({"src": os.path.basename(src),
                         "error": "worker: " + done.stderr.strip()[-120:]})
        if index % 50 == 0:
            print("  … %d/%d" % (index, len(paths)), flush=True)
    return rows


def show(rows):
    ok = [r for r in rows if "error" not in r]
    bad = [r for r in rows if "error" in r]
    tabs = [(r, t) for r in ok for t in r["tables"]]
    out = []
    say = out.append
    say("경로 %d · 잰 것 %d · 실패 %d · `data` 표 %d"
        % (len(rows), len(ok), len(bad), len(tabs)))
    for r in bad:
        say("   실패 %s — %s" % (r["src"], r["error"][:90]))

    say("")
    say("## 1. 메타데이터")
    keys = ("표", "tblHeader 표", "tblCaption 표", "tblDescription 표",
            "표 안 sdt", "표 안 dataBinding", "repeatingSection",
            "repeatingSectionItem", "표 안 MERGEFIELD", "표 안 ffData")
    total = collections.Counter()
    docs = collections.Counter()
    for r in ok:
        for key in keys:
            n = r["meta"]["tally"].get(key, 0)
            total[key] += n
            if n:
                docs[key] += 1
    say("   %-22s %8s %8s" % ("항목", "개수", "문서"))
    for key in keys:
        say("   %-22s %8d %8d" % (key, total[key], docs[key]))

    say("")
    say("   한글 비중 구간별 문서 수와 `data` 표 수")
    bt = collections.Counter(bucket(r["meta"]["hangul"]) for r in ok)
    bt2 = collections.Counter(bucket(r["meta"]["hangul"]) for r, _ in tabs)
    bh = collections.Counter()
    for r in ok:
        if r["meta"]["tally"].get("tblHeader 표", 0):
            bh[bucket(r["meta"]["hangul"])] += 1
    say("   %-8s %8s %8s %12s" % ("구간", "문서", "data표", "tblHeader문서"))
    for name, _, _ in BUCKET:
        say("   %-8s %8d %8d %12d" % (name, bt[name], bt2[name], bh[name]))

    say("")
    say("   `sdt` alias 상위 10 · tag 상위 10")
    alias = collections.Counter()
    tag = collections.Counter()
    for r in ok:
        alias.update(r["meta"]["alias"])
        tag.update(r["meta"]["tag"])
    for name, book in (("alias", alias), ("tag", tag)):
        for key, n in sorted(book.items(), key=lambda kv: (-kv[1], kv[0]))[:10]:
            say("      %-6s ×%-4d %s" % (name, n, (key or "(빈 값)")[:60]))

    say("")
    say("## 2. 등급 분포")
    rg = collections.Counter(t["row_grade"] for _, t in tabs)
    cg = collections.Counter(t["col_grade"] for _, t in tabs)
    say("   %-6s %8s %8s" % ("등급", "머리 행", "머리 열"))
    for g in (1, 2, 3, 4):
        say("   %-6s %8d %8d" % (g, rg[g], cg[g]))
    multi = [t for _, t in tabs if t["head_rows"] >= 2]
    say("   다단 머리(2행 이상) **%d표** · 머리 행 수 분포 %s"
        % (len(multi),
           dict(sorted(collections.Counter(t["head_rows"]
                                           for _, t in tabs).items()))))
    cross = collections.Counter((t["row_grade"], t["col_grade"])
                                for _, t in tabs)
    say("   교차표 (행 등급, 열 등급) → 표 수")
    for key, n in sorted(cross.items()):
        say("      %s  %d" % (key, n))
    both = sum(n for (a, b), n in cross.items() if a < 4 and b < 4)
    say("   머리 행과 머리 열이 **둘 다** 있는 표 **%d개**" % both)

    say("")
    say("   현행 `header_row` 대비")
    now = sum(1 for _, t in tabs if t["header_row"])
    new = sum(1 for _, t in tabs if t["row_grade"] < 4)
    gained = [(r, t) for r, t in tabs
              if t["row_grade"] < 4 and not t["header_row"]]
    lost = [(r, t) for r, t in tabs
            if t["row_grade"] == 4 and t["header_row"]]
    say("   현행 참 **%d표** · 새 정의 등급 1~3 **%d표**" % (now, new))
    say("   새로 잡힌 것 **%d표** · 놓친 것 **%d표**" % (len(gained), len(lost)))
    say("   새로 잡힌 것의 등급 분포 %s"
        % dict(sorted(collections.Counter(t["row_grade"]
                                          for _, t in gained).items())))
    for r, t in lost[:8]:
        say("      놓침 %-34s %-11s %s" % (r["src"][:34], t["path"],
                                          t["row_why"]))

    say("")
    say("   등급 사이의 충돌 (독립 판정)")
    pairs = (("1", "2"), ("1", "3"), ("2", "3"))
    for a, b in pairs:
        both = [(r, t) for r, t in tabs if t["g" + a] and t["g" + b]]
        diff = [(r, t) for r, t in both if t["g" + a] != t["g" + b]]
        only_a = [(r, t) for r, t in tabs if t["g" + a] and not t["g" + b]]
        only_b = [(r, t) for r, t in tabs if t["g" + b] and not t["g" + a]]
        say("      등급%s vs 등급%s — 둘 다 말함 %d (**머리 행 수가 다름 %d**)"
            " · %s만 %d · %s만 %d"
            % (a, b, len(both), len(diff), a, len(only_a), b, len(only_b)))
    clash = [(r, t) for r, t in tabs if t["g2"] and not t["g3"]]
    say("      **등급2 는 머리라 하고 등급3 은 침묵** %d표" % len(clash))
    clash2 = [(r, t) for r, t in tabs if t["g3"] and not t["g2"]]
    say("      **등급3 은 머리라 하고 등급2 는 침묵** %d표" % len(clash2))
    rowdiff = [(r, t) for r, t in tabs
               if t["g1"] and t["g2"] and t["g1"] != t["g2"]]
    for r, t in rowdiff[:6]:
        say("         행 수 충돌 %-30s %-11s g1=%d g2=%d"
            % (r["src"][:30], t["path"], t["g1"], t["g2"]))

    say("")
    say("## 3. pair (2열 표)")
    two = [(r, t) for r, t in tabs if t["pair"]]
    pair = [(r, t) for r, t in two if t["row_grade"] == 4]
    took = [(r, t) for r, t in two if t["row_grade"] < 4]
    say("   모든 행이 2셀인 표 **%d개**" % len(two))
    say("   그중 `pair` (등급 4) **%d개 · %d문서**"
        % (len(pair), len({r["src"] for r, _ in pair})))
    GOLD = ("L1_naive_spec.docx", "L1_spec02.docx",
            "L2_complex_spec.docx", "L2_math_spec.docx")
    gold = [(r, t) for r, t in two if r["src"] in GOLD]
    say("   **골든 문서의 2열 표 %d개**" % len(gold))
    for r, t in gold:
        say("      %-22s %-11s 등급 %d · %s · 첫행 %s"
            % (r["src"], t["path"], t["row_grade"], t["row_why"],
               t["first"][:2]))
    for name, path in (("1ae79e4ea12741ef3537c40f0a3e3bdabc0ccf333e7dcae51c4d5bf95eb13a8c.docx", "body[103]"),
                       ("sample.docx", "body[5]")):
        hit = [(r, t) for r, t in tabs
               if r["src"] == name and t["path"] == path]
        for r, t in hit:
            say("   지정 사례 %-18s %-11s 등급 %d · pair %s · %s · 첫행 %s"
                % (name[:18], path, t["row_grade"], t["pair"], t["row_why"],
                   t["first"][:3]))
    say("   등급 1~3 으로 머리가 잡혀 `pair` 에서 빠진 것 **%d개** %s"
        % (len(took),
           dict(sorted(collections.Counter(t["row_grade"]
                                           for _, t in took).items()))))

    say("")
    say("## 4. 잔여 (등급 4)")
    rest = [(r, t) for r, t in tabs if t["row_grade"] == 4]
    say("   표 **%d개 · %d문서** · 글자 **%d자**"
        % (len(rest), len({r["src"] for r, _ in rest}),
           sum(t["chars"] for _, t in rest)))
    say("   크기 분포 (본문 행 수)")
    size = collections.Counter(min(t["body"], 20) for _, t in rest)
    for key in sorted(size):
        say("      %s%-3d행  %d표" % ("20+" if key == 20 else "", key,
                                     size[key]))
    say("   열 수 분포 %s"
        % dict(sorted(collections.Counter(min(t["cols"], 12)
                                          for _, t in rest).items())))
    return "\n".join(out)


def samples(rows):
    ok = [r for r in rows if "error" not in r]
    tabs = [(r, t) for r in ok for t in r["tables"]]
    out = []
    say = out.append
    rng = random.Random(SEED)

    def pick(pool, count):
        pool = sorted(pool, key=lambda x: (x[0]["src"], x[1]["path"]))
        return pool if len(pool) <= count else rng.sample(pool, count)

    for grade in (1, 2, 3):
        pool = [(r, t) for r, t in tabs if t["row_grade"] == grade]
        say("")
        say("### 등급 %d 표본 (%d / %d표)" % (grade, min(10, len(pool)),
                                           len(pool)))
        for r, t in pick(pool, 10):
            say("   %-34s %-11s 머리 %d행 · %s"
                % (r["src"][:34], t["path"], t["head_rows"], t["row_why"]))
            say("      머리 %s" % (t["first"][:6],))
            say("      본문 %s" % (t["second"][:6],))
    pool = [(r, t) for r, t in tabs if t["pair"] and t["row_grade"] == 4]
    say("")
    say("### `pair` 표본 (%d / %d표) — 첫 행이 실제로 머리인가"
        % (min(20, len(pool)), len(pool)))
    for r, t in pick(pool, 20):
        say("   %-34s %-11s 첫행 %s" % (r["src"][:34], t["path"],
                                       t["first"][:3]))
    pool = [(r, t) for r, t in tabs if t["row_grade"] == 4]
    say("")
    say("### 잔여(등급 4) 표본 (%d / %d표)" % (min(10, len(pool)), len(pool)))
    for r, t in pick(pool, 10):
        say("   %-34s %-11s %d행 × %d열" % (r["src"][:34], t["path"],
                                           t["body"], t["cols"]))
        say("      1행 %s" % (t["first"][:5],))
        say("      2행 %s" % (t["second"][:5],))
    return "\n".join(out)


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: header_grade.py <출력.json> <경로...>")
        return 2
    dest, paths = argv[0], sorted(argv[1:])
    rows = run(paths)
    with open(dest, "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)
    body = show(rows)
    print()
    print(body)
    extra = samples(rows)
    stem = os.path.splitext(dest)[0]
    with open(stem + ".txt", "w", encoding="utf-8") as out:
        out.write(body + "\n")
    with open(stem + "_samples.txt", "w", encoding="utf-8") as out:
        out.write(extra + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
