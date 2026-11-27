# -*- coding: utf-8 -*-
"""TOC-1 — 목차 필드가 선언한 **수준 · 대상 · 쪽**. 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/toc1.py <경로...>

## 읽는 자리 (값마다 적는다)

    필드 코드 · 필드 결과 · 책갈피 · `docPartGallery` · `pgNumType`
        **XML** (`word/document.xml`). IR₀ 가 보존하지 않는다 —
        `parse._run` 은 `w:t`·`w:tab`·`w:br`·`w:drawing`·
        `w:footnoteReference`·`w:pict` 만 받고, `w:instrText`·`w:fldChar`·
        `w:bookmarkStart` 는 어느 분기에도 없다
    스타일 이름 (`toc N`)
        **XML** (`word/styles.xml`) — `w:name` 으로 판정한다. `styleId` 는
        언어판마다 다르므로 쓰지 않는다. 같은 값이 IR₀
        `StyleRef.key` 에도 있고 둘이 어긋나는지 함께 센다
    `w:hyperlink/@w:anchor`
        **IR₀ 도 보존한다** (`ir0.Hyperlink.anchor`). 이 도구는 XML 쪽을
        쓰고(필드 범위와 같은 순회에서 나온다) IR₀ 와 어긋나는지 센다
    L_direct · L_style
        **IR₀** — `Paragraph.outline` · `StyleRef.outline`(`basedOn` 사슬을
        `styles.py` 가 이미 풀어 둔다)
    L_ours · P_ours
        **IR₁** — `materialize.apply` 의 노드. `tag == "heading"` 이면
        `detail` 이 수준이고 `attrs["page"]` 가 쪽이다

## XML 문단 열과 IR₀ 문단 열을 어떻게 맞추는가

XML 쪽은 본문을 `w:p` · `w:tbl`(행→칸) · `w:sdt`(sdtContent) 로만 내려가며
**`w:txbxContent` 안으로는 들어가지 않는다.** IR₀ 쪽은
`walk.paragraphs(doc)` 에서 `origin == "textbox"` 를 뺀다. 두 열은 같은
순서가 되고, 길이가 다르면 그 문서는 **정렬 실패**로 적고 IR 쪽 값(L_ours ·
P_ours)을 비운다. 글자가 어긋나는 짝도 센다 — 맞춘 것을 믿지 않고 센다.

## 고정 수치 기준을 쓰지 않는다

쪽 비교는 절대값이 아니라 문서 안의 차이 `d = P_toc − P_ours` 로 한다.
분포만 낸다.
"""
from __future__ import annotations

import collections
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import materialize, parse                          # noqa: E402
from word2md.dla import headings as _headings                   # noqa: E402
from word2md.dla import pipeline, walk                          # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TOC_STYLE = re.compile(r"^toc(\d+)$")
F8_STYLE = re.compile(r"^toc\d*$")
SWITCH = re.compile(r'\\([a-zA-Z])(?:\s+"([^"]*)"|\s+([^\\\s"]+))?')
RANGE = re.compile(r"^(\d+)\s*-\s*(\d+)$")


def flat(text):
    return " ".join((text or "").split())


def read(src, name):
    try:
        with zipfile.ZipFile(src) as zf:
            if name not in zf.namelist():
                return None
            return ET.fromstring(zf.read(name))
    except BaseException:                                       # noqa: BLE001
        return None


def style_keys(root):
    """`styleId → 정규형 w:name`. 비교는 `w:name` 으로 한다."""
    out = {}
    if root is None:
        return out
    for style in root.findall(W + "style"):
        ident = style.get(W + "styleId", "")
        name = style.find(W + "name")
        value = name.get(W + "val", "") if name is not None else ""
        out[ident] = "".join(value.lower().split())
    return out


def letters(switch):
    """조합은 **글자**로 본다. 같은 글자가 거듭되면 한 번만 적는다.

    실측 반례 — `TOC \\t "…" \\t "…" \\n "2-7" \\w \\* MERGEFORMAT` 처럼
    `\\t` 가 둘이고 인자가 400자다. 인자를 조합 키에 넣으면 분포가 문서마다
    유일해져 **분포가 아니게 된다.** 인자는 `\\o`·`\\n` 만 따로 낸다.
    (`\\*` 는 글자가 아니므로 이 셈에 들어오지 않는다 — 서식 스위치다)
    """
    out = []
    for item, _arg in switch:
        if item not in out:
            out.append(item)
    return " ".join("\\" + x for x in out) or "(없음)"


def switches(code):
    """`TOC \\o "1-3" \\h \\z \\u` → `(("o", "1-3"), ("h", ""), …)`."""
    out = []
    for letter, quoted, bare in SWITCH.findall(code):
        out.append((letter, quoted or bare or ""))
    return tuple(out)


