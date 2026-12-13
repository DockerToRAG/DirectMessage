# -*- coding: utf-8 -*-
"""Q-111 M2 곁 — 캐시 경계 하나를 가리면 추정기가 **그 자리**를 짚는가.

측정 전용. 카드의 M2 는 "빠진 쪽 수만큼 경계를 둘 **자리가 서는가**"(구간
여유)를 묻는다. 여유는 자리의 **수**만 말하고 자리가 **맞는지**는 말하지
않는다. 그래서 캐시가 맞는 문서에서 캐시 머리 경계를 하나씩 가리고, 보충안이
쓸 두 규칙이 가린 자리를 다시 짚는지 잰다.

    python3 -B q111_holdout.py --src <사본/03_src> --tree <해시> \\
        <q111_docs.jsonl> <출력 .txt>

## 집합

`캐시 있음 ∧ <Pages> ∧ P₀ 쪽 수 = <Pages>` (관문 없는 V). 그중 신선도 관문
(±5%)을 지난 문서는 따로 센다.

## 가리기 하나

캐시 머리 경계 `j`(블록 번호 ≥ 1)를 빼면 앞뒤 구간이 하나로 합쳐진다
(`[앞 머리, 뒤 머리)`). 합친 구간 안에 블록 안 경계(블록 중간 캐시·수동
나눔)가 있으면 **건너뛴다** — 채우기가 그 경계를 모르므로 비교가 어긋난다.

    채우기   `refine` 과 같은 채우기를 구간 머리에서 시작해 **처음 넘치는
             블록**. 블록 하나가 H 를 넘어 블록 안에서 먼저 넘기면 그 블록
    p 최대   구간 안 블록 머리마다 `heights.probability(누적, H, s)` 를 내고
             가장 큰 자리 (같으면 앞)

맞힘은 블록 번호가 같을 때 · 곁으로 ±1 · ±2 블록. 견줄 값으로 **구간 안에서
고르게 고를 때의 맞힘 기대값**(1 ÷ 후보 수)을 함께 낸다.

## 채움 비율 — 변형마다 (카드 밖 곁 측정)

같은 집합의 캐시 머리 경계 `j` 마다, 앞 머리부터 `j` 앞까지의 추정 높이 합을
그 쪽의 `H` 로 나눈다. 추정기가 맞다면 `j` 앞까지는 한 쪽에 들어가고(`lo ≤ 1`)
`j` 를 더하면 넘친다(`hi = (합 + j 높이) ÷ H > 1`).

    넘친다   lo > 1        — 추정 높이가 크다 (또는 H 가 작다)
    맞다     lo ≤ 1 < hi
    모자란다 hi ≤ 1        — 추정 높이가 작다 (또는 keepNext·과부 제어로
                            Word 가 일찍 넘겼다 — 둘을 가르지 않는다)

변형은 기준 · M1 ㉮ ㉯ · M3 ×0.9 ×0.95 ×1.05 ×1.1 · A=1.0 이다. `H`·높이는
`q111_pages` 의 같은 함수로 바꿔 끼운다. 구간 안에 블록 안 경계가 있으면
건너뛴다(가리기와 같은 규칙).

## 한 방향

가린 자리마다 **맞혔는가**만 본다 — 추정기가 다른 자리에 경계를 더 내는지
(헛짚음의 수)는 여기서 세지 않는다. 그 쪽은 `q111_report.py` 의 "① 에서
추정기가 더 있다고 보는 쪽" 이 센다.
"""

import sys

from q111_common import take_src

SRC, TREE, ARGV = take_src(sys.argv)

import collections  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402

import q111_common as C  # noqa: E402

C.check_import(SRC)

from word2md import parse  # noqa: E402
from word2md.dla import heights as H  # noqa: E402
from word2md.dla import pipeline as PL  # noqa: E402

import q111_pages as QP  # noqa: E402  (같은 --src 를 다시 읽는다)

VARIANTS = ("base", "max", "default", "x0.9", "x0.95", "x1.05", "x1.1",
            "A1.0", "L1.2")
ORIG_LH = H.line_height


