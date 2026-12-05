# -*- coding: utf-8 -*-
"""Q-62 검증 — 제품을 import 하지 않는 독립 재현.

읽는 것은 `.docx` 안의 `word/numbering.xml` · `word/styles.xml` ·
`word/document.xml` 뿐이다. 03_src 를 sys.path 에 넣지 않는다.

㉢ 네 조건 (카드·작업자 도구의 머리말과 같은 글):
 1. 자리 i 의 실효 numPr 이 (A, L) 이고 A 가 L 에 startOverride 를 선언
 2. i 가 (A, L) 의 첫 등장
 3. 형제 B != A (같은 abstractNumId) 가 i 앞에서 L 을 올렸다
 4. i 뒤에 (B, L) 이 있다
"""

import collections
import io
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"


def _val(node):
    return node.get(W + "val") if node is not None else None


def numbering_facts(root):
    """(abstract_levels, num_map, over_map) 를 낸다."""
    abstract = {}
    for node in root.findall(W + "abstractNum"):
        ident = node.get(W + "abstractNumId", "")
        abstract[ident] = {one.get(W + "ilvl") for one in node.findall(W + "lvl")}
    nums = {}
    over = {}
    decls = []
    n_num = 0
    n_over = 0
    for node in root.findall(W + "num"):
        n_num += 1
        num_id = node.get(W + "numId", "")
        ab = _val(node.find(W + "abstractNumId")) or ""
        nums[num_id] = ab
        for item in node.findall(W + "lvlOverride"):
            n_over += 1
            start = item.find(W + "startOverride")
            if start is None:
                continue
            ilvl = item.get(W + "ilvl")
            decls.append((num_id, ab, ilvl, start.get(W + "val", ""),
                          item.find(W + "lvl") is not None,
                          ilvl in abstract.get(ab, set())))
            try:
                over.setdefault(num_id, set()).add(int(ilvl))
            except (TypeError, ValueError):
                pass
    return nums, over, decls, n_num, n_over


def style_nums(root):
    """styleId -> (numId, ilvl). basedOn 사슬을 걷는다 (가까운 선언이 이긴다)."""
    raw = {}
    based = {}
    for node in root.findall(W + "style"):
        ident = node.get(W + "styleId") or ""
        pr = node.find(W + "pPr/" + W + "numPr")
        got = (None, None)
        if pr is not None:
            one = pr.find(W + "numId")
            two = pr.find(W + "ilvl")
            got = (one.get(W + "val") if one is not None else None,
                   two.get(W + "val") if two is not None else None)
        raw[ident] = got
        b = node.find(W + "basedOn")
        based[ident] = b.get(W + "val", "") if b is not None else ""
    out = {}
    for ident in raw:
        num, ilvl = raw[ident]
        cur, seen = based.get(ident, ""), {ident}
        for _ in range(16):
            if num is not None or not cur or cur in seen or cur not in raw:
                break
            seen.add(cur)
            num, ilvl = raw[cur]
            cur = based.get(cur, "")
        out[ident] = (num, ilvl)
    return out


def textboxes(para):
    """그 문단에 앵커된 w:txbxContent. mc:Fallback 과 더 안쪽 것은 뺀다."""
    parent = {kid: node for node in para.iter() for kid in node}
    out = []
    for box in para.iter(W + "txbxContent"):
        cursor = parent.get(box)
        skip = False
        while cursor is not None and cursor is not para:
            if cursor.tag == MC + "Fallback":
                skip = True
                break
            if cursor.tag in (W + "txbxContent", W + "p"):
                skip = True
                break
            cursor = parent.get(cursor)
        if not skip:
            out.append(box)
    return out


def block_list(owner):
    """owner 의 블록 열. ('p'|'tbl'|'sdt', element) 이고 상자를 펼친다."""
    out = []
    for child in owner:
        if child.tag == W + "p":
            out.append(("p", child))
            for box in textboxes(child):
                out.extend(block_list(box))
        elif child.tag == W + "tbl":
            out.append(("tbl", child))
        elif child.tag == W + "sdt":
            out.append(("sdt", child))
    return out


def rows_of(tbl):
    """(행, 칸들) 목록. w:sdt 로 감싸진 행·칸을 펼친다."""
    rows = []
    for child in tbl:
        if child.tag == W + "tr":
            rows.append(child)
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            if content is not None:
                rows.extend(one for one in content if one.tag == W + "tr")
    out = []
    for row in rows:
        cells = []
        for child in row:
            if child.tag == W + "tc":
                cells.append(child)
            elif child.tag == W + "sdt":
                content = child.find(W + "sdtContent")
                if content is not None:
                    cells.extend(one for one in content
                                 if one.tag == W + "tc")
        out.append(cells)
    return out


def walk(items, path, out):
    for index, (kind, el) in enumerate(items):
        here = "%s[%d]" % (path, index)
        if kind == "p":
            out.append((here, el))
        elif kind == "tbl":
            for r, cells in enumerate(rows_of(el)):
                for c, cell in enumerate(cells):
                    walk(block_list(cell), "%s.r%dc%d" % (here, r, c), out)
        elif kind == "sdt":
            content = el.find(W + "sdtContent")
            if content is not None:
                walk(block_list(content), here + "sdt", out)


