# -*- coding: utf-8 -*-
"""앞 간격 합성 — **무엇을 읽고 무엇을 빠뜨리는가**를 센다 (H-2 항목 3).

현행 경로 (`dla/stats.py:89 space_before`).

    ① 문단 직접   `pPr/spacing/@before`
    ② 스타일 사슬  자기 `w:pPr/w:spacing/@before` → `basedOn` 부모
    ③ docDefaults  **읽지 않는다** — `styles.py:130` 은 거기서 `w:sz` 만 본다

빠진 처리 셋.

    `w:beforeLines`          1/100 줄 단위다. 줄 높이를 모르면 twip 과
                             **같은 눈금이 아니다**
    `w:beforeAutospacing`    켜지면 Word 가 간격을 정한다 — `@before` 는 뜻이 없다
    `w:contextualSpacing`    **같은 스타일끼리** 간격을 없앤다

`rPr/w:spacing`(자간)을 앞 간격으로 읽는 경로는 **없다**. `parse._props` 가
그룹 접두어를 붙여 `rPr/spacing` 과 `pPr/spacing` 을 다른 키로 두고,
`space_before` 는 `pPr/spacing` 만 읽는다. 스타일 쪽 `_before` 도
`w:pPr/w:spacing` 만 찾는다.

docDefaults 는 IR₀ 에 없으므로 **`zipfile` 로 `word/styles.xml` 을 직접
읽는다.** 값마다 어디서 읽었는지 아래 표에 적는다.

    python3 05_external/tools/h2_spacing.py <문서...>
"""

from __future__ import annotations

import argparse
import collections
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)        # 옆의 `h1_decl` 을 쓴다

from word2md import parse                                  # noqa: E402
from word2md.dla import pipeline as _pipeline              # noqa: E402
from word2md.dla import stats as _stats                    # noqa: E402
from word2md.dla import walk as _walk                      # noqa: E402

W = parse.W
ON = ("1", "true", "on")


def truthy(value) -> bool:
    """`w:val` 이 없으면 참이다 (ECMA-376 의 toggle 기본값)."""
    return value is None or str(value).lower() in ON


def doc_default_before(path):
    """`docDefaults/pPrDefault/pPr/spacing/@before`. **XML 에서 직접 읽는다.**"""
    try:
        with zipfile.ZipFile(path) as box:
            data = box.read("word/styles.xml")
    except (KeyError, OSError, zipfile.BadZipFile):
        return None
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return None
    node = root.find(W + "docDefaults/" + W + "pPrDefault/"
                     + W + "pPr/" + W + "spacing")
    if node is None:
        return None
    return node.get(W + "before")       # ET 의 get 은 없으면 None 이다


def style_flags(path):
    """스타일이 선언한 `beforeLines`·`beforeAutospacing`·`contextualSpacing`."""
    out = collections.Counter()
    try:
        with zipfile.ZipFile(path) as box:
            data = box.read("word/styles.xml")
    except (KeyError, OSError, zipfile.BadZipFile):
        return out
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return out
    for node in root.findall(W + "style"):
        spacing = node.find(W + "pPr/" + W + "spacing")
        if spacing is not None:
            if spacing.get(W + "beforeLines") is not None:
                out["스타일 beforeLines"] += 1
            if spacing.get(W + "beforeAutospacing") is not None:
                out["스타일 beforeAutospacing"] += 1
        if node.find(W + "pPr/" + W + "contextualSpacing") is not None:
            out["스타일 contextualSpacing"] += 1
    return out


def measure(path):
    doc = parse.parse(path)
    sites = _pipeline._outside_box(_walk.paragraphs(doc))
    flow = [s for s in sites if not s.in_table]
    hits = collections.Counter()
    for site in flow:
        prop = site.para.props.get("pPr/spacing")
        if prop is not None:
            # **`Prop.get` 은 없을 때 `None` 이 아니라 빈 문자열을 준다.**
            # `is not None` 으로 보면 늘 참이 된다 — 실측으로 겪었다
            # (`beforeLines` 가 `before` 와 똑같이 11,324 로 나왔다).
            # 기본값을 `None` 으로 바꿔 넘긴다
            if prop.get("beforeLines", None) is not None:
                hits["문단 beforeLines"] += 1
            if truthy(prop.get("beforeAutospacing", None)) \
                    and prop.get("beforeAutospacing", None) is not None:
                hits["문단 beforeAutospacing"] += 1
            if prop.get("before", None) is not None:
                hits["문단 before"] += 1
        if site.para.props.get("pPr/contextualSpacing") is not None:
            hits["문단 contextualSpacing"] += 1
        if _stats.space_before(site.para) is not None:
            hits["실효 before 있음"] += 1
    hits.update(style_flags(path))
    return dict(path=path, hits=hits, flow=len(flow),
                doc_default=doc_default_before(path))


