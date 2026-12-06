# -*- coding: utf-8 -*-
"""Q-75 · `w:startOverride` 의 **두 읽기가 갈리는 자리**를 코퍼스에서 센다.

## 무엇을 묻는가

`w:startOverride` 선언이 쓰이는 때를 두 가지로 읽을 수 있다.

| 읽기 | 문장 |
|---|---|
| **(A)** | 선언은 **그 실례를 처음 쓸 때** 한 번 쓰인다 — 그 자리에서 쓰는 수준만 다시 시작한다 |
| **(B)** | 실례를 시작할 때 **선언된 모든 수준**의 override 를 그 자리에서 적용한다 |

두 읽기는 같은 값을 낼 수도 있다. 이 도구는 **제품 두 벌 이상**을 받아
코퍼스 전수의 `DN` 라벨을 **자리마다** 견주고, 갈리는 자리를 **전부** 찍는다.
갈리는 자리에 외부 정답이 있는지는 이 도구가 판정하지 않는다 — 그 자리의
**책갈피 이름**(`_Toc…`)을 함께 찍어 `TOC` 결과 캐시와 짝 맞출 수 있게 둔다.

## 어느 제품을 읽는가

`--product 이름=<03_src 경로>` 로 **인자로 받는다.** 작업 트리를 읽지
않는다 — 같은 가지에서 남이 `03_src` 를 고치고 있으면 작업 트리를 겨눈
측정이 그 사람의 미커밋 변경을 내 수로 적는다 (Q-64). `git archive <커밋>
03_src` 로 꺼낸 사본을 겨누고 **적재한 파일 경로를 머리에 찍는다.**

이 파일은 `ROOT` 를 자기 `__file__` 에서 유도하지 않는다 — `argparse` 와
`sys.path` 의 차례 문제가 없다.

## 경로는 **목록 파일**에서 읽는다

코퍼스에 **공백 든 파일 이름**이 있다. 쉘 인자로 넘기면 쪼개진다.

## 분모를 줄이지 않는다

목록 줄 수 → 변환이 터진 문서 → 견준 문서 → 라벨이 붙은 자리 → 갈린 자리로
**사다리로 찍는다** (F-47 의 눈 — 비율만 적으면 분모가 조용히 줄어도 보이지
않는다). 터진 문서는 이름을 적는다.

## §6.6 — 이 도구는 **출력 횟수를 세지 않는다**

묻는 것은 **라벨 값이 두 읽기에서 같은가**이고, 글자가 몇 번 나갔는가
(0번 손실 · 1번 · 2번 이상 중복)를 세지 않는다. 그 셋은 `q72_cmp.py` 가
같은 표에 찍는다. 다만 **한쪽에만 라벨이 있는** 자리는 따로 센다 — 그것은
값이 아니라 **있음·없음**이다.

사용법:

    python3 -I 05_external/tools/q75_split.py \\
        --product pA=/tmp/q75/pA/03_src --product pB=/tmp/q75/pB/03_src \\
        --paths 05_external/results/Q64_paths.txt --prefix 00_test/

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import os
import sys
import traceback

TOC_PREFIX = "_Toc"


def _purge() -> None:
    for name in sorted(sys.modules):
        if name == "word2md" or name.startswith("word2md."):
            del sys.modules[name]


def read_paths(path: str):
    out = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            one = line.strip()
            if one:
                out.append(one)
    return out


def one_product(src: str, root: str, docs):
    """제품 한 벌로 **문서마다 자리 → 라벨**을 낸다.

    낸 것: `(자리표, 터진 문서, 적재한 파일)`. 자리표는
    `{문서: {자리: (라벨 글자, numId, ilvl, 출처, 표 칸인가, 책갈피들,
    문단 글자)}}` 다.
    """
    _purge()
    sys.path.insert(0, src)
    try:
        from word2md import parse                            # noqa: PLC0415
        from word2md.dla import numbers, walk                # noqa: PLC0415
        where = numbers.__file__
        table = {}
        broken = []
        for rel in docs:
            full = os.path.join(root, rel)
            try:
                doc = parse.parse(full)
                sites = walk.paragraphs(doc) + walk.parts(doc)
                labels = numbers.label(doc, sites)
            except Exception:                                # noqa: BLE001
                broken.append(rel)
                continue
            by_path = {site.path: site for site in sites}
            here = {}
            for one in labels:
                site = by_path.get(one.path)
                marks = ()
                body = ""
                in_table = False
                if site is not None:
                    marks = tuple(
                        getattr(mark, "name", "")
                        for mark in site.para.bookmarks)
                    body = site.para.text
                    in_table = bool(site.in_table)
                here[one.path] = (one.text, one.num_id, one.ilvl,
                                  one.source, in_table, marks, body)
            table[rel] = here
        return table, broken, where
    finally:
        if sys.path and sys.path[0] == src:
            sys.path.pop(0)
        _purge()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--product", action="append", required=True,
                    help="이름=<03_src 경로>. 둘 이상")
    ap.add_argument("--paths", required=True, help="문서 목록 파일")
    ap.add_argument("--root", default=os.getcwd(),
                    help="목록의 상대 경로가 걸린 뿌리 (기본: 지금 자리)")
    ap.add_argument("--prefix", action="append", default=[],
                    help="따로 셀 경로 앞머리 (예: 00_test/)")
    ap.add_argument("--out", default="", help="적을 자리 (없으면 화면)")
    args = ap.parse_args()

    names = []
    srcs = {}
    for one in args.product:
        if "=" not in one:
            raise SystemExit("--product 는 이름=경로 꼴이다: %s" % one)
        name, src = one.split("=", 1)
        names.append(name)
        srcs[name] = src
    if len(names) < 2:
        raise SystemExit("--product 를 둘 이상 주어야 견준다")

    docs = read_paths(args.paths)
    tables = {}
    broken = {}
    loaded = {}
    for name in names:
        tables[name], broken[name], loaded[name] = one_product(
            srcs[name], args.root, docs)

    out = []
    out.append("# Q-75 · 두 읽기가 갈리는 자리 — 코퍼스 전수")
    out.append("")
    out.append("| 제품 | 적재한 파일 |")
    out.append("|---|---|")
    for name in names:
        out.append("| `%s` | `%s` |" % (name, loaded[name]))
    out.append("")

    all_broken = sorted(set().union(*[set(broken[n]) for n in names]))
    shared = [rel for rel in docs
              if all(rel in tables[name] for name in names)]

    sites_total = 0
    for rel in shared:
        sites_total += len(set().union(
            *[set(tables[name][rel]) for name in names]))

    rows = []           # 갈린 자리
    missing = []        # 한쪽에만 라벨이 있는 자리
    for rel in shared:
        keys = set()
        for name in names:
            keys |= set(tables[name][rel])
        for key in sorted(keys):
            got = [tables[name][rel].get(key) for name in names]
            if any(one is None for one in got):
                missing.append((rel, key, got))
                continue
            texts = [one[0] for one in got]
            if len(set(texts)) > 1:
                rows.append((rel, key, got))

    out.append("## 사다리 — 분모를 줄이지 않는다")
    out.append("")
    out.append("| 칸 | 수 |")
    out.append("|---|---:|")
    out.append("| 목록 줄 | %d |" % len(docs))
    out.append("| 변환이 터진 문서 | %d |" % len(all_broken))
    out.append("| 견준 문서 | %d |" % len(shared))
    out.append("| 라벨이 붙은 자리 (견준 문서 합집합) | %d |" % sites_total)
    out.append("| **라벨이 갈린 자리** | **%d** |" % len(rows))
    out.append("| 한쪽에만 라벨이 있는 자리 | %d |" % len(missing))
    out.append("| 라벨이 갈린 문서 | %d |"
               % len({rel for rel, _, _ in rows}))
    out.append("")
    if all_broken:
        out.append("터진 문서: " + " · ".join("`%s`" % one
                                              for one in all_broken))
        out.append("")
    for prefix in args.prefix:
        inside = [rel for rel in shared if rel.startswith(prefix)]
        hit = {rel for rel, _, _ in rows if rel.startswith(prefix)}
        out.append("| 앞머리 `%s` | 견준 %d · 갈린 문서 %d |"
                   % (prefix, len(inside), len(hit)))
    if args.prefix:
        out.append("")

    out.append("## 갈린 자리 전부")
    out.append("")
    if not rows:
        out.append("**0건** — 이 코퍼스에서 두 읽기는 갈리지 않는다.")
    else:
        head = ("| # | 문서 | 자리 | `numId` | `ilvl` | 출처 | 표 칸 | "
                + " | ".join("`%s`" % one for one in names)
                + " | `_Toc` 책갈피 | 문단 글자 |")
        out.append(head)
        out.append("|---:|---|---|---|---:|---|---|"
                   + "---|" * len(names) + "---|---|")
        for index, (rel, key, got) in enumerate(rows, 1):
            first = got[0]
            marks = [one for one in first[5]
                     if one.startswith(TOC_PREFIX)]
            body = (first[6] or "").replace("|", "\\|")
            out.append("| %d | `%s` | `%s` | `%s` | %d | `%s` | %s | %s | %s | %s |"
                       % (index, rel, key, first[1], first[2], first[3],
                          "그렇다" if first[4] else "아니다",
                          " | ".join("`%s`" % (one[0] or "(빈 글자)")
                                     for one in got),
                          " · ".join("`%s`" % one for one in marks)
                          or "(없다)",
                          body[:60]))
    out.append("")
    if missing:
        out.append("## 한쪽에만 라벨이 있는 자리")
        out.append("")
        out.append("| # | 문서 | 자리 | " +
                   " | ".join("`%s`" % one for one in names) + " |")
        out.append("|---:|---|---|" + "---|" * len(names))
        for index, (rel, key, got) in enumerate(missing, 1):
            out.append("| %d | `%s` | `%s` | %s |"
                       % (index, rel, key,
                          " | ".join("(없다)" if one is None
                                     else "`%s`" % (one[0] or "(빈 글자)")
                                     for one in got)))
        out.append("")

    text = "\n".join(out) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(text)
        print("적었다: %s (갈린 자리 %d)" % (args.out, len(rows)))
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:                                       # noqa: BLE001
        traceback.print_exc()
        sys.exit(2)