class Scan:
    """`document.xml` 한 벌. 문단 열 · 필드 · 책갈피를 한 번에 거둔다."""

    def __init__(self, root, keys):
        self.keys = keys
        self.paras = []
        self.fields = []
        self.stack = []
        self.pending = []
        self.books = {}        # 이름 → (문단 색인 or None, 자리)
        self.dupes = collections.Counter()
        self.sect_at = []      # `pPr/sectPr` 가 붙은 문단 색인
        self.pgnum = []        # (문단 색인, start, fmt)
        self.box_books = 0
        body = root.find(W + "body") if root is not None else None
        if body is not None:
            self.blocks(body, "body", 0)

    # ── 블록 층 ──────────────────────────────────────────────────────
    def blocks(self, node, place, gallery):
        for child in node:
            tag = child.tag
            if tag == W + "p":
                self.para(child, place, gallery)
            elif tag == W + "tbl":
                self.table(child, gallery)
            elif tag == W + "sdt":
                self.blocks(self.content(child), place,
                            gallery + (1 if self.is_gallery(child) else 0))
            elif tag == W + "bookmarkStart":
                self.pending.append((child.get(W + "name", ""), place))
            elif tag == W + "sectPr":
                self.section(child, None)

    def table(self, tbl, gallery):
        for row in self.unwrap(tbl, "tr"):
            for cell in self.unwrap(row, "tc"):
                self.blocks(cell, "cell", gallery)

    def unwrap(self, node, want):
        """`w:tr`·`w:tc` 자리에 `w:sdt` 가 올 수 있다 (`parse._rows` 와 같다)."""
        out = []
        for child in node:
            if child.tag == W + want:
                out.append(child)
            elif child.tag == W + "sdt":
                out.extend(self.unwrap(self.content(child), want))
            elif child.tag == W + "bookmarkStart":
                self.pending.append((child.get(W + "name", ""), "cell"))
        return out

    def content(self, sdt):
        got = sdt.find(W + "sdtContent")
        return got if got is not None else []

    def is_gallery(self, sdt):
        pr = sdt.find(W + "sdtPr")
        if pr is None:
            return False
        for item in pr.iter(W + "docPartGallery"):
            if item.get(W + "val", "") == "Table of Contents":
                return True
        return False

    def section(self, sect, idx):
        if idx is not None:
            self.sect_at.append(idx)
        num = sect.find(W + "pgNumType")
        if num is not None:
            self.pgnum.append((idx, num.get(W + "start", ""),
                               num.get(W + "fmt", "")))

    # ── 문단 층 ──────────────────────────────────────────────────────
    def para(self, el, place, gallery):
        idx = len(self.paras)
        pr = el.find(W + "pPr")
        ident = ""
        if pr is not None:
            style = pr.find(W + "pStyle")
            ident = style.get(W + "val", "") if style is not None else ""
            sect = pr.find(W + "sectPr")
            if sect is not None:
                self.section(sect, idx)
        self.paras.append({
            "idx": idx, "place": place, "gallery": bool(gallery),
            "style": self.keys.get(ident, ""), "ident": ident,
            "tokens": [], "anchors": [], "pagerefs": [],
            "in_code": set(), "in_result": set()})
        for name, _place in self.pending:
            self.books.setdefault(name, (idx, place))
            self.dupes[name] += 1
        self.pending = []
        self.runs(el, idx, place, False)

    def runs(self, node, idx, place, in_link):
        for child in node:
            tag = child.tag
            if tag == W + "pPr":
                continue
            if tag == W + "r":
                self.run(child, idx, place)
            elif tag == W + "hyperlink":
                anchor = child.get(W + "anchor", "")
                if anchor:
                    self.paras[idx]["anchors"].append(anchor)
                self.runs(child, idx, place, True)
            elif tag == W + "fldSimple":
                self.push(child.get(W + "instr", ""), idx, simple=True)
                self.runs(child, idx, place, in_link)
                self.pop(idx)
            elif tag == W + "bookmarkStart":
                name = child.get(W + "name", "")
                self.books.setdefault(name, (idx, place))
                self.dupes[name] += 1
            elif tag == W + "txbxContent":
                self.textbox(child)
            elif tag in (W + "sdt", W + "smartTag", W + "ins", W + "del",
                         W + "sdtContent", W + "dir", W + "bdo"):
                self.runs(child, idx, place, in_link)

    def run(self, node, idx, place):
        for child in node:
            tag = child.tag
            if tag == W + "t":
                self.token(child.text or "", idx)
            elif tag == W + "tab":
                self.token("\t", idx)
            elif tag == W + "instrText":
                if self.stack:
                    self.stack[-1]["code"].append(child.text or "")
            elif tag == W + "fldChar":
                kind = child.get(W + "fldCharType", "")
                if kind == "begin":
                    self.push("", idx)
                elif kind == "separate" and self.stack:
                    self.stack[-1]["state"] = "result"
                    self.stack[-1]["sep"] = idx
                elif kind == "end":
                    self.pop(idx)
            elif tag == W + "drawing":
                for box in child.iter(W + "txbxContent"):
                    self.textbox(box)

    def textbox(self, box):
        """상자 **안**은 문단 열에 넣지 않는다 (IR₀ 가 따로 뗀다).
        책갈피만 자리와 함께 적는다."""
        for item in box.iter(W + "bookmarkStart"):
            self.books.setdefault(item.get(W + "name", ""), (None, "textbox"))
            self.box_books += 1

    # ── 필드 ────────────────────────────────────────────────────────
    def push(self, code, idx, simple=False):
        field = {"code": [code] if code else [], "state": "result" if simple
                 else "code", "begin": idx, "sep": idx if simple else None,
                 "end": None, "paras_code": set(), "paras_result": set(),
                 "result": [], "simple": simple}
        self.fields.append(field)
        self.stack.append(field)

    def pop(self, idx):
        if not self.stack:
            return
        field = self.stack.pop()
        field["end"] = idx
        field["text"] = "".join(field["code"]).strip()
        field["switch"] = switches(field["text"])
        head = field["text"].split()
        field["kind"] = head[0].upper() if head else ""
        if field["kind"] == "PAGEREF":
            name = head[1] if len(head) > 1 else ""
            self.paras[field["begin"]]["pagerefs"].append(
                {"name": name, "result": "".join(field["result"]).strip(),
                 "para": field["begin"]})

    def token(self, text, idx):
        page = any(("".join(f["code"]).strip().upper().startswith("PAGEREF")
                    and f["state"] == "result") for f in self.stack)
        simple = any(f["simple"] for f in self.stack)
        for field in self.stack:
            if field["state"] == "result":
                field["paras_result"].add(idx)
                field["result"].append(text)
            else:
                field["paras_code"].add(idx)
        self.paras[idx]["tokens"].append(
            {"text": text, "page": page, "simple": simple})

    # ── 꺼내 쓰는 값 ────────────────────────────────────────────────
    def text_all(self, idx):
        return "".join(t["text"] for t in self.paras[idx]["tokens"])

    def text_parse(self, idx):
        """`parse.py` 가 담는 글자 — `w:fldSimple` 안은 빠진다."""
        return "".join(t["text"] for t in self.paras[idx]["tokens"]
                       if not t["simple"])

    def text_item(self, idx):
        """항목 글자 — `PAGEREF` 결과와 바로 앞 탭을 뺀다."""
        out = []
        for item in self.paras[idx]["tokens"]:
            if item["page"]:
                while out and out[-1].strip() in ("", "."):
                    out.pop()
                continue
            out.append(item["text"])
        return flat("".join(out).rstrip("\t ."))

    def tocs(self):
        return [f for f in self.fields if f.get("kind") == "TOC"]


