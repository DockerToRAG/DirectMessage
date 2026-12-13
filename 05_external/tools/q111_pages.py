# -*- coding: utf-8 -*-
"""Q-111 — 쪽 계산 사전 측정: 문서마다의 원자료 (M0 · M1 · M2 · M3 흔들기).

측정 전용이다. 제품·검사기·정답지를 바꾸지 않는다. 사본(`--src`)의 제품을
import 하고, 모형 변경은 **이 도구 안에서** 제품 함수를 잠깐 바꿔 끼워 잰다
(`heights.frames` · `heights.em_ratio`). 끝나면 원래 함수로 되돌린다.

    python3 -B q111_pages.py --src <사본/03_src> --tree <묶음 해시> \\
        <경로 목록> <출력 .jsonl>

## 무엇을 적나 (문서 한 줄)

- 독립 신호 — `<Pages>`·`<Characters>`(app.xml), 머리말·꼬리말 `NUMPAGES`
  결과(원문에서 읽는다 · `q111_common`)
- 우리 글자 셈 — 본문 문단(표 칸 · `sdt` · 펼친 글상자 포함)의 공백 아닌
  글자 수. 글상자를 뺀 셈도 함께 적는다
- 기준(M0) — `pipeline.run(order=D0,P0,P1)` 의 `Verdict` 와 `P₀`·`P₁` 쪽 수
- M1 — 쪽 높이 `H` 에 머리말·꼬리말 높이를 넣어 `refine` 을 다시 돈 결과.
  ㉮ 활성 종류(기본 · `titlePg` 면 첫 쪽 · `evenAndOddHeaders` 면 짝수 쪽)
  가운데 최대 · ㉯ 기본 것 · ㉮′ 참조된 종류 전부 가운데 최대 · ㉰ 쪽마다 `H`
  (`refine_per_page` — 재기만 한다) · (곁) ㉮ 에서 글상자 블록을 뺀 높이
- M3 — 글자 폭 비율 ×0.9 · ×0.95 · ×1.05 · ×1.1 과 `A`=1.0 으로 다시 돈 결과
- M2 — 캐시 경계 사이 구간마다 추정기가 더 있다고 보는 쪽 수(구간 여유)

## 분모

목록의 문서 가운데 `parse.parse` 가 읽는 것. 못 읽는 문서는 `error` 줄로
남긴다 — 빠뜨리지 않는다.

## 한 방향만 보는 곳

- **M2 의 구간 여유는 "더 있다" 쪽만 센다** (`max(0, 추정 − 알려진 것)`).
  추정기가 구간에 쪽이 **적다**고 보는 경우는 `under` 로 따로 적지만 보충안은
  더하기만 하므로(D-36) 그 수는 판정에 쓰지 않는다.
- 쪽 수 오차는 부호를 가진 채로 적는다 — 방향을 접지 않는다.

## 출력에 닿는가

`[Page_n]` 은 `materialize._carry_pages` 가 `P₁` 쪽 라벨에서만 만든다
(`page` 와 `page_span`). 그 함수의 투영을 여기서 같은 규칙으로 다시 계산해
기준과 견준다 (`carry`). 투영이 같으면 출력 바이트가 같다 — 다른 소비자가
없다(`__main__.convert` 만 `pages1` 을 넘긴다). **거꾸로는 아니다** — 투영이
바뀌어도 바이트가 같은 문서가 있다(표식이 출력에 나오지 않는 블록 · F-66).
그래서 "출력에 닿는 문서 수" 는 `q111_render.py` 의 **바이트 대조**를 쓴다.
"""

import sys

from q111_common import take_src

SRC, TREE, ARGV = take_src(sys.argv)

import collections  # noqa: E402
import dataclasses  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import zipfile  # noqa: E402

import q111_common as C  # noqa: E402

C.check_import(SRC)

from word2md import ir0, parse  # noqa: E402
from word2md.dla import heights as H  # noqa: E402
from word2md.dla import pages as PG  # noqa: E402
from word2md.dla import pipeline as PL  # noqa: E402

