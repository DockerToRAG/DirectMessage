# -*- coding: utf-8 -*-
"""텍스트 상자 실태 (X1) — 측정. 일꾼은 `txbx_worker.py` 다.

    python3 05_external/tools/txbx_census.py <출력.json> <경로...>
"""
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WORKER = os.path.join(HERE, "txbx_worker.py")

KEYS = ("txbxContent Choice", "txbxContent Fallback", "txbxContent 단독",
        "framePr 문단", "linkedTxbx", "묶음", "묶음 안 상자",
        "연결선 든 묶음", "상자 안 w:tbl")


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
    out = []
    say = out.append
    has = [r for r in ok
           if any(v.get(k, 0) for v in r["parts"].values() for k in KEYS)]
    say("경로 %d · 잰 것 %d · 실패 %d" % (len(rows), len(ok),
                                      len(rows) - len(ok)))
    say("")
    say("## X1-1. 재고")
    say("   텍스트 상자 계열이 있는 문서 **%d / %d**" % (len(has), len(ok)))
    total = collections.Counter()
    docs = collections.Counter()
    bypart = collections.defaultdict(collections.Counter)
    for r in ok:
        seen = collections.Counter()
        for name, tally in r["parts"].items():
            stem = ("document" if name.endswith("document.xml")
                    else "header" if "header" in name
                    else "footer" if "footer" in name
                    else "footnotes" if "footnotes" in name else "endnotes")
            for key in KEYS:
                n = tally.get(key, 0)
                total[key] += n
                seen[key] += n
                bypart[stem][key] += n
        for key in KEYS:
            if seen[key]:
                docs[key] += 1
    say("   %-22s %8s %8s" % ("항목", "합계", "문서"))
    for key in KEYS:
        say("   %-22s %8d %8d" % (key, total[key], docs[key]))
    say("")
    say("   파트별 합계")
    say("   %-12s %s" % ("파트", " ".join("%10s" % k[:10] for k in KEYS)))
    for stem in ("document", "header", "footer", "footnotes", "endnotes"):
        say("   %-12s %s"
            % (stem, " ".join("%10d" % bypart[stem][k] for k in KEYS)))
    say("")
    say("   문서별 (상자가 있는 문서만 · 상위 20)")
    rank = sorted(has, key=lambda r: -sum(v.get(k, 0)
                                          for v in r["parts"].values()
                                          for k in KEYS))
    say("   %-40s %s" % ("문서", " ".join("%8s" % k[:8] for k in KEYS)))
    for r in rank[:20]:
        got = collections.Counter()
        for v in r["parts"].values():
            for k in KEYS:
                got[k] += v.get(k, 0)
        say("   %-40s %s" % (r["src"][:40],
                             " ".join("%8d" % got[k] for k in KEYS)))

    boxes = [(r, b) for r in ok for b in r["boxes"]]
    say("")
    say("## X1-2. 배치 방식 — 대상 상자 %d개" % len(boxes))
    combo = collections.Counter()
    for _, b in boxes:
        combo[(b.get("frame", ""), b.get("wrap", "-"),
               b.get("behindDoc", "-"), b.get("relH", "-"),
               b.get("relV", "-"))] += 1
    say("   %-9s %-16s %-7s %-12s %-12s %6s"
        % ("frame", "wrap", "behind", "relH", "relV", "상자"))
    for key, n in sorted(combo.items(), key=lambda kv: (-kv[1], str(kv[0]))):
        say("   %-9s %-16s %-7s %-12s %-12s %6d"
            % (key[0], key[1], key[2], key[3], key[4], n))

    say("")
    say("## X1-3. 현재 출력에서의 처리")
    tally = collections.Counter()
    for _, b in boxes:
        if b["want"] == b["got"]:
            tally["같음"] += 1
        elif b["got"] < b["want"]:
            tally["적음"] += 1
        else:
            tally["많음"] += 1
    for key in ("같음", "적음", "많음"):
        say("   %-6s %d상자" % (key, tally[key]))
    zero = sum(1 for _, b in boxes if b["got"] == 0)
    say("   그중 **출력 0회** %d상자" % zero)
    noir = sum(1 for _, b in boxes if not b["ir0"])
    say("   IR₀ 에서 글자를 찾지 못한 상자 **%d개**" % noir)
    for name in ("적음", "많음"):
        here = [(r, b) for r, b in boxes
                if (b["got"] < b["want"]) == (name == "적음")
                and b["got"] != b["want"]]
        say("")
        say("   ### %s 전수 (%d상자)" % (name, len(here)))
        for r, b in here:
            say("   %-34s %-22s 블록 %-5s 기대 %-3d 출력 %-3d"
                % (r["src"][:34], os.path.basename(b["part"]),
                   b["anchor_block"], b["want"], b["got"]))
            say("      %s" % b["text"][:80])
            say("      IR₀ %s" % (b["ir0"] or "(없음)"))
    return "\n".join(out)


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: txbx_census.py <출력.json> <경로...>")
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
