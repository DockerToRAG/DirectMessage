# -*- coding: utf-8 -*-
"""Q-20 — `roundtrip` 의 `Math` KNOWN 이 세는 원소를 건별로 가른다. 측정 전용.

    python3 -I -B 05_external/tools/q20_known.py \\
        --src <git archive 사본의 03_src> --tree <그 묶음 해시> \\
        --check <같은 사본의 04_check> --check-tree <그 묶음 해시> \\
        <경로 목록 파일>

Q-20 이 겨눈 목록은 저장소 뿌리에서 만든 다음 것이다 — 결과 머리의 sha256 으로
같은 목록인지 확인한다.

    find 05_external/data 00_test -name '*.docx' ! -name '~$*' | LC_ALL=C sort

결과는 표준 출력 하나다. 목록의 상대 경로는 저장소 뿌리에서 연다. 문서 차례는
NFC 경로의 차례다. 제품 · 검사기 · 기록을 바꾸지 않는다 — ④ 의 포장 빼기는 이
프로세스의 메모리 안에서만 `parse._run` 의 결과를 거른다.

## 무엇을 재는가

    ① KNOWN     사본 `roundtrip.KNOWN` 의 `Math` 항목마다 폭을 **검사기의 셈**
                (`roundtrip.source` − `roundtrip.tally`)으로 다시 내고, IR₀ 의
                `Math` 를 원문 뿌리 태그(`m:oMath` · `m:oMathPara` · `w:pict`)로
                나눈다
    ② 건별      KNOWN 문서의 `w:pict` 뿌리 `ir0.Math` 하나하나를 원문 `w:pict`
                와 **XML 글자로** 맞댄다 (`ET.tostring` 이 같다 — `parse._run`
                이 담는 글자가 그것이다). 원소 · 부모 사슬 · `r:id` · 글자 ·
                앵커 문단 라벨 · 성질을 적는다
    ③ 세 갈래   글자를 품은 상자의 문단마다 출력 횟수 (AGENTS §6.6)
    ④ 포장 빼기 `w:pict` 뿌리 `ir0.Math` 를 거른 IR₀ 로 다시 변환해 출력
                바이트와 앵커 문단 라벨을 맞댄다. 출력이 달라지면 어느 길로
                닿는지 가르려고 **제목 묶기만** 뺀 변환(IR₀ 는 그대로 두고
                `headings._beyond_text` 가 그 Math 를 세지 않게 한 것)을 함께
                돌려 포장 빼기와 맞댄다
    ⑤ 전수      목록 전체 — 원소 수 · 같은 꼴의 수 · 검사기 셈의 폭 · ③ · ④
    ⑥ F-4       바이트가 딸린 VML 의 수와 그 바이트의 출력 횟수

## 성질 — 원소로만 가른다 (판정이 아니다)

    그림          `v:imagedata` 가 있고 `v:textbox` 가 없다
    글상자        `v:textbox` 가 있고 `v:imagedata` 가 없다. 상자 안 `w:t` 에
                  공백 아닌 글자가 있으면 "글자 있음", 없으면 "글자 없음"
    그림+글상자   둘 다 있다
    그려진 도형   둘 다 없다

`v:shapetype` 안은 세지 않는다 — 도형의 틀(형판)이고 그려지는 도형이 아니다.

## 세 갈래는 값으로 센다 — 자리로 세지 않는다

출력에 원문 자리가 적혀 있지 않아 글자를 자리로 따라갈 수 없다.

    단위   원문 — `w:p` 하나의 자기 글자(`w:t` · `w:tab`)를 쪽 나눔이 아닌
           `w:br` 과 `w:cr` 에서 끊은 조각. 안쪽 `w:p`(상자 · 표 칸)의 글자는
           그 문단의 것이다. `mc:Fallback` 안은 뺀다 (D-53)
           출력 — 줄 → 표 칸(`|`) → `<br>` 로 끊은 조각. 줄 머리 표지
           (`>` · `-` · `*` · `+` · `1.` · `1)` · `#`) · 그림 · 링크 주소 · 각주
           표지 · HTML 꼬리표를 걷는다
    값     조각의 NFC 글자 가운데 `str.isalnum()` 인 것만 이은 것. 따옴표 ·
           이스케이프 · 강조 표지 · 공백이 출력에서 바뀌어도 같은 값이 된다
    범위   원문은 본문 · 각주 · 미주 파트다 (D-140 — 머리말 · 꼬리말 · 메모는
           의도한 손실). 그 밖 파트의 상자는 세 갈래를 세지 않고 따로 적는다

상자 문단의 값마다 원문 수 s 와 출력 수 o 를 견준다 — o < s 면 0번(손실),
o = s 면 1번, o > s 면 2번 이상(중복). 같은 값이 원문 두 자리에 있으면 어느
자리의 것이 빠졌는지는 말하지 못한다. o < s 인 값에는 그 값을 **품은** 출력
조각의 수를 함께 적는다 — 조각이 합쳐져 나간 것(번호 글자 · 행 이음)을 손실과
가르기 위해서다. 값이 빈 조각(알파벳 · 숫자 없음)은 따로 센다.

## F-4 분모 — Q-04 의 규칙 그대로

`w:pict` · `w:object` 하나에 `v:imagedata/@r:id` 가 하나라도 있으면 1건이다.
`mc:Fallback` 사본은 뺀다 (D-53 — 파서는 `mc:Choice` 를 읽는다). `w:object`
안의 `w:pict` 는 바깥 `w:object` 가 센다. 파서가 읽는 파트만 본다. 바이트의
출력 횟수는 그 `r:id` 가 가리키는 파트와 sha256 이 같은 출력 미디어의 수다 —
같은 파트를 DrawingML(`a:blip/@r:embed`)이 따로 가리키면 그 수를 함께 적는다.

## 멈춤

    ㉠ `--src` · `--check` 가 저장소 안이다 — 작업 트리를 겨눴다
    ㉡ 다시 센 묶음 해시(git tree 객체 규칙 · `__pycache__` 뺌)가 다르다
    ㉢ 검사기 사본이 제품 사본 옆이 아니다 · 적재된 `word2md.*` 가 사본 밖이다
    ㉣ 이 도구의 `Math` 셈이 `roundtrip.tally` 의 `Math` 와 다르다
    ㉤ IR₀ 의 `w:pict` 뿌리 `Math` 가 원문 `w:pict` 와 하나씩 맞지 않는다
    ㉥ KNOWN 문서가 목록의 `00_test` 아래에 정확히 하나가 아니다
    ㉦ 변환할 문서(w:pict 뿌리 Math · 바이트 딸린 VML)의 변환이 실패한다 —
       예외를 삼키지 않는다. 삼키면 ③ ④ ⑥ 의 분모가 조용히 준다
"""