FACTORS = (0.9, 0.95, 1.05, 1.1)
ORIG_FRAMES = H.frames
ORIG_EM = H.em_ratio


def _blk(bound):
    return int(bound.block[len("body["):-1])


def walk_paras(blocks):
    """본문 블록의 문단 — 표 칸과 `sdt` 안까지. 인라인 `sdt` 는 `.text` 가 덮는다."""
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            yield block
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    for para in walk_paras(cell.blocks):
                        yield para
        elif isinstance(block, ir0.Sdt):
            for para in walk_paras(block.blocks):
                yield para


def our_chars(doc, textbox):
    """공백이 아닌 글자 수. `textbox` 가 거짓이면 펼친 글상자 블록을 뺀다."""
    total = 0
    for block in doc.body:
        if not textbox and getattr(block, "origin", "") == "textbox":
            continue
        for para in walk_paras([block]):
            total += sum(1 for ch in para.text if not ch.isspace())
    return total


def carry(pages1):
    """`materialize._carry_pages` 의 투영 — 블록 경로 → (page, page_span)."""
    opens = {}
    previous = 0
    for label in pages1:
        extra = []
        if label.page > previous:
            extra.append(("page", str(label.page)))
        if label.span[1] > label.span[0]:
            extra.append(("page_span", "%d-%d" % label.span))
        if extra:
            opens[label.path] = tuple(extra)
        previous = max(previous, label.page)
    return opens


def carry_diff(one, two):
    """두 투영에서 값이 다른 블록 수."""
    keys = set(one) | set(two)
    return sum(1 for key in keys if one.get(key) != two.get(key))


def frames_from(section_frames):
    """절마다의 `Frame` 열로 `heights.frames` 와 **같은 배정**을 하는 함수."""
    def frames(doc):
        out = {}
        ordered = [(i, s) for i, s in enumerate(doc.sections) if s.at >= 0]
        tail = next(((i, s) for i, s in enumerate(doc.sections) if s.at < 0),
                    None)
        for index in range(len(doc.body)):
            found = next(((i, s) for i, s in ordered if index <= s.at), None)
            if found is None:
                found = tail
            if found is not None:
                out[index] = section_frames[found[0]]
        return out
    return frames


def run_refine(doc, bounds0, scale, frames_fn=None, em_fn=None):
    """`pages.refine` 를 잠깐 바꿔 끼운 함수로 돈다. 끝나면 되돌린다."""
    try:
        if frames_fn is not None:
            H.frames = frames_fn
        if em_fn is not None:
            H.em_ratio = em_fn
        return PG.refine(doc, bounds0, scale)
    finally:
        H.frames = ORIG_FRAMES
        H.em_ratio = ORIG_EM


def scaled_em(factor):
    def em(ch, ambiguous=0.5):
        return factor * ORIG_EM(ch, ambiguous)
    return em


# ── M1 — 머리말·꼬리말 높이 ────────────────────────────────────────────


def hf_heights(doc, scale, rels):
    """절마다 `{header|footer: {종류: (높이, 글상자 뺀 높이, 경로)}}`.

    **물려받기**: 절이 어떤 종류의 참조를 두지 않으면 앞 절의 같은 종류를
    쓴다 (ECMA-376 §17.10.5). 첫 절에 없으면 그 종류는 없다.

    폭은 **단으로 나누지 않은** 본문 폭(`pgSz.w − left − right`)이다 —
    머리말은 다단을 따르지 않는다.
    """
    parts = {part.name: part for part in doc.parts}
    current = {"header": {}, "footer": {}}
    inherited = 0
    out = []
    for section in doc.sections:
        page_w, page_h = section.page
        width = (page_w.value - H._margin(section, "left")
                 - H._margin(section, "right"))
        box = H.Frame(height=max(page_h.value, 1), width=max(width, 1),
                      columns=1, usable=True)
        for kind, refs in (("header", section.header_refs),
                           ("footer", section.footer_refs)):
            own = set()
            for typ, rid in refs:
                current[kind][typ or "default"] = rels.target(rid).path
                own.add(typ or "default")
            if set(current[kind]) - own:
                inherited += 1
        here = {}
        for kind in ("header", "footer"):
            here[kind] = {}
            for typ, path in sorted(current[kind].items()):
                part = parts.get(path)
                if part is None:
                    here[kind][typ] = (0, 0, path)
                    continue
                full = H.block_height(part.blocks, box, scale)
                bare = H.block_height(
                    [b for b in part.blocks
                     if getattr(b, "origin", "") != "textbox"], box, scale)
                here[kind][typ] = (full, bare, path)
        out.append(here)
    return out, inherited