# ── IR₀ · IR₁ 쪽 ─────────────────────────────────────────────────────


def ir(src, need_tree):
    """`(flow 사이트, 노드, 추론 수준, 직접 선언, 쪽)`. 트리는 필요할 때만.

    **직접 선언이 있으면 트리를 반드시 돌린다.** 돌리지 않으면 `guess` 가
    비어 §7 이 선언 전부를 "추론은 제목이 아니다" 로 센다 — 첫 판에서 108 이
    175 로 부풀었다. 내 도구의 결함이었고 여기서 고쳤다.
    """
    doc = parse.parse(src)
    sites = [s for s in walk.paragraphs(doc) if s.para.origin != "textbox"]
    direct = {s.path: s.para.outline for s in sites
              if s.para.outline is not None}
    need_tree = need_tree or bool(direct)
    nodes, guess, pages = {}, {}, {}
    labels = None
    if need_tree:
        labels = pipeline.run(doc)
        result = materialize.apply(labels.refined, labels.tables,
                                   walk.tables(doc), pages=labels.pages1)
        nodes = {n.path: n for n in result.nodes}
        # **쪽은 라벨에서 읽는다.** 노드의 `attrs["page"]` 는 `_carry_pages`
        # 가 **쪽을 여는 블록에만** 붙이므로(D-05 폴드 원칙) 대상 블록에는
        # 거의 없다 — 실측으로 881항목 가운데 4개만 있었다
        pages = {label.path: label.page for label in labels.pages1}
        if direct and labels.stats is not None:
            layout = frozenset(item.path for item in labels.tables
                               if item.kind in ("degenerate_row",
                                                "degenerate_col", "grid"))
            box = pipeline._outside_box(walk.paragraphs(doc)
                                        + walk.parts(doc))
            guess = {item.path: item.level
                     for item in _headings.label(box, labels.stats,
                                                 declared=False,
                                                 layout=layout)}
    return doc, sites, nodes, guess, direct, pages


def level_of(node):
    if node is None or node.tag != "heading":
        return None
    try:
        return int(node.detail)
    except ValueError:
        return None


def page_of(node):
    if node is None:
        return None
    for key, value in node.attrs:
        if key == "page" and value.isdigit():
            return int(value)
    return None


def mark(value, none="—"):
    return none if value is None else str(value)


def cross(rows, left, right, lo="L_toc", hi=""):
    """교차표를 낸다. 값은 정수 · `None` · 문자열이 섞인다."""
    tally = collections.Counter((mark(r[left]), mark(r[right])) for r in rows)
    cols = sorted({b for _a, b in tally}, key=lambda x: (x == "—", x))
    heads = sorted({a for a, _b in tally}, key=lambda x: (x == "—", x))
    print("   %-8s %s  %6s" % (lo + "\\" + hi,
                               " ".join("%6s" % c for c in cols), "계"))
    for head in heads:
        line = [tally[(head, c)] for c in cols]
        print("   %-8s %s  %6d"
              % (head, " ".join("%6d" % n for n in line), sum(line)))
    print("   %-8s %s  %6d"
          % ("계", " ".join("%6d" % sum(tally[(h, c)] for h in heads)
                            for c in cols), sum(tally.values())))


