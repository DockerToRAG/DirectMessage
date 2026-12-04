# -*- coding: utf-8 -*-
"""Q-22 검증 · **제품을 import 하지 않는** 독립 번호 센서스.

`03_src/` 의 어떤 함수도 쓰지 않는다. `zipfile` + `xml.etree` 로 OOXML 을
직접 읽어 아래를 센다 — 보고서의 분모 사슬을 교차 확인하기 위한 것이다.

    · 실효 `numPr` 이 있는 문단 수 (문단 직접 + 스타일 사슬 · D-75 규칙을
      ECMA-376 해석으로 다시 구현)
    · 그 가운데 `numId` 가 0 이거나 빈 것 (번호 끔)
    · `numbering.xml` 의 `numFmt` **선언** 분포
    · 문단이 **실제로 쓴** 수준의 `numFmt` 분포
    · `russianLower` 등 render() 가 모르는 꼴이 쓰인 수준에 있는가
      (문단의 제 수준 · `lvlText` 의 `%n` 이 가리키는 수준 **둘 다**)

쓰기: python3 -I 05_external/verify/q22_indep_census.py --paths <목록>
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.markup-compatibility/2006}"
MC2 = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = ("http://schemas.openxmlformats.org/officeDocument/2006/"
      "relationships/")

PART_KINDS = ("header", "footer", "footnotes", "endnotes", "comments")

# `numbers.render()` 가 아는 꼴. **글자로 적는다** — 제품에서 끌어오면
# 제품이 바뀔 때 기대도 같이 움직인다 (AGENTS §6.5)
KNOWN_FMT = ("decimal", "", "decimalFullWidth", "decimalHalfWidth",
             "decimalZero", "lowerLetter", "upperLetter", "lowerRoman",
             "upperRoman", "ganada", "chosung", "decimalEnclosedCircle")
PLACE = re.compile(r"%(\d)")


def read(zf, name):
    try:
        return zf.read(name)
    except KeyError:
        return None


def xml_of(zf, name):
    raw = read(zf, name)
    if raw is None:
        return None
    try:
        return ET.fromstring(raw)
    except ET.ParseError:
        return None


def paragraphs(root):
    """`w:p` 전부. `mc:Fallback` 아래는 뺀다 (D-53 과 같은 규칙).

    `w:p` 안으로도 들어간다 — 글상자(`w:txbxContent`)의 문단이 그 안에
    있다. 가장 바깥 `w:txbxContent` 만 본다 (중첩은 제품도 뺀다).
    """
    out = []

    def walk(node, in_box):
        for child in list(node):
            tag = child.tag
            if tag in (MC + "Fallback", MC2 + "Fallback"):
                continue
            if tag == W + "txbxContent":
                if in_box:
                    continue
                walk(child, True)
                continue
            if tag == W + "p":
                out.append(child)
                walk(child, in_box)
                continue
            walk(child, in_box)

    walk(root, False)
    return out


def style_numbering(styles_root):
    """styleId → (numId, ilvl). `w:basedOn` 사슬을 따라 올라간다."""
    nodes, based, direct = {}, {}, {}
    if styles_root is None:
        return {}
    for one in styles_root.findall(W + "style"):
        ident = one.get(W + "styleId")
        if ident is None:
            continue
        nodes[ident] = one
        parent = one.find(W + "basedOn")
        if parent is not None:
            based[ident] = parent.get(W + "val")
        num = one.find(W + "pPr/" + W + "numPr")
        if num is not None:
            got = num.find(W + "numId")
            lvl = num.find(W + "ilvl")
            direct[ident] = (
                got.get(W + "val", "") if got is not None else None,
                lvl.get(W + "val") if lvl is not None else None)

    def resolve(ident, seen=()):
        if ident is None or ident in seen or ident not in nodes:
            return None
        num_id, ilvl = direct.get(ident, (None, None))
        if num_id is None:
            up = resolve(based.get(ident), seen + (ident,))
            if up is None:
                return None
            up_id, up_lvl = up
            num_id = up_id
            if ilvl is None:
                ilvl = up_lvl
        return (num_id, ilvl)

    return {ident: resolve(ident) for ident in nodes
            if resolve(ident) is not None}


def numbering_defs(root):
    """numId → {ilvl: (numFmt, lvlText)}. `w:abstractNum` 을 풀어 둔다."""
    if root is None:
        return {}, {}
    abstracts = {}
    for one in root.findall(W + "abstractNum"):
        ident = one.get(W + "abstractNumId")
        levels = {}
        for lvl in one.findall(W + "lvl"):
            seat = lvl.get(W + "ilvl")
            fmt = lvl.find(W + "numFmt")
            text = lvl.find(W + "lvlText")
            levels[int(seat) if seat is not None else 0] = (
                fmt.get(W + "val", "") if fmt is not None else "",
                text.get(W + "val", "") if text is not None else "")
        abstracts[ident] = levels
    nums = {}
    for one in root.findall(W + "num"):
        ident = one.get(W + "numId")
        ref = one.find(W + "abstractNumId")
        levels = dict(abstracts.get(
            ref.get(W + "val") if ref is not None else None, {}))
        for over in one.findall(W + "lvlOverride"):
            seat = over.get(W + "ilvl")
            lvl = over.find(W + "lvl")
            if lvl is None or seat is None:
                continue
            fmt = lvl.find(W + "numFmt")
            text = lvl.find(W + "lvlText")
            levels[int(seat)] = (
                fmt.get(W + "val", "") if fmt is not None else "",
                text.get(W + "val", "") if text is not None else "")
        nums[ident] = levels
    return nums, abstracts


def part_names(zf):
    """document.xml 의 rels 에서 파트 경로를 모은다 (제품과 같은 규칙)."""
    rels = xml_of(zf, "word/_rels/document.xml.rels")
    if rels is None:
        return []
    out = []
    for one in list(rels):
        kind = (one.get("Type") or "").replace(PR, "")
        target = one.get("Target") or ""
        if kind in PART_KINDS and not target.startswith("http"):
            path = os.path.normpath(os.path.join("word", target))
            out.append(path.replace(os.sep, "/"))
    return sorted(set(out))


def census(src):
    with zipfile.ZipFile(src) as zf:
        doc = xml_of(zf, "word/document.xml")
        if doc is None:
            return None
        styles = style_numbering(xml_of(zf, "word/styles.xml"))
        nums, _abs = numbering_defs(xml_of(zf, "word/numbering.xml"))
        roots = [doc]
        for name in part_names(zf):
            got = xml_of(zf, name)
            if got is not None:
                roots.append(got)

    out = dict(declared=0, off=0, used_fmt=collections.Counter(),
               unknown=0, unknown_fmt=collections.Counter(),
               no_def=0, no_lvl=0, labeled=0)
    for root in roots:
        for para in paragraphs(root):
            num = para.find(W + "pPr/" + W + "numPr")
            num_id = ilvl = None
            if num is not None:
                got = num.find(W + "numId")
                lvl = num.find(W + "ilvl")
                num_id = got.get(W + "val", "") if got is not None else ""
                ilvl = lvl.get(W + "val") if lvl is not None else None
            else:
                style = para.find(W + "pPr/" + W + "pStyle")
                if style is not None:
                    got = styles.get(style.get(W + "val"))
                    if got is not None:
                        num_id, ilvl = got
            if num_id is None:
                continue
            out["declared"] += 1
            if num_id in ("", "0"):
                out["off"] += 1
                continue
            levels = nums.get(num_id)
            if levels is None:
                out["no_def"] += 1
                continue
            seat = int(ilvl or 0)
            here = levels.get(seat)
            if here is None:
                out["no_lvl"] += 1
                continue
            out["labeled"] += 1
            fmt, text = here
            out["used_fmt"][fmt or "(없음)"] += 1
            # 모르는 꼴 — 제 수준과 `%n` 이 가리키는 수준 **둘 다** 본다.
            # `numbers.label` 은 bullet·none 을 먼저 거른다
            if fmt in ("bullet", "none") or not text:
                continue
            bad = []
            for mark in PLACE.finditer(text):
                want = int(mark.group(1)) - 1
                other = levels.get(want)
                other_fmt = other[0] if other else ""
                if other_fmt not in KNOWN_FMT:
                    bad.append(other_fmt)
            if bad:
                out["unknown"] += 1
                for one in bad:
                    out["unknown_fmt"][one] += 1
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--paths", dest="listing")
    args = ap.parse_args(argv)
    todo = list(args.paths)
    if args.listing:
        with open(args.listing, encoding="utf-8") as handle:
            todo += [one.strip() for one in handle if one.strip()]

    total = collections.Counter()
    used = collections.Counter()
    unknown_fmt = collections.Counter()
    docs = collections.Counter()
    bad = []
    for src in todo:
        try:
            got = census(src)
        except BaseException as exc:                        # noqa: BLE001
            bad.append((src, "%s: %s" % (type(exc).__name__, exc)))
            continue
        if got is None:
            bad.append((src, "word/document.xml 이 없다"))
            continue
        for key in ("declared", "off", "no_def", "no_lvl", "labeled",
                    "unknown"):
            total[key] += got[key]
            if got[key]:
                docs[key] += 1
        used.update(got["used_fmt"])
        unknown_fmt.update(got["unknown_fmt"])

    print("# 독립 센서스 (제품 import 없음)")
    print("경로 %d · 읽은 것 %d · 실패 %d" % (len(todo), len(todo) - len(bad),
                                        len(bad)))
    print()
    print("%-34s %7s %6s" % ("", "건수", "문서"))
    for key, name in (("declared", "실효 numPr 이 있는 문단"),
                      ("off", "  numId 0·빈 값 (번호 끔)"),
                      ("no_def", "  정의 없음 (numId)"),
                      ("no_lvl", "  수준 없음 (ilvl)"),
                      ("labeled", "  라벨이 될 문단"),
                      ("unknown", "그 가운데 모르는 numFmt 를 쓴다")):
        print("%-34s %7d %6d" % (name, total[key], docs[key]))
    print()
    print("## 쓰인 수준의 numFmt 분포 (합 %d)" % sum(used.values()))
    for key, num in used.most_common():
        print("   %-28s %6d" % (key, num))
    if unknown_fmt:
        print()
        print("## 모르는 꼴")
        for key, num in unknown_fmt.most_common():
            print("   %-28s %6d" % (key, num))
    if bad:
        print()
        print("## 실패")
        for src, why in bad:
            print("   %s  %s" % (src, why))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