def scaled_line(factor):
    """(카드 밖 탐침) `lineRule` 이 auto·없음인 줄 높이만 `factor` 배."""
    def line(para, sz_half):
        got = ORIG_LH(para, sz_half)
        spacing = para.props.get("pPr/spacing")
        rule = H._attr(spacing, "lineRule") or "auto"
        if rule in ("exact", "atLeast") and \
                H._attr(spacing, "line") is not None:
            return got
        return max(int(got * factor), 1)
    return line


def variant_geometry(doc, scale, rels, titlepg, evenodd, key):
    """변형 하나의 `(높이 열, frames)`. 끝나면 원래 함수로 되돌린다."""
    frames_fn = em_fn = None
    use = scale
    if key in ("max", "default"):
        hf, _ = QP.hf_heights(doc, scale, rels)
        made = [QP.m1_frame(s, hf[i], key, titlepg[i], evenodd)[0]
                for i, s in enumerate(doc.sections)]
        frames_fn = QP.frames_from(made)
    elif key.startswith("x"):
        em_fn = QP.scaled_em(float(key[1:]))
    elif key == "A1.0":
        use = QP.dataclasses.replace(scale, ambiguous=1.0)
    line_fn = scaled_line(float(key[1:])) if key.startswith("L") else None
    try:
        if line_fn is not None:
            H.line_height = line_fn
        if frames_fn is not None:
            H.frames = frames_fn
        if em_fn is not None:
            H.em_ratio = em_fn
        return H.heights(doc, use), H.frames(doc)
    finally:
        H.frames = QP.ORIG_FRAMES
        H.em_ratio = QP.ORIG_EM
        H.line_height = ORIG_LH


def style_spacing(path):
    """`docDefaults/pPrDefault` 와 기본 문단 스타일이 `w:spacing` 을 선언하는가.

    제품은 문단 **직접** `pPr/spacing` 만 읽는다 (`heights.line_height` ·
    `para_height`). 여기서는 선언이 있는지만 센다 — 값을 쓰지 않는다.
    """
    import xml.etree.ElementTree as ET
    import zipfile
    W = C.W
    with zipfile.ZipFile(path) as zf:
        try:
            root = ET.fromstring(zf.read("word/styles.xml"))
        except (KeyError, ET.ParseError):
            return False, False
    dflt = root.find(W + "docDefaults/" + W + "pPrDefault/" + W + "pPr/"
                     + W + "spacing")
    normal = False
    for node in root.findall(W + "style"):
        if node.get(W + "type") == "paragraph" and \
                node.get(W + "default") in ("1", "true", "on"):
            normal = node.find(W + "pPr/" + W + "spacing") is not None
            break
    return dflt is not None, normal


def fill_ratios(path):
    """변형마다 `[(lo, hi)]` — 캐시 머리 경계마다 하나."""
    import zipfile
    with zipfile.ZipFile(path) as zf:
        titlepg = C.title_pages(zf)
        evenodd = C.evenodd(zf)
    doc = parse.parse(path)
    rels = parse._RELS
    if len(titlepg) != len(doc.sections):
        titlepg = [False] * len(doc.sections)
    labels = PL.run(doc, order=("D0", "P0", "P1"))
    scale = H.Scale(stat=labels.stats, default_size=doc.default_size)
    bounds = labels.bounds0
    heads = sorted({_blk(b) for b in bounds if b.inside == 0})
    inside = collections.Counter(_blk(b) for b in bounds if b.inside > 0)
    cached = sorted({_blk(b) for b in bounds
                     if b.inside == 0 and b.source == "cached"
                     and _blk(b) >= 1})
    out = {}
    for key in VARIANTS:
        tall, box = variant_geometry(doc, scale, rels, titlepg, evenodd, key)
        got = []
        for j in cached:
            before = [h for h in heads if h < j]
            start = before[-1] if before else 0
            if any(inside[i] for i in range(start, j)):
                continue
            page = box.get(j - 1, H.Frame(height=1, width=1)).height
            cum = sum(tall[start:j])
            got.append((cum / float(page), (cum + tall[j]) / float(page)))
        out[key] = got
    return out