def active_kinds(titlepg, evenodd):
    kinds = ["default"]
    if titlepg:
        kinds.append("first")
    if evenodd:
        kinds.append("even")
    return kinds


def m1_frame(section, hf, mode, titlepg, evenodd, use_textbox=True):
    """`실효 위 = max(top, header + 머리말 높이)` 꼴로 `H` 를 줄인 `Frame`.

    `mode` — `max`(㉮ 활성 종류 가운데 최대) · `default`(㉯ 기본 것) ·
    `max_all`(㉮′ 참조된 종류 전부 가운데 최대 — `titlePg`·`evenAndOddHeaders`
    가 꺼져 보이지 않는 종류까지 넣는 글자 그대로의 읽기).
    폭은 `heights.frame` 과 같은 식이다 — `H` 만 바뀐다.
    """
    pick = 0 if use_textbox else 1

    def tall(kind):
        got = hf[kind]
        if mode == "default":
            return got["default"][pick] if "default" in got else 0
        if mode == "max_all":
            return max((v[pick] for v in got.values()), default=0)
        kinds = [k for k in active_kinds(titlepg, evenodd) if k in got]
        return max((got[k][pick] for k in kinds), default=0)

    page_w, page_h = section.page
    top = H._margin(section, "top")
    bottom = H._margin(section, "bottom")
    eff_top = max(top, H._margin(section, "header") + tall("header"))
    eff_bottom = max(bottom, H._margin(section, "footer") + tall("footer"))
    height = page_h.value - eff_top - eff_bottom
    body = page_w.value - H._margin(section, "left") - H._margin(section,
                                                                 "right")
    columns = max(section.columns, 1)
    width = (body - section.gutter * (columns - 1)) // columns
    return H.Frame(height=max(height, 1), width=max(width, 1),
                   columns=columns,
                   usable=page_h.value > 0 and height > 0 and width > 0), \
        (eff_top - top, eff_bottom - bottom)


def inactive_taller(hf, titlepg, evenodd):
    """활성이 아닌 종류(참조만 있고 보이지 않는 것)가 활성 최대보다 높은가."""
    for kind in ("header", "footer"):
        got = hf[kind]
        act = [k for k in active_kinds(titlepg, evenodd) if k in got]
        best = max((got[k][0] for k in act), default=0)
        if any(got[k][0] > best for k in got if k not in act):
            return True
    return False


def sec_index(doc):
    """block 번호 → 절 색인. `heights.frames` 와 같은 배정이다."""
    out = {}
    ordered = [(i, s) for i, s in enumerate(doc.sections) if s.at >= 0]
    tail = next(((i, s) for i, s in enumerate(doc.sections) if s.at < 0),
                None)
    for index in range(len(doc.body)):
        found = next(((i, s) for i, s in ordered if index <= s.at), None)
        if found is None:
            found = tail
        if found is not None:
            out[index] = found[0]
    return out