# ── 항목 1 · 제품 코드에 같은 결함이 있는가 ──────────────────────────
#
# `ir0.Prop.get` 은 없을 때 **빈 문자열**을 준다. 그래서
# `prop.get("x") is not None` 은 **늘 참**이다. 제품 코드에서 그 꼴을 찾는다.
#
# 기계로 찾는 것은 **직접 비교뿐**이다. 간접적인 꼴(`_int(...)` 를 거쳐
# 가는 것 등)은 사람이 읽어야 하므로, 꺼내는 자리 수를 함께 세어 읽은
# 범위를 밝힌다.

_RISK = __import__("re").compile(r"\.get\([^)]*\)\s*is\s+(?:not\s+)?None")
_SITE = __import__("re").compile(r"\.props\.get\(|\.props\[")


def audit_prop_get():
    """제품 코드 전수. `(위험한 줄, 꺼내는 자리 수)`."""
    risky, sites = [], 0
    base = os.path.join(ROOT, "03_src", "word2md")
    for folder, _, names in sorted(os.walk(base)):
        for name in sorted(names):
            if not name.endswith(".py"):
                continue
            where = os.path.join(folder, name)
            rel = os.path.relpath(where, os.path.join(ROOT, "03_src"))
            with open(where, encoding="utf-8") as handle:
                for index, line in enumerate(handle, 1):
                    if _SITE.search(line):
                        sites += 1
                    if _RISK.search(line):
                        risky.append((rel, index, line.strip()[:70]))
    return risky, sites


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="h2_spacing")
    ap.add_argument("paths", nargs="+")
    args = ap.parse_args(argv)
    rows, broke = [], []
    for path in args.paths:
        try:
            rows.append(measure(path))
        except Exception as exc:                            # noqa: BLE001
            broke.append((path, "%s: %s" % (type(exc).__name__, exc)))

    print("# H-2 항목 3 · 앞 간격 합성")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(rows), len(broke)))
    print()
    print("## 합성 순서 (코드에서 뽑았다)")
    print()
    print("   ① 문단 직접   `pPr/spacing/@before`      `dla/stats.py:90`")
    print("   ② 스타일 사슬  `w:pPr/w:spacing/@before`  `styles.py:93·188`")
    print("   ③ docDefaults **읽지 않는다**            `styles.py:130` 은 "
          "`w:sz` 만 본다")
    print()
    print("`rPr/w:spacing`(자간)을 앞 간격으로 읽는 경로는 **없다** — "
          "`parse._props` 가")
    print("`rPr/spacing` 과 `pPr/spacing` 을 다른 키로 두고 "
          "`space_before` 는 뒤만 읽는다.")
    print()
    print("## 쓰인 문서 수 · 문단 수")
    print()
    keys = ("문단 before", "실효 before 있음", "문단 beforeLines",
            "문단 beforeAutospacing", "문단 contextualSpacing",
            "스타일 beforeLines", "스타일 beforeAutospacing",
            "스타일 contextualSpacing")
    print("%-26s %8s %10s %s" % ("속성", "문서", "건수", "현행 처리"))
    care = {"문단 before": "읽는다", "실효 before 있음": "읽는다"}
    for key in keys:
        docs = sum(1 for r in rows if r["hits"].get(key))
        count = sum(r["hits"].get(key, 0) for r in rows)
        print("%-26s %8d %10d %s"
              % (key, docs, count, care.get(key, "**무시한다**")))
    print()
    got = [r for r in rows if r["doc_default"] is not None]
    print("`docDefaults/pPrDefault/pPr/spacing/@before` 를 선언한 문서 "
          "**%d개**" % len(got))
    for row in got[:8]:
        try:
            bad = int(row["doc_default"]) < 0
        except (TypeError, ValueError):
            bad = True
        print("   %-44s before=%s%s"
              % (os.path.basename(row["path"])[:44], row["doc_default"],
                 "   ← 명세 범위 밖(음수). **미상으로 둔다**" if bad else ""))
    print()
    print("## 고친 값으로 H-1 의 σ3 (다)·(라) 를 다시 센다")
    print()
    print("고치는 규칙 넷 — `beforeAutospacing` 켜짐 → **미상** · "
          "`beforeLines` 있음 → **미상** ·")
    print("`contextualSpacing` 켜짐 ∧ 앞 문단과 스타일 같음 → **0** · "
          "그 밖에는 ① 문단 직접")
    print("→ ② 스타일 사슬 → **③ docDefaults** (현행은 ③ 이 없다).")
    print("미상은 ≻ 비교에서 뺀다. 간격을 **선언하지 않은** 것은 미상이 "
          "아니라 0 이다.")
    print()
    fixed, bad2 = [], 0
    for row in rows:
        try:
            got = recount(row["path"])
        except Exception:                                   # noqa: BLE001
            bad2 += 1
            continue
        if got is not None:
            fixed.append(got)
    inv = sum(g["inverted"] for g in fixed)
    inv_docs = sum(1 for g in fixed if g["inverted"])
    uns = sum(g["unseen"] for g in fixed)
    uns_docs = sum(1 for g in fixed if g["unseen"])
    unknown = sum(g["unknown"] for g in fixed)
    unknown_docs = sum(1 for g in fixed if g["unknown"])
    print("%-28s %12s %12s" % ("", "건수", "문서"))
    print("%-28s %12d %12d" % ("(다) 서열 역전 — 고친 값", inv, inv_docs))
    print("%-28s %12d %12d" % ("(라) 보이지 않는 선언 — 고친 값",
                               uns, uns_docs))
    print()
    print("간격이 **미상**이 된 블록 **%d개 · %d문서** "
          "(autospacing · beforeLines)" % (unknown, unknown_docs))
    print("되돌아본 문서 %d개 · 실패 %d개" % (len(fixed), bad2))
    print()
    print("## 항목 1 · 제품 코드에 같은 결함이 있는가")
    print()
    risky, sites = audit_prop_get()
    print("`Prop` 을 꺼내는 자리 **%d곳**. 그 가운데 `.get(...) is "
          "(not) None` 꼴 **%d곳**." % (sites, len(risky)))
    for rel, index, line in risky:
        print("   %s:%d  %s" % (rel, index, line))
    if not risky:
        print()
        print("   **0건이다.** 꺼내는 자리는 전부 아래 넷 가운데 하나로")
        print("   없음을 가린다 — 어느 것도 `Prop.get` 의 빈 문자열에")
        print("   걸리지 않는다.")
        print()
        print("     ① `props.get(key) is None`  — **사전**의 get 이라 "
              "없으면 `None` 이다")
        print("     ② 참·거짓 (`if chars:` · `or` 기본값) — 빈 문자열이 "
              "거짓이라 맞게 동작한다")
        print("     ③ `dla/stats.py:_int(text)` — `int(\"\")` 가 "
              "`ValueError` 라 `None` 이 된다")
        print("     ④ `dla/heights.py:_attr(prop, name)` — `prop.attrs` 를 "
              "직접 훑어 **`None` 을 돌려준다**")
        print()
        print("   `heights.py:177` 의 `if line is None:` 은 ④ 를 쓰므로 "
              "안전하다.")
    print()
    print("## 기록만")
    print()
    print("`size_tiers` 는 **판정에서 읽지 않는다** — "
          "`pipeline.dump:268` 의 동결 줄에만 쓰인다.")
    print("`body_size` 는 `headings.is_candidate` 말고 "
          "**`dla/heights.py`** 도 읽는다 (P₁ 쪽 추정의 글자 크기 폴백).")
    print("H-2 는 그 경로를 바꾸지 않는다.")
    print()
    for path, why in broke:
        print("실패 %s — %s" % (path, why))
    return 0