def _blk(bound):
    return int(bound.block[len("body["):-1])


def trials(path):
    doc = parse.parse(path)
    labels = PL.run(doc, order=("D0", "P0", "P1"))
    scale = H.Scale(stat=labels.stats, default_size=doc.default_size)
    tall = H.heights(doc, scale)
    box = H.frames(doc)
    step = H.line_scale(doc, scale)
    size = len(doc.body)
    bounds = labels.bounds0
    heads = sorted({_blk(b) for b in bounds if b.inside == 0})
    inside = collections.Counter(_blk(b) for b in bounds if b.inside > 0)
    cached = sorted({_blk(b) for b in bounds
                     if b.inside == 0 and b.source == "cached"
                     and _blk(b) >= 1})
    out = []
    skipped = 0
    for j in cached:
        before = [h for h in heads if h < j]
        after = [h for h in heads if h > j]
        start = before[-1] if before else 0
        end = after[0] if after else size
        if any(inside[i] for i in range(start, end)):
            skipped += 1
            continue
        cands = list(range(start + 1, end))
        # 채우기
        filled = 0
        fill = None
        for i in range(start, end):
            limit = box.get(i, H.Frame(height=1, width=1)).height
            if i > start and filled and filled + tall[i] > limit:
                fill = i
                break
            filled += tall[i]
            if filled > limit:
                fill = i            # 블록 안에서 먼저 넘긴다
                break
        # p 최대
        best = None
        cum = 0
        for i in range(start, end):
            if i > start:
                page = box.get(i, H.Frame(height=1, width=1)).height
                prob = H.probability(cum, page, step)
                if best is None or prob > best[0]:
                    best = (prob, i)
            cum += tall[i]
        out.append({"j": j, "fill": fill, "pmax": best[1] if best else None,
                    "cands": len(cands)})
    return out, skipped, len(cached)


