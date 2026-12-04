# -*- coding: utf-8 -*-
"""Q-04 — F-36 · F-37 · F-4 의 **기제와 규모**를 전수로 잰다 (측정 전용).

세 결함은 `roundtrip`·`once` 의 KNOWN 목록에 적혀 빨간불이 꺼져 있다.
그 목록은 "알려진 실패" 를 적는 자리이고 **원인을 적는 자리가 아니다.**
고치기 전에 기제를 확인한다. **제품 코드는 고치지 않는다.**

## ① F-36 — 파트 안 글상자 문단이 IR₀ 에 오지 않는다

파트의 블록을 거두는 길이 **둘**이다.

    header1.xml·footer1.xml  루트 직속 → `_blocks_of(child)`
    footnotes·endnotes·comments  래퍼 → `_blocks(child)`  (boxes 기본값)

`_blocks_of` 는 `_textboxes` 분기가 **없고**, `_blocks(child)` 는
`boxes=False` 라 `if not boxes: continue` 에서 상자를 버린다. 기록은
앞의 하나만 적고 있다. 그래서 두 길을 **따로 세고**, `boxes` 를 참으로
돌린 복제 경로로 **몇 문단이 돌아오는가**를 센다.

돌아오는 문단을 **파트 종류별로** 나눈다 — 머리말·꼬리말은 정책상
출력하지 않지만 **각주는 출력된다** (`emit` 이 `kind != "footnotes"` 를
건너뛴다 · F-5). 각주 쪽에 상자가 있으면 "출력 손실 0" 이 깨진다.

## ② F-37 — 파트 안 표의 칸 문단이 IR₁ 트리에 없다

`once` 와 같은 계산을 하고 (최종 열 ↔ 트리 잎) 어긋난 노드를
`container` · 부모 모양으로 나눈다. `w:sdt` 와 중첩 표가 같은 자리를
지나는지 본다.

## ③ F-4 — VML 을 `ir0.Math` 로 담는다

`ir0.Math` 를 전수로 거둬 **원문 뿌리 태그**로 나눈다 (`m:oMath` ·
`m:oMathPara` · `w:pict`). `w:pict` 는 `v:imagedata/@r:id` 가 있는지
(= 꺼낼 바이트가 있는지)와 `v:textbox` 가 있는지(= 글자가 있는지)로 또
나눈다. 그리고 `omml.to_latex` 가 그 원문에서 무엇을 내는지 센다.

바이트가 딸린 VML(`w:pict`·`w:object` 안의 `v:imagedata/@r:id`)은 원문
XML 쪽에서 따로 세어 `VML_census.txt` 의 19건·12문서와 대조한다.

    python3 -I 05_external/tools/q04_cause.py <문서...>
"""

from __future__ import annotations

import argparse
import collections
import dataclasses
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import ir0, materialize, omml, parse            # noqa: E402
from word2md.dla import pipeline, walk                       # noqa: E402
from word2md.ir1 import tree                                 # noqa: E402

import h1_decl as H1                                         # noqa: E402

W = parse.W
MC = parse.MC
V = "{urn:schemas-microsoft-com:vml}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

# 파트 컨테이너의 종류. **글자로 적는다** — `tree._PART_CONTAINERS` 를
# 읽으면 그 상수가 바뀔 때 측정도 같이 움직여 변이를 못 잡는다
# (AGENTS §6.5)
PART_KINDS = ("header", "footer", "footnotes", "endnotes", "comments")
# 각주 파트만 출력된다 (`emit` 의 `kind != "footnotes"` · F-5)
EMITTED_PART = "footnotes"


# ── ① F-36 ──────────────────────────────────────────────────────────────


