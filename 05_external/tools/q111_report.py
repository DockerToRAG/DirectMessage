# -*- coding: utf-8 -*-
"""Q-111 — 원자료(`q111_pages.py` · `q111_fonts.py` 의 jsonl)에서 표를 낸다.

    python3 -B q111_report.py <q111_docs.jsonl> <q111_fonts.jsonl>

제품을 import 하지 않는다 — 원자료만 읽는다. 출력은 결정적이다(정렬).

## 집합 (글자로 정의한다)

    캐시 있음   P₀ 에 **캐시 머리 경계**가 하나 이상 (`Verdict.cached > 0`) —
                제품이 `cached`·`cached_low` 로 내고 `B₁ = B₀` 인 문서
    캐시 없음   `Verdict.cached == 0` — 제품이 `estimated` 로 내고 추정기가
                경계를 더하는 문서. 둘로 가른다:
                  C0  원문에 `lastRenderedPageBreak` 가 하나도 없다
                  C1  있지만 전부 블록 중간이거나 선언 경계와 겹친다
    P₀ 쪽 수    `P₀` 의 마지막 쪽 번호 (선언 경계 + 캐시 경계 + 1, 홀짝 민 것 포함)
    신선        app.xml `<Characters>` 가 우리 글자 셈(공백 아닌 본문 글자)과
                `|차| ≤ tol × max(둘)` — tol = 5% (주) · 2% (곁)
    신호        신선한 `<Pages>` 와 머리말·꼬리말 `NUMPAGES` 결과값의 **집합**.
                값이 하나면 그 값, 둘 이상이면 **신호끼리 어긋남**

    V   캐시 있음 ∧ 신선한 `<Pages>` ∧ P₀ 쪽 수 = `<Pages>`
    N   캐시 없음 ∧ 쪽 기하 있음(`pgSz`) ∧ 신호 있음 — 오차는 신호가 하나인 것만
    P   캐시 있음 ∧ 신호 있음

## 오차

`추정 쪽 수 − 신호` (부호 있음) · 절대값 · 비율(÷ 신호). 칸 나눔(0 · ±1 ·
±2–5 · ±6 이상)은 **보여 주는 칸**이고 판정이 아니다. 합을 많이 차지하는 문서
셋을 함께 찍는다 — 한 문서가 합을 지배하는지 읽는 사람이 본다.
"""

import collections
import io
import json
import statistics
import sys

TOLS = (0.05, 0.02)


def load(path):
    with io.open(path, encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle]
    return rows[0], rows[1:]


def short(rec):
    name = rec["name"]
    return name[:12] if len(name) > 30 else name


def fresh(rec, tol):
    ours = rec["chars"]
    theirs = rec["app"]["Characters"]
    return bool(ours and theirs and abs(ours - theirs) <= tol * max(ours,
                                                                     theirs))


def signal(rec, tol):
    """`(값 또는 None, 상태)`. 상태 — none · one · conflict."""
    vals = set()
    if rec["app"]["Pages"] and fresh(rec, tol):
        vals.add(rec["app"]["Pages"])
    for _, value in rec["numpages"]:
        vals.add(value)
    if not vals:
        return None, "none"
    if len(vals) > 1:
        return None, "conflict"
    return next(iter(vals)), "one"


def klass(rec):
    if rec["base"]["cached"] > 0:
        return "C2"
    return "C1" if rec["marks"] > 0 else "C0"


def bins(errs):
    out = collections.OrderedDict(
        (("0", 0), ("±1", 0), ("±2–5", 0), ("±6 이상", 0)))
    for err in errs:
        size = abs(err)
        key = ("0" if size == 0 else "±1" if size == 1
               else "±2–5" if size <= 5 else "±6 이상")
        out[key] += 1
    return out