def main():
    if len(ARGV) != 3:
        raise SystemExit("쓰는 법: q111_holdout.py --src S --tree T docs.jsonl"
                         " 출력")
    with io.open(ARGV[1], encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle][1:]
    rows = sorted((r for r in rows if "error" not in r),
                  key=lambda r: r["path"])
    chosen = [r for r in rows if r["base"]["cached"] > 0
              and r["app"]["Pages"] and r["p0_pages"] == r["app"]["Pages"]]
    lines = ["# Q-111 가리기 — 묶음 해시 %s" % TREE,
             "집합: 캐시 있음 ∧ <Pages> ∧ P₀ 쪽 수 = <Pages> — %d 문서"
             % len(chosen)]
    total = collections.Counter()
    per_doc = []
    for r in chosen:
        got, skipped, cached = trials(r["path"])
        ours, theirs = r["chars"], r["app"]["Characters"]
        is_fresh = bool(ours and theirs
                        and abs(ours - theirs) <= .05 * max(ours, theirs))
        hit = collections.Counter()
        for t in got:
            for rule in ("fill", "pmax"):
                pos = t[rule]
                if pos is None:
                    hit[rule + "_none"] += 1
                    continue
                dist = abs(pos - t["j"])
                hit[rule + "_0"] += dist == 0
                hit[rule + "_1"] += dist <= 1
                hit[rule + "_2"] += dist <= 2
            hit["uniform"] += 1.0 / t["cands"] if t["cands"] else 0.0
        hit["n"] = len(got)
        hit["skipped"] = skipped
        hit["cached"] = cached
        total.update(hit)
        per_doc.append((r, hit, is_fresh))
        lines.append("  %-24s 캐시 머리 %3d · 잰 것 %3d · 건너뜀 %3d · 채우기 "
                     "맞힘 %3d(±1 %3d) · p최대 맞힘 %3d(±1 %3d)%s"
                     % (r["name"][:24], cached, len(got), skipped,
                        hit["fill_0"], hit["fill_1"], hit["pmax_0"],
                        hit["pmax_1"], " · 신선" if is_fresh else ""))
    n = total["n"]
    lines.append("")
    lines.append("합 — 캐시 머리 %d · 잰 가리기 %d · 건너뜀(구간 안 블록 안 경계) %d"
                 % (total["cached"], n, total["skipped"]))
    for rule, name in (("fill", "채우기"), ("pmax", "p 최대")):
        lines.append("  %s — 맞힘 %d (%.1f%%) · ±1 %d (%.1f%%) · ±2 %d (%.1f%%)"
                     " · 자리를 못 냄 %d"
                     % (name, total[rule + "_0"], 100.0 * total[rule + "_0"] / n,
                        total[rule + "_1"], 100.0 * total[rule + "_1"] / n,
                        total[rule + "_2"], 100.0 * total[rule + "_2"] / n,
                        total[rule + "_none"]))
    lines.append("  고르게 고를 때의 맞힘 기대 %.1f (%.1f%%)"
                 % (total["uniform"], 100.0 * total["uniform"] / n))
    docs = [(r, h) for r, h, _ in per_doc if h["n"]]
    for rule, name in (("fill", "채우기"), ("pmax", "p 최대")):
        rates = sorted(h[rule + "_0"] / float(h["n"]) for _, h in docs)
        lines.append("  문서 평균(가리기가 있는 %d문서) %s 맞힘률 %.3f · 중위 %.3f"
                     % (len(docs), name, sum(rates) / len(rates),
                        rates[len(rates) // 2]))
    fresh_docs = [(r, h) for r, h, f in per_doc if f and h["n"]]
    fn = sum(h["n"] for _, h in fresh_docs)
    if fn:
        lines.append("  신선(±5%%) %d문서 — 잰 것 %d · 채우기 맞힘 %d · p최대 맞힘 %d"
                     " · 고르게 기대 %.1f"
                     % (len(fresh_docs), fn,
                        sum(h["fill_0"] for _, h in fresh_docs),
                        sum(h["pmax_0"] for _, h in fresh_docs),
                        sum(h["uniform"] for _, h in fresh_docs)))
    top = sorted(per_doc, key=lambda x: (-x[1]["n"], x[0]["name"]))[:3]
    lines.append("  가리기를 많이 낸 문서: " + " · ".join(
        "%s %d (%.0f%%)" % (r["name"][:12], h["n"], 100.0 * h["n"] / n)
        for r, h, _ in top))
    lines.append("")
    lines.append("채움 비율 — 변형마다 (넘친다 lo>1 · 맞다 lo≤1<hi · 모자란다 hi≤1)")
    agg = {key: [] for key in VARIANTS}
    spaced = collections.Counter()
    for r in chosen:
        dflt, normal = style_spacing(r["path"])
        spaced["dflt"] += dflt
        spaced["normal"] += normal
        spaced["either"] += dflt or normal
        got = fill_ratios(r["path"])
        for key in VARIANTS:
            agg[key].extend(got[key])
    for key in VARIANTS:
        pairs = agg[key]
        over = sum(1 for lo, _ in pairs if lo > 1)
        under = sum(1 for _, hi in pairs if hi <= 1)
        good = len(pairs) - over - under
        los = sorted(lo for lo, _ in pairs)
        lines.append("  %-8s 경계 %d · 넘친다 %d · 맞다 %d · 모자란다 %d · lo 중위 %.3f"
                     " · 25분위 %.3f · 75분위 %.3f"
                     % (key, len(pairs), over, good, under,
                        los[len(los) // 2], los[int(.25 * (len(los) - 1))],
                        los[int(.75 * (len(los) - 1))]))
    lines.append("  (L1.2 는 카드 밖 탐침 — lineRule auto·없음의 줄 높이를 1.2배)")
    lines.append("  같은 %d문서에서 줄 간격을 스타일이 선언 — docDefaults %d · 기본 문단"
                 " 스타일 %d · 둘 중 하나 %d (제품은 문단 직접 선언만 읽는다)"
                 % (len(chosen), spaced["dflt"], spaced["normal"],
                    spaced["either"]))
    with open(ARGV[2], "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    print("\n".join(lines[-22:]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
