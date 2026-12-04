# -*- coding: utf-8 -*-
"""U-1 — 풀린 표의 출력 실태. 일꾼은 `unwrap_worker.py` 다.

    python3 05_external/tools/unwrap.py <출력.json> <경로...>
    python3 05_external/tools/unwrap.py --show <출력.json>
"""
from __future__ import annotations

import collections
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "unwrap_worker.py")
ENV = dict(os.environ, W2M_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1")
SPACE = re.compile(r"\s+")
DEGEN = ("degenerate_row", "degenerate_col")


def run(paths):
    rows = []
    for index, src in enumerate(paths, 1):
        done = subprocess.run([sys.executable, "-I", WORKER, src], env=ENV,
                              capture_output=True, text=True, timeout=900)
        try:
            rows.append(json.loads(done.stdout.strip().splitlines()[-1]))
        except (ValueError, IndexError):
            rows.append({"src": os.path.basename(src), "path": src,
                         "error": "worker: " + done.stderr.strip()[-200:]})
        if index % 50 == 0:
            print("  … %d/%d" % (index, len(paths)), flush=True)
    return rows


def treat(para):
    """그 문단이 출력에서 받은 대우. 한 낱말로 줄인다.

    `표칸` 과 `유지전폭` 은 **`_paragraph` 를 지나지 않는다** — `_segment` 가
    GFM 표의 칸 글자로 직접 만든다. 그래서 이 측정으로는 그 둘의 "줄" 을
    집을 수 없고 `표칸` 으로 묶는다. `유지전폭` 을 `출력없음` 으로 때리면
    **측정 결함**이다 (글자는 표 안에 있다).
    """
    if para["head"]:
        return "제목%d" % para["level"]
    if para["lane"] in ("표칸", "유지전폭"):
        return "표칸"
    if not para["emitted"] and not para["out"]:
        return "출력없음"
    if para["bold"]:
        return "굵게"
    return "평문"


def shape(blocks, cells):
    """1행 표의 출력 모양. 빈 줄과 쪽 표식을 뺀 **블록 수**로 가른다.

    한 칸이 블록 둘을 낼 수 있다 (그림 + 캡션). 그래서 `블록 수 == 칸 수` 를
    요구하지 않고 **칸 수 이상이면 칸마다 나뉘었다**고 본다. 칸보다 적으면
    어딘가 합쳐지거나 비었으므로 따로 센다.
    """
    body = [x for x in (blocks or [])
            if x.strip() and not x.startswith("[Page_")]
    if not body:
        return "빈 출력"
    if len(body) == 1:
        return "한 줄로 이어짐"
    if len(body) >= cells:
        return "칸마다 나뉨"
    return "칸보다 적음"


def show(rows):
    out = []
    say = out.append
    ok = [r for r in rows if "error" not in r]
    bad = [r for r in rows if "error" in r]
    tabs = [(r, t) for r in ok for t in r["tables"]]
    paras = [(r, p) for r in ok for p in r["paras"]]
    say("경로 %d · 잰 것 %d · 실패 %d · 본문 표 %d · 문단 %d"
        % (len(rows), len(ok), len(bad), len(tabs), len(paras)))
    for r in bad:
        say("   실패 %s — %s" % (r["src"], r["error"][:90]))
    say("")
    degen = [(r, t) for r, t in tabs if t["d1"] in DEGEN]
    canon = [(r, t) for r, t in tabs if t["canon"] == "퇴화"]
    say("   분모 — 격자 `퇴화` **%d표** · D1 `degenerate_*` **%d표**"
        % (len(canon), len(degen)))
    say("   차이 %d표는 격자가 퇴화라 해도 D1 이 `data` 여서 **표로 남는다**"
        % len([1 for r, t in canon if t["d1"] not in DEGEN]))
    for r, t in canon:
        if t["d1"] not in DEGEN:
            say("      %s %s — d1=%s" % (r["src"][:12], t["path"], t["d1"]))
    say("   풀려 나오는 것은 D1 `degenerate_*` %d표다" % len(degen))
    say("")

    say("## 1. 퇴화 표에서 나온 블록 가운데 D3 가 제목으로 올린 것")
    cells = [(r, p) for r, p in paras if p["lane"] == "퇴화칸"]
    heady = [(r, p) for r, p in cells if p["head"]]
    say("   퇴화 표의 칸 문단 **%d개** · 그중 제목 **%d개 · %d문서**"
        % (len(cells), len(heady), len({r["src"] for r, _ in heady})))
    say("   선언/추론 %s"
        % dict(collections.Counter(p["source"] or "(출력단계)"
                                   for _, p in heady)))
    say("   근거 %s"
        % dict(collections.Counter(p["evidence"][:18] for _, p in heady)))
    say("   계층 %s" % dict(sorted(collections.Counter(
        p["level"] for _, p in heady).items())))
    say("")
    geom = {}
    for r, t in tabs:
        geom[(r["src"], t["path"])] = t
    solo, multi = [], []
    for r, p in heady:
        t = geom.get((r["src"], p["table"]))
        if t and t["rows"] == 1 and t["cells"] == [1]:
            solo.append((r, p, t))
        else:
            multi.append((r, p, t))
    say("   ### (가) 1×1 표 — 칸 하나뿐인 표의 제목  **%d개 · %d문서**"
        % (len(solo), len({r["src"] for r, _, _ in solo})))
    say("   길이 (문서 중위 문단 길이와 견준다)")
    for key, n in sorted(collections.Counter(
            "중위 이하" if (r["median_len"] or 0) >= p["len"] else "중위 초과"
            for r, p, _ in solo).items()):
        say("      %-10s %d개" % (key, n))
    for r, p, t in sorted(solo, key=lambda x: -x[1]["len"])[:6]:
        say("      %-12s %-10s h%d %-12s 길이%-5d (중위%s) %r"
            % (r["src"][:12], p["table"], p["level"], p["source"],
               p["len"], r["median_len"], p["text"][:46]))
    say("")
    say("   ### (나) 칸이 둘 이상인 표의 제목  **%d개 · %d문서**"
        % (len(multi), len({r["src"] for r, _, _ in multi})))
    say("   길이")
    for key, n in sorted(collections.Counter(
            "중위 이하" if (r["median_len"] or 0) >= p["len"] else "중위 초과"
            for r, p, _ in multi).items()):
        say("      %-10s %d개" % (key, n))
    for r, p, t in sorted(multi, key=lambda x: (x[0]["src"],
                                                x[1]["path"]))[:10]:
        say("      %-12s %-14s h%d %-12s %dx%s 길이%-4d %r"
            % (r["src"][:12], p["path"][-14:], p["level"], p["source"],
               t["rows"] if t else -1, t["cells"][:3] if t else "?",
               p["len"], p["text"][:40]))
    say("")

    say("## 2. 가장자리로 꺼낸 전폭 행 가운데 제목이 된 것")
    edge = [(r, p) for r, p in paras if p["lane"] == "가장자리"]
    say("   꺼낸 행의 문단 **%d개 · %d문서**"
        % (len(edge), len({r["src"] for r, _ in edge})))
    say("   D3 가 제목 라벨을 붙인 것        **%d개**"
        % sum(1 for _, p in edge if p["head"]))
    say("   출력 줄이 `#` 으로 시작하는 것    **%d개**"
        % sum(1 for _, p in edge
              if p["out"] and p["out"][0].startswith("#")))
    say("   대우 분포 %s"
        % dict(collections.Counter(treat(p) for _, p in edge)))
    for r, p in edge:
        if p["head"]:
            say("      제목 라벨 %s %s h%d %-10s %r"
                % (r["src"][:12], p["path"], p["level"], p["source"],
                   p["text"][:40]))
    say("")
    say("   `_data_table` 이 꺼낸 행을 `out.append(got.strip())` 로 내므로")
    say("   `_paragraph` 를 지나지 않는다 — `#` 이 붙을 자리가 **구조적으로**")
    say("   없다. D3 라벨이 붙어도 출력에 나타나지 않는다")
    say("")

    say("## 3. 칸이 둘 이상인 1행 퇴화 표의 출력")
    one = [(r, t) for r, t in tabs
           if t["d1"] == "degenerate_row" and t["rows"] == 1
           and t["cells"] and t["cells"][0] >= 2]
    say("   해당 표 **%d개 · %d문서**"
        % (len(one), len({r["src"] for r, _ in one})))
    tally = collections.Counter(shape(t["out"], t["cells"][0])
                                for _, t in one)
    for key, n in sorted(tally.items(), key=lambda kv: -kv[1]):
        say("   %-26s %d표" % (key, n))
    say("")
    say("   (블록 수, 칸 수) 분포 — 위 분류의 근거")
    for key, n in sorted(collections.Counter(
            (len([x for x in (t["out"] or [])
                  if x.strip() and not x.startswith("[Page_")]),
             t["cells"][0]) for _, t in one).items(),
            key=lambda kv: -kv[1])[:10]:
        say("      블록 %-3d 칸 %-3d  %d표" % (key[0], key[1], n))
    say("")
    say("   (대조) 1행 퇴화 표 가운데 칸이 하나인 것 %d표"
        % len([1 for r, t in tabs if t["d1"] == "degenerate_row"
               and t["rows"] == 1 and t["cells"] == [1]]))
    say("")
    for r, t in sorted(one, key=lambda x: (x[0]["src"], x[1]["path"]))[:4]:
        say("   ### %s %s — 칸 %d개 · %s"
            % (r["src"][:40], t["path"], t["cells"][0],
               shape(t["out"], t["cells"][0])))
        for line in (t["out"] or [])[:6]:
            say("      %r" % line[:90])
    say("")

    say("## 4. 같은 글자가 경로에 따라 다르게 처리되는 사례")
    say("   문서 안에서 같은 글자(공백 정규화)가 **두 길 이상**에 나오고")
    say("   **대우가 다른** 경우를 센다")
    inside = collections.Counter()
    cases = []
    for r in ok:
        bag = collections.defaultdict(set)
        for p in r["paras"]:
            key = SPACE.sub(" ", p["text"]).strip()
            if not key:
                continue
            bag[key].add((p["lane"], treat(p)))
        for key, got in sorted(bag.items()):
            lanes = {lane for lane, _ in got}
            kinds = {kind for _, kind in got}
            if len(lanes) < 2 or len(kinds) < 2:
                continue
            inside[tuple(sorted(got))] += 1
            cases.append((r["src"], key, sorted(got)))
    say("   사례 **%d건 · %d문서**"
        % (len(cases), len({src for src, _, _ in cases})))
    say("")
    say("   %-54s %s" % ("(길, 대우) 짝", "건"))
    for key, n in sorted(inside.items(), key=lambda kv: -kv[1])[:12]:
        label = " ↔ ".join("%s:%s" % pair for pair in key)
        say("   %-54s %d" % (label[:54], n))
    say("")
    want = ("퇴화칸", "가장자리", "유지전폭")
    pick = [c for c in cases
            if any(lane in want for lane, _ in c[2])
            and any(kind.startswith("제목") for _, kind in c[2])]
    say("   그중 **풀린 길 ∧ 한쪽이 제목**인 사례 **%d건**" % len(pick))
    for src, key, got in pick[:10]:
        say("      %-12s %r" % (src[:12], key[:44]))
        say("         %s" % " · ".join("%s→%s" % pair for pair in got))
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
