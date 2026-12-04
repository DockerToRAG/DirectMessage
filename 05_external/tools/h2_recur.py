# -*- coding: utf-8 -*-
"""H-2 · 통계 재귀로 제목을 다시 추론한다. **판정은 재귀하지 않는다.**

## 무엇이 재귀하는가

분포 `F(R)` 만 재귀한다. 덧셈으로 합쳐지므로 결합·교환 법칙이 서고,
재귀 순서와 무관하게 같은 값이 나온다. **순서에 의존하는 판정은 맨 위에서
한 번만** 한다.

    F(b) = |b| · e_σ(b)            블록 하나
    F(R) = Σ F(자식)               노드

## 컨테이너 나무

    문서 → 흐름 조각 → 블록
    표   → 칸 → 블록
    글상자 → 블록                    `w:sdt` 는 투명하게 통과한다

**흐름 조각의 경계는 선언된 것만** 쓴다 (지시).

    구역 나눔     `Section.at`  — `continuous` 도 쓴다
    쪽 나눔       `P₀` 의 **schema** 경계만. 캐시는 쓰지 않는다
    표 · 글상자    흐름을 끊는다

스타일 사슬의 `pageBreakBefore` 는 **쓰지 않는다.** 썼을 때 조각 수가
몇 개 바뀌는지만 적는다.

## 비교 기준

    R*(b)  b 를 담은 노드 가운데 **b 말고 다른 글자가 있는** 가장 작은 노드
    β(b)   argmax( F(R*(b)) − F(b) )

## 후보와 수준 — 판정은 한 번만

제목 자격은 **흐름 문단**만 갖는다 (표 칸 D-72 · 글상자 D-53 제외).

    배제   빈 글자 · 워드 목록 · 다른 역할 선언 · 길이 > R*(b) 안 중위 길이
    인정   keepNext ∨ 번호세그먼트
           ∨ σ2(b) ≻ β2(b)
           ∨ R*(b) 안에서 b 의 앞 간격이 **최상위 서열**

수준은 **σ2 의 부분 순서**만 쓴다. `h(σ)` 는 σ 에서 ≻ 로 내려가는 가장
긴 사슬의 원소 수, `H` 는 그 최댓값, 수준은 `H − h(σ) + 1` 이다.

## 변형 둘

    (가) 선언 존중   **보이는** 선언(H-1 (라) 가 아닌 것)이 있으면 선언을 따른다
    (나) 선언 무시   흐름의 모든 문단에 적용한다

모집단은 **제외**(흐름 블록만) 하나다 — 지시로 "포함" 변형을 뺐다.

    python3 05_external/tools/h2_recur.py <문서...> [--seed N]
"""

from __future__ import annotations

import argparse
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import ir0, parse                             # noqa: E402
from word2md.dla import headings as _headings              # noqa: E402
from word2md.dla import pipeline as _pipeline              # noqa: E402
from word2md.dla import stats as _stats                    # noqa: E402
from word2md.dla import walk as _walk                      # noqa: E402

import h1_decl as H1                                       # noqa: E402
import h2_spacing as SP                                    # noqa: E402

TOP = "body"


def sig3(site, stat, default, miss):
    return H1.signature(site.para, stat, default, miss)