def count_paras(blocks) -> int:
    """블록 열 안의 `ir0.Paragraph` 수. 표 칸과 `sdt` 안을 포함한다."""
    got = 0
    for one in blocks:
        if isinstance(one, ir0.Paragraph):
            got += 1
        elif isinstance(one, ir0.Table):
            for row in one.rows:
                for cell in row.cells:
                    got += count_paras(cell.blocks)
        elif isinstance(one, ir0.Sdt):
            got += count_paras(one.blocks)
    return got


def _expand_blocks_of(child):
    """`_blocks_of` 의 **복제**에 글상자 분기를 더한 것.

    제품 코드를 고치지 않고 "고치면 몇 문단이 돌아오는가" 를 재기 위한
    사본이다. 본문 쪽 `_blocks` 와 같은 선형화 규칙을 쓴다 (D-53).
    """
    if child.tag == W + "p":
        out = [parse._paragraph(child)]
        for box in parse._textboxes(child):
            for block in parse._blocks(box, True):
                out.append(dataclasses.replace(block, origin="textbox",
                                               anchor="0")
                           if hasattr(block, "origin") else block)
        return out
    if child.tag == W + "tbl":
        return [parse._table(child, True)]
    if child.tag == W + "sdt":
        return [parse._sdt(child, True)]
    return []


def parse_expanded(path):
    """파트에서도 글상자를 펼치는 `parse.parse`.

    `_blocks` 를 `boxes=True` 로 고정하면 각주·미주·주석 래퍼 경로
    (`_part_blocks` 의 `_blocks(child)`)까지 함께 덮인다. 본문은 이미
    `_blocks(body, True)` 라 바뀌지 않는다.
    """
    old_blocks = parse._blocks
    old_of = parse._blocks_of

    def forced(owner, boxes=False):
        return old_blocks(owner, True)

    parse._blocks = forced
    parse._blocks_of = _expand_blocks_of
    try:
        return parse.parse(path)
    finally:
        parse._blocks = old_blocks
        parse._blocks_of = old_of


def _part_xml(path):
    """`{패키지 경로: 뿌리 element}`. 파트 후보 XML 전부."""
    out = {}
    with zipfile.ZipFile(path) as box:
        for name in sorted(box.namelist()):
            base = os.path.basename(name)
            if not name.startswith("word/") or not name.endswith(".xml"):
                continue
            if not base.startswith(("header", "footer", "footnote",
                                    "endnote", "comment")):
                continue
            try:
                out[name] = ET.fromstring(box.read(name))
            except ET.ParseError:
                continue
    return out


def _routes(root):
    """파트 XML 하나의 **글상자 경로별 문단 수**.

    `mc:Fallback` 쪽 사본은 뺀다 (D-53 — 같은 상자가 두 벌이다). 안쪽
    상자는 밖 상자가 이미 세므로 **가장 바깥 상자만** 센다.
    """
    parent = {kid: node for node in root.iter() for kid in node}
    got = collections.Counter()
    for shell in root.iter(W + "txbxContent"):
        chain = []
        cursor = parent.get(shell)
        while cursor is not None:
            chain.append(cursor.tag)
            cursor = parent.get(cursor)
        if MC + "Fallback" in chain or W + "txbxContent" in chain:
            continue
        top = chain[-2] if len(chain) >= 2 else ""   # 루트 직속 자식
        if top in (W + "footnote", W + "endnote", W + "comment"):
            route = "래퍼"
        elif W + "tbl" in chain:
            route = "파트 표 칸"
        elif W + "sdt" in chain:
            route = "파트 sdt"
        elif top == W + "p":
            route = "파트 직속 문단"
        else:
            route = "그 밖"
        if route == "래퍼":
            route = "래퍼 표 칸" if W + "tbl" in chain else "래퍼 문단"
        got[route] += len(list(shell.iter(W + "p")))
    return got