def refine_per_page(doc, bounds0, scale, limits, titlepg, evenodd):
    """㉰ — **쪽마다** `H` 가 다른 모형. `refine` 의 추정 갈래만 다시 짠다.

    `limits[절] = {"default": H, "first": H, "even": H}`. 절의 첫 쪽은
    `titlePg` 면 `first`, 짝수 쪽은 `evenAndOddHeaders` 면 `even`, 그 밖은
    `default` 다. 쪽 번호는 채우기 안의 `page_no` 다 (블록 안 넘김 포함).

    **고르지 않는다** — 카드가 "재기만 한다" 고 했다. `CE` 는 내지 않는다:
    `r = 누적 mod H` 꼴이 절마다 `H` 하나를 전제한다.

    경계 수집 · 쪽 다시 매기기 · `PageLabel` 만들기는 `pages.refine` 의 줄을
    그대로 옮겼다. `limits` 가 절마다 상수면 제품과 **같은 `pages1`** 을 내야
    한다 — `measure` 가 그 점검(`selfcheck_pp`)을 한다.
    """
    tall = H.heights(doc, scale)
    box = H.frames(doc)
    owner = sec_index(doc)
    # 제품의 `count` 와 같게 — 경계 확률 열은 body[1] 부터다
    truth_count = len({_blk(b) for b in bounds0
                       if b.inside == 0 and b.source == "cached"
                       and _blk(b) >= 1})
    head = {_blk(b) for b in bounds0 if b.inside == 0}
    usable = all(f.usable for f in box.values()) if box else False
    extra = []
    if not truth_count and usable:
        page_no = 1
        filled = 0
        first_page = {}

        def limit_of(index, page):
            sec = owner.get(index)
            if sec is None:
                return 1
            got = limits[sec]
            if titlepg[sec] and page == first_page.get(sec):
                return got["first"]
            if evenodd and page % 2 == 0:
                return got["even"]
            return got["default"]

        for index in range(len(doc.body)):
            if index in head:
                filled = 0
                page_no = max(page_no,
                              next(b.page for b in bounds0
                                   if b.inside == 0
                                   and b.block == "body[%d]" % index))
            sec = owner.get(index)
            if sec is not None and sec not in first_page:
                first_page[sec] = page_no
            limit = limit_of(index, page_no)
            if index not in head and filled and \
                    filled + tall[index] > limit:
                page_no += 1
                extra.append(PG.Boundary(
                    block="body[%d]" % index, inside=0, page=page_no,
                    source="estimated", sources=("per-page",)))
                filled = 0
                limit = limit_of(index, page_no)
            filled += tall[index]
            while filled > limit:
                filled -= limit
                page_no += 1
                limit = limit_of(index, page_no)

    merged = tuple(sorted(
        tuple(bounds0) + tuple(extra),
        key=lambda b: (int(b.block[len("body["):-1]), b.inside)))
    page_no = 1
    renumber = []
    for item in merged:
        page_no = PG._advance(page_no,
                              PG._kind_of([(item.source, item.evidence)]))
        renumber.append(dataclasses.replace(item, page=page_no))
    opened = {b.block: b for b in renumber if b.inside == 0}
    pages1 = []
    page_no = 1
    for index in range(len(doc.body)):
        path = "body[%d]" % index
        if path in opened:
            page_no = opened[path].page
            source = opened[path].source
        elif pages1:
            source = pages1[-1].source
        else:
            source = "schema"
        inside = [b for b in renumber if b.block == path and b.inside]
        end = inside[-1].page if inside else page_no
        pages1.append(PG.PageLabel(path=path, page=page_no,
                                   span=(page_no, end), source=source))
        page_no = end
    return tuple(pages1), len(extra)


def m1_limits(section, hf, use_textbox=True):
    """㉰ 의 재료 — 종류마다의 `H`. 없는 종류는 높이 0 으로 본다."""
    pick = 0 if use_textbox else 1
    out = {}
    page_w, page_h = section.page
    for typ in ("default", "first", "even"):
        hh = hf["header"][typ][pick] if typ in hf["header"] else 0
        fh = hf["footer"][typ][pick] if typ in hf["footer"] else 0
        eff_top = max(H._margin(section, "top"),
                      H._margin(section, "header") + hh)
        eff_bottom = max(H._margin(section, "bottom"),
                         H._margin(section, "footer") + fh)
        out[typ] = max(page_h.value - eff_top - eff_bottom, 1)
    return out


# ── M2 — 구간 여유 ────────────────────────────────────────────────────