def collect(src, mine):
    """한 문서. `(요약, 항목들, 문단 신호들)`."""
    root = read(src, "word/document.xml")
    if root is None:
        raise ValueError("word/document.xml 이 없다")
    scan = Scan(root, style_keys(read(src, "word/styles.xml")))
    tocs = scan.tocs()
    f8 = [p for p in scan.paras if F8_STYLE.match(p["style"] or "")]
    need = bool(tocs or f8)
    doc, sites, nodes, guess, direct, pages = ir(src, need)
    align = len(sites) == len(scan.paras)
    bad = 0
    text_rows = []
    if align:
        for site, para in zip(sites, scan.paras):
            here = flat(scan.text_parse(para["idx"]))
            if flat(site.text) == here:
                continue
            bad += 1
            if len(text_rows) < 2:
                text_rows.append((os.path.basename(src), site.path,
                                  flat(site.text)[:40], here[:40]))
    name = os.path.basename(src)
    app = None
    got = doc.props.get("app/Application")
    if got is not None:
        app = dict(got.attrs).get("value")
    out = {"src": name, "mine": mine, "app": app or "없음",
           "paras": len(scan.paras), "ir_paras": len(sites),
           "align": align, "align_bad": bad, "tocs": len(tocs),
           "f8": len(f8), "box_books": scan.box_books,
           "anchor_agree": 0, "anchor_differ": 0,
           "style_agree": 0, "style_differ": 0,
           "dupe_names": sum(1 for _n, c in scan.dupes.items() if c > 1),
           "text_rows": text_rows, "style_rows": []}
    # 스타일 이름과 하이퍼링크 닻 — XML 과 IR₀ 가 어긋나는지 센다
    if align:
        for site, para in zip(sites, scan.paras):
            if (site.para.style.key or "") == (para["style"] or ""):
                out["style_agree"] += 1
            else:
                out["style_differ"] += 1
                if len(out["style_rows"]) < 2:
                    out["style_rows"].append(
                        (site.path, para["ident"], para["style"] or "(없음)",
                         site.para.style.key or "(없음)"))
            links = [i.anchor for i in site.para.inlines
                     if getattr(i, "anchor", "")]
            if sorted(links) == sorted(para["anchors"]):
                out["anchor_agree"] += 1
            else:
                out["anchor_differ"] += 1

    def info(idx):
        """문단 색인 → IR₀·IR₁ 값."""
        if not align or idx is None or idx >= len(sites):
            return None, None, None, None, None
        site = sites[idx]
        node = nodes.get(site.path)
        value = site.para.outline
        page = pages.get(site.path)
        l_direct = ("본문" if value == 9
                    else (value + 1) if value is not None else None)
        style = site.para.style.outline
        l_style = ("본문" if style == 9
                   else (style + 1) if style is not None else None)
        return site, l_direct, l_style, level_of(node), page

    items = []
    for number, field in enumerate(tocs):
        caption = any(letter in ("c", "a") for letter, _arg in
                      field["switch"])
        order = sorted(field["paras_result"])
        last = None
        for idx in order:
            para = scan.paras[idx]
            found = TOC_STYLE.match(para["style"] or "")
            refs = para["pagerefs"]
            p_toc = refs[0]["result"] if refs else ""
            pname = refs[0]["name"] if refs else ""
            anchor = para["anchors"][0] if para["anchors"] else ""
            target = anchor or pname
            where = scan.books.get(target)
            t_idx = where[0] if where else None
            site, l_direct, l_style, l_ours, p_ours = info(t_idx)
            number_text = p_toc.strip()
            page = int(number_text) if number_text.isdigit() else None
            item = {
                "src": name, "mine": mine, "app": out["app"],
                "field": number, "caption": caption,
                "switch": field["switch"],
                "unified": any(l == "u" for l, _a in field["switch"]),
                "para": idx, "text": scan.text_item(idx),
                "l_toc": int(found.group(1)) if found else "미상",
                "anchor": anchor, "pageref": pname,
                "same_name": (not anchor or not pname or anchor == pname),
                "p_toc": page, "p_toc_raw": number_text,
                "target": t_idx, "place": where[1] if where else None,
                "found": where is not None,
                "means": bool(anchor or pname),
                "l_direct": l_direct, "l_style": l_style,
                "l_ours": l_ours if l_ours is not None else (
                    "본문" if site is not None else None),
                "p_ours": p_ours,
                "target_text": flat(scan.text_all(t_idx))
                if t_idx is not None else "",
                "numbered": bool(site is not None
                                 and site.para.numbering is not None),
                "dupe": scan.dupes.get(target, 0) > 1,
            }
            item["d"] = (page - p_ours
                         if page is not None and p_ours is not None else None)
            item["s3"] = bool(last is not None and page is not None
                              and page < last)
            if page is not None:
                last = page
            # S2 — 공백 정규화 뒤 글자 대조. 번호 접두를 허용한다
            head = item["text"]
            body = item["target_text"]
            item["s2"] = False
            item["s2_number"] = False
            if item["found"] and t_idx is not None:
                if head and body and head != body:
                    cut = head[:-len(body)] if head.endswith(body) else None
                    if cut is not None and len(cut) <= 12:
                        item["s2_number"] = True
                    else:
                        item["s2"] = True
            items.append(item)
    # S4 — `\o` 범위의 수준 후보 가운데 어느 항목의 대상도 아닌 문단
    hit = {i["target"] for i in items if i["target"] is not None}
    region = set()
    for field in tocs:
        region |= field["paras_result"] | field["paras_code"]
    region |= {p["idx"] for p in scan.paras if p["gallery"]}
    out["s4_direct"], out["s4_style"], out["s4_rows"] = 0, 0, []
    spans = []
    for field in tocs:
        for letter, arg in field["switch"]:
            if letter != "o":
                continue
            found = RANGE.match(arg.strip()) if arg else None
            spans.append((int(found.group(1)), int(found.group(2)))
                         if found else (1, 9))
    if spans and align:
        lo = min(a for a, _b in spans)
        hi = max(b for _a, b in spans)
        for idx, para in enumerate(scan.paras):
            if idx in region or idx in hit or para["place"] == "textbox":
                continue
            site, l_direct, l_style, _l_ours, _p = info(idx)
            why = []
            if isinstance(l_direct, int) and lo <= l_direct <= hi:
                why.append("L_direct")
            if isinstance(l_style, int) and lo <= l_style <= hi:
                why.append("L_style")
            if not why:
                continue
            out["s4_direct"] += 1 if "L_direct" in why else 0
            out["s4_style"] += 1 if "L_style" in why and "L_direct" \
                not in why else 0
            if len(out["s4_rows"]) < 3:
                out["s4_rows"].append((sites[idx].path, "·".join(why),
                                       flat(sites[idx].text)[:46]))
    out["region"] = region
    out["scan"] = scan
    out["sites"] = sites
    out["nodes"] = nodes
    out["guess"] = guess
    out["direct"] = direct
    return out, items