# ── 고친 값으로 H-1 의 σ3 (다)·(라) 를 다시 센다 ─────────────────────
#
# 고치는 규칙 넷. **제품 코드는 그대로 두고 이 도구 안에서만** 쓴다.
#
#   `beforeAutospacing` 켜짐   → **미상**. Word 가 정하므로 `@before` 는 뜻이 없다
#   `beforeLines` 있음         → **미상**. 1/100 줄이라 twip 과 눈금이 다르다
#   `contextualSpacing` 켜짐   → 앞 문단과 **스타일이 같으면 0**
#   둘 다 침묵                 → ① 문단 직접 → ② 스타일 사슬 → ③ docDefaults
#
# 미상은 ≻ 비교에서 뺀다 (H-1 의 크기 미상과 같은 처리). 간격을 **선언하지
# 않은** 것은 미상이 아니라 0 이다 — "간격 없음" 이라는 뜻이 통한다.

import h1_decl as _H1                                       # noqa: E402


def _style_flags(path):
    """스타일 id → (contextualSpacing, beforeAutospacing, beforeLines)."""
    out = {}
    try:
        with zipfile.ZipFile(path) as box:
            root = ET.fromstring(box.read("word/styles.xml"))
    except Exception:                                        # noqa: BLE001
        return out
    for node in root.findall(W + "style"):
        ident = node.get(W + "styleId") or ""
        spacing = node.find(W + "pPr/" + W + "spacing")
        auto = lines = None
        if spacing is not None:
            auto = spacing.get(W + "beforeAutospacing")
            lines = spacing.get(W + "beforeLines")
        ctx = node.find(W + "pPr/" + W + "contextualSpacing") is not None
        out[ident] = (ctx, auto, lines)
    return out