from __future__ import annotations

import collections
import difflib
import hashlib
import html
import importlib
import importlib.util
import os
import posixpath
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))
USAGE = ("사용법: q20_known.py --src <사본의 03_src> --tree <묶음 해시> "
         "--check <사본의 04_check> --check-tree <묶음 해시> <경로 목록 파일>")

# OOXML · VML 이름공간은 표준이 정한 외부 상수다 — 제품에서 받지 않는다
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
V = "{urn:schemas-microsoft-com:vml}"
O = "{urn:schemas-microsoft-com:office:office}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
PREFIX = {W: "w", V: "v", O: "o", R: "r", MC: "mc", M: "m", A: "a",
          "{urn:schemas-microsoft-com:office:word}": "w10"}
BODY = "word/document.xml"
# 출력되는 파트 종류 (D-140). 글자로 적는다 — 제품 상수를 읽지 않는다
OUT_KINDS = ("footnotes", "endnotes")
CENSUS = (W + "pict", V + "textbox", V + "imagedata", V + "line")
# 건별 표에 수를 적는 VML 원소. `v:imagedata` 는 0 이어도 적는다
SHOWN = ("imagedata", "textbox", "line", "group", "shape", "rect", "oval",
         "roundrect", "polyline", "arc", "curve", "image")
NATURES = ("그림", "글상자 · 글자 있음", "글상자 · 글자 없음", "그림+글상자",
           "그려진 도형")
BUCKETS = ("0번", "1번", "2번 이상")
CUT = 48        # 표 칸에 글자를 보일 때의 길이
LINE = 160      # 바뀐 출력 줄을 보일 때의 길이