def capacity(doc, bounds0, scale):
    """캐시·선언 경계 사이 구간마다 추정기가 보는 쪽 넘김.

    `refine` 의 채우기와 같은 규칙이다 — 구간 머리에서 0 으로 시작하고,
    블록이 넘치면 그 블록 머리에 경계(`head`), 한 블록이 쪽을 넘으면 블록 안
    넘김(`within`)이다. 구간 안에 이미 있는 블록 안 경계(`known` — 블록 중간
    캐시 · 수동 나눔)를 뺀 것이 **여유**다.
    """
    tall = H.heights(doc, scale)
    box = H.frames(doc)
    size = len(doc.body)
    heads = sorted({_blk(b) for b in bounds0 if b.inside == 0})
    inside = collections.Counter(_blk(b) for b in bounds0 if b.inside > 0)
    cuts = sorted(set([0] + heads + [size]))
    rows = []
    for start, end in zip(cuts, cuts[1:]):
        filled = 0
        head = within = 0
        for index in range(start, end):
            limit = box.get(index, H.Frame(height=1, width=1)).height
            if filled and filled + tall[index] > limit:
                head += 1
                filled = 0
            filled += tall[index]
            while filled > limit:
                filled -= limit
                within += 1
        known = sum(inside[i] for i in range(start, end))
        surplus = max(0, head + within - known)
        rows.append({"start": start, "end": end, "head": head,
                     "within": within, "known": known, "surplus": surplus,
                     "surplus_head": min(head, surplus),
                     "under": max(0, known - head - within)})
    return rows


# ── 문서 하나 ─────────────────────────────────────────────────────────


def verdict_row(pages1, told, base_carry):
    return {"pages": told.pages, "ce": told.ce, "kind": told.provenance,
            "added": told.added, "usable": told.geometry,
            "changed": carry_diff(base_carry, carry(pages1))}