def f36(path, doc, wide):
    """`(파트 종류별 회수 문단, 경로별 문단, 남은 어긋남)`."""
    base = {p.name: count_paras(p.blocks) for p in doc.parts}
    kind = {p.name: p.kind for p in doc.parts}
    after = {p.name: count_paras(p.blocks) for p in wide.parts}
    back = collections.Counter()
    for name in sorted(base):
        if after.get(name, 0) != base[name]:
            back[kind.get(name, "?")] += after[name] - base[name]

    routes = collections.Counter()
    left = collections.Counter()
    for name, root in sorted(_part_xml(path).items()):
        if name not in base:
            continue           # 관계에 없는 파트. IR₀ 가 읽지 않는다
        for route, count in sorted(_routes(root).items()):
            routes[route] += count
        blocked = set()
        for skip in root.iter(MC + "Fallback"):
            for node in skip.iter():
                blocked.add(id(node))
        raw = sum(1 for one in root.iter(W + "p") if id(one) not in blocked)
        if raw != after.get(name, 0):
            left[kind.get(name, "?")] += raw - after.get(name, 0)
    return back, routes, left


# ── ② F-37 ──────────────────────────────────────────────────────────────


def leaves(group, out):
    for member in group.members:
        if hasattr(member, "members"):
            leaves(member, out)
        else:
            out.append(member.path)
    return out


def final_nodes(doc):
    """`once` 가 보는 **최종 열**. 문서 하나에 한 번만 돈다."""
    labels = pipeline.run(doc)
    done = materialize.apply(labels.refined, labels.tables,
                             walk.tables(doc), pages=labels.pages1)
    return done.nodes


def f37(nodes):
    """`once` 와 같은 계산. 어긋난 노드를 자리별로 나눈다."""
    done_nodes = nodes
    got = leaves(tree.build(done_nodes), [])
    want = collections.Counter(node.path for node in done_nodes)
    have = collections.Counter(got)
    by_path = {node.path: node for node in done_nodes}
    miss = sorted(p for p in want if have[p] != want[p])
    stray = sorted(p for p in have if p not in want)

    where = collections.Counter()
    chars = 0
    for one in miss:
        node = by_path[one]
        head = one.split("[")[0]
        part = head if head.startswith("word/") else "본문"
        depth = one.count(".r")
        if part == "본문":
            spot = "본문"
        elif depth == 0:
            spot = "파트 직속"
        elif depth == 1:
            spot = "파트 표 칸"
        else:
            spot = "파트 중첩 표 칸"
        if "sdt" in one:
            spot += "+sdt"
        where["%s · container=%s" % (spot, node.container)] += 1
        chars += len(node.text)
    return len(miss), len(stray), where, chars, len(done_nodes), len(got)


def _tables_in(blocks, path):
    """`walk._walk_tables` 와 같은 경로 규약으로 표 경로를 낸다.

    `walk.tables` 는 **본문만** 돈다 (`walk.py` 의 `tables`). 그래서 파트
    안 표에는 `table` 라벨이 아예 없다 — `once` 는 최종 열에도 트리에도
    없는 것은 보지 못한다. 그 수를 따로 센다.
    """
    for index, block in enumerate(blocks):
        here = "%s[%d]" % (path, index)
        if isinstance(block, ir0.Table):
            yield here
            for r, row in enumerate(block.rows):
                for c, cell in enumerate(row.cells):
                    yield from _tables_in(cell.blocks,
                                          "%s.r%dc%d" % (here, r, c))
        elif isinstance(block, ir0.Sdt):
            yield from _tables_in(block.blocks, here + "sdt")


def part_tables(doc, nodes):
    """`(파트 종류, 라벨 유무)` 별 파트 안 표 수."""
    seen = set(node.path for node in nodes)
    got = collections.Counter()
    for part in doc.parts:
        for one in _tables_in(part.blocks, part.name):
            got[(part.kind, "라벨 있다" if one in seen else "라벨 없다")] += 1
    return got


