"""Q-80 검증 — 네 갈래 건수와 표식 출력 횟수를 **독립으로** 센다.

작업자의 `05_external/tools/pgspan.py` 를 **import 하지도 읽지도 않는다.**
쪽 라벨의 출처(`dla.pipeline.run(doc).pages1`)만 제품에서 받고, 갈래를
가르는 규칙과 표식을 세는 규칙은 **여기서 다시 쓴다** — 제품의
`materialize._carry_pages` 와 `emit._page_mark` 를 import 하지 않는다.

갈래 규칙 (과업 카드 §2 를 글자 그대로 옮긴 것)

    `page`  : label.page > (앞 라벨들의 page 최대값)
    `span`  : label.span[1] > label.span[0]

표식 세기는 **세 갈래를 같은 표에** 찍는다 (AGENTS §6.6) — 0번(손실) ·
1번 · 2번 이상(중복).
"""
import argparse
import collections
import os
import re
import sys

MARK = re.compile(r"^\[Page_(\d+)(?:-(\d+))?\]$")


def classify(labels):
    """라벨 열 → [(path, has_page, has_span, page, span)]."""
    out, previous = [], 0
    for label in labels:
        has_page = label.page > previous
        has_span = label.span[1] > label.span[0]
        out.append((label.path, has_page, has_span, label.page, label.span))
        previous = max(previous, label.page)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--list", required=True)
    ap.add_argument("--md", required=True, help="vconv.py 가 쓴 출력 디렉터리")
    ap.add_argument("--base-md", help="구현 전 출력 (있으면 옛 꼴로도 센다)")
    ap.add_argument("--title", default="")
    args = ap.parse_args()

    sys.path.insert(0, os.path.join(args.root, "03_src"))
    from word2md import parse                        # noqa: E402
    from word2md.dla import pipeline                 # noqa: E402

    with open(args.list, encoding="utf-8") as fh:
        want = [l.rstrip("\n") for l in fh if l.strip()]
    index_of = {}
    with open(os.path.join(args.md, "_manifest.txt"), encoding="utf-8") as fh:
        for line in fh:
            i, path = line.rstrip("\n").split("\t", 1)
            index_of[path] = i

    tally = collections.Counter()
    marks_total = 0
    hits = collections.Counter()          # page+span 노드의 표식 출력 횟수
    hits_old = collections.Counter()      # 같은 노드, 옛 꼴 (구현 전 출력)
    page_labelled = 0
    docs, failed, changed_docs, span_docs = 0, 0, 0, 0
    per_doc_gap = []
    for path in want:
        md = os.path.join(args.md, index_of[path] + ".md")
        if not os.path.exists(md):
            failed += 1
            continue
        docs += 1
        try:
            labels = pipeline.run(parse.parse(path)).pages1
        except Exception as exc:                      # noqa: BLE001
            print("  읽기 실패 %s %r" % (path, exc))
            failed += 1
            docs -= 1
            continue
        with open(md, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        seen = collections.Counter(l for l in lines if MARK.match(l))
        marks_total += sum(seen.values())
        old_seen = None
        if args.base_md:
            with open(os.path.join(args.base_md, index_of[path] + ".md"),
                      encoding="utf-8") as fh:
                old_seen = collections.Counter(
                    l for l in fh.read().split("\n") if MARK.match(l))
        rows = classify(labels)
        here_changed = 0
        here_span = 0
        for _, has_page, has_span, page, span in rows:
            if has_page and has_span:
                tally["page+span"] += 1
                here_changed += 1
                want_mark = "[Page_%d-%d]" % span
                n = seen[want_mark]
                hits["0" if n == 0 else ("1" if n == 1 else "2+")] += 1
                if old_seen is not None:
                    m = old_seen["[Page_%d]" % page]
                    hits_old["0" if m == 0 else ("1" if m == 1 else "2+")] += 1
            elif has_page:
                tally["page"] += 1
            elif has_span:
                tally["span"] += 1
            else:
                tally["none"] += 1
            if has_page:
                page_labelled += 1
            if has_span:
                here_span += 1
        if here_changed:
            changed_docs += 1
        if here_span:
            span_docs += 1
        gap = sum(1 for _, hp, _, _, _ in rows if hp) - sum(seen.values())
        if gap:
            per_doc_gap.append((gap, os.path.basename(path),
                                sum(1 for _, hp, _, _, _ in rows if hp),
                                sum(seen.values())))

    total = sum(tally.values())
    print("══ %s ══" % args.title)
    print("문서 %d (주어진 %d · 읽기 실패 %d) · 제품 %s"
          % (docs, len(want), failed, os.path.join(args.root, "03_src")))
    print("쪽 라벨 총수 %d  ← 네 갈래의 분모" % total)
    for key in ("page", "page+span", "span", "none"):
        print("  %-10s %6d / %d" % (key, tally[key], total))
    print("`page` 를 받은 라벨 %d  ·  출력 표식 총수 %d  ·  차 %d"
          % (page_labelled, marks_total, page_labelled - marks_total))
    print("`page+span` 노드의 표식 출력 횟수 (분모 %d) — 세 갈래를 같은 표에"
          % tally["page+span"])
    for key in ("0", "1", "2+"):
        print("  %-4s번 %6d / %d" % (key, hits[key], tally["page+span"]))
    if args.base_md:
        print("같은 노드, **구현 전** 출력에서 옛 꼴 `[Page_n]` 의 횟수")
        for key in ("0", "1", "2+"):
            print("  %-4s번 %6d / %d" % (key, hits_old[key],
                                          tally["page+span"]))
    print("표식이 바뀌는 문서 %d / %d  ·  걸친 블록(span)이 있는 문서 %d / %d"
          % (changed_docs, docs, span_docs, docs))
    print("`page` 라벨 수 ≠ 출력 표식 수 인 문서 %d — 큰 것부터"
          % len(per_doc_gap))
    for gap, name, labelled, shown in sorted(per_doc_gap, reverse=True)[:8]:
        print("  차 %-4d %-48s 라벨 %4d  출력 %4d" % (gap, name[:48],
                                                      labelled, shown))
    return 0


if __name__ == "__main__":
    sys.exit(main())
