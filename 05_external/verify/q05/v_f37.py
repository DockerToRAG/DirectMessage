"""F-37 — 트리 잎 ↔ 최종 열. 빠진 노드·글자·문서 수를 **직접** 센다.

제품에서 받는 것은 최종 열과 트리뿐이고, 집계는 이 파일이 한다.
"""
import collections
import os
import sys

ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import materialize, parse              # noqa: E402
from word2md.ir1 import tree                        # noqa: E402
from word2md.dla import pipeline, walk              # noqa: E402


def leaves(group, out, texts):
    for m in group.members:
        if hasattr(m, "members"):
            leaves(m, out, texts)
        else:
            out.append(m.path)
    return out


def main():
    paths = [l.strip() for l in open(sys.argv[2]) if l.strip()]
    miss_nodes = miss_chars = 0
    stray_nodes = 0
    bad_docs = []
    order_bad = []
    for p in paths:
        try:
            doc = parse.parse(p)
            labels = pipeline.run(doc)
            done = materialize.apply(labels.refined, labels.tables,
                                     walk.tables(doc), pages=labels.pages1)
            seq = list(done.nodes)
            got = leaves(tree.build(done.nodes), [], None)
        except Exception as exc:                     # noqa: BLE001
            print("  실패 %s %s" % (type(exc).__name__, p))
            continue
        want = collections.Counter(n.path for n in seq)
        have = collections.Counter(got)
        text_of = {n.path: n.text for n in seq}
        miss = sorted(x for x in want if have[x] != want[x])
        stray = sorted(x for x in have if x not in want)
        if miss or stray:
            chars = sum(len(text_of.get(x, "")) for x in miss)
            miss_nodes += len(miss)
            miss_chars += chars
            stray_nodes += len(stray)
            bad_docs.append((os.path.basename(p), len(miss), len(stray),
                             chars))
        else:
            # 집합이 맞을 때만 순서를 본다 (I1′ (c))
            if [n.path for n in seq] != got:
                first = next(i for i, (a, b) in
                             enumerate(zip([n.path for n in seq], got))
                             if a != b)
                order_bad.append((os.path.basename(p), first,
                                  [n.path for n in seq][first:first + 3],
                                  got[first:first + 3]))
    print("집합 어긋난 문서 %d · 빠진 노드 %d · 빠진 글자 %d · 군더더기 %d"
          % (len(bad_docs), miss_nodes, miss_chars, stray_nodes))
    for name, m, s, c in sorted(bad_docs):
        print("   %-70s miss %3d stray %2d chars %5d" % (name[:70], m, s, c))
    print("순서 어긋난 문서 %d (집합이 맞은 것 가운데)" % len(order_bad))
    for name, i, a, b in order_bad:
        print("   %-70s 자리 %d  열 %s  잎 %s" % (name[:70], i, a, b))


main()