def para_text(para):
    out = []
    for node in para.iter():
        if node.tag == W + "t":
            out.append(node.text or "")
        elif node.tag == W + "tab":
            out.append("\t")
    return "".join(out)


def sites_of(docx):
    """(path, numId, ilvl, 글자) 를 문서 순서로. 번호 없는 자리는 뺀다."""
    with zipfile.ZipFile(docx) as archive:
        names = archive.namelist()
        if "word/numbering.xml" not in names:
            return None
        num_root = ET.fromstring(archive.read("word/numbering.xml"))
        styles = {}
        if "word/styles.xml" in names:
            styles = style_nums(ET.fromstring(archive.read("word/styles.xml")))
        doc_root = ET.fromstring(archive.read("word/document.xml"))
    nums, over, decls, n_num, n_over = numbering_facts(num_root)
    body = doc_root.find(W + "body")
    paras = []
    if body is not None:
        walk(block_list(body), "body", paras)
    out = []
    for path, para in paras:
        pr = para.find(W + "pPr")
        num_id = None
        ilvl = None
        direct = pr.find(W + "numPr") if pr is not None else None
        if direct is not None:
            one = direct.find(W + "numId")
            two = direct.find(W + "ilvl")
            num_id = one.get(W + "val", "") if one is not None else ""
            raw = two.get(W + "val") if two is not None else None
            try:
                ilvl = int(raw) if raw is not None else 0
            except ValueError:
                ilvl = 0
            if ilvl is None:
                ilvl = 0
        else:
            pstyle = pr.find(W + "pStyle") if pr is not None else None
            ident = pstyle.get(W + "val", "") if pstyle is not None else ""
            got = styles.get(ident, (None, None))
            if got[0] is None:
                continue
            num_id = got[0]
            try:
                ilvl = int(got[1] or 0)
            except ValueError:
                ilvl = 0
        if num_id in (None, "", "0"):
            continue
        out.append((path, num_id, ilvl, para_text(para)))
    return out, nums, over, decls, n_num, n_over


def joins(docx):
    got = sites_of(docx)
    if got is None:
        return None
    seq, nums, over, decls, n_num, n_over = got
    kin = collections.defaultdict(set)
    for num_id, ab in nums.items():
        if ab:
            kin[ab].add(num_id)
    family = {num_id: frozenset(kin.get(ab, set()) - {num_id})
              for num_id, ab in nums.items()}
    used = {(a, b) for _p, a, b, _t in seq}
    used_decl = 0
    kin_decl = 0
    for num_id, _ab, ilvl, _v, _l, _k in decls:
        try:
            level = int(ilvl)
        except (TypeError, ValueError):
            continue
        if (num_id, level) in used:
            used_decl += 1
        if family.get(num_id):
            kin_decl += 1
    seen = set()
    found = []
    for index, (path, num_id, level, text) in enumerate(seq):
        fresh = (num_id, level) not in seen
        seen.add((num_id, level))
        if not fresh or level not in over.get(num_id, ()):
            continue
        ahead = {other for other in family.get(num_id, ())
                 if (other, level) in seen}
        if not ahead:
            continue
        for after in range(index + 1, len(seq)):
            later = seq[after]
            if later[2] == level and later[1] in ahead:
                found.append((path, num_id, level, later[0], later[1],
                              text[:40], later[3][:40]))
                break
    return used_decl, kin_decl, found, decls, n_num, n_over


def main(argv):
    paths = []
    if argv and argv[0] == "--paths":
        with io.open(argv[1], encoding="utf-8") as fp:
            paths = [line.rstrip("\n") for line in fp if line.strip()]
    else:
        paths = list(argv)
    total_decl = 0
    decl_paths = set()
    both = 0
    both_paths = set()
    unknown = 0
    unknown_paths = set()
    with_num = 0
    n_num = 0
    n_over = 0
    used_total = 0
    kin_total = 0
    all_join = []
    for docx in paths:
        got = joins(docx)
        if got is None:
            continue
        with_num += 1
        used, kinc, found, decls, nn, no = got
        n_num += nn
        n_over += no
        total_decl += len(decls)
        if decls:
            decl_paths.add(docx)
        for one in decls:
            if one[4]:
                both += 1
                both_paths.add(docx)
            if not one[5]:
                unknown += 1
                unknown_paths.add(docx)
        used_total += used
        kin_total += kinc
        for one in found:
            all_join.append((docx,) + one)
    print("받은 경로 %d · numbering.xml 있는 경로 %d" % (len(paths), with_num))
    print("w:num %d · w:lvlOverride %d" % (n_num, n_over))
    print("w:startOverride %d선언 · %d경로" % (total_decl, len(decl_paths)))
    print("  w:lvl 과 함께 %d선언 · %d경로" % (both, len(both_paths)))
    print("  ilvl 이 추상에 없는 것 %d선언 · %d경로"
          % (unknown, len(unknown_paths)))
    print("쓰인 선언 %d · 형제 있는 선언 %d" % (used_total, kin_total))
    print("㉢ 잇는 자리 %d · %d경로"
          % (len(all_join), len({r[0] for r in all_join})))
    for row in all_join:
        print("  %-28s %-16s A=%-3s L=%d -> %-16s B=%-3s | %s | %s"
              % (os.path.basename(row[0])[:28], row[1], row[2], row[3],
                 row[4], row[5], row[6], row[7]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