# ── 사본 확인 (㉠ ㉡ ㉢) ────────────────────────────────────────────────


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q134_pairs.tree_hash` 와 같은 규칙이다 — 파일은 blob 의 SHA-1, 디렉터리는
    항목을 이름 차례(디렉터리는 끝에 `/` 를 붙여 견준다)로 이은 tree 의 SHA-1,
    실행 비트가 있으면 모드 100755. `__pycache__` 는 뺀다.
    """
    entries = []
    for name in os.listdir(path):
        if name == "__pycache__":
            continue
        full = os.path.join(path, name)
        if os.path.isdir(full):
            entries.append((name + "/", b"40000", name,
                            bytes.fromhex(tree_hash(full))))
            continue
        with open(full, "rb") as handle:
            data = handle.read()
        mode = b"100755" if os.stat(full).st_mode & 0o100 else b"100644"
        entries.append((name, mode, name,
                        hashlib.sha1(b"blob %d\0" % len(data) + data).digest()))
    entries.sort(key=lambda entry: entry[0].encode("utf-8"))
    body = b"".join(mode + b" " + name.encode("utf-8") + b"\0" + digest
                    for _, mode, name, digest in entries)
    return hashlib.sha1(b"tree %d\0" % len(body) + body).hexdigest()


def _take(argv, names):
    """`names` 의 값을 꺼낸다 — (이름 → 값, 나머지 인자)."""
    found, rest, index = {}, [], 0
    while index < len(argv):
        if argv[index] in names and index + 1 < len(argv):
            found[argv[index]] = argv[index + 1]
            index += 2
            continue
        rest.append(argv[index])
        index += 1
    return found, rest


def _copy(where, tree, marker):
    """사본인지 확인한다 (㉠ ㉡) — (실제 자리, 다시 센 묶음 해시)."""
    if not where or not tree or not os.path.exists(
            os.path.join(where, marker)):
        raise SystemExit(USAGE)
    where = os.path.realpath(where)
    if where == ROOT or where.startswith(ROOT + os.sep):
        raise SystemExit("㉠ 사본이 저장소 안이다 — git archive 사본을 겨눈다")
    got = tree_hash(where)
    if len(tree) < 7 or not got.startswith(tree.lower()):
        raise SystemExit("㉡ 묶음 해시 %s 가 %s 와 다르다" % (got, tree))
    return where, got


# **`argparse` 보다 먼저 `sys.argv` 를 훑는다** — 제품을 적재하기 전에 사본
# 자리를 `sys.path` 앞에 두어야 작업 트리의 제품이 끼어들지 않는다
_OPTS, _REST = _take(sys.argv[1:], ("--src", "--tree", "--check",
                                    "--check-tree"))
if len(_REST) != 1:
    raise SystemExit(USAGE)
SRC, SRC_HASH = _copy(_OPTS.get("--src"), _OPTS.get("--tree"), "word2md")
CHECK, CHECK_HASH = _copy(_OPTS.get("--check"), _OPTS.get("--check-tree"),
                          "roundtrip.py")
# 검사기는 자기 자리의 `../03_src` 를 `sys.path` 앞에 둔다 — 그 자리가 제품
# 사본과 같아야 두 사본이 한 제품을 본다
if os.path.realpath(os.path.join(CHECK, os.pardir, "03_src")) != SRC:
    raise SystemExit("㉢ 검사기 사본 옆의 03_src 가 --src 가 아니다")
LISTFILE = _REST[0]
sys.path.insert(0, SRC)

import word2md  # noqa: E402
from word2md import ir0, omml, parse  # noqa: E402
from word2md.dla import headings, pipeline, walk  # noqa: E402

CLI = importlib.import_module("word2md.__main__")
_SPEC = importlib.util.spec_from_file_location(
    "q20_roundtrip", os.path.join(CHECK, "roundtrip.py"))
RT = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(RT)


def _modules_inside() -> None:
    """㉢ — 적재된 `word2md.*` 가 모두 사본 안인가."""
    for name, module in sorted(sys.modules.items()):
        if name == "word2md" or name.startswith("word2md."):
            where = getattr(module, "__file__", None)
            if where and not os.path.realpath(where).startswith(SRC + os.sep):
                raise SystemExit("㉢ 사본 밖의 모듈: %s" % name)


_modules_inside()


# ── 원문 XML ────────────────────────────────────────────────────────────


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def qname(tag: str) -> str:
    """`{이름공간}이름` → `접두:이름`. 모르는 이름공간은 `?:이름`."""
    if tag.startswith("{"):
        space, local = tag[1:].split("}", 1)
        return "%s:%s" % (PREFIX.get("{%s}" % space, "?"), local)
    return tag


def short(text: str) -> str:
    text = " ".join(text.split())
    return text if len(text) <= CUT else text[:CUT - 1] + "…"


class Part:
    """패키지 안 XML 파트 하나 — 뿌리 · 부모 표 · 관계."""

    def __init__(self, box: zipfile.ZipFile, name: str):
        self.name = name
        self.root = ET.fromstring(box.read(name))
        self.parent = {kid: node for node in self.root.iter()
                       for kid in node}
        self.rels = {}
        rels = posixpath.join(posixpath.dirname(name), "_rels",
                              posixpath.basename(name) + ".rels")
        if rels in box.namelist():
            for one in ET.fromstring(box.read(rels)):
                self.rels[one.get("Id", "")] = (
                    one.get("Type", "").rsplit("/", 1)[-1],
                    one.get("Target", ""), one.get("TargetMode", ""))

    def chain(self, node):
        """부모부터 뿌리까지의 태그."""
        out = []
        cursor = self.parent.get(node)
        while cursor is not None:
            out.append(cursor.tag)
            cursor = self.parent.get(cursor)
        return out

    def target(self, rid: str):
        """`r:id` → (관계 종류, 패키지 경로 또는 외부 주소, 외부인가)."""
        kind, where, mode = self.rels.get(rid, ("", "", ""))
        if not where or mode == "External":
            return kind, where, bool(where)
        if where.startswith("/"):
            return kind, where.lstrip("/"), False
        return kind, posixpath.normpath(posixpath.join(
            posixpath.dirname(self.name), where)), False


def _outside_shapetype(node):
    """`v:shapetype` 의 안을 빼고 자손을 낸다 (자기 포함)."""
    yield node
    for kid in node:
        if kid.tag != V + "shapetype":
            yield from _outside_shapetype(kid)


def _outer_boxes(pict):
    """`w:pict` 안의 가장 바깥 `w:txbxContent` 들 — 안쪽 상자는 그 문단의 것."""
    out = []

    def visit(node):
        for kid in node:
            if kid.tag == W + "txbxContent":
                out.append(kid)
            elif kid.tag != MC + "Fallback":
                visit(kid)
    visit(pict)
    return out


def own_units(para):
    """`w:p` 하나의 자기 글자를 쪽 나눔이 아닌 줄 바꿈에서 끊은 조각들."""
    units, buf = [], []

    def visit(node):
        for kid in node:
            if kid.tag in (W + "p", MC + "Fallback"):
                continue
            if kid.tag == W + "t":
                buf.append(kid.text or "")
            elif kid.tag == W + "tab":
                buf.append("\t")
            elif kid.tag == W + "cr" or (kid.tag == W + "br" and
                                         kid.get(W + "type") != "page"):
                units.append("".join(buf))
                buf.clear()
            else:
                visit(kid)
    visit(para)
    units.append("".join(buf))
    return [unit for unit in units if unit]


def value(text: str) -> str:
    """세 갈래의 값 — NFC 글자 가운데 `str.isalnum()` 인 것만."""
    return "".join(char for char in nfc(text) if char.isalnum())


def box_glyphs(box) -> int:
    """`roundtrip` 의 `상자글자` 와 같은 규칙 — `w:t` 글자 수 + `w:tab` 수."""
    return (sum(len(t.text or "") for t in box.iter(W + "t"))
            + len(list(box.iter(W + "tab"))))


def describe(pict, part: Part, box: zipfile.ZipFile) -> dict:
    """원문 `w:pict` 하나의 원소 · 사슬 · `r:id` · 글자 · 성질."""
    chain = part.chain(pict)
    count = collections.Counter(
        node.tag[len(V):] for node in _outside_shapetype(pict)
        if node.tag.startswith(V))

    def shape(node):
        if node.tag == V + "group":
            kids = [shape(kid) for kid in node
                    if kid.tag.startswith(V) and kid.tag != V + "shapetype"]
            return "v:group[%s]" % " · ".join(kids)
        text = qname(node.tag)
        if node.get("type"):
            text += "(%s)" % node.get("type")
        for inner in ("textbox", "imagedata"):
            if node.find(V + inner) is not None:
                text += " > v:" + inner
        return text

    inner = " · ".join(shape(kid) for kid in pict
                       if kid.tag != V + "shapetype") or "—"
    rids = []
    for node in pict.iter():
        for key, rid in sorted(node.attrib.items()):
            if key.startswith(R) or key == O + "relid":
                kind, where, external = part.target(rid)
                size = ""
                if where and not external and where in box.namelist():
                    size = "%d바이트" % box.getinfo(where).file_size
                rids.append("%s/@%s=%s → %s %s %s" % (
                    qname(node.tag), qname(key), rid, kind or "?",
                    where or "(관계 없음)", size or
                    ("외부" if external else "")))
    boxes = _outer_boxes(pict)
    paras = [p for one in boxes for p in one.iter(W + "p")]
    units = [unit for p in paras for unit in own_units(p)]
    glyphs = sum(box_glyphs(one) for one in boxes)
    texty = any((t.text or "").strip() for one in boxes
                for t in one.iter(W + "t"))
    img, txt = count["imagedata"] > 0, count["textbox"] > 0
    if img and txt:
        nature = "그림+글상자"
    elif img:
        nature = "그림"
    elif txt:
        nature = "글상자 · 글자 있음" if texty else "글상자 · 글자 없음"
    else:
        nature = "그려진 도형"
    return {
        "chain": " < ".join(qname(tag) for tag in chain),
        "fallback": MC + "Fallback" in chain,
        "direct": bool(chain) and chain[0] == W + "r",
        "inner": inner,
        "vml": " · ".join("v:%s %d" % (name, count[name]) for name in SHOWN
                          if count[name] or name == "imagedata"),
        "rids": rids,
        "boxes": len(boxes),
        "paras": len(paras),
        "texty_paras": sum(1 for p in paras if own_units(p)),
        "glyphs": glyphs,
        "tables": sum(len(list(one.iter(W + "tbl"))) for one in boxes),
        "units": units,
        "nature": nature,
    }


# ── IR₀ ────────────────────────────────────────────────────────────────


def _paras(blocks):
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            yield block
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    yield from _paras(cell.blocks)
        elif isinstance(block, ir0.Sdt):
            yield from _paras(block.blocks)


def _items(inlines):
    """인라인을 편다 — `roundtrip.inlines` 와 같은 깊이다 (하이퍼링크는 직속
    자식만, 인라인 `Sdt` 는 그 안 문단의 인라인). ㉣ 이 그 같음을 지킨다."""
    for item in inlines:
        yield item
        if isinstance(item, ir0.Hyperlink):
            yield from item.children
        elif isinstance(item, ir0.Sdt):
            for para in _paras(item.blocks):
                yield from _items(para.inlines)


def root_tag(math) -> str:
    try:
        return ET.fromstring(math.xml).tag
    except ET.ParseError:
        return "(파싱 실패)"


def ir_maths(doc):
    """IR₀ 의 `ir0.Math` — (파트 이름, 블록 경로, 앵커 글자, Math)."""
    out = []
    for site in walk.paragraphs(doc):
        for item in _items(site.para.inlines):
            if isinstance(item, ir0.Math):
                out.append((BODY, site.path, site.para.text, item))
    for site in walk.parts(doc):
        for item in _items(site.para.inlines):
            if isinstance(item, ir0.Math):
                out.append((site.path.split("[", 1)[0], site.path,
                            site.para.text, item))
    return out


class Doc:
    """문서 하나 — 쓸 값만 남기고 IR₀ 와 XML 나무는 버린다.

    `items`  IR₀ 의 `w:pict` 뿌리 Math 를 원문과 맞댄 건별 기술 (㉤)
    `missed` 읽는 파트 · `mc:Fallback` 밖인데 Math 로 담기지 않은 `w:pict` (부모별)
    `roots`  IR₀ `Math` 의 원문 뿌리 태그별 수 — 합이 `roundtrip.tally` 다 (㉣)
    `census` 원소 수 (⑤) · `vml` 바이트가 딸린 VML (⑥) · `src` 세 갈래의 원문 값
    """

    def __init__(self, rel: str):
        self.rel = rel
        self.path = os.path.join(ROOT, rel)
        self.stem = nfc(os.path.basename(rel))[:-5]
        doc = parse.parse(self.path)
        self.kinds = {p.name: p.kind for p in doc.parts}
        self.read = [BODY] + sorted(self.kinds)
        with zipfile.ZipFile(self.path) as box:
            parts = {}
            for name in sorted(box.namelist()):
                if name.startswith("word/") and name.endswith(".xml"):
                    try:
                        parts[name] = Part(box, name)
                    except ET.ParseError:
                        continue
            maths = ir_maths(doc)
            self.roots = collections.Counter(qname(root_tag(m))
                                             for _, _, _, m in maths)
            self.items = self._match(box, parts, maths)
            self.census = self._census(parts)
            self.vml = self._vml_bytes(box, parts)
            self.src = (self._source_values(parts)
                        if any(i["units"] and self.scope(i["part"])
                               for i in self.items) else None)
        # 검사기와 같은 셈 (`roundtrip` 사본의 함수 그대로)
        self.tally = RT.tally(doc)["Math"]
        self.source = RT.source(self.path)["Math"]
        if sum(self.roots.values()) != self.tally:            # ㉣
            raise SystemExit("㉣ %s — 이 도구의 Math %d ≠ tally %d"
                             % (rel, sum(self.roots.values()), self.tally))

    def scope(self, name: str) -> bool:
        """그 파트가 출력되는가 (D-140)."""
        return name == BODY or self.kinds.get(name) in OUT_KINDS

    def _match(self, box, parts, maths):
        """IR₀ 의 `w:pict` 뿌리 Math 를 원문 `w:pict` 와 XML 글자로 맞댄다 (㉤)."""
        raw = collections.defaultdict(list)
        for name in self.read:
            if name in parts:
                for pict in parts[name].root.iter(W + "pict"):
                    raw[name].append([ET.tostring(pict, encoding="unicode"),
                                      pict, False])
        out = []
        for name, path, text, math in maths:
            if root_tag(math) != W + "pict":
                continue
            hit = next((one for one in raw.get(name, ())
                        if not one[2] and one[0] == math.xml), None)
            if hit is None:
                raise SystemExit("㉤ %s %s — 원문 w:pict 와 맞지 않는다"
                                 % (self.rel, path))
            hit[2] = True
            info = describe(hit[1], parts[name], box)
            info.update(part=name, path=path, anchor=text,
                        tex=omml.to_latex(math.xml))
            out.append(info)
        # Math 로 담기지 않은 `w:pict` — `mc:Fallback` 밖인 것만 부모로 센다
        self.missed = collections.Counter()
        for name, picts in raw.items():
            for _, pict, used in picts:
                chain = parts[name].chain(pict)
                if not used and MC + "Fallback" not in chain:
                    self.missed[qname(chain[0]) if chain else "—"] += 1
        return out

    def _census(self, parts):
        """원소 수 — (태그, 자리) 와 `v:imagedata` 의 `r:id` 유무."""
        got = collections.Counter()
        for name, part in parts.items():
            blocked = {id(node) for shadow in part.root.iter(MC + "Fallback")
                       for node in shadow.iter()}
            for tag in CENSUS:
                for node in part.root.iter(tag):
                    if name not in self.read:
                        where = "읽지 않는 파트"
                    elif id(node) in blocked:
                        where = "Fallback 안"
                    else:
                        where = "Fallback 밖"
                    got[(tag, where)] += 1
                    if tag == V + "imagedata":
                        got[(tag, where, "r:id 있음" if node.get(R + "id")
                             else "r:id 없음")] += 1
        return got

    def _vml_bytes(self, box, parts):
        """F-4 의 건 — (열쇠, 대상 바이트 sha256, 같은 대상을 가리키는 a:blip 수)."""
        names = set(box.namelist())
        found = []
        for name in self.read:
            part = parts.get(name)
            if part is None:
                continue
            for tag in ("pict", "object"):
                for node in part.root.iter(W + tag):
                    chain = part.chain(node)
                    if MC + "Fallback" in chain:
                        continue
                    if tag == "pict" and W + "object" in chain:
                        continue
                    rids = [one.get(R + "id") for one in
                            node.iter(V + "imagedata") if one.get(R + "id")]
                    if not rids:
                        continue
                    key = (tag, "본문" if name == BODY else "파트",
                           "표 안" if W + "tbl" in chain else "표 밖",
                           ("OLEObject 있음" if node.find(O + "OLEObject")
                            is not None else "OLEObject 없음")
                           if tag == "object" else "—")
                    where = part.target(rids[0])[1]
                    sha = (hashlib.sha256(box.read(where)).hexdigest()
                           if where in names else "")
                    blips = sum(
                        1 for other in self.read if other in parts
                        for one in parts[other].root.iter(A + "blip")
                        if parts[other].target(one.get(R + "embed", ""))[1]
                        == where)
                    found.append((key, sha, blips))
        return found

    def _source_values(self, parts):
        """출력 범위 원문 조각의 값 → 수."""
        got = collections.Counter()
        for name in self.read:
            part = parts.get(name)
            if part is None or not self.scope(name):
                continue
            blocked = {id(node) for shadow in part.root.iter(MC + "Fallback")
                       for node in shadow.iter()}
            for para in part.root.iter(W + "p"):
                if id(para) in blocked:
                    continue
                for unit in own_units(para):
                    if value(unit):
                        got[value(unit)] += 1
        return got


# ── 출력 ───────────────────────────────────────────────────────────────

_HEAD = re.compile(r"^\s*(?:>|[-*+]|\d+[.)]|#{1,6})(?:\s+|$)")
_CELL = re.compile(r"(?<!\\)\|")
_BR = re.compile(r"<br\s*/?>")
_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_NOTE = re.compile(r"\[\^[^\]]*\]:?")
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_TAG = re.compile(r"<[^>]+>")


def _strip_head(text: str) -> str:
    while True:
        cut = _HEAD.sub("", text, count=1)
        if cut == text:
            return text.strip()
        text = cut


def output_values(markdown: str):
    """출력 조각의 값 → 수."""
    got = collections.Counter()
    for line in markdown.split("\n"):
        body = _strip_head(line)
        pieces = [body]
        if body.startswith("|"):
            body = body[1:]
            if body.endswith("|") and not body.endswith("\\|"):
                body = body[:-1]
            pieces = _CELL.split(body)
        for piece in pieces:
            for unit in _BR.split(piece):
                unit = _strip_head(unit)
                unit = _LINK.sub(r"\1", _NOTE.sub("", _IMAGE.sub("", unit)))
                got[value(html.unescape(_TAG.sub("", unit)))] += 1
    got.pop("", None)
    return got


def three_way(units, src, out):
    """상자 조각들의 세 갈래 — 값마다 (값, 상자 안 수, s, o, 갈래, 품은 수)."""
    rows, seen = [], collections.Counter(value(u) for u in units if value(u))
    done = set()
    for unit in units:
        key = value(unit)
        if not key or key in done:
            continue
        done.add(key)
        have, got = src[key], out[key]
        bucket = ("0번" if got < have else "1번" if got == have
                  else "2번 이상")
        holding = (sum(n for k, n in out.items() if key in k and k != key)
                   if got < have else 0)
        rows.append((unit, seen[key], have, got, bucket, holding))
    return rows


def totals(units, rows):
    """상자 조각과 글자를 갈래로 — 값이 빈 조각은 `값 없음`."""
    bucket_of = {value(row[0]): row[4] for row in rows}
    pieces, glyphs = collections.Counter(), collections.Counter()
    for unit in units:
        key = bucket_of.get(value(unit), "값 없음")
        pieces[key] += 1
        glyphs[key] += len(unit)
    return pieces, glyphs


def is_pict(item) -> bool:
    return isinstance(item, ir0.Math) and root_tag(item) == W + "pict"


def convert(path: str, mode: str = "보통"):
    """(markdown, {미디어 이름: 바이트}, 블록 라벨, 태그) — 바꿔 끼움은 메모리 안.

    `포장 빼기`  `parse._run` 의 결과에서 `w:pict` 뿌리 Math 를 거른다
    `묶기만`     IR₀ 는 그대로 두고 `headings._beyond_text` 가 그 Math 를
                 세지 않게 한다 — 모든 호출이 그 모듈의 전역 이름을 거친다
    """
    run, beyond = parse._run, headings._beyond_text
    if mode == "포장 빼기":
        def stripped(node):
            out, marks, events = run(node)
            return [x for x in out if not is_pict(x)], marks, events
        parse._run = stripped
    elif mode == "묶기만":
        headings._beyond_text = lambda inlines: beyond(
            [x for x in inlines if not is_pict(x)])
    try:
        markdown, media = CLI.convert(path)
        labels = pipeline.run(parse.parse(path))
    finally:
        parse._run, headings._beyond_text = run, beyond
    blocks = {b.path: "%s/%s (%s)" % (b.kind, b.detail, b.evidence)
              for b in labels.blocks}
    tags = {n.path: n.tag for n in labels.refined}
    return markdown, media, blocks, tags


def diff(one: str, two: str):
    return [line for line in difflib.unified_diff(
        one.split("\n"), two.split("\n"), lineterm="", n=0)
        if line[:1] in "+-" and not line.startswith(("+++", "---"))]


# ── 보고 ───────────────────────────────────────────────────────────────


def say(text: str = "") -> None:
    sys.stdout.write(text + "\n")


def table(rows, head) -> None:
    """칸 폭을 맞춘 표 — 글자 폭이 아니라 글자 수로 맞춘다."""
    wide = [max(len(str(row[i])) for row in [head] + list(rows))
            for i in range(len(head))]
    for row in [head] + list(rows):
        say("   " + "  ".join(str(cell).ljust(wide[i])
                              for i, cell in enumerate(row)).rstrip())


def spread(counter, keys) -> str:
    return " · ".join("%s %d" % (key, counter[key]) for key in keys)


def scope_text(doc, item) -> str:
    return ("나간다 (본문 · 각주 · 미주)" if doc.scope(item["part"])
            else "나가지 않는다 (%s · D-140)" % doc.kinds.get(item["part"], "?"))


def report_item(number: int, doc, item: dict, now, stripped) -> None:
    say(" #%d  %s · %s · %s" % (number, doc.stem, item["part"], item["path"]))
    say("     앵커 글자    %r" % short(item["anchor"]))
    say("     원문 사슬    w:pict < %s" % item["chain"])
    say("     바깥 원소    w:pict (%s · %s)" % (
        "w:r 직속" if item["direct"] else "w:r 직속 아님",
        "mc:Fallback 안" if item["fallback"] else "mc:Fallback 밖"))
    say("     안쪽 원소    %s" % item["inner"])
    say("     VML 원소     %s" % item["vml"])
    say("     r:id         %s" % (item["rids"][0] if item["rids"] else "없음"))
    for more in item["rids"][1:]:
        say("                  %s" % more)
    say("     글자         상자 %d · 문단 %d · 글자 있는 문단 %d · 글자 %d · "
        "상자 안 표 %d" % (item["boxes"], item["paras"], item["texty_paras"],
                         item["glyphs"], item["tables"]))
    say("     to_latex     %s" % ("빈 글자" if not item["tex"]
                                   else repr(short(item["tex"]))))
    for title, (blocks, tags) in (("앵커 라벨", now), ("포장 빼면", stripped)):
        say("     %s    %s · 태그 %s" % (
            title, blocks.get(item["path"], "— (블록 라벨 없음)"),
            tags.get(item["path"], "—")))
    say("     출력 범위    %s" % scope_text(doc, item))
    say("     성질         %s" % item["nature"])


def section_known(picked) -> None:
    say()
    say("## ① KNOWN 다시 재기 — 검사기와 같은 셈 "
        "(폭 = roundtrip.source − roundtrip.tally)")
    say()
    rows = []
    for doc, (stem, _key, gap, _code) in picked:
        got = doc.source - doc.tally
        rows.append((stem, doc.source, doc.tally, "%+d" % got, "%+d" % gap,
                     RT.known_as(stem, "Math", got) or "아니오",
                     "%d · %d · %d" % (doc.roots["m:oMath"],
                                       doc.roots["m:oMathPara"],
                                       doc.roots["w:pict"]),
                     "예" if got == -doc.roots["w:pict"] else "아니오"))
    table(rows, ("문서", "원문 Math", "IR₀ Math", "폭", "기록 폭", "발화",
                 "IR₀ 뿌리 oMath · oMathPara · w:pict", "폭 = −w:pict"))


def section_items(picked, conv) -> None:
    say()
    say("## ② 건별 — KNOWN 문서의 w:pict 뿌리 ir0.Math")
    number, summary = 0, []
    for doc, _ in picked:
        now, stripped = conv[doc.rel]["보통"], conv[doc.rel]["포장 빼기"]
        for item in doc.items:
            number += 1
            say()
            report_item(number, doc, item, now[2:], stripped[2:])
            summary.append((number, doc.stem, item["part"].split("/")[-1],
                            item["path"], item["inner"][:44],
                            len(item["rids"]), item["glyphs"],
                            item["nature"]))
    say()
    say("### 건별 요약")
    say()
    table(summary, ("#", "문서", "파트", "블록 경로", "안쪽 원소", "r:id",
                    "글자", "성질"))
    say()
    say("   성질별  %s · 합 %d" % (spread(collections.Counter(
        row[7] for row in summary), NATURES), len(summary)))


def section_three_way(picked, conv) -> None:
    say()
    say("## ③ 세 갈래 (§6.6) — KNOWN 문서의 상자 글자, 값으로 센다")
    number = 0
    for doc, _ in picked:
        out = output_values(conv[doc.rel]["보통"][0])
        for item in doc.items:
            number += 1
            say()
            if not item["units"]:
                say(" #%d  %s %s — 글자 없음 (조각 0 · 글자 %d)"
                    % (number, doc.stem, item["path"], item["glyphs"]))
                continue
            if not doc.scope(item["part"]):
                say(" #%d  %s %s — 출력 범위 밖 · 조각 %d 은 세지 않는다"
                    % (number, doc.stem, item["path"], len(item["units"])))
                continue
            say(" #%d  %s %s" % (number, doc.stem, item["path"]))
            rows = three_way(item["units"], doc.src, out)
            table([(r[1], r[2], r[3], r[4], r[5] if r[4] == "0번" else "",
                    short(r[0])) for r in rows],
                  ("상자 안", "원문 s", "출력 o", "갈래", "품은 조각",
                   "조각 (첫 값)"))
            pieces, glyphs = totals(item["units"], rows)
            say("   합 — 조각 %s / 글자 %s" % (
                spread(pieces, BUCKETS + ("값 없음",)),
                spread(glyphs, BUCKETS + ("값 없음",))))


def section_strip_known(picked, conv) -> None:
    say()
    say("## ④ 포장 빼기 — w:pict 뿌리 ir0.Math 를 메모리에서 거른 변환")
    say()
    rows = []
    for doc, _ in picked:
        one, two = conv[doc.rel]["보통"], conv[doc.rel]["포장 빼기"]
        rows.append((doc.stem, "같다" if one[0] == two[0] else "다르다",
                     "같다" if one[1] == two[1] else "다르다",
                     len(diff(one[0], two[0]))))
    table(rows, ("문서", "md", "미디어", "바뀐 줄"))


def section_census(docs) -> None:
    say()
    say("### 원소 수 — 파서가 읽는 파트(본문 + 파서가 찾은 파트) 의 "
        "mc:Fallback 밖 · 안 · 읽지 않는 파트")
    say()
    cells, holders = collections.Counter(), collections.Counter()
    for doc in docs:
        cells.update(doc.census)
        holders.update(key for key, n in doc.census.items() if n)
    wheres = ("Fallback 밖", "Fallback 안", "읽지 않는 파트")
    table([[qname(tag)] + ["%d (%d문서)" % (cells[(tag, w)],
                                           holders[(tag, w)])
                           for w in wheres] for tag in CENSUS],
          ("원소", "읽는 파트 · Fallback 밖", "읽는 파트 · Fallback 안",
           "읽지 않는 파트"))
    say()
    say("   v:imagedata 의 r:id — " + " · ".join(
        "%s %s %d" % (w, k, cells[(V + "imagedata", w, k)])
        for w in wheres for k in ("r:id 있음", "r:id 없음")))
    missed = collections.Counter()
    for doc in docs:
        missed.update(doc.missed)
    say("   w:pict (읽는 파트 · Fallback 밖) %d = ir0.Math %d + 담기지 않음 %d "
        "(부모 — %s)" % (cells[(W + "pict", "Fallback 밖")],
                        sum(len(d.items) for d in docs),
                        sum(missed.values()),
                        spread(missed, sorted(missed)) or "없음"))
    for doc in docs:
        if doc.missed:
            say("      담기지 않음  %s  %s" % (doc.rel, spread(
                doc.missed, sorted(doc.missed))))


def section_same_form(docs) -> None:
    say()
    say("### w:pict → ir0.Math (KNOWN 과 같은 꼴) — 성질 × 출력 범위")
    say()
    grid, grid_docs = collections.Counter(), collections.defaultdict(set)
    for doc in docs:
        home = "00_test" if doc.rel.startswith("00_test/") else "그 밖"
        for item in doc.items:
            side = "나감" if doc.scope(item["part"]) else "안 나감"
            for key in ((item["nature"], side), (item["nature"], side, home),
                        ("합", side), ("합", side, home)):
                grid[key] += 1
                grid_docs[key].add(doc.rel)
    table([[name] + ["%d (%d문서)" % (grid[(name, side)],
                                     len(grid_docs[(name, side)]))
                     for side in ("나감", "안 나감")]
           + ["%d · %d" % (grid[(name, side, "00_test")],
                           grid[(name, side, "그 밖")])
              for side in ("나감", "안 나감")]
           for name in NATURES + ("합",)],
          ("성질", "나가는 파트", "안 나가는 파트",
           "나감 00_test · 그 밖", "안 나감 00_test · 그 밖"))
    holders = [d.rel for d in docs if d.items]
    say()
    say("   w:pict 뿌리 Math 가 있는 문서 %d (00_test %d · 그 밖 %d)" % (
        len(holders), sum(1 for r in holders if r.startswith("00_test/")),
        sum(1 for r in holders if not r.startswith("00_test/"))))
    say()
    say("### 같은 꼴 건별 — 문서 · 블록 경로 · 안쪽 원소 · 성질 · 출력 범위")
    say()
    table([(doc.rel, item["path"], item["inner"][:60], item["nature"],
            "나감" if doc.scope(item["part"]) else
            "안 나감 (%s)" % doc.kinds.get(item["part"], "?"))
           for doc in docs for item in doc.items],
          ("문서", "블록 경로", "안쪽 원소", "성질", "출력 범위"))


def section_gap(docs) -> None:
    say()
    say("### 검사기 셈의 Math 폭 — 폭 ≠ 0 이거나 w:pict 뿌리 Math 가 있는 문서")
    say()
    rows = [(doc.rel, doc.source, doc.tally, "%+d" % (doc.source - doc.tally),
             doc.roots["w:pict"],
             "예" if doc.source - doc.tally == -doc.roots["w:pict"]
             else "아니오")
            for doc in docs if doc.source != doc.tally or doc.roots["w:pict"]]
    table(rows, ("문서", "원문", "IR₀", "폭", "w:pict 뿌리", "폭 = −w:pict"))
    say()
    say("   폭 ≠ 0 문서 %d · 그 가운데 폭 = −w:pict %d · 폭 = 0 인데 w:pict "
        "뿌리가 있는 문서 %d" % (
            sum(1 for r in rows if r[3] != "+0"),
            sum(1 for r in rows if r[3] != "+0" and r[5] == "예"),
            sum(1 for r in rows if r[3] == "+0")))


def section_three_way_all(docs, conv) -> None:
    say()
    say("### 세 갈래 — 나가는 파트의 글자 있는 VML 글상자 전부 (값으로)")
    say()
    pieces_all, glyphs_all = collections.Counter(), collections.Counter()
    boxes, odd = 0, []
    for doc in docs:
        texty = [i for i in doc.items if i["units"] and doc.scope(i["part"])]
        if not texty:
            continue
        out = output_values(conv[doc.rel]["보통"][0])
        for item in texty:
            boxes += 1
            rows = three_way(item["units"], doc.src, out)
            pieces, glyphs = totals(item["units"], rows)
            pieces_all.update(pieces)
            glyphs_all.update(glyphs)
            odd.extend((doc.rel, item["path"], r[4], r[2], r[3], r[5],
                        short(r[0])) for r in rows if r[4] != "1번")
    say("   상자 %d · 문서 %d" % (boxes, sum(
        1 for d in docs if any(i["units"] and d.scope(i["part"])
                               for i in d.items))))
    say("   조각 %s" % spread(pieces_all, BUCKETS + ("값 없음",)))
    say("   글자 %s" % spread(glyphs_all, BUCKETS + ("값 없음",)))
    if odd:
        say()
        table(odd, ("문서", "블록 경로", "갈래", "원문 s", "출력 o",
                    "품은 조각", "값 (첫 글자)"))


def section_strip_all(docs, conv) -> None:
    say()
    say("### 포장 빼기 — w:pict 뿌리 ir0.Math 가 있는 문서 전부")
    say()
    holders = [d for d in docs if d.items]
    same = collections.Counter()
    changed, labels, moved = [], collections.Counter(), []
    for doc in holders:
        one, two, three = (conv[doc.rel][k] for k in ("보통", "포장 빼기",
                                                     "묶기만"))
        same["md"] += one[0] == two[0]
        same["미디어"] += one[1] == two[1]
        same["묶기만 = 포장 빼기"] += three[0] == two[0]
        if one[0] != two[0] or one[1] != two[1]:
            changed.append((doc, diff(one[0], two[0])))
        for path in sorted({i["path"] for i in doc.items}):
            pair = (one[2].get(path, "—").split(" (")[0],
                    two[2].get(path, "—").split(" (")[0])
            labels[pair] += 1
            if pair[1] not in ("artifact/empty", "text/", pair[0]):
                moved.append((doc.rel, path, pair[0], pair[1],
                              one[3].get(path, "—"), two[3].get(path, "—")))
    say("   문서 %d · md 같다 %d · 미디어 같다 %d · 묶기만 뺀 변환의 md 가 포장 "
        "빼기와 같다 %d" % (len(holders), same["md"], same["미디어"],
                         same["묶기만 = 포장 빼기"]))
    for doc, lines in changed:
        say()
        say("   출력이 바뀐 문서  %s  (바뀐 줄 %d)" % (doc.rel, len(lines)))
        for line in lines:
            say("      %s" % (line if len(line) <= LINE
                               else line[:LINE - 1] + "…"))
    say()
    say("   앵커 문단의 블록 라벨 — 지금 → 포장 빼면")
    say()
    table([(one, two, n) for (one, two), n in sorted(labels.items())],
          ("지금", "포장 빼면", "앵커 문단"))
    if moved:
        say()
        say("   글자 문단 · 빈 문단 밖으로 옮기는 앵커 — 태그까지")
        say()
        table(moved, ("문서", "블록 경로", "지금", "포장 빼면", "태그 지금",
                      "태그 포장 빼면"))


def section_f4(docs, conv) -> None:
    say()
    say("## ⑥ F-4 분모 — 바이트가 딸린 VML (Q-04 의 규칙)")
    say()
    count, holders = collections.Counter(), collections.defaultdict(set)
    shown, blip = collections.Counter(), collections.Counter()
    for doc in docs:
        if not doc.vml:
            continue
        shas = collections.Counter(hashlib.sha256(b).hexdigest()
                                   for b in conv[doc.rel]["보통"][1].values())
        for key, sha, blips in doc.vml:
            for one in (key, ("합", key[0]), ("합",)):
                count[one] += 1
                holders[one].add(doc.rel)
            shown[(key[0], BUCKETS[min(shas[sha] if sha else 0, 2)])] += 1
            blip[key[0]] += blips
    table([list(key) + [count[key], len(holders[key])]
           for key in sorted(k for k in count if k[0] != "합")],
          ("꼴", "자리", "표", "OLEObject", "건", "문서"))
    say()
    say("   합 %d건 · %d문서 (pict %d건 %d문서 · object %d건 %d문서)" % (
        count[("합",)], len(holders[("합",)]),
        count[("합", "pict")], len(holders[("합", "pict")]),
        count[("합", "object")], len(holders[("합", "object")])))
    for tag in ("pict", "object"):
        say("   %-6s 바이트의 출력 — %s · 같은 파트를 가리키는 a:blip %d"
            % (tag, spread(collections.Counter(
                {b: shown[(tag, b)] for b in BUCKETS}), BUCKETS), blip[tag]))


def main() -> int:
    with open(LISTFILE, "rb") as handle:
        blob = handle.read()
    rels = sorted({nfc(line) for line in blob.decode("utf-8").split("\n")
                   if line.strip()})
    docs, failed = [], []
    for rel in rels:
        try:
            docs.append(Doc(rel))
        except SystemExit:
            raise
        except Exception as error:          # noqa: BLE001 — 실패도 센다
            failed.append((rel, type(error).__name__))
    picked = []
    for entry in (k for k in RT.KNOWN if k[1] == "Math"):
        hits = [d for d in docs if d.stem == entry[0]
                and d.rel.split("/", 1)[0] == "00_test"]
        if len(hits) != 1:                                    # ㉥
            raise SystemExit("㉥ KNOWN 문서 %s 가 00_test 에 %d개"
                             % (entry[0], len(hits)))
        picked.append((hits[0], entry))
    # 변환은 w:pict 뿌리 Math · 바이트 딸린 VML 이 있는 문서만 한다. 그 밖의
    # 문서는 이 측정이 묻는 원소가 없다. 실패는 삼키지 않는다 (㉦)
    conv = {}
    for doc in docs:
        if doc.items or doc.vml:
            modes = ("보통", "포장 빼기", "묶기만") if doc.items else ("보통",)
            conv[doc.rel] = {mode: convert(doc.path, mode) for mode in modes}
    _modules_inside()

    say("# Q-20 · roundtrip 의 Math KNOWN — 원소로 가르기")
    say()
    say("도구 `05_external/tools/q20_known.py` · 측정 전용 · 출력 그대로")
    say("제품 묶음 해시 03_src %s · 검사기 묶음 해시 04_check %s"
        % (SRC_HASH, CHECK_HASH))
    say("경로 목록 sha256 %s · %d줄 · 읽은 문서 %d · 읽기 실패 %d"
        % (hashlib.sha256(blob).hexdigest(), len(rels), len(docs),
           len(failed)))
    for rel, why in failed:
        say("   읽기 실패  %s  %s" % (rel, why))
    say("변환한 문서 %d (w:pict 뿌리 Math 또는 바이트 딸린 VML 이 있는 문서)"
        % len(conv))
    section_known(picked)
    section_items(picked, conv)
    section_three_way(picked, conv)
    section_strip_known(picked, conv)
    say()
    say("## ⑤ 전수 — 읽은 문서 %d" % len(docs))
    section_census(docs)
    section_same_form(docs)
    section_gap(docs)
    section_three_way_all(docs, conv)
    section_strip_all(docs, conv)
    section_f4(docs, conv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
