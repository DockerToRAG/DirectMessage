# -*- coding: utf-8 -*-
"""Q-64 · **원문 XML 만** 읽는 문단 조사 — 제품을 import 하지 않는다.

## 왜 따로 두는가

F-52 가 묻는 것은 "번호가 붙었는데 **글자가 빈** 문단" 이다. 그 "빈" 을
제품(`ir0.Paragraph.text`)으로 재면 **제품이 글자를 잃었을 때도 비어
보인다** — 자문자답이다. 그래서 이 파일은

* `03_src` 를 `sys.path` 에 넣지 않는다
* `word2md` 를 import 하지 않는다
* `zipfile` 과 `xml.etree.ElementTree` 로 `w:t` 를 직접 모은다

읽는 글자는 **`w:t` 뿐**이다. `w:instrText`(필드 코드) · `w:delText`
(지운 글자)는 다른 태그이므로 섞이지 않고, 각각 따로 센다.

**한 가지 더 섞인다** — `w:moveFrom`(옮기기 전 사본) 안의 `w:t` 도 센다.
그 글자는 `w:moveTo` 쪽에 한 번 더 있으므로 **같은 글자를 두 번 세는
자리**다. 측정으로 확인한 규모는 코퍼스 330문서에서 **2문단**이고 둘 다
제품이 옳게 버린 자리다. 번호 붙은 빈 문단 쪽에는 `w:t` 가 아예 0개이므로
이 겹침이 그 수를 가리지 못한다.

## 경로 규약은 **제품의 것을 쓴다** — 그래야 짝지을 수 있다

경로(`body[3]` · `body[7].r2c0[0]` · `body[9]sdt[1]`)는
`03_src/word2md/dla/walk.py` 가 정한 규약이고, 짝을 지으려면 같은 규약이
필요하다. 규약만 같고 **구현은 여기서 다시 쓴다.** 규약이 어긋났는지는
`q64_blank.py` 가 **경로 집합을 맞대어** 확인한다 — 어긋나면 대칭차가
0 이 아니다.

규약의 세 가지는 OOXML 쪽 사실이 아니라 제품의 선택이므로 여기 적어 둔다.

1. 블록은 `w:p` · `w:tbl` · `w:sdt` 셋이다. 그 밖(`w:sectPr` ·
   문단 밖 `w:bookmarkStart` 등)은 자리를 차지하지 않는다
2. 문단에 앵커된 **텍스트 상자**의 블록은 그 문단 **바로 뒤**에 펼쳐
   같은 컨테이너의 다음 자리를 차지한다 (D-53)
3. `w:tr` · `w:tc` 를 감싼 `w:sdt` 는 벗긴다

## 상자 중복 — `mc:Fallback` 을 뺀다

`mc:AlternateContent` 는 같은 상자를 `mc:Choice`(DrawingML)와
`mc:Fallback`(VML)에 **두 벌** 적는다. 둘 다 읽으면 글자가 두 번 세어진다.
`Fallback` 쪽은 빼고, **뺀 양을 따로 찍는다** — 숨기지 않는다.

## 세는 갈래 (AGENTS.md §6.6)

이 파일은 **출력을 세지 않는다.** 원문 쪽 사실만 적고, 출력 횟수의 세
갈래(0번 · 1번 · 2번 이상)는 `q64_blank.py` 가 붙인다. 그래서 이 파일의
수로는 **손실·중복 어느 쪽도 말할 수 없다.**

    python3 -I 05_external/tools/q64_xml.py --paths <목록> -o <출력.jsonl>

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import io
import json
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"


# ── 블록 열 만들기 ────────────────────────────────────────────────────

def _textboxes(para):
    """그 문단에 앵커된 `w:txbxContent`. `mc:Fallback` 과 **더 안쪽 문단의
    상자**는 뺀다 — 안쪽 문단이 자기 차례에 펼친다."""
    parent = {kid: node for node in para.iter() for kid in node}
    out = []
    dropped = 0
    for box in para.iter(W + "txbxContent"):
        cursor = parent.get(box)
        skip = ""
        while cursor is not None and cursor is not para:
            if cursor.tag == MC + "Fallback":
                skip = "fallback"
                break
            if cursor.tag in (W + "txbxContent", W + "p"):
                skip = "inner"
                break
            cursor = parent.get(cursor)
        if skip:
            dropped += 1
        else:
            out.append(box)
    return out, dropped


def _build(owner, out, drops):
    """`owner` 의 자식에서 블록 열을 만든다. `out` 은 `(종류, 원소)` 목록."""
    for child in owner:
        if child.tag == W + "p":
            out.append(("p", child))
            boxes, dropped = _textboxes(child)
            drops[0] += dropped
            for box in boxes:
                inner = []
                _build(box, inner, drops)
                out.extend(inner)
        elif child.tag == W + "tbl":
            out.append(("tbl", child))
        elif child.tag == W + "sdt":
            out.append(("sdt", child))


def _rows(node):
    """`w:tr` 을 차례로. `w:sdt` 로 감싸인 행을 벗긴다."""
    for child in node:
        if child.tag == W + "tr":
            yield child
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            if content is not None:
                for one in _rows(content):
                    yield one


def _cells(row):
    """`w:tc` 를 차례로. `w:sdt` 로 감싸인 셀을 벗긴다."""
    for child in row:
        if child.tag == W + "tc":
            yield child
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            if content is not None:
                for one in _cells(content):
                    yield one


# ── 문단 안을 센다 ───────────────────────────────────────────────────

def _under(para):
    """문단 안 원소마다 `(원소, 상자 안인가, Fallback 안인가, 어버이 태그)`.

    어버이 태그를 함께 내는 이유는 **같은 이름이 두 뜻으로 쓰이기**
    때문이다 — `w:r/w:tab` 은 탭 **글자**이고 `w:pPr/w:tabs/w:tab` 은 탭
    **정지 위치 선언**이다. 어버이를 보지 않으면 글자가 없는 문단이 탭을
    가진 것으로 세어진다 (첫 판에서 그렇게 셌다).
    """
    parent = {kid: node for node in para.iter() for kid in node}

    def flags(node):
        box = fall = False
        cursor = parent.get(node)
        while cursor is not None and cursor is not para:
            if cursor.tag == W + "txbxContent":
                box = True
            if cursor.tag == MC + "Fallback":
                fall = True
            cursor = parent.get(cursor)
        return box, fall

    for node in para.iter():
        if node is para:
            continue
        box, fall = flags(node)
        owner = parent.get(node)
        yield node, box, fall, (owner.tag if owner is not None else "")


def _num_of(para):
    """문단이 **직접** 쓴 `w:numPr`. `(numId, ilvl)` 또는 `(None, None)`."""
    pr = para.find(W + "pPr")
    if pr is None:
        return None, None
    num = pr.find(W + "numPr")
    if num is None:
        return None, None
    nid = num.find(W + "numId")
    lvl = num.find(W + "ilvl")
    return ((nid.get(W + "val") if nid is not None else None),
            (lvl.get(W + "val") if lvl is not None else None))


def _style_of(para):
    pr = para.find(W + "pPr")
    if pr is None:
        return ""
    got = pr.find(W + "pStyle")
    return got.get(W + "val", "") if got is not None else ""


def _sectpr_of(para):
    """`w:pPr/w:sectPr` 가 있는가. **구역 끝 문단**이라는 선언이다.

    Word 는 구역 나누기를 문단의 `pPr` 에 붙인다. 그래서 글자가 없는
    문단이 구역 경계로만 존재할 수 있다 — 글쓴이가 넣은 **문단**이지
    글이 아니다.
    """
    pr = para.find(W + "pPr")
    return pr is not None and pr.find(W + "sectPr") is not None


def _spacing_of(para):
    """`w:pPr/w:spacing` 의 속성 원문. 줄 간격용 빈 문단인지의 단서다."""
    pr = para.find(W + "pPr")
    if pr is None:
        return {}
    got = pr.find(W + "spacing")
    if got is None:
        return {}
    return {k.replace(W, ""): v for k, v in got.attrib.items()}


def _styles(archive):
    """`styleId` → `(basedOn, numId, ilvl, name)`. 조회만 한다."""
    out = {}
    if "word/styles.xml" not in archive.namelist():
        return out
    try:
        root = ET.fromstring(archive.read("word/styles.xml"))
    except ET.ParseError:
        return out
    for node in root.findall(W + "style"):
        ident = node.get(W + "styleId", "")
        based = node.find(W + "basedOn")
        name = node.find(W + "name")
        num = node.find(W + "pPr/" + W + "numPr")
        nid = num.find(W + "numId") if num is not None else None
        lvl = num.find(W + "ilvl") if num is not None else None
        out[ident] = {
            "basedOn": based.get(W + "val", "") if based is not None else "",
            "numId": nid.get(W + "val") if nid is not None else None,
            "ilvl": lvl.get(W + "val") if lvl is not None else None,
            "name": name.get(W + "val", "") if name is not None else "",
        }
    return out


def _style_num(styles, ident):
    """스타일 사슬을 따라 올라가 `numId` 를 찾는다. 되돌이를 막는다."""
    seen = set()
    while ident and ident in styles and ident not in seen:
        seen.add(ident)
        one = styles[ident]
        if one["numId"] is not None:
            return one["numId"], one["ilvl"], ident
        ident = one["basedOn"]
    return None, None, ""


def _lvl_texts(archive):
    """`numId` → `ilvl` → `(numFmt, lvlText)`. 선언만 읽는다."""
    out = {}
    if "word/numbering.xml" not in archive.namelist():
        return out
    try:
        root = ET.fromstring(archive.read("word/numbering.xml"))
    except ET.ParseError:
        return out
    abstract = {}
    for node in root.findall(W + "abstractNum"):
        key = node.get(W + "abstractNumId", "")
        levels = {}
        for lvl in node.findall(W + "lvl"):
            fmt = lvl.find(W + "numFmt")
            text = lvl.find(W + "lvlText")
            levels[lvl.get(W + "ilvl", "")] = (
                fmt.get(W + "val", "") if fmt is not None else "",
                text.get(W + "val", "") if text is not None else "")
        abstract[key] = levels
    for node in root.findall(W + "num"):
        nid = node.get(W + "numId", "")
        ref = node.find(W + "abstractNumId")
        key = ref.get(W + "val", "") if ref is not None else ""
        out[nid] = dict(abstract.get(key, {}))
        for over in node.findall(W + "lvlOverride"):
            lvl = over.find(W + "lvl")
            if lvl is None:
                continue
            fmt = lvl.find(W + "numFmt")
            text = lvl.find(W + "lvlText")
            cur = out[nid].get(lvl.get(W + "ilvl", ""), ("", ""))
            out[nid][lvl.get(W + "ilvl", "")] = (
                fmt.get(W + "val", "") if fmt is not None else cur[0],
                text.get(W + "val", "") if text is not None else cur[1])
    return out


def _para_facts(para):
    """문단 하나의 원문 사실. **`w:t` 만 글자로 센다.**"""
    out = {
        "wt": "", "wt_box": "", "wt_fall": "",
        "n_t": 0, "n_t_box": 0, "n_t_fall": 0,
        "instr": "", "deltext": "",
        "n_r": 0, "n_fldsimple": 0, "n_instrtext": 0,
        "n_tab": 0, "n_tabstop": 0, "n_br": 0, "n_sym": 0,
        "n_nobreakhyphen": 0,
        "n_drawing": 0, "n_pict": 0, "n_object": 0, "n_chart": 0,
        "n_math": 0, "n_bookmarkstart": 0,
        "n_footnoteref": 0, "n_endnoteref": 0, "n_commentref": 0,
        "n_txbx": 0,
    }
    for node, box, fall, owner in _under(para):
        tag = node.tag
        if tag == W + "t":
            value = node.text or ""
            if fall:
                out["wt_fall"] += value
                out["n_t_fall"] += 1
            elif box:
                out["wt_box"] += value
                out["n_t_box"] += 1
            else:
                out["wt"] += value
                out["n_t"] += 1
        elif tag == W + "instrText":
            if not fall:
                out["instr"] += node.text or ""
                out["n_instrtext"] += 1
        elif tag == W + "delText":
            if not fall:
                out["deltext"] += node.text or ""
        elif tag == W + "r" and not box and not fall:
            out["n_r"] += 1
        elif tag == W + "fldSimple" and not fall:
            out["n_fldsimple"] += 1
        elif tag == W + "tab" and not box and not fall:
            # `w:r` 안이면 탭 **글자**, `w:tabs` 안이면 탭 **정지 선언**이다
            if owner == W + "r":
                out["n_tab"] += 1
            else:
                out["n_tabstop"] += 1
        elif tag == W + "br" and not box and not fall:
            out["n_br"] += 1
        elif tag == W + "sym" and not box and not fall:
            out["n_sym"] += 1
        elif tag == W + "noBreakHyphen" and not box and not fall:
            out["n_nobreakhyphen"] += 1
        elif tag == W + "drawing" and not fall:
            out["n_drawing"] += 1
        elif tag == W + "pict" and not fall:
            out["n_pict"] += 1
        elif tag == W + "object" and not fall:
            out["n_object"] += 1
        elif tag == C + "chart" and not fall:
            out["n_chart"] += 1
        elif tag == M + "oMath" and not fall:
            out["n_math"] += 1
        elif tag == W + "bookmarkStart":
            out["n_bookmarkstart"] += 1
        elif tag == W + "footnoteReference" and not fall:
            out["n_footnoteref"] += 1
        elif tag == W + "endnoteReference" and not fall:
            out["n_endnoteref"] += 1
        elif tag == W + "commentReference" and not fall:
            out["n_commentref"] += 1
        elif tag == W + "txbxContent" and not fall:
            out["n_txbx"] += 1
    return out


# ── 순회 ─────────────────────────────────────────────────────────────

def _walk(blocks, path, out, ctx, drops):
    for index, (kind, elem) in enumerate(blocks):
        here = "%s[%d]" % (path, index)
        if kind == "p":
            out.append((here, elem, dict(ctx)))
        elif kind == "tbl":
            rows = list(_rows(elem))
            # 그 표 **첫 행**의 칸 글자. 번호 열(`№`)인지 가리는 단서다
            head = []
            if rows:
                for cell in _cells(rows[0]):
                    head.append("".join(node.text or ""
                                        for node in cell.iter(W + "t")))
            for r, row in enumerate(rows):
                cells = list(_cells(row))
                texts = []
                for cell in cells:
                    texts.append(sum(len(node.text or "")
                                     for node in cell.iter(W + "t")))
                for c, cell in enumerate(cells):
                    inner = []
                    _build(cell, inner, drops)
                    nest = dict(ctx)
                    nest.update({
                        "col": c, "ncells": len(cells),
                        "nrows": len(rows),
                        "cell_blocks": len(inner),
                        "row_other_chars": sum(texts) - texts[c],
                        "tbl_path": here,
                        "col_head": (head[c] if c < len(head) else ""),
                        "row_index": r,
                    })
                    _walk(inner, "%s.r%dc%d" % (here, r, c), out, nest, drops)
        elif kind == "sdt":
            content = elem.find(W + "sdtContent")
            inner = []
            if content is not None:
                _build(content, inner, drops)
            _walk(inner, here + "sdt", out, dict(ctx), drops)


def census(docx):
    """문서 하나. `(기록 목록, 요약)`."""
    with zipfile.ZipFile(docx) as archive:
        names = archive.namelist()
        if "word/document.xml" not in names:
            raise ValueError("word/document.xml 이 없다")
        root = ET.fromstring(archive.read("word/document.xml"))
        styles = _styles(archive)
        decl = _lvl_texts(archive)
    body = root.find(W + "body")
    if body is None:
        raise ValueError("w:body 가 없다")
    drops = [0]
    blocks = []
    _build(body, blocks, drops)
    sites = []
    _walk(blocks, "body", sites, {}, drops)

    rows = []
    for path, elem, ctx in sites:
        facts = _para_facts(elem)
        nid, ilvl = _num_of(elem)
        style = _style_of(elem)
        s_nid, s_ilvl, s_from = _style_num(styles, style)
        use_nid = nid if nid is not None else s_nid
        use_ilvl = ilvl if ilvl is not None else (
            s_ilvl if nid is None else None)
        fmt, lvl_text = decl.get(use_nid or "", {}).get(
            str(use_ilvl if use_ilvl is not None else 0), ("", ""))
        one = {
            "docx": docx, "path": path,
            "numId": nid, "ilvl": ilvl,
            "style": style, "style_name": styles.get(style, {}).get("name",
                                                                    ""),
            "style_numId": s_nid, "style_ilvl": s_ilvl,
            "style_num_from": s_from,
            "eff_numId": use_nid, "eff_ilvl": use_ilvl,
            "numFmt": fmt, "lvlText": lvl_text,
            "spacing": _spacing_of(elem),
            "sectpr": _sectpr_of(elem),
        }
        one.update(facts)
        one.update(ctx)
        rows.append(one)
    summary = {"docx": docx, "paragraphs": len(rows),
               "blocks": len(blocks), "boxes_dropped": drops[0]}
    return rows, summary


def show(docx, want, around=1):
    """경로 몇 개의 **원문 XML 을 그대로** 찍는다. 이웃도 함께 낸다.

    표가 아니라 **글자**로 확인하려고 둔다 — 집계 표만 보면 그 문단이
    무엇인지 알 수 없다.
    """
    with zipfile.ZipFile(docx) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    body = root.find(W + "body")
    drops = [0]
    blocks = []
    _build(body, blocks, drops)
    sites = []
    _walk(blocks, "body", sites, {}, drops)
    order = {path: i for i, (path, _e, _c) in enumerate(sites)}
    pick = set()
    for path in want:
        at = order.get(path)
        if at is None:
            sys.stdout.write("## %s — 그 경로가 없다\n" % path)
            continue
        for step in range(-around, around + 1):
            if 0 <= at + step < len(sites):
                pick.add(at + step)
    for at in sorted(pick):
        path, elem, _ctx = sites[at]
        sys.stdout.write("## [%d] %s%s\n"
                         % (at, path, "  ← 찾던 자리" if path in want else ""))
        raw = ET.tostring(elem, encoding="unicode")
        raw = raw.replace("{%s}" % W[1:-1], "w:")
        sys.stdout.write(raw.strip()[:2400] + "\n\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docx", nargs="*")
    ap.add_argument("--paths", help="경로 목록 파일. 공백 든 이름 때문에 있다")
    ap.add_argument("-o", "--out", help="JSONL 출력")
    ap.add_argument("--show", default="",
                    help="원문 XML 을 찍을 경로들 (쉼표로 나눈다)")
    ap.add_argument("--around", type=int, default=1)
    args = ap.parse_args(argv)

    if args.show:
        want = [x.strip() for x in args.show.split(",") if x.strip()]
        for docx in args.docx:
            sys.stdout.write("# %s\n\n" % docx)
            show(docx, want, args.around)
        return 0
    if not args.out:
        ap.error("--out 이 없다")

    paths = list(args.docx)
    if args.paths:
        with io.open(args.paths, encoding="utf-8") as handle:
            paths += [x.rstrip("\n") for x in handle if x.strip()]

    broke = []
    total = 0
    with io.open(args.out, "w", encoding="utf-8") as handle:
        for docx in paths:
            try:
                rows, summary = census(docx)
            except Exception as exc:                      # noqa: BLE001
                broke.append((docx, "%s: %s" % (type(exc).__name__, exc)))
                continue
            total += len(rows)
            for one in rows:
                handle.write(json.dumps(one, ensure_ascii=False,
                                        sort_keys=True) + "\n")
            sys.stderr.write("%s\t문단 %d\t블록 %d\t상자 중복 제외 %d\n"
                             % (os.path.basename(docx), summary["paragraphs"],
                                summary["blocks"], summary["boxes_dropped"]))
    sys.stderr.write("합계 문단 %d · 문서 %d · 실패 %d\n"
                     % (total, len(paths) - len(broke), len(broke)))
    for docx, why in broke:
        sys.stderr.write("실패 %s — %s\n" % (docx, why))
    return 0


if __name__ == "__main__":
    sys.exit(main())
