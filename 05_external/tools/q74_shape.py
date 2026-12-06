# -*- coding: utf-8 -*-
"""Q-74 · **모양 S** 를 코퍼스에서 센다 — `w:startOverride` 를 늦게 만나는 자리.

## 모양 S — 글자로 적은 정의

문단 하나가 다음을 **모두** 만족한다.

| | 조건 |
|---|---|
| **(가)** | 실효 `numPr` 이 `(numId = N, ilvl = L)` 이고, `N` 의 수준 `L` 선언에 `w:startOverride` 가 있다 |
| **(나)** | 그 문단이 **번호 셈에 드는 문단**이다 — 글자가 있거나 표 칸 안이다 (D-102 · D-106) |
| **(다)** | 번호 셈에 드는 문단을 문서 순서로 볼 때 그 문단이 **`(N, L)` 의 첫 자리**다 |
| **(라)** | 같은 `N` 이 그 앞에서 **다른 수준** `L′ ≠ L` 에 이미 쓰였다 |
| **(마)** | `N` 이 `w:abstractNumId` 를 가진다 — 카운터 자리를 **형제와 공유**한다 |

(가)…(다) 는 제품이 `w:startOverride` 를 **쓰는** 자리다. (라) 가 그 가운데
**실례를 이미 쓴 뒤에 그 수준을 처음 쓰는** 자리를 가른다. (마) 가 그 가운데
**형제가 올려 둔 값을 버릴 수 있는** 자리를 가른다 — 혼자 쓰는 자리에서는
그 수준에 쓴 문단이 없으므로 버릴 값이 없다.

**사다리로 찍는다** — (가) → (가나다) → (가나다라) → (가나다라마). 비율만
적으면 분모가 조용히 줄어도 보이지 않는다 (F-47 의 눈).

## 이 도구는 **제품을 import 한다**

(나)의 "표 칸 안" 과 실효 `numPr`(스타일 사슬이 건 번호 · D-75)이 제품의
값이다. `--src` 로 받은 `03_src` 를 적재하고 **적재한 파일 경로를 출력
머리에 찍는다**. 작업 트리를 읽지 않는다.

**선언(`w:startOverride`)은 제품의 전사를 쓴다** — 원문 직독 대조는
`q74_tail4.py` §3 이 한다 (`numId 32`·`11` 18줄 전부 `같다`).

## §6.6 — 이 도구는 **출력 횟수를 세지 않는다**

세는 것은 **입력의 모양**(선언과 순서)이고 글자가 몇 번 나갔는가(0번 손실 ·
1번 · 2번 이상 중복)를 세지 않는다. 그러므로 이 수를 손실·중복의 근거로 쓸
수 없다.

사용법:

    python3 -I 05_external/tools/q74_shape.py --src /tmp/q74/base/03_src \
        --paths 05_external/results/Q64_paths.txt --prefix 00_test/

경로는 **목록 파일**에서 읽는다 — 코퍼스에 공백 든 파일명이 있다.
끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import os
import sys


def _purge():
    for name in sorted(sys.modules):
        if name == "word2md" or name.startswith("word2md."):
            del sys.modules[name]


def scan(src: str, docx: str):
    """문서 하나. `(사다리 수, 걸린 자리 목록, 적재한 파일)`."""
    _purge()
    sys.path.insert(0, src)
    try:
        from word2md import parse                          # noqa: PLC0415
        from word2md.dla import numbers, walk              # noqa: PLC0415
        where = numbers.__file__
        doc = parse.parse(docx)
        sites = walk.paragraphs(doc)
        defs = {one.num_id: one for one in doc.numbering_defs}
        ladder = {"a": 0, "abc": 0, "abcd": 0, "abcde": 0}
        hits = []
        seen_pair = set()     # (numId, ilvl)
        seen_num = {}         # numId -> 처음 쓴 ilvl
        for site in sites:
            got = numbers.effective(site.para)
            if got is None:
                continue
            num_id, ilvl, _source = got
            if num_id in ("", "0"):
                continue
            one = defs.get(num_id)
            if one is None:
                continue
            levels = {lvl.ilvl: lvl for lvl in one.levels}
            here = levels.get(ilvl)
            if here is None:
                continue
            has_over = here.start_override is not None
            if has_over:
                ladder["a"] += 1
            # (나) — 번호 셈에 드는 문단인가
            counted = bool(site.para.text.strip()) or site.in_table
            if not counted:
                continue
            first_pair = (num_id, ilvl) not in seen_pair
            other_level = num_id in seen_num and seen_num[num_id] != ilvl
            if has_over and first_pair:
                ladder["abc"] += 1
                if other_level:
                    ladder["abcd"] += 1
                    if one.abstract:
                        ladder["abcde"] += 1
                    hits.append({
                        "path": site.path,
                        "num_id": num_id,
                        "ilvl": ilvl,
                        "first_ilvl": seen_num[num_id],
                        "abstract": one.abstract,
                        "in_table": site.in_table,
                        "override": here.start_override,
                        "start": here.start,
                        "text": site.para.text.strip()[:40],
                    })
            seen_pair.add((num_id, ilvl))
            seen_num.setdefault(num_id, ilvl)
        return ladder, hits, where
    finally:
        if sys.path and sys.path[0] == src:
            sys.path.pop(0)
        _purge()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="03_src 사본 경로")
    ap.add_argument("--paths", required=True, help="문서 목록 파일")
    ap.add_argument("--prefix", default="00_test/", help="부분 분모 앞머리")
    ap.add_argument("--root", default=".", help="문서 경로의 기준")
    args = ap.parse_args(argv)

    with open(args.paths, encoding="utf-8") as handle:
        paths = [line.rstrip("\n") for line in handle if line.strip()]

    total = {"a": 0, "abc": 0, "abcd": 0, "abcde": 0}
    sub = {"a": 0, "abc": 0, "abcd": 0, "abcde": 0}
    docs = {"all": 0, "sub": 0, "broke": 0,
            "hit": 0, "hit_sub": 0}
    rows = []
    where = ""
    for rel in paths:
        full = os.path.join(args.root, rel)
        is_sub = rel.startswith(args.prefix)
        try:
            ladder, hits, where = scan(args.src, full)
        except Exception as exc:                            # noqa: BLE001
            docs["broke"] += 1
            rows.append((rel, None, None, "터졌다: %s" % exc))
            continue
        docs["all"] += 1
        if is_sub:
            docs["sub"] += 1
        for key in total:
            total[key] += ladder[key]
            if is_sub:
                sub[key] += ladder[key]
        if ladder["abcde"]:
            docs["hit"] += 1
            if is_sub:
                docs["hit_sub"] += 1
        if hits:
            rows.append((rel, ladder, hits, ""))

    out = []
    out.append("# Q-74 · 모양 S 의 코퍼스 분모")
    out.append("")
    out.append("세는 것은 **입력의 모양**이다 — 출력 횟수(0번·1번·2번 이상)를 "
               "세지 않는다.")
    out.append("")
    out.append("| 칸 | 값 |")
    out.append("|---|---|")
    out.append("| 목록 | `%s` (%d줄) |" % (args.paths, len(paths)))
    out.append("| 적재한 제품 | `%s` |" % where)
    out.append("| 견준 문서 | %d |" % docs["all"])
    out.append("| 터진 문서 | %d |" % docs["broke"])
    out.append("| 부분 분모 (`%s`) | %d |" % (args.prefix, docs["sub"]))
    out.append("")
    out.append("## 사다리 — 자리 수")
    out.append("")
    out.append("| 조건 | 전체 %d문서 | `%s` %d문서 |"
               % (docs["all"], args.prefix, docs["sub"]))
    out.append("|---|---:|---:|")
    names = [("a", "(가) `w:startOverride` 가 선언된 수준을 쓴 문단"),
             ("abc", "(가나다) + 셈에 들고 그 `(N,L)` 의 첫 자리"),
             ("abcd", "(가나다라) + `N` 을 다른 수준에서 이미 썼다"),
             ("abcde", "**(가나다라마) 모양 S** + 자리를 형제와 공유한다")]
    for key, title in names:
        out.append("| %s | %d | %d |" % (title, total[key], sub[key]))
    out.append("")
    out.append("| 칸 | 값 |")
    out.append("|---|---:|")
    out.append("| **모양 S 가 있는 문서** | %d / %d |"
               % (docs["hit"], docs["all"]))
    out.append("| └ `%s` 안 | %d / %d |"
               % (args.prefix, docs["hit_sub"], docs["sub"]))
    out.append("")
    out.append("## 자리마다 — (가나다라) 가 걸린 문단 전부")
    out.append("")
    out.append("| 문서 | 경로 | `numId` | `abstract` | `ilvl` | "
               "처음 쓴 `ilvl` | 표 칸 | `startOverride` | `start` | "
               "글자 (앞 40) |")
    out.append("|---|---|---|---|---:|---:|---|---|---|---|")
    for rel, ladder, hits, note in rows:
        if note:
            out.append("| `%s` | %s | | | | | | | | |" % (rel, note))
            continue
        for one in hits:
            out.append("| `%s` | `%s` | `%s` | `%s` | %d | %d | %s | `%s` | "
                       "`%s` | `%s` |" % (
                           rel, one["path"], one["num_id"],
                           one["abstract"] or "(없다)", one["ilvl"],
                           one["first_ilvl"],
                           "**예**" if one["in_table"] else "아니다",
                           one["override"], one["start"], one["text"]))
    out.append("")
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
