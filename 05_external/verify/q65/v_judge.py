# -*- coding: utf-8 -*-
"""Q-65 검증 · 제품 라벨을 **내 독립 캐시 읽기**(v_cache)에 대본다.

`q65_judge.py` 를 import 하지 않는다. 캐시 쪽은 `v_cache.py`(내 독립 구현)를
쓰고, 제품은 `git archive` 사본을 인자로 받아 적재한다.

사용법:
    python3 -I 05_external/verify/q65/v_judge.py \
        --product pre=<03_src> --product post=<03_src> [--split base,nb,sh] \
        --docx <문서>
"""

import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import v_cache as V          # noqa: E402

DIG = re.compile(r"[0-9]+")


def _purge():
    for name in sorted(sys.modules):
        if name == "word2md" or name.startswith("word2md."):
            del sys.modules[name]


def labels(src, docx):
    _purge()
    sys.path.insert(0, src)
    try:
        from word2md import parse
        from word2md.dla import numbers, walk
        where = numbers.__file__
        doc = parse.parse(docx)
        sites = walk.paragraphs(doc)
        out = {}
        by_path = {s.path: s for s in sites}
        for one in numbers.label(doc, sites):
            site = by_path.get(one.path)
            if site is None:
                continue
            for mark in site.para.bookmarks:
                name = getattr(mark, "name", "")
                if name.startswith("_Toc"):
                    out.setdefault(name, one.text)
        return out, where
    finally:
        if sys.path and sys.path[0] == src:
            sys.path.pop(0)
        _purge()


def parts(text):
    return [int(x) for x in DIG.findall(text or "")]


def verdict(ours, theirs):
    a, b = parts(ours), parts(theirs)
    if not a or not b or len(a) != len(b):
        return "못가름"
    sg = {(x > y) - (x < y) for x, y in zip(a, b)}
    sg.discard(0)
    if not sg:
        return "같다"
    if sg == {-1}:
        return "내려감"
    if sg == {1}:
        return "올라감"
    return "못가름"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--product", action="append", default=[])
    ap.add_argument("--docx", action="append", required=True)
    ap.add_argument("--split", default="")
    ap.add_argument("--list", default="")
    args = ap.parse_args()
    prods = []
    for one in args.product:
        name, _, src = one.partition("=")
        prods.append((name, os.path.abspath(src)))
    grand = {n: {"같다": 0, "내려감": 0, "올라감": 0, "못가름": 0}
             for n, _ in prods}
    grand_den = 0
    split_tot = {}
    for docx in args.docx:
        rows, _spans, _d = V.read(docx)
        got = {}
        for name, src in prods:
            got[name], where = labels(src, docx)
            print("# 적재 %-6s %s" % (name, where), file=sys.stderr)
        cand = [r for r in rows if r["number"] and r["check"] == "split-ok"]
        # 같은 앵커 중복은 첫 줄만
        seen = set()
        uniq = []
        for r in cand:
            if r["anchor"] in seen:
                continue
            seen.add(r["anchor"])
            uniq.append(r)
        den = [r for r in uniq
               if all(got[n].get(r["anchor"]) for n, _ in prods)]
        grand_den += len(den)
        print("## %s" % docx)
        print("   후보 %d · 판정 분모 %d · 라벨 없음 %d"
              % (len(uniq), len(den), len(uniq) - len(den)))
        for name, _ in prods:
            c = {"같다": 0, "내려감": 0, "올라감": 0, "못가름": 0}
            for r in den:
                c[verdict(got[name][r["anchor"]], r["number"])] += 1
            for k in c:
                grand[name][k] += c[k]
            print("   %-6s 같다=%-3d 내려감=%-3d 올라감=%-3d 못가름=%-3d"
                  % (name, c["같다"], c["내려감"], c["올라감"], c["못가름"]))
        if args.split:
            base, nb, sh = [x.strip() for x in args.split.split(",")]
            for r in den:
                a = r["anchor"]
                b_, n_, s_ = got[base][a], got[nb][a], got[sh][a]
                mv_n, mv_s = n_ != b_, s_ != b_
                if b_ == r["number"]:
                    k = ("맞다-둘이지움" if (mv_n and mv_s)
                         else "맞다-한결함" if (mv_n or mv_s)
                         else "맞다-안움직임")
                else:
                    k = ("틀리다-둘다" if (mv_n and mv_s)
                         else "틀리다-F54만" if mv_n
                         else "틀리다-F51만" if mv_s
                         else "틀리다-못가름")
                split_tot[k] = split_tot.get(k, 0) + 1
                if args.list and args.list in k:
                    print("   [%s] %s cache=%r base=%r nb=%r sh=%r title=%r"
                          % (k, a, r["number"], b_, n_, s_, r["title"][:40]))
    print("=== 합계 · 판정 분모 %d ===" % grand_den)
    for name, _ in prods:
        c = grand[name]
        print("%-6s 같다=%-3d 내려감=%-3d 올라감=%-3d 못가름=%-3d"
              % (name, c["같다"], c["내려감"], c["올라감"], c["못가름"]))
    if split_tot:
        print("=== 변이 가름 ===")
        for k in sorted(split_tot):
            print("%-16s %d" % (k, split_tot[k]))
        print("합 %d" % sum(split_tot.values()))


if __name__ == "__main__":
    main()