def measure(path):
    rec = {"path": path, "name": os.path.basename(path)}
    with zipfile.ZipFile(path) as zf:
        rec["app"] = C.app_values(zf)
        rec["numpages"] = C.numpages(zf)
        rec["evenodd"] = C.evenodd(zf)
        titlepg = C.title_pages(zf)
        rec["raw_lrpb"] = C.raw_lrpb(zf)
    doc = parse.parse(path)
    rels = parse._RELS                      # 이 문서의 관계 (parse 직후)
    labels = PL.run(doc, order=("D0", "P0", "P1"))
    scale = H.Scale(stat=labels.stats, default_size=doc.default_size)
    told = labels.verdict

    rec["chars"] = our_chars(doc, True)
    rec["chars_notb"] = our_chars(doc, False)
    rec["blocks"] = len(doc.body)
    rec["marks"] = sum(len(p.page_marks) for p in walk_paras(doc.body))
    rec["p0_pages"] = max((m.span[1] for m in labels.pages0), default=1)
    rec["base"] = {"pages": told.pages, "ce": told.ce, "tau": told.tau,
                   "rate": told.rate, "kind": told.provenance,
                   "cached": told.cached, "added": told.added,
                   "usable": told.geometry}
    base_carry = carry(labels.pages1)

    # ── 다시 구현한 배정이 제품과 같은가 (도구 자체 점검) ──
    plain = [H.frame(s) for s in doc.sections]
    same = frames_from(plain)(doc) == ORIG_FRAMES(doc)
    again = run_refine(doc, labels.bounds0, scale,
                       frames_fn=frames_from(plain))
    rec["selfcheck"] = bool(same and again[0] == labels.pages1
                            and again[2] == told)

    # ── 절 기하 ──
    secs = []
    for section in doc.sections:
        secs.append({k: H._margin(section, k)
                     for k in ("top", "bottom", "header", "footer")})
        secs[-1]["h"] = section.page[1].value
        secs[-1]["has"] = sorted(k for k in ("top", "bottom", "header",
                                             "footer")
                                 if k in section.margins)
    rec["sections"] = secs
    rec["titlepg"] = titlepg
    rec["titlepg_aligned"] = len(titlepg) == len(doc.sections)
    if not rec["titlepg_aligned"]:
        titlepg = [False] * len(doc.sections)

    # ── 글상자 블록이 절 자리(`Section.at`)보다 앞에 있는가 (곁가지) ──
    tb_before = 0
    for section in doc.sections:
        if section.at < 0:
            continue
        tb_before = max(tb_before, sum(
            1 for b in doc.body[:section.at + 1]
            if getattr(b, "origin", "") == "textbox"))
    rec["textbox_before_sect"] = tb_before

    # ── M1 ──
    hf, inherited = hf_heights(doc, scale, rels)
    rec["hf"] = [{kind: {t: list(v) for t, v in got[kind].items()}
                  for kind in got} for got in hf]
    rec["hf_inherited"] = inherited
    rec["inactive_taller"] = any(
        inactive_taller(hf[i], titlepg[i], rec["evenodd"])
        for i in range(len(doc.sections)))
    rec["m1"] = {}
    for mode, use_tb, key in (("max", True, "max"),
                              ("default", True, "default"),
                              ("max_all", True, "max_all"),
                              ("max", False, "max_notb")):
        made = [m1_frame(s, hf[i], mode, titlepg[i], rec["evenodd"], use_tb)
                for i, s in enumerate(doc.sections)]
        pushes = [m[1] for m in made]
        pages1, _, got = run_refine(doc, labels.bounds0, scale,
                                    frames_fn=frames_from([m[0]
                                                           for m in made]))
        row = verdict_row(pages1, got, base_carry)
        row["push_top"] = max((p[0] for p in pushes), default=0)
        row["push_bottom"] = max((p[1] for p in pushes), default=0)
        row["h_ratio"] = min(
            (m[0].height / float(f.height)
             for m, f in zip(made, plain) if f.usable), default=1.0)
        rec["m1"][key] = row

    # ── ㉰ 쪽마다 H — 먼저 상수 H 로 제품과 같은지 본다 ──
    flat = [{t: f.height for t in ("default", "first", "even")}
            for f in plain]
    same_pp, _ = refine_per_page(doc, labels.bounds0, scale, flat, titlepg,
                                 rec["evenodd"])
    rec["selfcheck_pp"] = same_pp == labels.pages1
    limits = [m1_limits(s, hf[i]) for i, s in enumerate(doc.sections)]
    pages_pp, added_pp = refine_per_page(doc, labels.bounds0, scale, limits,
                                         titlepg, rec["evenodd"])
    rec["m1"]["perpage"] = {
        "pages": max((m.span[1] for m in pages_pp), default=1),
        "added": added_pp, "changed": carry_diff(base_carry,
                                                 carry(pages_pp))}

    # ── M3 ──
    rec["m3"] = {}
    for factor in FACTORS:
        pages1, _, got = run_refine(doc, labels.bounds0, scale,
                                    em_fn=scaled_em(factor))
        rec["m3"]["x%s" % factor] = verdict_row(pages1, got, base_carry)
    wide = dataclasses.replace(scale, ambiguous=1.0)
    pages1, _, got = run_refine(doc, labels.bounds0, wide)
    rec["m3"]["A1.0"] = verdict_row(pages1, got, base_carry)

    # ── M2 ──
    if told.geometry:
        rec["cap"] = capacity(doc, labels.bounds0, scale)
    else:
        rec["cap"] = None
    return rec


def main():
    if len(ARGV) != 3:
        raise SystemExit("쓰는 법: q111_pages.py --src S --tree T 목록 출력")
    paths = C.read_paths(ARGV[1])
    with open(ARGV[2], "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps({"tree": TREE, "list": len(paths)},
                                ensure_ascii=False, sort_keys=True) + "\n")
        for path in paths:
            try:
                rec = measure(path)
            except Exception as exc:          # noqa: BLE001 — 문서별로 남긴다
                rec = {"path": path, "name": os.path.basename(path),
                       "error": "%s: %s" % (type(exc).__name__,
                                            str(exc)[:160])}
            handle.write(json.dumps(rec, ensure_ascii=False,
                                    sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
