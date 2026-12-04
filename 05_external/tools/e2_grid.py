# -*- coding: utf-8 -*-
"""E-2 · 전 조합 실행. **측정 전용이다.**

38 구성(M0 × C1…C6 × A/B/C × off/on + C0 × off/on)을 돌려 평가 넷을
낸다. 구성 정의와 스택은 `edfs.py` 가 가지고 **이 도구는 평가만** 한다.

## 평가 (계획 §3)

| 기준 | 대상 | base |
|---|---|---|
| E1 골든 | 골든 4문서 | **정답지(`.golden.md`)의 제목 수준** |
| E2 정답 표본 | 사람이 판정한 표본 | **아직 없다** — E-3 에서 만든다 |
| E3 선언 재현 | H-1 "일관" 외부 문서 | 그 문서의 **선언 트리** |
| E4 걸린 몫 | 외부 전체 | **현행**(C0) |
| E5 진단 | 전체 | — |

W·M·N 은 `h2_recur._delta` 를 **그대로 쓴다.** 지표를 다시 정의하면
기존 측정과 비교가 끊긴다. 단위는 **제목이 아닌 블록**이고 가중치는
**글자 수**다.

    W 오귀속   조상에 **base 쪽 제목**이 더 붙었다
    M 절단     base 에 있던 조상이 사라졌다
    N 잡음     base 에서 제목이 **아니던** 것이 조상이 됐다

**셋을 하나로 합치지 않는다.** 구성끼리의 우열은 파레토 지배로만 말한다
(계획 §1.4).

## E1 의 base — 정답지의 **제목 절 경로**

골든 `.md` 에서 `#` 개수로 트리를 만들고 각 제목의 **조상 제목 글자**를
얻는다. 구성이 만든 제목의 경로와 그것을 견준다.

**계획과 다른 점을 적는다.** 계획 §3 은 E1 을 "W·M·N, 절 경로 정확도"
로 적었는데 W·M·N 은 **비제목 블록의 글자 수 가중**이고, 그러려면
정답지의 비제목 블록을 IR₀ 블록과 짝지어야 한다. 출력은 글자 **사이에**
끼워 넣는 것이 많아(`<br>` · `**` · `[^N]` · `![](…)`) 그 짝짓기가
거짓 양성을 낸다 — F-33 측정에서 네 번 겪었다. 그래서 **제목만 글자로
짝짓고 경로 일치를 제목 수로 센다.** 제목은 짧고 문서 안에서 거의
고유하다. 글자 가중이 아니므로 E3·E4 의 W·M·N 과 **같은 자로 읽지
않는다.**

    python3 -I 05_external/tools/e2_grid.py [--table …] [--only C3]
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

import edfs                                                 # noqa: E402
import h2_recur as H2                                       # noqa: E402

TABLE = os.path.join(ROOT, "05_external", "results", "E0_blocks.tsv.gz")
GOLDEN_DIR = os.path.join(ROOT, "00_test")
GOLDEN = ("L1_naive_spec", "L1_spec02", "L2_complex_spec", "L2_math_spec")
_SPACE = re.compile(r"\s+")
_HEAD = re.compile(r"^(#{1,6})\s+(.*)$")
_NUM = re.compile(r"^\s*([0-9]+[.)]|[가-힣][.)]|[A-Za-z][.)]|[-*+])\s+")


def flat(text):
    return _SPACE.sub(" ", (text or "").replace(" ", " ")).strip()


def bare(text):
    """제목 글자에서 번호와 강조 표시를 뗀다."""
    text = _NUM.sub("", (text or "").strip())
    return flat(text.replace("**", "").replace("`", "").replace("*", ""))


def golden_paths(name):
    """정답지의 `{제목 글자: 조상 제목 글자들}`."""
    path = os.path.join(GOLDEN_DIR, name + ".golden.md")
    out = {}
    try:
        body = open(path, encoding="utf-8").read()
    except OSError:
        return out
    stack = []
    for line in body.split("\n"):
        got = _HEAD.match(line.strip())
        if not got:
            continue
        level = len(got.group(1))
        text = bare(got.group(2))
        while stack and stack[-1][0] >= level:
            stack.pop()
        out.setdefault(text, tuple(one for _, one in stack))
        stack.append((level, text))
    return out


def golden_score(blocks, heads, chain, name):
    """정답지의 제목 경로와 맞는 제목 수. **제목만 글자로 짝짓는다.**"""
    out = collections.Counter()
    want = golden_paths(name)
    if not want:
        return out
    text_of = {one.path: bare(one.preview) for one in blocks}
    for one in blocks:
        if one.path not in heads:
            continue
        here = text_of.get(one.path, "")
        if here not in want:
            out["정답지에 없음"] += 1
            continue
        out["전체"] += 1
        mine = tuple(text_of.get(p, "") for p in chain.get(one.path, ()))
        if mine == want[here]:
            out["맞음"] += 1
    return out


def run_one(blocks, band, ladder, rule, degenerate, heads):
    """구성 하나. `(부모, 사슬, 결정 단계 집계)`."""
    parent_of, why = edfs.parents(blocks, ladder, rule, band, heads)
    if degenerate == "on":
        parent_of = fold_degenerate(blocks, parent_of, heads)
    return parent_of, edfs.chains(blocks, parent_of, heads), why


def depths(parent_of, heads):
    """`{제목 경로: 깊이}`. 뿌리의 자식이 1 이다.

    **재귀로 쓰면 안 된다.** F2 `B`("아래로 본다")는 스택을 닫지 않으므로
    제목이 쌓이는 만큼 깊이가 깊어진다 — 제목 1,256개인 문서에서 파이썬
    재귀 한도를 넘겼다(실측). 깊은 트리는 그 구성의 **성질**이지 결함이
    아니므로 한도를 올리는 대신 반복문으로 센다.
    """
    memo = {edfs.ROOT_NAME: 0}
    for start in heads:
        if start in memo:
            continue
        chain = []
        cursor = start
        while cursor not in memo:
            chain.append(cursor)
            memo[cursor] = 0            # 고리를 끊는다
            cursor = parent_of.get(cursor, edfs.ROOT_NAME)
        base = memo[cursor]
        for step, path in enumerate(reversed(chain), 1):
            memo[path] = base + step
    return {one: memo[one] for one in heads}


def runs_of(blocks, parent_of, heads):
    """퇴화 절 묶음 — `h3_runs.runs_of` 와 **같은 규칙**이다.

        ① **본문만** 본다. 표 칸·글상자는 묶지 않는다
        ② 제목이고 **깊이가 같으면** 묶음에 더한다 (부모가 아니라 깊이다)
        ③ **글자가 없는** 비제목 블록은 묶음을 끊지 않는다 (`artifact`)
        ④ 길이 **2 이상**만 묶음이다

    그 측정이 H-3 의 기준값(묶음 441 · 묶인 제목 1,302 · 59,036자)을
    냈으므로 정의를 달리 쓰면 대조가 끊긴다. 처음에는 ①~③ 을 어겨
    W·M 이 열 배로 나왔다.

    **③ 은 근사다.** `h3_runs` 는 제품의 `tag == "artifact"` 를 보는데
    E-0 표에는 그 열이 없어 **글자 수 0** 으로 대신한다. 그림만 든 문단은
    글자가 0 이면서 내용이라 이쪽이 조금 더 묶는다 — 실측 묶음 463 대
    441(+5%) · 묶인 제목 1,434 대 1,302(+10%) · 묶인 글자 62,916 대
    59,036(+7%)이다. 그 차이를 보고에 적는다.
    """
    deep = depths(parent_of, heads)
    out, run = [], []
    for one in blocks:
        if one.place != "본문":
            continue                                        # ①
        if one.path in heads:                               # ②
            if run and deep.get(run[0]) == deep.get(one.path):
                run.append(one.path)
            else:
                if len(run) >= 2:
                    out.append(run)
                run = [one.path]
            continue
        if not one.chars:
            continue                                        # ③
        if len(run) >= 2:
            out.append(run)
        run = []
    if len(run) >= 2:                                       # ④
        out.append(run)
    return out


def fold_degenerate(blocks, parent_of, heads):
    """F3 on — 묶음을 **여러 줄 제목 하나**로 본다.

    머리 아닌 제목은 머리와 같은 자리로 가고, 그것을 조상으로 쓰던
    블록은 **머리**를 가리킨다. 그래서 묶음 전체가 한 제목이 된다.
    """
    out = dict(parent_of)
    fold = {}
    for group in runs_of(blocks, parent_of, heads):
        for path in group[1:]:
            fold[path] = group[0]
    for path, into in fold.items():
        out[path] = out.get(into, edfs.ROOT_NAME)
    for path, above in list(out.items()):
        if above in fold:
            out[path] = fold[above]
    return out


def print_trees(table, combos, wanted):
    """구성별 트리를 들여쓰기로. 계획 §4 E-2 가 요구하는 전문이다."""
    want = {one.strip() for one in wanted if one.strip()}
    print("# E-2 · 구성별 트리")
    print()
    for ident, (blocks, fname) in sorted(table.items(),
                                        key=lambda kv: kv[1][1]):
        stem = fname[:-5] if fname.endswith(".docx") else fname
        if fname not in want and stem not in want:
            continue
        band = blocks[0].band if blocks else ""
        heads0 = {one.path for one in blocks if one.head0}
        text_of = {one.path: bare(one.preview) for one in blocks}
        print("## %s  (제목 %d개 · H-1 분류 %s)"
              % (fname, len(heads0), band or "(없음)"))
        print()
        for name, rule, deg in combos:
            parent_of, _chain, _why = run_one(blocks, band,
                                              edfs.LADDERS[name], rule,
                                              deg, heads0)
            deep = depths(parent_of, heads0)
            print("### %s / %s / %s" % (name, rule, deg))
            print()
            for one in blocks:
                if one.path not in heads0:
                    continue
                level = deep.get(one.path, 1)
                print("%s%s  [%s]"
                      % ("  " * (level - 1),
                         text_of.get(one.path, "")[:56] or "(빈 제목)",
                         one.path))
            print()
    return 0


def shape(parent_of, heads):
    """트리 모양 — `(최대 깊이, 빈 절 수, 형제 수 분포)`.

    **빈 절**은 자식도 내용 블록도 없는 제목이다. 여기서는 부모 사전만
    보므로 "자식이 없는 제목" 으로 센다 — 내용 블록의 부모도 적혀 있어
    (`edfs.parents` 가 전부 담는다) 구별된다.
    """
    kids = collections.Counter()
    for path, above in parent_of.items():
        kids[above] += 1
    deep = depths(parent_of, heads)
    empty = sum(1 for one in heads if kids[one] == 0)
    return (max(deep.values()) if deep else 0, empty,
            collections.Counter(kids[one] for one in heads))


def disagree(blocks, ladder, rule, band, heads, cases, undecided):
    """E5 — 단계 불일치와 미정의 근거 조합. 예시도 모은다."""
    out = collections.Counter()
    flow = []
    boxes = collections.defaultdict(list)
    for one in blocks:
        here = edfs.container(one.path)
        in_flow = bool(edfs._FLOW.match(here))
        stack = flow if in_flow else boxes[here]
        if one.path not in heads:
            continue
        while stack:
            got, chosen, seen = edfs.rel_full(one, stack[-1], ladder, band)
            if got == edfs.UNDECIDED:
                out["미정"] += 1
                # C1 — 미정 쌍 가운데 **둘 다 크기 미상**인 것
                blind = (one.size is None, stack[-1].size is None)
                if all(blind):
                    out["미정 · 미상 × 미상"] += 1
                elif any(blind):
                    out["미정 · 미상 × 명시"] += 1
                else:
                    out["미정 · 둘 다 명시"] += 1
                combo = " · ".join(
                    edfs.why_none(n, one, stack[-1], band)
                    for n, v in seen if v is None)
                undecided[combo] += 1
                if len(cases["미정"]) < 5:
                    cases["미정"].append((one.preview[:40],
                                          stack[-1].preview[:40], combo))
            else:
                later = [(n, v) for n, v in seen
                         if v is not None and n != chosen]
                if any(v != got for _, v in later):
                    out["단계 불일치"] += 1
                    if len(cases["단계 불일치"]) < 5:
                        cases["단계 불일치"].append(
                            (one.preview[:40], stack[-1].preview[:40],
                             "%s=%s vs %s" % (chosen.replace("step_", ""),
                                              got,
                                              " ".join("%s=%s"
                                                       % (n.replace("step_",
                                                                    ""), v)
                                                       for n, v in later))))
            close, stop = _resolve_proxy(got, rule)
            if close:
                stack.pop()
            if stop:
                break
        # **스택 불일치** — 자기 조상이 될 원소와의 관계가 "아래" 가
        # 아니면, 만들어진 트리가 `rel` 과 모순이다 (계획 §3 E5)
        for other in stack:
            got, _ = edfs.rel(one, other, ladder, band)
            if got != edfs.BELOW:
                out["스택 불일치"] += 1
                break
        stack.append(one)
    return out


def _resolve_proxy(got, rule):
    """`edfs._resolve` 를 그대로 쓴다 — 두 번 정의하지 않는다."""
    return edfs._resolve(got, rule)


def evaluate(chain_mine, chain_base, heads_mine, heads_base, sizes, order):
    """W·M·N — `h2_recur._delta` 를 그대로 쓴다."""
    return H2._delta(order, sizes, chain_mine, chain_base,
                     heads_mine, heads_base)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="e2_grid")
    ap.add_argument("--table", default=TABLE)
    ap.add_argument("--only", default="", help="구성 하나만 (예: C3)")
    ap.add_argument("--examples", type=int, default=5)
    ap.add_argument("--trees", default="",
                    help="구성별 트리를 낼 문서 (파일 이름, 쉼표로 여럿)")
    args = ap.parse_args(argv)

    table = edfs.read_table(args.table)
    want = [one for one in edfs.CONFIGS
            if not args.only or one == args.only]
    combos = []
    for name in want:
        rules = ("A",) if name == "C0" else edfs.UNDECIDED_RULES
        for rule in rules:
            for deg in edfs.DEGENERATE:
                combos.append((name, rule, deg))

    if args.trees:
        return print_trees(table, combos, args.trees.split(","))

    print("# E-2 · 전 조합 실행")
    print()
    print("문서 %d개 · 구성 %d개" % (len(table), len(combos)))
    print()

    # 바깥 루프를 **문서**로 둔다. 구성마다 base(C0)를 다시 계산하면
    # 38 배 헛일이다
    acc = {one: collections.defaultdict(collections.Counter)
           for one in combos}
    whys = {one: collections.Counter() for one in combos}
    gold = {one: collections.Counter() for one in combos}
    runs = collections.Counter()
    shapes = {one: collections.Counter() for one in combos}
    fights = {one: collections.Counter() for one in combos}
    combos_of = {one: collections.Counter() for one in combos}
    cases = {one: collections.defaultdict(list) for one in combos}
    for ident, (blocks, fname) in sorted(table.items()):
        band = blocks[0].band if blocks else ""
        heads0 = {one.path for one in blocks if one.head0}
        sizes = {one.path: one.chars for one in blocks}
        order = [one.path for one in blocks]
        stem = fname[:-5] if fname.endswith(".docx") else fname
        where = ("골든" if stem in GOLDEN
                 else "우리" if "/00_test" in fname or stem[:2].isdigit()
                 or stem.startswith("이력서") else "외부")
        base_parent, _ = edfs.parents(blocks, edfs.LADDERS["C0"], "A",
                                      band, heads0)
        base_chain = edfs.chains(blocks, base_parent, heads0)
        decl = {one.path for one in blocks if one.decl is not None}
        decl_chain = None
        if band == "일관" and where == "외부" and decl:
            dparent, _ = edfs.parents(blocks, (edfs.step_declared,), "B",
                                      band, decl)
            decl_chain = edfs.chains(blocks, dparent, decl)
        for combo in combos:
            name, rule, deg = combo
            parent_of, chain, got = run_one(blocks, band,
                                            edfs.LADDERS[name], rule,
                                            deg, heads0)
            whys[combo].update(got)
            fights[combo].update(disagree(blocks, edfs.LADDERS[name], rule,
                                          band, heads0, cases[combo],
                                          combos_of[combo]))
            tall, empty, kids = shape(parent_of, heads0)
            shapes[combo]["최대 깊이 합"] += tall
            shapes[combo]["깊이 7 이상 문서"] += 1 if tall >= 7 else 0
            shapes[combo]["빈 절"] += empty
            shapes[combo]["제목"] += len(heads0)
            shapes[combo]["자식 합"] += sum(k * v for k, v in kids.items())
            if deg == "on":
                # **그 구성의** 접기 전 트리로 센다. C0 트리로 세면 모든
                # 구성이 같은 수를 내 진단이 뜻을 잃는다
                raw, _ = edfs.parents(blocks, edfs.LADDERS[name], rule,
                                      band, heads0)
                found = runs_of(blocks, raw, heads0)
                runs[combo + ("묶음",)] += len(found)
                runs[combo + ("제목",)] += sum(len(g) for g in found)
                runs[combo + ("글자",)] += sum(
                    sizes.get(p, 0) for g in found for p in g)
            if where == "외부":
                acc[combo]["E4"].update(
                    evaluate(chain, base_chain, heads0, heads0, sizes,
                             order))
                if decl_chain is not None:
                    acc[combo]["E3"].update(
                        evaluate(chain, decl_chain, heads0, decl, sizes,
                                 order))
            else:
                gold[combo].update(golden_score(blocks, heads0, chain,
                                                stem))
    rows = [(one[0], one[1], one[2], acc[one], whys[one], gold[one])
            for one in combos]
    diag = collections.defaultdict(collections.Counter)
    for combo in combos:
        diag[combo[0]].update(whys[combo])

    print("## 구성별 요약 — W·M·N (글자 수)")
    print()
    print("%-4s %-2s %-4s  %8s  %8s %8s %8s  %8s %8s %8s  %10s"
          % ("구성", "F2", "F3", "미정비율",
             "E4 W", "E4 M", "E4 N", "E3 W", "E3 M", "E3 N",
             "E1 경로맞음"))
    for name, rule, deg, acc, why, gold in rows:
        total = sum(why.values()) or 1
        share = 100.0 * why[edfs.UNDECIDED] / total
        print("%-4s %-2s %-4s  %7.1f%%  %8d %8d %8d  %8d %8d %8d  %5d/%-5d"
              % (name, rule, deg, share,
                 acc["E4"]["W"], acc["E4"]["M"], acc["E4"]["N"],
                 acc["E3"]["W"], acc["E3"]["M"], acc["E3"]["N"],
                 gold["맞음"], gold["전체"]))
    print()

    print("## E5 — 퇴화 절 묶음 (F3 on · H-3 기준값과 대조)")
    print()
    print("   H-3 기준값   묶음 441 · 묶인 제목 1,302 · 묶인 글자 59,036")
    for combo in combos:
        if combo[2] != "on":
            continue
        print("   %-4s %-2s      묶음 %d · 묶인 제목 %d · 묶인 글자 %d"
              % (combo[0], combo[1], runs[combo + ("묶음",)],
                 runs[combo + ("제목",)], runs[combo + ("글자",)]))
    print()
    print("## E5 — 트리 모양")
    print()
    print("%-4s %-2s %-4s %10s %12s %8s %10s"
          % ("구성", "F2", "F3", "깊이 합", "깊이7+ 문서", "빈 절",
             "평균 형제"))
    for combo in combos:
        got = shapes[combo]
        heads = got["제목"] or 1
        print("%-4s %-2s %-4s %10d %12d %8d %10.2f"
              % (combo[0], combo[1], combo[2], got["최대 깊이 합"],
                 got["깊이 7 이상 문서"], got["빈 절"],
                 1.0 * got["자식 합"] / heads))
    print()
    print("## E5 — 단계 불일치와 미정 쌍")
    print()
    print("%-4s %-2s %-4s %10s %12s %12s   %12s %12s %12s"
          % ("구성", "F2", "F3", "미정 쌍", "단계 불일치", "스택 불일치",
             "미상×미상", "미상×명시", "둘 다 명시"))
    for combo in combos:
        got = fights[combo]
        print("%-4s %-2s %-4s %10d %12d %12d   %12d %12d %12d"
              % (combo[0], combo[1], combo[2], got["미정"],
                 got["단계 불일치"], got["스택 불일치"],
                 got["미정 · 미상 × 미상"], got["미정 · 미상 × 명시"],
                 got["미정 · 둘 다 명시"]))
    print()
    print("## E5 — 미정의 근거 조합 (상위 8 · C3/A/off 기준)")
    print()
    pick = ("C3", "A", "off")
    if pick in combos_of:
        for combo, count in combos_of[pick].most_common(8):
            print("   %-70s %d" % (combo, count))
    print()
    print("## E5 — 예시 (C3/A/off)")
    print()
    for kind in ("미정", "단계 불일치"):
        got = cases.get(pick, {}).get(kind, [])
        print("### %s — %d개" % (kind, len(got)))
        for row in got:
            print("   %r  ↔  %r" % (row[0], row[1]))
            print("      %s" % row[2])
        print()
    print("## E5 — 결정 단계의 분포 (구성별, F2·F3 합계)")
    print()
    steps = ("step_current", "step_declared", "step_declared_trusted",
             "step_number", "step_format", edfs.UNDECIDED)
    print("%-4s %s" % ("구성", " ".join("%22s" % one for one in steps)))
    for name in want:
        got = diag[name]
        print("%-4s %s" % (name, " ".join("%22d" % got[one]
                                          for one in steps)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