# ── 집계 ─────────────────────────────────────────────────────────────


def reduce_doc(out, items):
    """무거운 것(`scan`·`sites`·`nodes`)을 버리고 **작은 집계만** 남긴다."""
    scan, sites, nodes = out["scan"], out["sites"], out["nodes"]
    region = out["region"]
    field_set = set()
    for field in scan.tocs():
        field_set |= field["paras_result"]
    signal = collections.Counter()
    clash = []
    f8_rows = []
    for para in scan.paras:
        key = (para["idx"] in field_set, para["gallery"],
               bool(TOC_STYLE.match(para["style"] or "")))
        signal[key] += 1
        if len(set(key)) > 1 and len(clash) < 3:
            clash.append((out["src"], para["idx"], key,
                          flat(scan.text_all(para["idx"]))[:40]))
        if F8_STYLE.match(para["style"] or ""):
            node = (nodes.get(sites[para["idx"]].path)
                    if out["align"] and para["idx"] < len(sites) else None)
            f8_rows.append((para["idx"] in region,
                            level_of(node) is not None))
    # §7 — 직접 선언과 목차 대상의 관계
    hit = {i["target"]: i for i in items if i["target"] is not None}
    direct_rows = []
    for path, value in sorted(out["direct"].items()):
        idx = next((n for n, s in enumerate(sites) if s.path == path), None)
        item = hit.get(idx)
        node = nodes.get(path)
        direct_rows.append({
            "src": out["src"], "path": path, "val": value,
            "guess": out["guess"].get(path),
            "l_toc": item["l_toc"] if item else None,
            "l_direct": ("본문" if value == 9 else value + 1),
            "l_ours": level_of(node),
            "text": flat(sites[idx].text)[:46] if idx is not None else "",
        })
    # §8 — d 가 바뀌는 자리에 구역 나눔이 있는가
    pairs = sorted((i["target"], i["d"]) for i in items
                   if i["target"] is not None and i["d"] is not None)
    change, with_sect, with_num = 0, 0, 0
    sect = set(x for x in scan.sect_at)
    nums = set(x for x, start, fmt in scan.pgnum
               if x is not None and (start or fmt))
    for (a, da), (b, db) in zip(pairs, pairs[1:]):
        if da == db:
            continue
        change += 1
        span = range(a, b + 1)
        if any(x in span for x in sect):
            with_sect += 1
        if any(x in span for x in nums):
            with_num += 1
    small = {key: out[key] for key in out
             if key not in ("scan", "sites", "nodes", "guess", "direct",
                            "region")}
    small["src_name"] = out["src"]
    small.update({
        "signal": signal, "clash": clash, "f8_rows": f8_rows,
        "direct_rows": direct_rows, "d_values": sorted(
            {i["d"] for i in items if i["d"] is not None}),
        "d_change": change, "d_sect": with_sect, "d_num": with_num,
        "sect_at": len(scan.sect_at), "pgnum": len(scan.pgnum),
    })
    return small


def table_of(items, src, limit=40):
    here = [i for i in items if i["src"] == src]
    print("## 10. 표본 — `%s` 의 항목 (%d개 가운데 앞 %d개)"
          % (src, len(here), min(limit, len(here))))
    print("   항목 글자 | L_toc | 연결 이름 | 대상 글자 | L_direct | L_style"
          " | L_ours | P_toc | P_ours | 낡음")
    for item in here[:limit]:
        flags = []
        if not item["found"]:
            flags.append("S1")
        if item["s2"]:
            flags.append("S2")
        if item["s3"]:
            flags.append("S3")
        if item["s2_number"]:
            flags.append("번호접두")
        print("   %-34s %-5s %-26s %-34s %-6s %-6s %-6s %-5s %-5s %s"
              % (item["text"][:34], item["l_toc"], item["anchor"][:26]
                 or item["pageref"][:26] or "—",
                 item["target_text"][:34] or "—", mark(item["l_direct"]),
                 mark(item["l_style"]), mark(item["l_ours"]),
                 mark(item["p_toc"]), mark(item["p_ours"]),
                 "·".join(flags) or "—"))