def err_block(title, pairs):
    """pairs = [(rec, 추정, 신호)]."""
    errs = [est - sig for _, est, sig in pairs]
    lines = ["  %s — %d문서" % (title, len(pairs))]
    if not pairs:
        return lines
    over = sum(1 for e in errs if e > 0)
    under = sum(1 for e in errs if e < 0)
    lines.append("    부호 있는 합 %+d · 절대 합 %d · 많게 %d · 적게 %d · 같음 %d"
                 % (sum(errs), sum(abs(e) for e in errs), over, under,
                    len(errs) - over - under))
    lines.append("    분포 " + " · ".join("%s %d" % kv
                                         for kv in bins(errs).items()))
    ratios = sorted((est - sig) / float(sig) for _, est, sig in pairs)
    lines.append("    비율(오차÷신호) 중위 %+.3f · 최소 %+.3f · 최대 %+.3f"
                 % (statistics.median(ratios), ratios[0], ratios[-1]))
    total = sum(abs(e) for e in errs)
    if total:
        top = sorted(pairs, key=lambda p: (-abs(p[1] - p[2]),
                                           p[0]["name"]))[:3]
        lines.append("    절대 합을 많이 차지하는 문서: " + " · ".join(
            "%s %+d (%.0f%%)" % (short(r), est - sig,
                                 100.0 * abs(est - sig) / total)
            for r, est, sig in top))
    return lines


def compare_block(title, pairs, after):
    """after[이름] = 바뀐 추정 쪽 수. 좋아짐·나빠짐·같음."""
    better = worse = same = 0
    moved = []
    for rec, est, sig in pairs:
        new = after[rec["name"]]
        if abs(new - sig) < abs(est - sig):
            better += 1
            moved.append("%s %d→%d(신호 %d)" % (short(rec), est, new, sig))
        elif abs(new - sig) > abs(est - sig):
            worse += 1
            moved.append("%s %d→%d(신호 %d)" % (short(rec), est, new, sig))
        else:
            same += 1
            if new != est:
                moved.append("%s %d→%d(신호 %d · 같은 거리)"
                             % (short(rec), est, new, sig))
    lines = ["  %s — 좋아짐 %d · 나빠짐 %d · 같음 %d"
             % (title, better, worse, same)]
    news = [(rec, after[rec["name"]], sig) for rec, _, sig in pairs]
    errs = [n - s for _, n, s in news]
    if pairs:
        lines.append("    부호 있는 합 %+d · 절대 합 %d · 분포 %s"
                     % (sum(errs), sum(abs(e) for e in errs),
                        " · ".join("%s %d" % kv
                                   for kv in bins(errs).items())))
    for item in sorted(moved):
        lines.append("    " + item)
    return lines


