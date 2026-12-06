"""검증자의 독립 코드 — 모양 S 의 사다리를 센다. 제품을 import 하지 않는다.

정의는 `05_external/results/Q74_tail4.md` §4 의 글자를 그대로 읽어 옮겼다.

 (가) 실효 numPr 이 (N, L) 이고 N 의 수준 L 선언에 w:startOverride 가 있다
 (나) 그 문단이 번호 셈에 든다 — 글자가 있거나 표 칸 안이다
 (다) 셈에 드는 문단을 문서 순서로 볼 때 그 문단이 (N, L) 의 첫 자리다
 (라) 같은 N 이 그 앞에서 다른 수준 L' != L 에 이미 쓰였다
 (마) N 이 w:abstractNumId 를 가진다

사용: python3 -I v_shape.py <경로목록> [접두]
"""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from v_walk import numbering, styles, walk, eff_numpr, ptext   # noqa: E402


def one(docx):
    """(가), (가나다), (가나다라), (가나다라마) 자리 수와 S 의 자리 목록."""
    num, abst = numbering(docx)
    st = styles(docx)
    g = gnd = gndr = gndrm = 0
    seen_nl = set()
    seen_n = {}
    hits = []
    for seq, path, p, in_tbl in walk(docx):
        got = eff_numpr(p, st)
        if got is None:
            continue
        nid, ilvl, src = got
        if nid in ("", "0") or nid not in num:
            continue
        a, ov = num[nid]
        has_so = ilvl in ov and ov[ilvl] is not None
        if has_so:
            g += 1
        counted = bool(ptext(p).strip()) or in_tbl
        if not counted:
            continue
        first_nl = (nid, ilvl) not in seen_nl
        other_lvl = sorted(x for x in seen_n.get(nid, ()) if x != ilvl)
        if has_so and first_nl:
            gnd += 1
            if other_lvl:
                gndr += 1
                if a:
                    gndrm += 1
                    hits.append((path, nid, a, ilvl, other_lvl[0], in_tbl,
                                 ov[ilvl], (abst.get(a, {}).get(ilvl)
                                            or (None, None))[0],
                                 ptext(p).strip()[:40]))
                else:
                    hits.append((path, nid, "", ilvl, other_lvl[0], in_tbl,
                                 ov[ilvl], None, ptext(p).strip()[:40]))
        seen_nl.add((nid, ilvl))
        seen_n.setdefault(nid, set()).add(ilvl)
    return g, gnd, gndr, gndrm, hits


def main():
    paths = [l.rstrip("\n") for l in open(sys.argv[1], encoding="utf-8")
             if l.strip()]
    prefix = sys.argv[2] if len(sys.argv) > 2 else None
    tot = [0, 0, 0, 0]
    sub = [0, 0, 0, 0]
    broke = []
    docs_s = set()
    docs_s_sub = set()
    hits_all = []
    nsub = 0
    for rel in paths:
        issub = prefix is not None and rel.startswith(prefix)
        if issub:
            nsub += 1
        try:
            g, gnd, gndr, gndrm, hits = one(rel)
        except Exception as e:                        # noqa: BLE001
            broke.append((rel, type(e).__name__, str(e)[:60]))
            continue
        for i, v in enumerate((g, gnd, gndr, gndrm)):
            tot[i] += v
            if issub:
                sub[i] += v
        if gndrm:
            docs_s.add(rel)
            if issub:
                docs_s_sub.add(rel)
        for h in hits:
            hits_all.append((rel,) + h)
    print("목록 %d · 터진 %d · 견준 %d" % (len(paths), len(broke),
                                           len(paths) - len(broke)))
    for rel, kind, msg in broke:
        print("  터졌다: %s (%s %s)" % (rel, kind, msg))
    print("접두 %r 에 든 문서 %d" % (prefix, nsub))
    print()
    print("| 조건 | 전체 | 접두 |")
    for name, i in (("(가)", 0), ("(가나다)", 1), ("(가나다라)", 2),
                    ("(가나다라마) 모양 S", 3)):
        print("| %-18s | %4d | %3d |" % (name, tot[i], sub[i]))
    print("모양 S 가 있는 문서: %d / %d · 접두 안 %d / %d"
          % (len(docs_s), len(paths) - len(broke), len(docs_s_sub), nsub))
    print()
    for h in hits_all:
        print("  %s %s numId=%s abstract=%s ilvl=%s 먼저쓴ilvl=%s 표칸=%s "
              "so=%s start=%s %r" % h)


if __name__ == "__main__":
    main()