def _median(values):
    values = sorted(values)
    return values[len(values) // 2] if values else 0


class Node:
    """컨테이너 나무의 노드. `F` 는 σ2 분포다."""

    __slots__ = ("kind", "key", "parent", "children", "blocks", "dist",
                 "chars")

    def __init__(self, kind, key, parent=None):
        self.kind = kind
        self.key = key
        self.parent = parent
        self.children = []
        self.blocks = []            # 직속 블록 (site, σ2, |b|, before)
        self.dist = collections.Counter()
        self.chars = 0

    def add(self, item):
        self.blocks.append(item)

    def roll(self):
        """아래에서 위로 분포를 모은다. **덧셈이라 순서와 무관하다.**"""
        for child in self.children:
            child.roll()
            self.dist.update(child.dist)
            self.chars += child.chars
        for _, sig, size, _ in self.blocks:
            self.dist[sig] += size
            self.chars += size


def build_tree(doc, labels):
    """컨테이너 나무와 흐름 조각 경계를 만든다."""
    sites = list(_walk.paragraphs(doc))
    root = Node("doc", "")

    # 흐름 조각 경계 — 선언된 것만
    cut = set()
    kinds = collections.Counter()
    for bound in labels.bounds0:
        if bound.source == "schema":
            cut.add(bound.block)
            kinds["쪽 나눔"] += 1
    for section in getattr(doc, "sections", ()):
        at = getattr(section, "at", -1)
        if at is None or at < 0:
            continue
        nxt = "%s[%d]" % (TOP, at + 1)
        cut.add(nxt)
        kinds["구역" if section.kind != "continuous"
              else "구역(continuous)"] += 1

    # 최상위 블록을 훑어 조각을 나눈다. 표·글상자는 흐름을 끊는다
    flow_of = {}
    seg = None
    index = 0
    for pos, block in enumerate(doc.body):
        path = "%s[%d]" % (TOP, pos)
        if isinstance(block, ir0.Table):
            seg = None
            kinds["표"] += 1
            continue
        if path in cut and seg is not None:
            seg = None
        if seg is None:
            seg = Node("flow", "seg%d" % index, root)
            root.children.append(seg)
            index += 1
        flow_of[path] = seg
    return root, flow_of, cut, kinds, sites


import re                                                   # noqa: E402

_TOP = re.compile(r"^(body\[\d+\])")
_CELL = re.compile(r"^(body\[\d+\])((?:\.r\d+c\d+))")
_SEGMENT = _headings._SEGMENT
_ROLES = _headings._OTHER_ROLES


def top_of(path):
    found = _TOP.match(path)
    return found.group(1) if found else path


def populate(doc, root, flow_of, sites, stat, default, miss):
    """블록을 노드에 담고 분포를 올린다."""
    tables, cells, boxes = {}, {}, {}
    info = {}
    for site in sites:
        s3 = sig3(site, stat, default, miss)
        s2 = s3[:2]
        size = len(site.text)
        before = _stats.space_before(site.para)
        box = getattr(site.para, "origin", "") == "textbox"
        found = _CELL.match(site.path)
        if site.container == "cell" and found:
            owner, cell = found.group(1), found.group(1) + found.group(2)
            node = tables.get(owner)
            if node is None:
                node = tables[owner] = Node("table", owner, root)
                root.children.append(node)
            inner = cells.get(cell)
            if inner is None:
                inner = cells[cell] = Node("cell", cell, node)
                node.children.append(inner)
            node = inner
        elif box:
            key = top_of(site.path)
            node = boxes.get(key)
            if node is None:
                node = boxes[key] = Node("box", key, root)
                root.children.append(node)
        else:
            node = flow_of.get(top_of(site.path)) or root
        node.add((site, s2, size, before))
        info[site.path] = dict(site=site, s3=s3, s2=s2, size=size,
                               before=before, node=node, box=box)
    root.roll()
    return info


def star(info_one):
    """R*(b) — b 말고 다른 글자가 있는 가장 작은 노드. 오른 깊이도 낸다."""
    node, size, depth = info_one["node"], info_one["size"], 0
    while node is not None and node.chars - size <= 0:
        node = node.parent
        depth += 1
    return (node, depth)


def beta_of(node, info_one):
    """β(b) = argmax( F(R*(b)) − F(b) ). 같으면 작은 서명 (결정성)."""
    if node is None:
        return None
    left = collections.Counter(node.dist)
    left[info_one["s2"]] -= info_one["size"]
    live = {k: v for k, v in left.items() if v > 0}
    if not live:
        return None
    best = max(live.values())
    return min((k for k, v in live.items() if v == best), key=H1._key)


def node_stats(node):
    """R* 안의 중위 길이와 앞 간격 최댓값."""
    lens, befores = [], []
    stack = [node]
    while stack:
        here = stack.pop()
        stack.extend(here.children)
        for site, _, size, before in here.blocks:
            text = site.text.strip()
            if text and site.para.numbering is None:
                lens.append(len(text))
            if before is not None and before > 0:
                befores.append(before)
    return _median(lens), (max(befores) if befores else None)


def _blocked(info_one, median):
    """배제 관문. 두 갈래가 같은 관문을 쓴다."""
    site = info_one["site"]
    text = site.text.strip()
    if not text:
        return True
    if site.para.numbering is not None:
        return True
    if site.in_table or info_one["box"]:
        return True
    if site.para.style.key in _ROLES:
        return True
    return bool(median and len(text) > median)


def _any_bigger(one, two):
    """**논리합** — 성분 하나라도 엄격히 크면 참.

    현행의 `크다 OR 굵다` 와 같은 뜻이다. `dominates`(논리곱)로 합치면
    기준의 국소화와 **뜻의 변경**이 섞인다 — 굵지만 본문보다 작은 줄이
    후보에서 빠진다 (회의록 사례).
    """
    if one is None or two is None:
        return False
    if any(x is None for x in one) or any(x is None for x in two):
        return False
    return any(a > b for a, b in zip(one, two))


def is_candidate(info_one, node, beta, median, top_before, mode="and"):
    """후보인가. 전역 기준값을 R*(b) 안의 값으로 바꾼 것이다.

    `mode` 가 서명 신호의 뜻을 가른다.

        and  sigma2(b) > beta2(b)      모든 성분이 >= 이고 하나는 엄격히 >
        or   성분 하나라도 엄격히 >     현행의 `크다 OR 굵다` 와 같은 뜻

    간격 신호(R*(b) 안 최상위 서열) · keepNext · 번호세그먼트 · 배제
    관문은 두 갈래가 같다.
    """
    site = info_one["site"]
    if _blocked(info_one, median):
        return False
    if site.para.style.keep_next or _SEGMENT.match(site.text):
        return True
    test = H1.dominates if mode == "and" else _any_bigger
    if beta is not None and test(info_one["s2"], beta):
        return True
    before = info_one["before"]
    if before is not None and top_before is not None \
            and before > 0 and before >= top_before:
        return True
    return False



def levels_of(sigs):
    """σ2 부분 순서 → 수준. `h(σ)` 는 ≻ 로 내려가는 가장 긴 사슬의 원소 수."""
    sigs = sorted(set(sigs), key=H1._key)
    memo = {}

    def height(one):
        if one in memo:
            return memo[one]
        memo[one] = 1
        best = 1
        for other in sigs:
            if other != one and H1.dominates(one, other):
                best = max(best, 1 + height(other))
        memo[one] = best
        return best

    tall = {one: height(one) for one in sigs}
    top = max(tall.values()) if tall else 0
    return {one: top - tall[one] + 1 for one in sigs}, top


def _chain(order, level_of):
    """블록마다의 제목 사슬. 수준이 **작을수록** 위다."""
    out, stack = {}, []
    for path in order:
        here = level_of.get(path)
        if here is None:
            out[path] = tuple(p for p, _ in stack)
            continue
        while stack and stack[-1][1] >= here:
            stack.pop()
        stack.append((path, here))
    return out


def _delta(order, sizes, mine, base, head_mine, head_base):
    """경로 변화 — W(오귀속) · M(절단) · N(잡음) 의 글자 수."""
    out = collections.Counter()
    for path in order:
        if path in head_mine or path in head_base:
            continue                       # 단위는 제목이 아닌 블록이다
        size = sizes.get(path, 0)
        if not size:
            continue
        p, t = set(mine.get(path, ())), set(base.get(path, ()))
        extra, lost = p - t, t - p
        if extra & head_base:
            out["W"] += size
        if lost:
            out["M"] += size
        if extra - head_base:
            out["N"] += size
    return out


def _outside(block):
    """흐름 밖 개체인가 — 부동 그림 · 상자 · 부동 표."""
    if isinstance(block, ir0.Table):
        return block.props.get("tblPr/tblpPr") is not None
    if not isinstance(block, ir0.Paragraph):
        return False
    if getattr(block, "origin", "") == "textbox":
        return True
    if block.text.strip():
        return False
    return any(isinstance(x, ir0.Drawing) and x.anchored
               for x in block.inlines)


def _unwrap(block):
    """`w:sdt` 는 **투명한 포장**이다 (D-56). 마지막 속 블록으로 내려간다.

    실측으로 겪었다 — 내려가지 않으면 `Sdt` 에 `.props` 가 없어 4문서가
    `AttributeError` 로 멈췄다.
    """
    seen = 0
    while isinstance(block, ir0.Sdt) and block.blocks and seen < 8:
        block = block.blocks[-1]
        seen += 1
    return block


import xml.etree.ElementTree as _ET                        # noqa: E402
import zipfile as _zip                                      # noqa: E402

_W = parse.W


def after_table(path):
    """`after` 를 **before 와 같은 순서로** 합성할 재료를 읽는다.

    `styles.py` 는 `after` 를 합성하지 않으므로(`before` 만 사슬을 탄다)
    여기서 직접 읽는다 — 스타일 id → 직접 선언, `basedOn` 부모, 그리고
    `docDefaults/pPrDefault` 의 값이다. **측정 도구 안에서만** 쓴다.
    """
    own, based = {}, {}
    default = None
    try:
        with _zip.ZipFile(path) as box:
            root = _ET.fromstring(box.read("word/styles.xml"))
    except Exception:                                       # noqa: BLE001
        return own, based, default
    node = root.find(_W + "docDefaults/" + _W + "pPrDefault/"
                     + _W + "pPr/" + _W + "spacing")
    if node is not None:
        default = node.get(_W + "after")
    for style in root.findall(_W + "style"):
        ident = style.get(_W + "styleId") or ""
        spacing = style.find(_W + "pPr/" + _W + "spacing")
        if spacing is not None:
            got = spacing.get(_W + "after")
            if got is not None:
                own[ident] = got
        parent = style.find(_W + "basedOn")
        if parent is not None:
            based[ident] = parent.get(_W + "val") or ""
    return own, based, default


def _after(para, table=None):
    """실효 after — ① 문단 직접 → ② 스타일 사슬 → ③ docDefaults.

    `table` 을 주지 않으면 ① 만 본다. 음수는 명세 범위 밖이라 **미상**으로
    둔다 (`before` 와 같은 처리).
    """
    def ok(text):
        got = _stats._int(text)
        if got is None or got < 0:
            return None
        return got

    prop = para.props.get("pPr/spacing")
    if prop is not None:
        got = ok(prop.get("after", None))
        if got is not None:
            return got
    if table is None:
        return None
    own, based, default = table
    ident = getattr(para.style, "ident", "") or ""
    seen = set()
    for _ in range(8):
        if not ident or ident in seen:
            break
        seen.add(ident)
        if ident in own:
            got = ok(own[ident])
            if got is not None:
                return got
        ident = based.get(ident, "")
    return ok(default)


def gap_source(doc, want, table=None):
    """항목 2 — 보이는 간격의 원천. `want` 는 볼 블록 경로의 집합."""
    out = []
    skipped = 0
    for pos, block in enumerate(doc.body):
        path = "%s[%d]" % (TOP, pos)
        if path not in want or not isinstance(block, ir0.Paragraph):
            continue
        blanks = 0
        prev = None
        for back in range(pos - 1, -1, -1):
            cand = _unwrap(doc.body[back])
            if _outside(cand):
                skipped += 1
                continue
            if isinstance(cand, ir0.Paragraph) and not cand.text.strip():
                blanks += 1
                continue
            prev = cand
            break
        if prev is None:
            after, kind = None, "앞이 없음"
        elif isinstance(prev, ir0.Paragraph):
            after, kind = _after(prev, table), None
        else:
            # 표, 그리고 속이 빈 `w:sdt` 포장. 둘 다 앞 문단의 `after` 가
            # 없다 — 셀 안 문단의 `after` 는 셀 안쪽 여백이라 표 아래
            # 간격에 들어가지 않는다 (지시)
            after, kind = None, "앞이 표"
        before = _stats.space_before(block)
        if kind is None:
            has = (bool(before), bool(after), blanks > 0)
            kind = {(0, 0, 0): "없음", (1, 0, 0): "before만",
                    (0, 1, 0): "after만", (0, 0, 1): "빈 문단만"}.get(
                        tuple(int(x) for x in has), "섞임")
        out.append((path, kind, before, after, blanks))
    return out, skipped


def measure(path):
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    stat = labels.stats
    if stat is None:
        return None
    miss = collections.Counter()
    root, flow_of, cut, kinds, sites = build_tree(doc, labels)
    info = populate(doc, root, flow_of, sites, stat, doc.default_size, miss)

    flow = [s for s in sites
            if s.container == "body"
            and not info[s.path]["box"] and s.text.strip()]
    beta3 = H1.mode_signature([(info[s.path]["s3"], len(s.text))
                               for s in flow])

    # 후보 판정 — 판정은 여기서 **한 번만** 한다
    cand = {"and": {}, "or": {}}
    inherit, depths = 0, collections.Counter()
    detail = {}
    for site in flow:
        one = info[site.path]
        node, depth = star(one)
        if depth:
            inherit += 1
            depths[depth] += 1
        median, top_before = node_stats(node) if node else (0, None)
        beta2 = beta_of(node, one)
        detail[site.path] = (one["s2"], beta2,
                             node.key if node else "",
                             node.kind if node else "")
        for mode in ("and", "or"):
            if is_candidate(one, node, beta2, median, top_before, mode):
                cand[mode][site.path] = one["s2"]

    ladder, tall, free = {}, {}, {}
    for mode in ("and", "or"):
        ladder[mode], tall[mode] = levels_of(cand[mode].values())
        free[mode] = {q: ladder[mode][s] for q, s in cand[mode].items()}

    now = {h.path: h.level for h in labels.headings}
    visible = set()
    for item in labels.headings:
        if item.source != "declared":
            continue
        one = info.get(item.path)
        if one is not None and beta3 is not None and one["s3"] != beta3:
            visible.add(item.path)
    keep = {}
    for mode in ("and", "or"):
        here = dict(free[mode])                            # (가) 선언 존중
        for path_ in list(here):
            if path_ in visible:
                here.pop(path_)
        for path_ in visible:
            if path_ in now:
                here[path_] = now[path_]
        keep[mode] = here

    order = [s.path for s in sites if s.container == "body"
             and not info[s.path]["box"]]
    sizes = {s.path: len(s.text) for s in sites}
    decl = {h.path: h.level for h in labels.headings
            if h.source == "declared"}
    plan = {"now": now, "decl": decl,
            "keep_and": keep["and"], "free_and": free["and"],
            "keep_or": keep["or"], "free_or": free["or"]}
    chains = {k: _chain(order, v) for k, v in plan.items()}
    heads = {k: set(v) for k, v in plan.items()}

    # H-1 의 문서 분류를 **여기서 바로** 낸다 — 다시 파싱하지 않는다.
    # (다) 는 σ2, (라) 는 σ3 기준이다 (지시)
    rows = []
    for item in labels.headings:
        if item.source != "declared":
            continue
        one = info.get(item.path)
        if one is None:
            continue
        got = _headings.declared_tier(one["site"])
        if got is None or got[0] == H1.NOT_A_HEADING:
            continue
        rows.append((item.path, got[0], got[1], one["s3"],
                     one["site"].text.strip()[:40], one["s2"]))
    s3p = H1.symptoms(rows, beta3, 3, H1.dominates)
    s2p = H1.symptoms(rows, beta3[:2] if beta3 else None, 5, H1.dominates)
    if not rows:
        kind = "선언없음"
    elif s2p["inverted"] or s3p["unseen"]:
        kind = "충돌"
    elif s3p["many"] or s3p["shared"]:
        kind = "정보추가"
    else:
        kind = "일관"

    want = set()
    for one in plan.values():
        want |= set(one)
    _after_tab = after_table(path)
    gaps, skipped = gap_source(doc, {p for p in want if "." not in p
                                     and "sdt" not in p},
                               _after_tab)
    return dict(path=path, group=H1.group_of(path), now=now, keep=keep,
                free=free, decl=decl, chains=chains, heads=heads,
                order=order, sizes=sizes, tall=tall, kinds=kinds,
                texts={s.path: s.text.strip().replace("\t", " ")[:52]
                       for s in sites},
                segs=len(root.children), inherit=inherit,
                depths=depths, gaps=gaps, skipped=skipped,
                flow=len(flow), plan=plan, detail=detail,
                after_default=_after_tab[2], stat=stat,
                default_size=doc.default_size,
                cand={k: len(v) for k, v in cand.items()}, kind=kind,
                inverted2=len(s2p["inverted"]),
                unseen3=len(s3p["unseen"]))


def report(rows, args, broke):
    order = ("골든", "우리", "외부", "증인")
    print("# H-2 · 통계 재귀로 다시 추론하기")
    print()
    print("문서 %d개 · 파싱 실패 %d개 · 씨앗 %d"
          % (len(rows), len(broke), args.seed))
    print("모집단은 **제외**(흐름 블록만) 하나다 — 지시로 '포함' 변형을 뺐다.")
    print("변형은 **(가) 선언 존중 · (나) 선언 무시** 둘이다.")
    print()

    print("## 1. 문서 전역 기준값과 이번에 바꾼 것")
    print()
    print("전부 `dla/stats.py:measure` 한 곳에서 나오고 **모집단이 같다** —")
    print("`walk.paragraphs` → `_outside_box` → `measure:142` 의 "
          "`not in_table`.")
    print("즉 흐름 문단(표 밖 · 상자 밖)이다. 항목 사이에 모집단 차이가 없다.")
    print()
    print("%-14s %-24s %s" % ("이름", "코드", "이번에"))
    print("%-14s %-24s %s" % ("body_size", "stats.py:146-160",
                              "σ2 ≻ β2 로 흡수"))
    print("%-14s %-24s %s" % ("median_len", "stats.py:163-165",
                              "R*(b) 안의 중위 길이로"))
    print("%-14s %-24s %s" % ("size_tiers", "stats.py:167-168",
                              "**판정에서 안 읽는다** — 그대로"))
    print("%-14s %-24s %s" % ("space_tiers", "stats.py:169-170",
                              "R*(b) 안의 최상위 서열로"))
    print()
    print("'전체가 굵음'·'본문보다 큼'·'간격 최상위' 셋 가운데 앞 둘은")
    print("`σ2(b) ≻ β2(b)` 로 합치고, 간격은 **R*(b) 안의 최상위 서열**로")
    print("따로 둔다 (지시). `keepNext`·번호세그먼트는 그대로다.")
    print()

    print("## 2. 상속 — R*(b) 가 b 의 부모가 아닌 경우")
    print()
    total = sum(g["inherit"] for g in rows)
    docs = sum(1 for g in rows if g["inherit"])
    print("상속이 일어난 블록 **%d개 · %d문서**" % (total, docs))
    deep = collections.Counter()
    for got in rows:
        deep.update(got["depths"])
    for depth in sorted(deep):
        print("   깊이 %d  %6d개" % (depth, deep[depth]))
    print()

    print("## 3. 흐름 조각")
    print()
    print("포함/제외 두 변형은 **지시로 '포함' 을 빼** 하나만 남았다 —")
    print("이 절은 조각 경계의 분포로 대신한다.")
    print()
    kinds = collections.Counter()
    for got in rows:
        kinds.update(got["kinds"])
    print("%-18s %10s" % ("경계 종류", "건수"))
    for key in sorted(kinds):
        print("%-18s %10d" % (key, kinds[key]))
    print()
    segs = sum(g["segs"] for g in rows)
    print("흐름 조각 **%d개** · 문서당 중위 %d"
          % (segs, _median([g["segs"] for g in rows])))
    print("스타일 사슬의 `pageBreakBefore` 는 **쓰지 않았다** (지시).")
    print()

    print("## 4. 교차표 — 현행 × 네 변형")
    print()
    print("논리곱 = σ2 ≻ β2 (모든 성분 ≥, 하나는 >) · "
          "논리합 = 성분 하나라도 >")
    print()
    pairs = (("keep_and", "논리곱 (가) 선언 존중"),
             ("free_and", "논리곱 (나) 선언 무시"),
             ("keep_or", "**논리합** (가) 선언 존중"),
             ("free_or", "**논리합** (나) 선언 무시"))
    for key, title in pairs:
        print("### %s" % title)
        print()
        print("%-6s %10s %10s %10s %10s"
              % ("집단", "둘 다", "현행만", "변형만", "둘 다 아님"))
        for name in order:
            part = [g for g in rows if g["group"] == name]
            if not part:
                continue
            both = only_now = only_new = neither = 0
            for got in part:
                now, new_ = set(got["plan"]["now"]), set(got["plan"][key])
                flow = set(got["order"])
                both += len(now & new_)
                only_now += len(now - new_)
                only_new += len(new_ - now)
                neither += len(flow - now - new_)
            print("%-6s %10d %10d %10d %10d"
                  % (name, both, only_now, only_new, neither))
        print()

    print("## 5. 수준 개수 H")
    print()
    print("%-10s %s" % ("", "H 분포 (문서 수)"))
    for mode, title in (("and", "논리곱"), ("or", "논리합")):
        tall = collections.Counter(g["tall"][mode] for g in rows)
        print("%-10s %s" % (title, " · ".join(
            "H=%d:%d" % (k, tall[k]) for k in sorted(tall))))
        print("%-10s H>=7 인 문서 **%d개**"
              % ("", sum(v for k, v in tall.items() if k >= 7)))
    nowtall = collections.Counter(
        len(set(g["plan"]["now"].values())) for g in rows)
    print("%-10s %s" % ("현행", " · ".join(
        "L=%d:%d" % (k, nowtall[k]) for k in sorted(nowtall))))
    print()
    for mode, title in (("and", "논리곱"), ("or", "논리합")):
        gap = collections.Counter()
        for got in rows:
            gap[got["tall"][mode]
                - len(set(got["plan"]["now"].values()))] += 1
        print("%s − 현행 : %s" % (title, " · ".join(
            "%+d:%d" % (k, gap[k]) for k in sorted(gap))))
    print()

    print("## 6. 경로 변화 — W(오귀속) · M(절단) · N(잡음) 의 글자 수")
    print()
    print("%-38s %10s %10s %10s" % ("기준 / 대상", "W", "M", "N"))
    plans = []
    for key, short in (("keep_and", "논리곱(가)"), ("free_and", "논리곱(나)"),
                       ("keep_or", "논리합(가)"), ("free_or", "논리합(나)")):
        plans.append(("외부 전체: 현행 → %s" % short, "외부", "now", key))
    plans.append(("선언 일관 외부: 선언 → 논리합(나)", "일관", "decl",
                  "free_or"))
    for key, short in (("keep_and", "논리곱(가)"), ("keep_or", "논리합(가)"),
                       ("free_or", "논리합(나)")):
        plans.append(("골든 4: 현행 → %s" % short, "골든", "now", key))
    for title, scope, base, mine in plans:
        acc = collections.Counter()
        for got in rows:
            if scope == "일관":
                if got["group"] != "외부" or got["kind"] != "일관":
                    continue
            elif got["group"] != scope:
                continue
            acc.update(_delta(got["order"], got["sizes"],
                              got["chains"][mine], got["chains"][base],
                              got["heads"][mine], got["heads"][base]))
        print("%-38s %10d %10d %10d"
              % (title, acc["W"], acc["M"], acc["N"]))
    print()
    print("정답 표본 기준은 **사람 판정이 끝난 뒤**에 낸다.")
    print()

    print("## 7. 예시")
    print()
    print("### 골든에서 **(가) 에서만** 제목이 된 블록 — 전부 낸다")
    print()
    for got in rows:
        if got["group"] != "골든":
            continue
        for path_ in sorted(set(got["plan"]["keep_or"])
                            | set(got["plan"]["keep_and"])
                            - set(got["plan"]["now"])):
            if path_ in got["plan"]["now"]:
                continue
            s2, beta2, key, kind = got["detail"].get(
                path_, (None, None, "", ""))
            print("   %-24s %-14s σ2=%s β2=%s R*=%s(%s)"
                  % (os.path.basename(got["path"])[:24], path_,
                     H1._sig(s2), H1._sig(beta2), key or "(문서)", kind))
            print("      %r" % got["texts"].get(path_, ""))
    print()
    only_now = [(g, p) for g in rows
                for p in set(g["plan"]["now"]) - set(g["plan"]["free_or"])]
    only_new = [(g, p) for g in rows
                for p in set(g["plan"]["free_or"]) - set(g["plan"]["now"])]
    for title, pool in (("현행에서만 제목", only_now),
                        ("논리합 (나) 에서만 제목", only_new)):
        print("### %s — %d개 중 5개" % (title, len(pool)))
        print()
        for got, path_ in H1._sample(pool, 5, args.seed):
            here = got["order"].index(path_) if path_ in got["order"] else -1
            print("   %-26s %-16s" % (os.path.basename(got["path"])[:26],
                                      path_))
            for step in (-1, 0, 1):
                at = here + step
                if here < 0 or at < 0 or at >= len(got["order"]):
                    continue
                near = got["order"][at]
                print("      %s %-16s %r"
                      % ("→" if step == 0 else " ", near,
                         got["texts"].get(near, "")))
        print()


    print("## 항목 2 · 보이는 간격의 원천 (기록만)")
    print()
    print("`after` 를 **`before` 와 같은 순서로 합성했다** — ① 문단 직접")
    print("→ ② 스타일 사슬(`basedOn`) → ③ `docDefaults/pPrDefault`.")
    print("`styles.py` 는 `after` 를 합성하지 않으므로 이 도구가 직접 읽는다.")
    print("음수는 명세 범위 밖이라 미상으로 둔다 (`before` 와 같은 처리).")
    hit = sum(1 for g in rows if g.get("after_default") is not None)
    print("`pPrDefault` 에 `after` 가 있는 문서 **%d개**" % hit)
    print()
    print("%-6s %8s %8s %8s %10s %8s %8s %8s"
          % ("집단", "before만", "after만", "빈문단만", "섞임", "없음",
             "앞이표", "앞없음"))
    keys = ("before만", "after만", "빈 문단만", "섞임", "없음",
            "앞이 표", "앞이 없음")
    for name in order:
        part = [g for g in rows if g["group"] == name]
        if not part:
            continue
        count = collections.Counter()
        for got in part:
            for _, kind, _, _, _ in got["gaps"]:
                count[kind] += 1
        print("%-6s %8d %8d %8d %10d %8d %8d %8d"
              % ((name,) + tuple(count[k] for k in keys)))
    print()
    print("흐름 밖 개체를 건너뛴 건수 **%d**"
          % sum(g["skipped"] for g in rows))
    print()
    for path_, why in broke:
        print("실패 %s — %s" % (path_, why))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="h2_recur")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)
    rows, broke = [], []
    for path in args.paths:
        try:
            got = measure(path)
        except Exception as exc:                            # noqa: BLE001
            broke.append((path, "%s: %s" % (type(exc).__name__, exc)))
            continue
        if got is not None:
            rows.append(got)
    report(rows, args, broke)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