def fixed_before(site, prev, flags, default_before):
    """고친 앞 간격. `None` 이면 미상이다."""
    para = site.para
    ident = getattr(para.style, "ident", "") or ""
    s_ctx, s_auto, s_lines = flags.get(ident, (False, None, None))
    prop = para.props.get("pPr/spacing")
    auto = prop.get("beforeAutospacing", None) if prop is not None else None
    lines = prop.get("beforeLines", None) if prop is not None else None
    if auto is None:
        auto = s_auto
    if lines is None:
        lines = s_lines
    if auto is not None and truthy(auto):
        return None
    if lines is not None:
        return None
    ctx = para.props.get("pPr/contextualSpacing") is not None or s_ctx
    if ctx and prev is not None \
            and getattr(prev.para.style, "ident", "") == ident:
        return 0
    got = _stats.space_before(para)
    if got is not None:
        return got
    if default_before is not None:
        try:
            value = int(default_before)
        except ValueError:
            value = None
        # **음수는 명세의 값 범위 밖이다** (`w:before` 는 음이 아닌 twip).
        # 0 으로 읽으면 "간격 없음" 이라는 선언이 되어 버리므로 **미상**으로
        # 둔다. 실측 1문서 (`ae86f617…`, before=-1)
        if value is not None and value < 0:
            return None
        if value is not None:
            return value
    # **선언이 없는 것은 미상이 아니라 0 이다** — "간격 없음" 이라는 뜻이
    # 통한다. 미상은 `autospacing`·`beforeLines` 뿐이다
    return 0


def _dom(one, two) -> bool:
    """성분에 미상이 하나라도 있으면 비교하지 않는다."""
    if any(x is None for x in one) or any(x is None for x in two):
        return False
    return (all(a >= b for a, b in zip(one, two))
            and any(a > b for a, b in zip(one, two)))


def recount(path):
    """고친 간격으로 σ3 의 (다)·(라) 를 다시 센다."""
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    stat = labels.stats
    if stat is None:
        return None
    sites = {s.path: s for s in _walk.paragraphs(doc)}
    flags = _style_flags(path)
    default_before = doc_default_before(path)

    flow = [s for s in sites.values()
            if s.container == "body"
            and getattr(s.para, "origin", "") != "textbox"
            and s.text.strip()]
    order = list(sites.values())
    prev_of = {}
    last = None
    for site in order:
        prev_of[site.path] = last
        last = site

    fixed = {s.path: fixed_before(s, prev_of[s.path], flags, default_before)
             for s in order}
    known = sorted({v for v in fixed.values() if v is not None and v > 0},
                   reverse=True)
    rank = {value: len(known) - i for i, value in enumerate(known)}

    def sig(site):
        size = _stats.para_size(site.para)
        if size is None:
            size = doc.default_size
        bold = 1 if _stats.para_bold(site.para) else 0
        before = fixed[site.path]
        if before is None:
            return (size, bold, None)
        return (size, bold, rank.get(before, 0))

    beta = _H1.mode_signature([(sig(s), len(s.text)) for s in flow])
    rows = []
    for item in labels.headings:
        if item.source != "declared":
            continue
        site = sites.get(item.path)
        if site is None:
            continue
        got = _H1._headings.declared_tier(site)
        if got is None or got[0] == _H1.NOT_A_HEADING:
            continue
        rows.append((item.path, got[0], got[1], sig(site),
                     site.text.strip()[:40]))
    rows = [r + (r[3][:2],) for r in rows]
    part = _H1.symptoms(rows, beta, 3, _dom)
    unknown = sum(1 for s in order if fixed[s.path] is None)
    return dict(path=path, inverted=len(part["inverted"]),
                unseen=len(part["unseen"]), unknown=unknown)


if __name__ == "__main__":
    raise SystemExit(main())