def part_sdt_ok(nodes):
    """파트 `w:sdt` 안의 노드가 트리에 있는가 — 사전 기대 ②의 확인."""
    got = set(leaves(tree.build(nodes), []))
    have = miss = 0
    for node in nodes:
        head = node.path.split("[")[0]
        if not head.startswith("word/") or "sdt" not in node.path:
            continue
        have += 1
        if node.path not in got:
            miss += 1
    return have, miss


# ── ③ F-4 ───────────────────────────────────────────────────────────────


def inlines_of(blocks):
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            for item in block.inlines:
                yield item
                if isinstance(item, ir0.Hyperlink):
                    for kid in item.children:
                        yield kid
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    yield from inlines_of(cell.blocks)
        elif isinstance(block, ir0.Sdt):
            yield from inlines_of(block.blocks)


def math_census(doc):
    """`ir0.Math` 를 **원문 뿌리 태그**로 나눈다."""
    got = collections.Counter()
    for where, blocks in [("본문", doc.body)] + [
            ("파트", p.blocks) for p in doc.parts]:
        for item in inlines_of(blocks):
            if not isinstance(item, ir0.Math):
                continue
            try:
                root = ET.fromstring(item.xml)
            except ET.ParseError:
                got[(where, "파싱 실패", "", "")] += 1
                continue
            tag = root.tag.split("}")[-1]
            if tag != "pict":
                got[(where, tag, "", "tex" if omml.to_latex(item.xml)
                     else "빈 tex")] += 1
                continue
            rids = [one.get(R + "id", "") for one in root.iter(V + "imagedata")]
            shape = ("바이트 있다" if any(rids) else "바이트 없다")
            text = ("글상자" if root.find(".//" + W + "txbxContent") is not None
                    else "도형만")
            got[(where, "pict", "%s · %s" % (shape, text),
                 "tex" if omml.to_latex(item.xml) else "빈 tex")] += 1
    return got


def vml_bytes(path):
    """원문 XML 에서 **바이트가 딸린 VML**. 자리마다 쪼개 센다.

    `w:pict`·`w:object` 하나에 `v:imagedata/@r:id` 가 하나라도 있으면
    1건이다. `VML_census.txt` 와 대조하려면 그쪽의 방법 둘을 알아야
    한다 — 그 도구는 **`word/document.xml` 만** 읽고 `mc:Fallback` 쪽
    사본을 **빼지 않는다.** 그래서 자리(본문·파트)와 사본 여부,
    `w:object` 안인지를 열로 남겨 둘을 같은 표에서 비교한다.
    """
    got = collections.Counter()
    with zipfile.ZipFile(path) as box:
        for name in sorted(box.namelist()):
            if not name.startswith("word/") or not name.endswith(".xml"):
                continue
            base = os.path.basename(name)
            if not (base == "document.xml"
                    or base.startswith(("header", "footer", "footnote",
                                        "endnote", "comment"))):
                continue
            try:
                root = ET.fromstring(box.read(name))
            except ET.ParseError:
                continue
            parent = {kid: node for node in root.iter() for kid in node}
            for tag in ("pict", "object"):
                for node in root.iter(W + tag):
                    chain = []
                    cursor = parent.get(node)
                    while cursor is not None:
                        chain.append(cursor.tag)
                        cursor = parent.get(cursor)
                    if not any(one.get(R + "id", "")
                               for one in node.iter(V + "imagedata")):
                        continue
                    spot = "표 안" if W + "tbl" in chain else "표 밖"
                    seat = "본문" if base == "document.xml" else "파트"
                    # `o:OLEObject` 가 있으면 `_embed` 가 `ir0.Embed` 로
                    # 담고 `emit` 이 자리 표시를 낸다 (D-83 · D-79).
                    # 없으면 `_embed` 가 `None` 을 돌려주고 **아무것도
                    # 남지 않는다** — 그 둘의 처분이 다르다
                    ole = ("OLEObject 있다" if node.find(parse.O + "OLEObject")
                           is not None else "OLEObject 없다")
                    got[(tag, seat, spot,
                         "Fallback 사본" if MC + "Fallback" in chain else "",
                         "w:object 안" if W + "object" in chain else "",
                         ole if tag == "object" else "")] += 1
    return got