def main():
    head, rows = load(sys.argv[1])
    fhead, frows = load(sys.argv[2])
    bad = [r for r in rows if "error" in r]
    rows = sorted((r for r in rows if "error" not in r),
                  key=lambda r: r["path"])
    out = []
    say = out.append
    say("# Q-111 측정 — 묶음 해시 %s (원자료 jsonl 머리)" % head["tree"])
    say("")
    say("## M0 — 분모와 집합")
    say("  목록 %d · 읽힘 %d · 못 읽음 %d (%s)"
        % (head["list"], len(rows), len(bad),
           ", ".join(r["name"] for r in bad)))
    say("  도구 자체 점검: 절 배정 재구현 = 제품 %d/%d · 쪽마다-H 재구현(상수 H) "
        "= 제품 %d/%d"
        % (sum(r["selfcheck"] for r in rows), len(rows),
           sum(r["selfcheck_pp"] for r in rows), len(rows)))
    cls = collections.Counter(klass(r) for r in rows)
    say("  캐시 있음(C2) %d · 캐시 없음 %d (C0 %d · C1 %d) · 쪽 기하 없음 %d"
        " (전부 %s)"
        % (cls["C2"], cls["C0"] + cls["C1"], cls["C0"], cls["C1"],
           sum(1 for r in rows if not r["base"]["usable"]),
           ",".join(sorted({klass(r) for r in rows
                            if not r["base"]["usable"]}))))
    say("  `<Pages>` 있음 %d · `<Characters>` > 0 %d · 신선 ±5%% %d · ±2%% %d"
        " · NUMPAGES(숫자) 있음 %d"
        % (sum(1 for r in rows if r["app"]["Pages"]),
           sum(1 for r in rows if r["app"]["Characters"]),
           sum(fresh(r, .05) for r in rows), sum(fresh(r, .02) for r in rows),
           sum(1 for r in rows if r["numpages"])))
    say("  (글상자를 뺀 셈으로 관문을 걸면 ±5%% %d · ±2%% %d)"
        % (sum(1 for r in rows if r["app"]["Characters"] and r["chars_notb"]
               and abs(r["chars_notb"] - r["app"]["Characters"])
               <= .05 * max(r["chars_notb"], r["app"]["Characters"])),
           sum(1 for r in rows if r["app"]["Characters"] and r["chars_notb"]
               and abs(r["chars_notb"] - r["app"]["Characters"])
               <= .02 * max(r["chars_notb"], r["app"]["Characters"]))))
    for tol in TOLS:
        est = [r for r in rows if klass(r) != "C2"]
        n_all = [r for r in est if r["base"]["usable"]
                 and signal(r, tol)[1] != "none"]
        n_one = [r for r in n_all if signal(r, tol)[1] == "one"]
        n_conf = [r for r in n_all if signal(r, tol)[1] == "conflict"]
        v = [r for r in rows if klass(r) == "C2" and r["app"]["Pages"]
             and fresh(r, tol) and r["p0_pages"] == r["app"]["Pages"]]
        p = [r for r in rows if klass(r) == "C2"
             and signal(r, tol)[1] != "none"]
        say("  tol %d%% — N %d (C0 %d · C1 %d · 신호 어긋남 %d: %s) · 오차를 "
            "재는 N %d · 그중 신호 ≥ 2 %d · V %d · P %d"
            % (round(tol * 100), len(n_all),
               sum(klass(r) == "C0" for r in n_all),
               sum(klass(r) == "C1" for r in n_all), len(n_conf),
               ",".join(short(r) for r in n_conf), len(n_one),
               sum(1 for r in n_one if signal(r, tol)[0] >= 2), len(v),
               len(p)))
    v_open = [r for r in rows if klass(r) == "C2" and r["app"]["Pages"]
              and r["p0_pages"] == r["app"]["Pages"]]
    say("  (관문 없이) V %d · 캐시 있음 ∧ `<Pages>` %d"
        % (len(v_open), sum(1 for r in rows if klass(r) == "C2"
                            and r["app"]["Pages"])))
    nopg = [r for r in rows if not r["base"]["usable"]]
    say("  쪽 기하 없어 N 에서 뺀 것 가운데 신호가 있는 문서 %d"
        % sum(1 for r in nopg if signal(r, .05)[1] != "none"))

    tol = .05
    n_pairs = []
    for r in rows:
        if klass(r) == "C2" or not r["base"]["usable"]:
            continue
        sig, state = signal(r, tol)
        if state == "one":
            n_pairs.append((r, r["base"]["pages"], sig))
    say("")
    say("### M0 — N 의 오차 (지금 제품 · tol 5%)")
    out.extend(err_block("N 전부", n_pairs))
    out.extend(err_block("N 의 C0 (캐시가 하나도 없다)",
                         [p for p in n_pairs if klass(p[0]) == "C0"]))
    out.extend(err_block("N 의 C1 (블록 중간·선언과 겹친 캐시만 있다)",
                         [p for p in n_pairs if klass(p[0]) == "C1"]))
    out.extend(err_block("N 가운데 신호 ≥ 2",
                         [p for p in n_pairs if p[2] >= 2]))
    say("  C1 — P₀ 쪽 수가 신호와 같은데 추정이 더한 문서 %d / %d · P₀ 쪽 수 "
        "오차 절대 합 %d (추정은 %d)"
        % (sum(1 for r, e, s in n_pairs if klass(r) == "C1"
               and r["p0_pages"] == s and e > s),
           sum(1 for r, _, _ in n_pairs if klass(r) == "C1"),
           sum(abs(r["p0_pages"] - s) for r, _, s in n_pairs
               if klass(r) == "C1"),
           sum(abs(e - s) for r, e, s in n_pairs if klass(r) == "C1")))
    within = {r["name"]: sum(c["within"] for c in r["cap"])
              for r, _, _ in n_pairs}
    say("  블록 안 넘김(한 블록이 H 를 넘은 횟수)이 쪽 수에 들어가지 않는다 — "
        "N 에서 그런 문서 %d · 넘김 합 %d"
        % (sum(1 for k in within.values() if k), sum(within.values())))
    out.extend(err_block("(참고) N 에서 추정 + 블록 안 넘김",
                         [(r, e + within[r["name"]], s)
                          for r, e, s in n_pairs]))
    out.extend(err_block("(참고) N 의 C0 에서 추정 + 블록 안 넘김",
                         [(r, e + within[r["name"]], s)
                          for r, e, s in n_pairs if klass(r) == "C0"]))
    v5 = [r for r in rows if klass(r) == "C2" and r["app"]["Pages"]
          and fresh(r, tol) and r["p0_pages"] == r["app"]["Pages"]]
    say("  V(5%%) CE < τ %d / %d · CE 중위 %.4f · τ 중위 %.4f"
        % (sum(1 for r in v5 if r["base"]["ce"] < r["base"]["tau"]), len(v5),
           statistics.median(r["base"]["ce"] for r in v5),
           statistics.median(r["base"]["tau"] for r in v5)))
    say("  V(관문 없음) CE < τ %d / %d · CE 중위 %.4f"
        % (sum(1 for r in v_open if r["base"]["ce"] < r["base"]["tau"]),
           len(v_open), statistics.median(r["base"]["ce"] for r in v_open)))

    # ── M1 ──
    say("")
    say("## M1 — 머리말·꼬리말 높이를 H 에 넣으면")
    for key, label in (("max", "㉮ 활성 종류 가운데 최대"),
                       ("default", "㉯ 기본 것"),
                       ("max_all", "㉮′ 참조된 종류 전부 가운데 최대"),
                       ("max_notb", "(곁) ㉮ 에서 글상자 블록을 뺀 높이")):
        pushed = [r for r in rows if r["m1"][key]["push_top"] > 0
                  or r["m1"][key]["push_bottom"] > 0]
        say("  %s — 본문 영역이 밀리는 문서 %d (C2 %d · C0 %d · C1 %d) · H 가 "
            "5%% 이상 준 문서 %d · 10%% 이상 %d · 가장 큰 것 %s %.1f%%"
            % (label, len(pushed), sum(klass(r) == "C2" for r in pushed),
               sum(klass(r) == "C0" for r in pushed),
               sum(klass(r) == "C1" for r in pushed),
               sum(1 for r in pushed if r["m1"][key]["h_ratio"] <= .95),
               sum(1 for r in pushed if r["m1"][key]["h_ratio"] <= .90),
               short(min(pushed, key=lambda r: (r["m1"][key]["h_ratio"],
                                                r["name"]))),
               100 * (1 - min(r["m1"][key]["h_ratio"] for r in pushed))))
    dist_only = 0
    for r in rows:
        for i, sec in enumerate(r["sections"]):
            hh = max([v[0] for v in r["hf"][i]["header"].values()] or [0])
            fh = max([v[0] for v in r["hf"][i]["footer"].values()] or [0])
            if (hh == 0 and sec["header"] > sec["top"]) or \
                    (fh == 0 and sec["footer"] > sec["bottom"]):
                dist_only += 1
                break
    say("  (밀림이 머리말 내용 없이 거리만으로 생기는 문서 %d · 비활성 종류가 "
        "활성 최대보다 높은 문서 %d · 절이 앞 절 머리말을 물려받는 문서 %d)"
        % (dist_only, sum(1 for r in rows if r["inactive_taller"]),
           sum(1 for r in rows if r["hf_inherited"])))
    for key, label in (("max", "㉮"), ("default", "㉯"), ("perpage",
                                                          "㉰ 쪽마다 H"),
                       ("max_all", "㉮′ 참조된 종류 전부"),
                       ("max_notb", "(곁) ㉮ 글상자 뺌")):
        after = {r["name"]: r["m1"][key]["pages"] for r in rows}
        out.extend(compare_block("N %s" % label, n_pairs, after))
        touched = [r for r in rows if r["m1"][key]["changed"] > 0]
        say("    투영이 바뀐 문서 %d (C0 %d · C1 %d · C2 %d · 바이트 대조는 q111_render.txt) · 바뀐 블록 합 %d"
            " · 쪽 수가 바뀐 문서 %d — %s"
            % (len(touched), sum(klass(r) == "C0" for r in touched),
               sum(klass(r) == "C1" for r in touched),
               sum(klass(r) == "C2" for r in touched),
               sum(r["m1"][key]["changed"] for r in touched),
               sum(1 for r in rows
                   if r["m1"][key]["pages"] != r["base"]["pages"]),
               ", ".join("%s(%d블록 · 쪽 %d→%d)"
                         % (short(r), r["m1"][key]["changed"],
                            r["base"]["pages"], r["m1"][key]["pages"])
                         for r in touched)))
        if key in ("perpage",):
            continue
        for vset, vname in ((v5, "V(5%)"), (v_open, "V(관문 없음)")):
            flips = [r for r in vset
                     if (r["base"]["ce"] < r["base"]["tau"])
                     != (r["m1"][key]["ce"] < r["base"]["tau"])]
            say("    %s CE < τ %d → %d · 뒤집힘 %d · CE 중위 %.4f → %.4f"
                % (vname, sum(1 for r in vset
                              if r["base"]["ce"] < r["base"]["tau"]),
                   sum(1 for r in vset
                       if r["m1"][key]["ce"] < r["base"]["tau"]),
                   len(flips),
                   statistics.median(r["base"]["ce"] for r in vset),
                   statistics.median(r["m1"][key]["ce"] for r in vset)))

    # ── M2 ──
    say("")
    say("## M2 — 캐시 신호 (P = 캐시 있음 ∧ 신호 있음 · tol 5%)")
    groups = collections.OrderedDict(
        (("① 맞다", []), ("② 캐시가 모자란다", []), ("③ 캐시가 많다", []),
         ("④ 신호끼리 어긋난다", [])))
    for r in rows:
        if klass(r) != "C2":
            continue
        sig, state = signal(r, tol)
        if state == "none":
            continue
        if state == "conflict":
            groups["④ 신호끼리 어긋난다"].append((r, None))
        elif r["p0_pages"] == sig:
            groups["① 맞다"].append((r, sig))
        elif r["p0_pages"] < sig:
            groups["② 캐시가 모자란다"].append((r, sig))
        else:
            groups["③ 캐시가 많다"].append((r, sig))
    say("  " + " · ".join("%s %d" % (k, len(v)) for k, v in groups.items()))
    for tol2 in (.02,):
        cnt = collections.Counter()
        for r in rows:
            if klass(r) != "C2":
                continue
            sig, state = signal(r, tol2)
            if state == "none":
                continue
            cnt["④" if state == "conflict" else "①" if r["p0_pages"] == sig
                else "②" if r["p0_pages"] < sig else "③"] += 1
        say("  (tol 2%%) ① %d · ② %d · ③ %d · ④ %d"
            % (cnt["①"], cnt["②"], cnt["③"], cnt["④"]))
    say("  ④: " + " · ".join(
        "%s(Pages %s%s · NUMPAGES %s · P₀ %d)"
        % (short(r), r["app"]["Pages"], "" if fresh(r, tol) else " 낡음",
           sorted({v for _, v in r["numpages"]}), r["p0_pages"])
        for r, _ in groups["④ 신호끼리 어긋난다"]))
    say("  관문(±5%) 을 지난 `<Pages>` 의 쪽당 글자(`<Characters>` ÷ `<Pages>`)"
        " — ③·④ 에서 P₀ 와 갈린 문서: " + " · ".join(
            "%s %d자/쪽(P₀ 기준 %d자/쪽)"
            % (short(r), r["app"]["Characters"] // r["app"]["Pages"],
               r["app"]["Characters"] // r["p0_pages"])
            for r, _ in sorted(groups["③ 캐시가 많다"]
                               + groups["④ 신호끼리 어긋난다"],
                               key=lambda p: (-(p[0]["app"]["Characters"]
                                                // p[0]["app"]["Pages"]),
                                              p[0]["name"]))[:6]
            if fresh(r, tol)))
    say("  ③ (캐시가 많다 — 재지 않는다 · D-36): " + " · ".join(
        "%s(P₀ %d · 신호 %d)" % (short(r), r["p0_pages"], s)
        for r, s in groups["③ 캐시가 많다"]))
    say("  ② 문서마다 — k = 신호 − P₀ 쪽 수 · 여유 = 구간마다 "
        "max(0, 추정 넘김 − 구간 안 기존 경계)의 합")
    kinds = collections.Counter()
    adds = 0
    for r, s in sorted(groups["② 캐시가 모자란다"],
                       key=lambda p: (p[1] - p[0]["p0_pages"], p[0]["name"])):
        k = s - r["p0_pages"]
        cap = r["cap"] or []
        s_all = sum(c["surplus"] for c in cap)
        s_head = sum(c["surplus_head"] for c in cap)
        nint = sum(1 for c in cap if c["surplus"] > 0)
        verdict = ("짚지 못한다" if s_all == 0 else "일부만" if s_all < k
                   else "딱 맞다" if s_all == k else "남는다(k 개를 고른다)")
        kinds[verdict] += 1
        if s_all:
            adds += 1
        say("    %-14s P₀ %4d · 신호 %4d · k %4d · 여유 %4d (머리 자리만 %4d)"
            " · 여유 있는 구간 %3d / %3d · %s"
            % (short(r), r["p0_pages"], s, k, s_all, s_head, nint, len(cap),
               verdict))
    say("  ② 갈래: " + " · ".join("%s %d" % kv for kv in sorted(kinds.items())))
    say("  보충안이 경계를 하나라도 더할 문서 %d / %d · 쪽 수를 신호까지 채울 수 "
        "있는 문서(여유 ≥ k) %d · 머리 자리만으로 %d"
        % (adds, len(groups["② 캐시가 모자란다"]),
           sum(1 for r, s in groups["② 캐시가 모자란다"]
               if sum(c["surplus"] for c in r["cap"] or [])
               >= s - r["p0_pages"]),
           sum(1 for r, s in groups["② 캐시가 모자란다"]
               if sum(c["surplus_head"] for c in r["cap"] or [])
               >= s - r["p0_pages"])))
    ones = groups["① 맞다"]
    say("  (곁) ① 에서 추정기가 '더 있다' 고 보는 쪽 합 %d · 그런 문서 %d / %d"
        " — k = 0 이라 보충안은 더하지 않는다"
        % (sum(sum(c["surplus"] for c in r["cap"] or []) for r, _ in ones),
           sum(1 for r, _ in ones
               if sum(c["surplus"] for c in r["cap"] or [])), len(ones)))

    # ── M3 ──
    say("")
    say("## M3 — 글자 폭 흔들기 (N · tol 5%)")
    for key in ("x0.9", "x0.95", "x1.05", "x1.1", "A1.0"):
        after = {r["name"]: r["m3"][key]["pages"] for r in rows}
        out.extend(compare_block("N %s" % key, n_pairs, after))
        touched = [r for r in rows if r["m3"][key]["changed"] > 0]
        say("    투영이 바뀐 문서 %d (C0 %d · C1 %d · C2 %d · 바이트 대조는 q111_render.txt) · 쪽 수가 바뀐 "
            "문서 %d"
            % (len(touched), sum(klass(r) == "C0" for r in touched),
               sum(klass(r) == "C1" for r in touched),
               sum(klass(r) == "C2" for r in touched),
               sum(1 for r in rows
                   if r["m3"][key]["pages"] != r["base"]["pages"])))
        say("    V(5%%) CE < τ %d → %d (CE 중위 %.4f → %.4f) · V(관문 없음) %d → %d"
            % (sum(1 for r in v5 if r["base"]["ce"] < r["base"]["tau"]),
               sum(1 for r in v5 if r["m3"][key]["ce"] < r["base"]["tau"]),
               statistics.median(r["base"]["ce"] for r in v5),
               statistics.median(r["m3"][key]["ce"] for r in v5),
               sum(1 for r in v_open if r["base"]["ce"] < r["base"]["tau"]),
               sum(1 for r in v_open
                   if r["m3"][key]["ce"] < r["base"]["tau"])))

    # ── 글꼴 ──
    say("")
    say("## M3 — 글꼴 (본문 공백 아닌 글자 · 묶음 해시 %s)" % fhead["tree"])
    frows = sorted((r for r in frows if "error" not in r),
                   key=lambda r: r["path"])
    total = collections.Counter()
    dominant = collections.Counter()
    share = collections.defaultdict(list)
    n_names = {p[0]["name"] for p in n_pairs}
    n_dom = collections.Counter()
    docs_with = collections.Counter()
    for r in frows:
        chars = r["chars"] or 0
        for name, cnt in r["fonts"]:
            total[name] += cnt
            docs_with[name] += 1
            if chars:
                share[name].append(cnt / float(chars))
        if r["fonts"]:
            dominant[r["fonts"][0][0]] += 1
            if r["name"] in n_names:
                n_dom[r["fonts"][0][0]] += 1
    grand = sum(total.values())
    counted = sum(1 for r in frows if r["chars"])
    say("  문서 %d (글자 있는 것 %d) · 글자 %d · 글꼴 이름 %d"
        % (len(frows), counted, grand, len(total)))
    say("  %-28s %9s %7s %6s %6s %7s %5s"
        % ("글꼴", "글자", "비율", "최다문서", "쓴문서", "문서평균", "N최다"))
    for name, cnt in sorted(total.items(), key=lambda kv: (-kv[1], kv[0]))[:25]:
        say("  %-28s %9d %6.2f%% %6d %6d %6.2f%% %5d"
            % (name, cnt, 100.0 * cnt / grand, dominant[name],
               docs_with[name], 100.0 * sum(share[name]) / counted,
               n_dom[name]))
    say("  최다 문서 수 순 상위 15: " + " · ".join(
        "%s %d" % kv for kv in sorted(dominant.items(),
                                      key=lambda kv: (-kv[1], kv[0]))[:15]))
    big = sorted(frows, key=lambda r: (-(r["chars"] or 0), r["name"]))[:3]
    say("  글자 합을 많이 차지하는 문서: " + " · ".join(
        "%s %d자(%.1f%% · 최다 %s)" % (short(r), r["chars"],
                                      100.0 * r["chars"] / grand,
                                      r["fonts"][0][0] if r["fonts"] else "-")
        for r in big))
    unseen = sum(r.get("unseen", 0) for r in frows)
    heavy = sorted(frows, key=lambda r: (-r.get("unseen", 0), r["name"]))[:3]
    say("  (곁) 줄 수 계산이 보지 않는 글자(하이퍼링크·인라인 sdt 안) %d / %d (%.2f%%)"
        " · 그런 문서 %d · N 에서 %d · 많은 문서: %s"
        % (unseen, grand, 100.0 * unseen / grand,
           sum(1 for r in frows if r.get("unseen")),
           sum(1 for r in frows if r.get("unseen") and r["name"] in n_names),
           " · ".join("%s %d자(문서의 %.1f%%)"
                      % (short(r), r["unseen"], 100.0 * r["unseen"]
                         / r["chars"]) for r in heavy if r.get("unseen"))))
    doms = sorted(r["fonts"][0][1] / float(r["chars"]) for r in frows
                  if r["chars"])
    say("  문서별 최다 글꼴이 덮는 비율 — 중위 %.3f · 25분위 %.3f · 최소 %.3f"
        % (statistics.median(doms), doms[int(.25 * (len(doms) - 1))],
           doms[0]))
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