def main(argv) -> int:
    docs, items, bad = [], [], []
    for src in argv:
        mine = src.startswith("00_test")
        try:
            out, got = collect(src, mine)
        except BaseException as exc:                           # noqa: BLE001
            bad.append((os.path.basename(src),
                        "%s: %s" % (type(exc).__name__, str(exc)[:60])))
            continue
        docs.append(reduce_doc(out, got))
        items.extend(got)
    ours = [d for d in docs if d["mine"]]
    with_toc = [d for d in docs if d["tocs"]]
    print("## 대상")
    print("   경로 **%d** (외부 %d · 우리 %d) · 잰 것 **%d** · 실패 **%d**"
          % (len(argv), sum(1 for s in argv if not s.startswith("00_test")),
             sum(1 for s in argv if s.startswith("00_test")), len(docs),
             len(bad)))
    for name, why in bad:
        print("   실패 — %-34s %s" % (name, why))
    print("   정렬 — 성공 **%d** · 실패 **%d** · 글자가 어긋난 짝 **%d개**"
          % (sum(1 for d in docs if d["align"]),
             sum(1 for d in docs if not d["align"]),
             sum(d["align_bad"] for d in docs)))
    print()
    print("## 1. IR₀ 가 보존하는가")
    print("   %-26s %-8s %s" % ("값", "보존", "근거"))
    rows = (("필드 코드 `w:instrText`", "없음",
             "`parse._run` 의 분기에 없다 — XML 에서 읽었다"),
            ("필드 경계 `w:fldChar`", "없음", "같다"),
            ("필드 결과", "일부",
             "결과의 글자는 `w:r` 로 들어오지만 **표식이 없다**. "
             "`w:fldSimple` 안은 **아예 들어오지 않는다**"),
            ("책갈피 `w:bookmarkStart`", "없음", "같다"),
            ("`w:hyperlink/@w:anchor`", "**보존**",
             "`ir0.Hyperlink.anchor`"),
            ("스타일 `w:name`", "**보존**", "`ir0.StyleRef.name`·`key`"))
    for row in rows:
        print("   %-26s %-8s %s" % row)
    print("   대조 — 닻이 XML 과 IR₀ 에서 같은 문단 **%d** · 다른 문단 "
          "**%d** · 스타일 이름 같은 문단 **%d** · 다른 문단 **%d**"
          % (sum(d["anchor_agree"] for d in docs),
             sum(d["anchor_differ"] for d in docs),
             sum(d["style_agree"] for d in docs),
             sum(d["style_differ"] for d in docs)))
    print()
    print("   스타일 이름이 갈리는 자리 — 이 도구는 `styles.xml` 의 "
          "`styleId → w:name` 지도를 쓰고 제품은 `Styles.resolve` 를 쓴다")
    print("   %-24s %-18s %-14s %-18s %s"
          % ("문서", "경로", "styleId", "XML 지도", "IR₀ `key`"))
    shown = 0
    for one in docs:
        for path, ident, mine, theirs in one["style_rows"]:
            if shown >= 4:
                break
            print("   %-24s %-18s %-14s %-18s %s"
                  % (one["src"][:24], path[:18], ident[:14] or "(없음)",
                     mine[:18], theirs))
            shown += 1
    print()
    print("   글자가 갈리는 자리 — 정렬은 맞았고 **글자가 다른** 짝이다")
    print("   %-24s %-16s %-40s %s" % ("문서", "경로", "IR₀", "XML"))
    shown = 0
    for one in docs:
        for name, path, head, body in one["text_rows"]:
            if shown >= 4:
                break
            print("   %-24s %-16s %-40s %r"
                  % (name[:24], path[:16], repr(head)[:40], body))
            shown += 1
    print()
    print("## 2. 목차 필드")
    print("   목차 필드가 있는 문서 **%d** (외부 %d · 우리 %d) · 필드 **%d개**"
          % (len(with_toc), sum(1 for d in with_toc if not d["mine"]),
             sum(1 for d in with_toc if d["mine"]),
             sum(d["tocs"] for d in docs)))
    spread = collections.Counter(d["tocs"] for d in with_toc)
    print("   문서당 목차 수 — %s"
          % " · ".join("%d개:%d문서" % (k, spread[k]) for k in sorted(spread)))
    for label, want in (("제목 목차", False), ("캡션 목록", True)):
        line, docs_of = collections.Counter(), collections.defaultdict(set)
        for item in items:
            if item["caption"] == want:
                key = letters(item["switch"])
                line[key] += 1
                docs_of[key].add(item["src"])
        print()
        print("   %s — 스위치 조합별 **항목 수**" % label)
        print("   %-30s %8s %8s" % ("조합", "항목", "문서"))
        for key, n in line.most_common(14):
            print("   %-30s %8d %8d" % (key[:30], n, len(docs_of[key])))
        if not line:
            print("   (없다)")
    print()
    print("   `\\o`·`\\n`·`\\t` 의 인자 (항목 수)")
    args = collections.Counter()
    for item in items:
        for one, arg in item["switch"]:
            if one in ("o", "n"):
                args["\\%s %s" % (one, arg or "(없음)")] += 1
            elif one == "t":
                args["\\t (스타일 지도 %d자)" % len(arg)] += 1
    for key, n in args.most_common(12):
        print("   %-30s %8d" % (key[:30], n))
    print()
    print("## 3. 목차 구역 신호의 교차표 (문단 단위)")
    total = collections.Counter()
    for one in docs:
        total.update(one["signal"])
    print("   %-8s %-8s %-8s %8s" % ("필드결과", "gallery", "toc N", "문단"))
    for key in sorted(total, key=lambda k: (-total[k], k)):
        print("   %-8s %-8s %-8s %8d"
              % ("O" if key[0] else "·", "O" if key[1] else "·",
                 "O" if key[2] else "·", total[key]))
    print()
    print("   셋이 갈리는 예시")
    shown = 0
    for one in docs:
        for src, idx, key, text in one["clash"]:
            if shown >= 3:
                break
            print("   %-26s p%-5d %s%s%s  %r"
                  % (src[:26], idx, "O" if key[0] else "·",
                     "O" if key[1] else "·", "O" if key[2] else "·", text))
            shown += 1
    print()
    print("## 4. F-8 대상 문단 × 목차 구역")
    f8 = collections.Counter()
    for one in docs:
        for in_region, promoted in one["f8_rows"]:
            f8[(in_region, promoted)] += 1
    print("   %-12s %-12s %8s" % ("목차 구역 안", "지금 제목이다", "문단"))
    for key in sorted(f8, key=lambda k: (-f8[k], k)):
        print("   %-12s %-12s %8d"
              % ("O" if key[0] else "·", "O" if key[1] else "·", f8[key]))
    print("   계 — `toc N` 스타일 문단 **%d개** · 그중 지금 제목이 되는 것 "
          "**%d개** · 목차 구역 안 **%d개**"
          % (sum(f8.values()),
             sum(n for k, n in f8.items() if k[1]),
             sum(n for k, n in f8.items() if k[0])))
    print()
    print("## 5. 연결 결과 (항목 %d개)" % len(items))
    link = collections.Counter()
    for item in items:
        if not item["means"]:
            link["연결 수단 없음"] += 1
        elif not item["found"]:
            link["S1 — 대상 책갈피가 없다"] += 1
        elif not item["same_name"]:
            link["anchor 와 PAGEREF 가 다르다"] += 1
        else:
            link["연결 성공"] += 1
    for key, n in link.most_common():
        print("   %-30s %6d  %5.1f%%" % (key, n, 100.0 * n / len(items)
                                         if items else 0))
    place = collections.Counter(mark(i["place"]) for i in items)
    print("   대상 위치 — %s"
          % " · ".join("%s %d" % (k, place[k]) for k in sorted(place)))
    none = [i for i in items if not i["means"]]
    print("   연결 수단이 없는 항목 %d개의 스위치 — `\\n`(쪽 번호 끄기) 있음 "
          "%d · `\\h`(하이퍼링크) 없음 %d"
          % (len(none),
             sum(1 for i in none
                 if any(l == "n" for l, _a in i["switch"])),
             sum(1 for i in none
                 if not any(l == "h" for l, _a in i["switch"]))))
    print("   책갈피 이름이 거듭 선언된 것 — 이름 **%d개** (그 이름을 가리키는 "
          "항목 %d개). 사전 기대값은 '유일' 이다"
          % (sum(d["dupe_names"] for d in docs),
             sum(1 for i in items if i["dupe"])))
    names = [i["anchor"] or i["pageref"] for i in items if i["means"]]
    toc_name = sum(1 for n in names if n.startswith("_Toc"))
    print("   연결 이름이 `_Toc` 로 시작 — %d / %d (%.1f%%) · 기록만"
          % (toc_name, len(names),
             100.0 * toc_name / len(names) if names else 0))
    print()
    print("## 6. 수준 교차표 (연결된 항목만)")
    good = [i for i in items if i["found"] and not i["caption"]]
    for label, rows in (("`\\u` 있음", [i for i in good if i["unified"]]),
                        ("`\\u` 없음", [i for i in good if not i["unified"]])):
        for right in ("l_direct", "l_style", "l_ours"):
            print()
            print("   %s · L_toc × %s (항목 %d개)"
                  % (label, right.replace("l_", "L_"), len(rows)))
            if rows:
                cross(rows, "l_toc", right, hi=right.replace("l_", "L_"))
            else:
                print("   (없다)")
    print()
    print("   사전 기대값 대조 — `\\t` 가 없으면 L_toc = L_style 인가")
    print("   %-14s %8s %8s %8s" % ("", "같다", "다르다", "L_toc 미상"))
    for label, want in (("`\\t` 없음", False), ("`\\t` 있음", True)):
        rows = [i for i in good
                if any(l == "t" for l, _a in i["switch"]) == want]
        print("   %-14s %8d %8d %8d"
              % (label,
                 sum(1 for i in rows if i["l_toc"] == i["l_style"]),
                 sum(1 for i in rows if i["l_toc"] != i["l_style"]
                     and i["l_toc"] != "미상"),
                 sum(1 for i in rows if i["l_toc"] == "미상")))
    print("   캡션 목록이 아닌 항목의 L_toc 미상 — **%d개** / %d"
          % (sum(1 for i in items if not i["caption"]
                 and i["l_toc"] == "미상"),
             sum(1 for i in items if not i["caption"])))
    print()
    print("## 7. F-18 — 직접 선언 문단과 목차 대상")
    direct_rows = [r for one in docs for r in one["direct_rows"]]
    target = [r for r in direct_rows if r["l_toc"] is not None]
    print("   직접 선언 **%d개** · 그중 목차 대상 **%d개**"
          % (len(direct_rows), len(target)))
    miss = [r for r in direct_rows if r["guess"] is None]
    miss_target = [r for r in miss if r["l_toc"] is not None]
    print("   추론이 제목 아님 **%d개** · 그중 목차 대상 **%d개**"
          % (len(miss), len(miss_target)))
    same_direct = sum(1 for r in miss_target if r["l_toc"] == r["l_direct"])
    same_ours = sum(1 for r in miss_target if r["l_toc"] == r["l_ours"])
    neither = sum(1 for r in miss_target
                  if r["l_toc"] != r["l_direct"] and r["l_toc"] != r["l_ours"])
    print("   그 가운데 L_toc = L_direct **%d** · L_toc = L_ours **%d** · "
          "둘 다 아님 **%d**" % (same_direct, same_ours, neither))
    if miss_target:
        print("   %-24s %-20s %5s %7s %7s %6s  %s"
              % ("문서", "경로", "val", "L_toc", "L_direct", "L_ours",
                 "글자"))
        for row in miss_target[:5]:
            print("   %-24s %-20s %5d %7s %7s %6s  %r"
                  % (row["src"][:24], row["path"][:20], row["val"],
                     mark(row["l_toc"]), mark(row["l_direct"]),
                     mark(row["l_ours"]), row["text"]))
    print()
    print("## 8. 쪽 — d = P_toc − P_ours")
    pages = [d for d in with_toc if d["d_values"]]
    print("   d 를 잰 문서 **%d** · d 가 하나뿐인 문서 **%d** · 둘 이상 "
          "**%d**" % (len(pages), sum(1 for d in pages
                                      if len(d["d_values"]) == 1),
                      sum(1 for d in pages if len(d["d_values"]) > 1)))
    print("   %-26s %-6s %-22s %6s %6s %6s"
          % ("문서", "App", "d 값", "바뀜", "sectPr", "pgNum"))
    for one in pages:
        got = one["d_values"]
        show = (",".join(str(x) for x in got[:5])
                + ("… (%d개)" % len(got) if len(got) > 5 else ""))
        print("   %-26s %-6s %-22s %6d %6d %6d"
              % (one["src"][:26], one["app"][:6], show[:22],
                 one["d_change"], one["d_sect"], one["d_num"]))
    spread = collections.Counter(x for one in pages for x in one["d_values"])
    print("   d 값 분포 (문서 수가 많은 것 12개) — %s"
          % " · ".join("%d:%d문서" % (k, n) for k, n in spread.most_common(12)))
    if spread:
        print("   d 의 최솟값 %d · 최댓값 %d · 서로 다른 값 %d개"
              % (min(spread), max(spread), len(spread)))
    print("   App 별 — %s"
          % " · ".join("%s %d문서" % (a, sum(1 for d in pages
                                             if d["app"] == a))
                       for a in sorted({d["app"] for d in pages})))
    print()
    print("## 9. 낡음 신호")
    s1 = [i for i in items if i["means"] and not i["found"]]
    s2 = [i for i in items if i["s2"]]
    s3 = [i for i in items if i["s3"]]
    print("   S1 대상 책갈피 없음 — 항목 **%d** · 문서 **%d**"
          % (len(s1), len({i["src"] for i in s1})))
    print("   S2 글자 다름         — 항목 **%d** · 문서 **%d** "
          "(번호 접두로 같다고 본 것 %d)"
          % (len(s2), len({i["src"] for i in s2}),
             sum(1 for i in items if i["s2_number"])))
    print("   S3 P_toc 가 줄어듦   — 항목 **%d** · 문서 **%d**"
          % (len(s3), len({i["src"] for i in s3})))
    print("   S4 범위 안의 비대상  — L_direct %d · L_style 만 %d · 문서 %d"
          % (sum(d["s4_direct"] for d in docs),
             sum(d["s4_style"] for d in docs),
             sum(1 for d in docs if d["s4_direct"] or d["s4_style"])))
    for label, rows in (("S1", s1), ("S2", s2), ("S3", s3)):
        for item in rows[:3]:
            head, body = item["text"], item["target_text"]
            cut = next((n for n in range(min(len(head), len(body)))
                        if head[n] != body[n]), min(len(head), len(body)))
            print("   %s %-22s p%-5d 항목 %r" % (label, item["src"][:22],
                                                 item["para"],
                                                 head[max(0, cut - 16):
                                                      cut + 24]))
            print("   %s %-22s %-6s 대상 %r (%d째 글자부터 다르다)"
                  % ("  ", "", "", body[max(0, cut - 16):cut + 24], cut))
    for one in docs:
        for path, why, text in one["s4_rows"][:1]:
            print("   S4 %-24s %-18s %-10s %r"
                  % (one["src"][:24], path[:18], why, text))
    print()
    pick = sorted({i["src"] for i in items if i["mine"]})
    if not pick:
        count = collections.Counter(i["src"] for i in items)
        wide = sorted(((n, s) for s, n in count.items() if n <= 40),
                      key=lambda x: (-x[0], x[1]))
        pick = [wide[0][1]] if wide else sorted(count)[:1]
        print("   (우리 픽스처에 목차가 **없다.** 외부 문서 하나를 고른다 — "
              "**항목이 40개 이하 가운데 가장 많은 것**. 고르는 규칙을 "
              "적어 두는 이유는 다음에 같은 문서가 뽑히게 하려는 것이다)")
    if pick:
        table_of(items, pick[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