# ── 실행 ────────────────────────────────────────────────────────────────


def one(path):
    doc = parse.parse(path)
    wide = parse_expanded(path)
    back, routes, left = f36(path, doc, wide)
    seq = final_nodes(doc)
    miss, stray, where, chars, nodes, got = f37(seq)
    sdt_have, sdt_miss = part_sdt_ok(seq)
    return {"back": back, "routes": routes, "left": left,
            "miss": miss, "stray": stray, "where": where, "chars": chars,
            "nodes": nodes, "leaves": got,
            "sdt_have": sdt_have, "sdt_miss": sdt_miss,
            "ptab": part_tables(doc, seq),
            "math": math_census(doc), "vml": vml_bytes(path)}


def dump(title, counter, docs=None):
    print("## %s" % title)
    print()
    if not counter:
        print("   0")
        print()
        return
    for key in sorted(counter, key=lambda k: (-counter[k], str(k))):
        name = key if isinstance(key, str) else " · ".join(
            str(x) for x in key if str(x))
        tail = ""
        if docs is not None:
            tail = "   (%d문서)" % len(docs.get(key, ()))
        print("   %-46s %6d%s" % (name, counter[key], tail))
    print()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    args = ap.parse_args(argv)

    bad = []
    back = collections.Counter()
    routes = collections.Counter()
    left = collections.Counter()
    where = collections.Counter()
    math = collections.Counter()
    math_docs = collections.defaultdict(list)
    vml = collections.Counter()
    vml_docs = collections.defaultdict(list)
    vml_rows = {}
    f36_docs = collections.Counter()
    f37_docs = []
    sdt = collections.Counter()
    ptab = collections.Counter()
    chars = 0
    for path in sorted(args.docs):
        full = path if os.path.isabs(path) else os.path.join(ROOT, path)
        stem = os.path.basename(path)
        try:
            got = one(full)
        except Exception as why:                            # noqa: BLE001
            bad.append((stem, "%s: %s" % (type(why).__name__, why)))
            continue
        if sum(got["back"].values()) or sum(got["routes"].values()):
            f36_docs[H1.group_of(path)] += 1
        back.update(got["back"])
        routes.update(got["routes"])
        left.update(got["left"])
        where.update(got["where"])
        chars += got["chars"]
        if got["miss"] or got["stray"]:
            f37_docs.append((stem, got["miss"], got["stray"]))
        sdt["노드"] += got["sdt_have"]
        sdt["빠짐"] += got["sdt_miss"]
        ptab.update(got["ptab"])
        for key, count in sorted(got["math"].items()):
            math[key] += count
            math_docs[key].append(stem)
        for key, count in sorted(got["vml"].items()):
            vml[key] += count
            vml_docs[key].append(stem)
            vml_rows.setdefault(stem, collections.Counter())[key] += count

    print("# Q-04 — F-36 · F-37 · F-4 의 기제와 규모")
    print()
    print("경로 %d개 · 읽은 것 %d개 · 실패 %d개"
          % (len(args.docs), len(args.docs) - len(bad), len(bad)))
    print()
    print("# ① F-36 — 파트 안 글상자 문단")
    print()
    dump("고치면 돌아오는 문단 — 파트 종류별", back)
    dump("상자가 앉은 경로별 문단 (원문 XML)", routes)
    dump("펼친 뒤에도 남는 어긋남 (원문 w:p − IR₀ 문단)", left)
    print("   상자를 가진 문서 — %s"
          % (" · ".join("%s %d" % (k, v) for k, v in sorted(f36_docs.items()))
             or "0"))
    # **출력 손실이 0 인가** — 돌아오는 문단이 출력되는 파트에 앉는지가
    # 그 답이다. 머리말·꼬리말은 정책상 버리지만 각주는 나간다 (F-5)
    print("   출력되는 파트(%s)로 돌아오는 문단 — %d"
          % (EMITTED_PART, back[EMITTED_PART]))
    odd = sorted(k for k in back if k not in PART_KINDS)
    if odd:
        print("   목록에 없는 파트 종류 — %s" % " · ".join(odd))
    print()
    print("# ② F-37 — 파트 안 표의 칸 문단")
    print()
    dump("트리에서 빠진 노드의 자리", where)
    print("   빠진 글자 %d자 · 어긋난 문서 %d개" % (chars, len(f37_docs)))
    print("   파트 `w:sdt` 노드 %d개 가운데 빠진 것 %d개"
          % (sdt["노드"], sdt["빠짐"]))
    print()
    dump("파트 안 표 — 종류별 `table` 라벨 유무", ptab)
    print("   출력되는 파트(%s)의 표 — %d개"
          % (EMITTED_PART,
             sum(v for k, v in ptab.items() if k[0] == EMITTED_PART)))
    odd = sorted(set(k[0] for k in ptab) - set(PART_KINDS))
    if odd:
        print("   목록에 없는 파트 종류 — %s" % " · ".join(odd))
    print()
    print("   문서별 (miss · stray)")
    for stem, miss, stray in sorted(f37_docs):
        print("      %-44s %4d · %d" % (stem[:44], miss, stray))
    print()
    print("# ③ F-4 — VML 을 `ir0.Math` 로 담는다")
    print()
    dump("`ir0.Math` 의 원문 뿌리 태그", math, math_docs)
    dump("바이트가 딸린 VML — 꼴 · 자리 · 사본 (원문 XML)", vml, vml_docs)

    # `VML_census.txt` 와의 대조. 그쪽은 **`word/document.xml` 만** 읽고
    # `mc:Fallback` 사본을 빼지 않으며, `w:object` 안의 `w:pict` 를 두
    # 번 센다. 같은 자료에서 두 방식의 수를 나란히 낸다.
    old = collections.Counter()
    new = collections.Counter()
    old_docs = collections.defaultdict(set)
    new_docs = collections.defaultdict(set)
    for key, count in sorted(vml.items()):
        tag, seat, _spot, copy, inside, _ole = key
        if seat == "본문":
            old[tag] += count
            old_docs[tag].update(vml_docs[key])
        if not copy and not inside:
            new[tag] += count
            new_docs[tag].update(vml_docs[key])
    print("## `VML_census.txt` 와의 대조")
    print()
    print("   %-40s %6s %6s" % ("", "pict", "object"))
    print("   %-40s %6d %6d"
          % ("census 방식 (document.xml · 사본 포함)",
             old["pict"], old["object"]))
    print("   %-40s %6d %6d"
          % ("이번 (324경로 · 사본 제외 · 겹침 제거)",
             new["pict"], new["object"]))
    print("   census 방식 문서 %d개 · 이번 문서 %d개"
          % (len(old_docs["pict"] | old_docs["object"]),
             len(new_docs["pict"] | new_docs["object"])))
    print()
    print("## 바이트가 딸린 VML 을 가진 문서")
    print()
    for stem in sorted(vml_rows):
        rows = []
        for key, count in sorted(vml_rows[stem].items()):
            rows.append("%s %s %s%s%s%s ×%d"
                        % (key[0], key[1], key[2],
                           " " + key[3] if key[3] else "",
                           " " + key[4] if key[4] else "",
                           " " + key[5] if key[5] else "", count))
        print("   %-32s %s" % (stem[:32], " · ".join(rows)))
    print()
    for stem, why in sorted(bad):
        print("실패 %s — %s" % (stem, why))
    return 0


if __name__ == "__main__":
    sys.exit(main())
