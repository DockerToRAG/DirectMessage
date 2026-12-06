# -*- coding: utf-8 -*-
"""Q-77 · **본문 목록** 자리를 선언에서 센다 — 꼴마다 · 제목과 갈라서.

## 왜 또 만드는가

`q58_numshape.py` 는 번호 꼴을 **두 갈래**로만 가른다 — ㉮ 자리표시가 둘
이상 · ㉯ `lvlText` 에 `)` 가 있다. 회의 문제 ① 이 말한 본문 목록(`1)`
`2)` · `가나다` · `①`)은 그 둘로 덮이지 않는다. 그리고 두 갈래 어디에도
**제목 번호와 본문 목록을 가르는 칸이 없다** — ㉮ 의 분모 13 이 전부 제목
번호인 것이 그래서 안 보였다.

이 도구는 **자리를 둘로 가르고 꼴을 여섯으로 가른다.**

## 제품을 import 하지 않는다

`zipfile` + `xml.etree` 로 `numbering.xml` · `styles.xml` · 주 부분을
직접 읽는다. 실효 `numPr` 의 뜻(문단 직접이 스타일 사슬을 이긴다 · 스타일
사슬은 가장 가까운 선언)만 **같게 두고** 코드는 베끼지 않는다 — 베끼면
자명하게 같아진다.

## 꼴은 **선언**에서 가른다 — 출력 글자를 다시 파싱하지 않는다

`n2_truth.py` 가 출력 줄을 `^(\\d+[.)])\\s+` 로 다시 파싱해서 여러 단계
번호를 **번호로 보지도 못했다**. 여기서 보는 것은 `w:numFmt` 와
`w:lvlText` 다.

| 족 (`w:numFmt`) | ECMA-376 ST_NumberFormat 값 |
|---|---|
| 숫자 | `decimal` `decimalZero` `decimalFullWidth` `decimalHalfWidth` |
| 로마 | `lowerRoman` `upperRoman` |
| 글자 | `lowerLetter` `upperLetter` `russianLower` `russianUpper` |
| 동근 | `decimalEnclosedCircle` `decimalEnclosedCircleChinese` `ideographEnclosedCircle` |
| 한글 | `ganada` `chosung` `koreanCounting` `koreanLegal` `koreanDigital` `koreanDigital2` |
| 글머리표 | `bullet` |
| 없음 | `none` |

족의 목록은 **명세가 정한 값 이름**이고 코퍼스에서 고른 것이 아니다.

`w:lvlText` 의 **꾸밈**은 자기 수준의 자리표시(`%<ilvl+1>`) 바로 앞뒤
글자로 가른다 — `닫는 괄호`(뒤가 `)` 이고 앞이 `(` 가 아니다) ·
`괄호 쌍`(`(` … `)`) · `점`(뒤가 `.`) · `맨`(뒤에 아무것도 없다) ·
`그 밖`. 자기 자리표시가 `lvlText` 에 없으면 `자기 자리 없음` 이다.

## 제목 번호와 본문 목록을 가르는 기준 — **선언으로만**

문서 이름도, 특정 글자도, 고정 수치도 쓰지 않는다. 셋 가운데 **하나라도**
서면 **제목 번호 자리**이고 아니면 **본문 목록 자리**다.

| 신호 | 무엇을 보는가 |
|---|---|
| (ㄱ) `outlineLvl` | 문단의 스타일 사슬이 `w:pPr/w:outlineLvl` 을 **0…8** 로 선언한다. `9` 는 ECMA-376 에서 "본문" 이므로 제목이 아니다 |
| (ㄴ) 붙박이 제목 이름 | 사슬의 어떤 스타일의 `w:name` 이 `heading 1`…`heading 9` 다 (ECMA-376 의 붙박이 스타일 이름) 또는 `w:styleId` 가 `Heading1`…`Heading9` 다 |
| (ㄷ) 수준 선언의 `w:pStyle` | `w:lvl/w:pStyle` 이 (ㄱ) 이나 (ㄴ) 을 만족하는 스타일을 가리킨다 — 그 수준은 제목을 매기는 수준이다 |

세 신호를 **따로 센다** — 어느 신호가 일을 했는지 보이게 둔다.

## 세 갈래 (AGENTS.md §6.6)

이 도구가 세는 것은 **자리의 수**이고 글자의 출력 횟수가 아니다. 그러므로
`0번 · 1번 · 2번 이상` 축을 **쓰지 않는다** — 쓸 수 있는 칸이 없다. 대신
자리를 **글자가 있는 자리 / 글자가 없는 자리**로 갈라 함께 찍는다. 평문
정답으로 견줄 수 있는 것은 앞쪽뿐이다. **0 인 칸도 비우지 않는다.**

사용법:

    python3 -I 05_external/tools/q77_shape.py --paths <목록 파일>
    python3 -I 05_external/tools/q77_shape.py --paths <목록> --pick 5
    python3 -I 05_external/tools/q77_shape.py --docx <문서> --dump

경로는 **목록 파일**에서 읽는다 — 코퍼스에 공백 든 파일명이 있다.
끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import collections
import dataclasses
import io
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"
RR = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
EP = "{http://schemas.openxmlformats.org/officeDocument/2006/extended-properties}"

# ECMA-376 ST_NumberFormat 의 값 이름으로 족을 만든다. **코퍼스에서 고른
# 목록이 아니다.** 여기에 없는 값은 `그 밖` 으로 간다
FAMILY = {}
for _name, _members in (
    ("숫자", ("decimal", "decimalZero", "decimalFullWidth",
              "decimalHalfWidth")),
    ("로마", ("lowerRoman", "upperRoman")),
    ("글자", ("lowerLetter", "upperLetter", "russianLower", "russianUpper")),
    ("동근", ("decimalEnclosedCircle", "decimalEnclosedCircleChinese",
              "ideographEnclosedCircle")),
    ("한글", ("ganada", "chosung", "koreanCounting", "koreanLegal",
              "koreanDigital", "koreanDigital2")),
    ("글머리표", ("bullet",)),
    ("없음", ("none",)),
):
    for _one in _members:
        FAMILY[_one] = _name

# ECMA-376 붙박이 제목 스타일의 이름과 식별자. **명세가 정한 이름**이다
HEAD_NAMES = frozenset("heading %d" % n for n in range(1, 10))
HEAD_IDS = frozenset("heading%d" % n for n in range(1, 10))

_PLACE = re.compile(r"%(\d)")
_SPACE = re.compile(r"[\s ​]+")

# 보고 표의 여섯 꼴. **차례가 우선순위**이고 앞의 것이 이긴다
SHAPES = ("닫는 괄호 숫자", "닫는 괄호 글자", "동근 숫자", "한글", "로마",
          "그 밖")


def flat(text):
    return _SPACE.sub(" ", text or "").strip()


def places(text):
    """`lvlText` 가 가리키는 수준 번호들 (0 부터). `'%1.%3'` → `(0, 2)`."""
    return tuple(int(x) - 1 for x in _PLACE.findall(text or ""))


def decoration(lvl_text, ilvl):
    """자기 수준 자리표시의 앞뒤 글자로 꾸밈을 가른다."""
    token = "%%%d" % (ilvl + 1)
    at = (lvl_text or "").find(token)
    if at < 0:
        return "자기 자리 없음"
    head = lvl_text[:at]
    tail = lvl_text[at + len(token):]
    if tail.startswith(")"):
        return "괄호 쌍" if head.endswith("(") else "닫는 괄호"
    if tail.startswith("."):
        return "점"
    if tail == "":
        return "맨"
    return "그 밖(%r)" % tail[:2]


def shape_of(num_fmt, lvl_text, ilvl):
    """여섯 꼴 가운데 하나. **우선순위를 글자로 적어 둔다.**

    ① 동근 → ② 닫는 괄호 숫자 → ③ 닫는 괄호 글자/한글/로마 →
    ④ 한글 → ⑤ 로마 → ⑥ 그 밖.

    `i)` 처럼 로마이면서 닫는 괄호인 것은 ③ 으로 간다 — 괄호가 읽는 쪽에
    더 센 신호이기 때문이다. 겹침을 숨기지 않으려고 **족 × 꾸밈 교차표**를
    따로 찍는다.
    """
    fam = FAMILY.get(num_fmt, "그 밖")
    deco = decoration(lvl_text, ilvl)
    if fam == "동근":
        return "동근 숫자"
    if deco == "닫는 괄호":
        if fam == "숫자":
            return "닫는 괄호 숫자"
        if fam in ("글자", "한글", "로마"):
            return "닫는 괄호 글자"
        return "그 밖"
    if fam == "한글":
        return "한글"
    if fam == "로마":
        return "로마"
    return "그 밖"


# ────────────────────────────────── 패키지 읽기


def _rels(archive, part):
    """부분 하나의 `.rels` → `(Type 꼬리, Target)` 목록."""
    here = os.path.dirname(part)
    name = "%s/_rels/%s.rels" % (here, os.path.basename(part)) if here \
        else "_rels/%s.rels" % os.path.basename(part)
    if name not in archive.namelist():
        return []
    root = ET.fromstring(archive.read(name))
    out = []
    for node in root.findall(PR + "Relationship"):
        kind = (node.get("Type") or "").rsplit("/", 1)[-1]
        target = node.get("Target") or ""
        if target.startswith("/"):
            full = target[1:]
        elif here:
            full = os.path.normpath(os.path.join(here, target))
        else:
            full = os.path.normpath(target)
        out.append((kind, full.replace(os.sep, "/")))
    return out


def _skip(tag):
    """훑지 않는 가지 — `mc:Fallback` 은 `mc:Choice` 의 **사본**이다."""
    return tag in (MC + "Fallback", W + "pPrChange", W + "rPrChange")


def _walk_tree(node, paras, marks, inside):
    """문서 순서로 `w:p` 와 `w:bookmarkStart` 를 모은다.

    중첩 `w:p`(글상자)도 **센다**. 문단 **밖**에서 열린 책갈피는 **다음**
    문단에 붙인다 — 목차 앵커가 그렇게 박힌 문서가 있다.
    """
    for child in list(node):
        if _skip(child.tag):
            continue
        if child.tag == W + "p":
            paras.append(child)
            _walk_tree(child, paras, marks, len(paras) - 1)
            continue
        if child.tag == W + "bookmarkStart":
            marks.append((child.get(W + "name") or "",
                          inside if inside is not None else len(paras)))
        _walk_tree(child, paras, marks, inside)


def _text_of(para):
    """그 문단 자신의 글자. **중첩 문단(글상자)의 글자는 빼고** 모은다."""
    chunks = []

    def walk(node):
        for child in list(node):
            if _skip(child.tag) or child.tag == W + "p":
                continue
            if child.tag == W + "t":
                chunks.append(child.text or "")
            elif child.tag == W + "tab":
                chunks.append(" ")
            walk(child)

    walk(para)
    return "".join(chunks)


@dataclasses.dataclass
class Style:
    sid: str
    name: str = ""
    based: str = ""
    num_id: str = ""
    num_ilvl: int = 0
    num_here: bool = False
    outline: int = -1
    outline_here: bool = False


class Styles:
    """`styles.xml` 선언. **사슬은 가장 가까운 선언이 이긴다.**"""

    def __init__(self, root):
        self.by_id = {}
        self.default = ""
        if root is None:
            return
        for node in root.findall(W + "style"):
            if (node.get(W + "type") or "paragraph") != "paragraph":
                continue
            sid = node.get(W + "styleId") or ""
            one = Style(sid=sid)
            got = node.find(W + "name")
            if got is not None:
                one.name = got.get(W + "val") or ""
            got = node.find(W + "basedOn")
            if got is not None:
                one.based = got.get(W + "val") or ""
            got = node.find(W + "pPr/" + W + "numPr/" + W + "numId")
            if got is not None:
                one.num_id = got.get(W + "val") or ""
                one.num_here = True
            got = node.find(W + "pPr/" + W + "numPr/" + W + "ilvl")
            if got is not None:
                try:
                    one.num_ilvl = int(got.get(W + "val") or "0")
                except ValueError:
                    one.num_ilvl = 0
            got = node.find(W + "pPr/" + W + "outlineLvl")
            if got is not None:
                try:
                    one.outline = int(got.get(W + "val") or "-1")
                except ValueError:
                    one.outline = -1
                one.outline_here = True
            self.by_id[sid] = one
            if node.get(W + "default") == "1" and not self.default:
                self.default = sid

    def chain(self, sid):
        """`sid` 에서 `basedOn` 을 거슬러 올라간 스타일 목록."""
        out = []
        seen = set()
        here = sid or self.default
        while here and here in self.by_id and here not in seen:
            seen.add(here)
            out.append(self.by_id[here])
            here = self.by_id[here].based
        return out

    def numbering(self, sid):
        """사슬이 건 `(numId, ilvl)`. 없으면 `None`."""
        for one in self.chain(sid):
            if one.num_here:
                return one.num_id, one.num_ilvl
        return None

    def is_heading(self, sid):
        """(ㄱ)·(ㄴ) 신호. `(outlineLvl 인가, 붙박이 제목 이름인가)`."""
        by_outline = False
        by_name = False
        for one in self.chain(sid):
            if one.outline_here and 0 <= one.outline <= 8:
                by_outline = True
            if one.name.strip().lower() in HEAD_NAMES:
                by_name = True
            if one.sid.strip().lower() in HEAD_IDS:
                by_name = True
        return by_outline, by_name


@dataclasses.dataclass
class Level:
    num_fmt: str = ""
    lvl_text: str = ""
    pstyle: str = ""


class Numbering:
    """`numbering.xml` 선언. **조회만 한다.**"""

    def __init__(self, root, styles):
        self.abstract = {}
        self.style_link = {}        # abstractNumId → w:numStyleLink 의 이름
        self.defines = {}           # w:styleLink 의 이름 → abstractNumId
        self.num_abstract = {}
        self.override = {}
        self.styles = styles
        if root is None:
            return
        for node in root.findall(W + "abstractNum"):
            ident = node.get(W + "abstractNumId") or ""
            self.abstract[ident] = self._levels(node)
            got = node.find(W + "numStyleLink")
            if got is not None:
                self.style_link[ident] = got.get(W + "val") or ""
            got = node.find(W + "styleLink")
            if got is not None:
                self.defines.setdefault(got.get(W + "val") or "", ident)
        for node in root.findall(W + "num"):
            ident = node.get(W + "numId") or ""
            got = node.find(W + "abstractNumId")
            self.num_abstract[ident] = got.get(W + "val") if got is not None \
                else ""
            patch = {}
            for over in node.findall(W + "lvlOverride"):
                try:
                    ilvl = int(over.get(W + "ilvl") or "0")
                except ValueError:
                    continue
                lvl = over.find(W + "lvl")
                if lvl is not None:
                    patch[ilvl] = self._one(lvl)
            if patch:
                self.override[ident] = patch

    def _one(self, lvl):
        out = Level()
        got = lvl.find(W + "numFmt")
        if got is not None:
            out.num_fmt = got.get(W + "val") or ""
        got = lvl.find(W + "lvlText")
        if got is not None:
            out.lvl_text = got.get(W + "val") or ""
        got = lvl.find(W + "pStyle")
        if got is not None:
            out.pstyle = got.get(W + "val") or ""
        return out

    def _levels(self, node):
        out = {}
        for lvl in node.findall(W + "lvl"):
            try:
                ilvl = int(lvl.get(W + "ilvl") or "0")
            except ValueError:
                continue
            out[ilvl] = self._one(lvl)
        return out

    def level(self, num_id, ilvl):
        """`(numId, ilvl)` 의 실효 수준 선언과 **어느 길로 닿았는가**.

        `(Level, 길)` 을 낸다. 못 찾으면 `(None, 길)` 이다. 길이 세 가지다.

        | 길 | 무엇 |
        |---|---|
        | `직접` | `w:num` 의 `w:lvlOverride` 또는 그 `w:abstractNum` 의 `w:lvl` |
        | `styleLink` | `w:numStyleLink` 가 가리키는 이름을 **`w:styleLink` 로 선언한 `w:abstractNum`** 에서 찾는다 — ECMA-376 이 적은 길이다 |
        | `styles.xml` | `w:numStyleLink` 의 이름을 **스타일 식별자**로 보고 그 스타일의 `w:numPr` 을 따라간다 |

        **두 길을 따로 세는 까닭**: 제품(`parse.py`)은 뒤쪽 길만 따라간다.
        `w:numStyleLink` 가 가리키는 이름이 `styles.xml` 에 없는 문서가
        있어서 그 길이 끊긴다. 어느 길로 몇 자리가 닿는지 세면 그 차이가
        보인다.
        """
        patch = self.override.get(num_id, {}).get(ilvl)
        if patch is not None and patch.num_fmt:
            return patch, "직접"
        ident = self.num_abstract.get(num_id)
        if ident is None:
            return None, "직접"
        got = self.abstract.get(ident, {}).get(ilvl)
        if got is not None:
            return got, "직접"
        seen = {ident}
        here = ident
        for _ in range(8):
            link = self.style_link.get(here)
            if not link:
                break
            target = self.defines.get(link)
            if target is not None and target not in seen:
                seen.add(target)
                got = self.abstract.get(target, {}).get(ilvl)
                if got is not None:
                    return got, "styleLink"
                here = target
                continue
            other = self.styles.numbering(link)
            if other is None:
                break
            target = self.num_abstract.get(other[0])
            if target is None or target in seen:
                break
            seen.add(target)
            got = self.abstract.get(target, {}).get(ilvl)
            if got is not None:
                return got, "styles.xml"
            here = target
        return None, "닿지 못함"

    def abstract_of(self, num_id):
        return self.num_abstract.get(num_id, "")


@dataclasses.dataclass
class Seat:
    docx: str
    index: int                 # 주 부분의 문단 차례 (0 부터)
    style: str
    num_id: str
    ilvl: int
    source: str                # direct | style
    num_fmt: str
    lvl_text: str
    text: str
    by_outline: bool
    by_name: bool
    by_pstyle: bool
    bookmarks: tuple = ()
    route: str = "직접"          # 수준 선언에 닿은 길

    @property
    def heading(self):
        return self.by_outline or self.by_name or self.by_pstyle

    @property
    def shape(self):
        return shape_of(self.num_fmt, self.lvl_text, self.ilvl)

    @property
    def family(self):
        return FAMILY.get(self.num_fmt, "그 밖")

    @property
    def deco(self):
        return decoration(self.lvl_text, self.ilvl)

    @property
    def multi(self):
        return len(places(self.lvl_text)) >= 2


@dataclasses.dataclass
class Doc:
    docx: str
    seats: tuple = ()
    paras: int = 0
    note: str = ""
    # `TOC` 결과 캐시가 가리키는 앵커 이름들
    toc_anchors: tuple = ()
    # 책갈피 이름 → 문단 차례. **자리가 아닌 문단의 것도 든다**
    marks: tuple = ()
    # 실효 `numPr` 은 있는데 **수준 선언에 닿지 못한** 자리
    lost: tuple = ()
    # 수준 선언에 닿았으나 `bullet`·`none` 인 자리 — 자동 번호가 아니다
    mute: tuple = ()
    pages: str = ""
    size: int = 0


def read(docx):
    """문서 하나를 읽어 `Doc` 을 낸다. 못 읽으면 `note` 에 사유를 남긴다."""
    out = Doc(docx=docx)
    try:
        out.size = os.path.getsize(docx)
    except OSError:
        pass
    try:
        archive = zipfile.ZipFile(docx)
    except (OSError, zipfile.BadZipFile) as exc:
        out.note = "열지 못함: %s" % exc
        return out
    with archive:
        main = ""
        for kind, target in _rels(archive, ""):
            if kind == "officeDocument":
                main = target
        if not main or main not in archive.namelist():
            main = "word/document.xml"
        if main not in archive.namelist():
            out.note = "주 부분이 없다"
            return out
        styles_part = numbering_part = ""
        for kind, target in _rels(archive, main):
            if kind == "styles":
                styles_part = target
            elif kind == "numbering":
                numbering_part = target
        try:
            root = ET.fromstring(archive.read(main))
            sroot = ET.fromstring(archive.read(styles_part)) \
                if styles_part in archive.namelist() else None
            nroot = ET.fromstring(archive.read(numbering_part)) \
                if numbering_part in archive.namelist() else None
        except (KeyError, ET.ParseError) as exc:
            out.note = "파싱 실패: %s" % exc
            return out
        if "docProps/app.xml" in archive.namelist():
            try:
                app = ET.fromstring(archive.read("docProps/app.xml"))
                got = app.find(EP + "Pages")
                out.pages = (got.text or "") if got is not None else ""
            except ET.ParseError:
                pass
        styles = Styles(sroot)
        numbering = Numbering(nroot, styles)
        paras = []
        marks = []
        _walk_tree(root, paras, marks, None)
        out.paras = len(paras)
        out.marks = tuple(marks)
        seats = []
        lost = []
        mute = []
        for index, para in enumerate(paras):
            ppr = para.find(W + "pPr")
            sid = ""
            direct = None
            if ppr is not None:
                got = ppr.find(W + "pStyle")
                if got is not None:
                    sid = got.get(W + "val") or ""
                npr = ppr.find(W + "numPr")
                if npr is not None:
                    got = npr.find(W + "numId")
                    if got is not None:
                        ilvl = 0
                        lv = npr.find(W + "ilvl")
                        if lv is not None:
                            try:
                                ilvl = int(lv.get(W + "val") or "0")
                            except ValueError:
                                ilvl = 0
                        direct = (got.get(W + "val") or "", ilvl)
            if direct is not None:
                num_id, ilvl = direct
                source = "direct"
            else:
                got = styles.numbering(sid)
                if got is None:
                    continue
                num_id, ilvl = got
                source = "style"
            if num_id in ("", "0"):
                continue
            lvl, route = numbering.level(num_id, ilvl)
            if lvl is None:
                # **수준 선언에 닿지 못한 자리**. 자리 수에서 빼지 않고
                # 따로 센다 — 번호가 통째로 비는 자리가 여기다
                lost.append((num_id, ilvl, sid, source))
                continue
            if lvl.num_fmt in ("bullet", "none", ""):
                mute.append((num_id, ilvl, lvl.num_fmt, route))
                continue
            by_outline, by_name = styles.is_heading(sid)
            by_pstyle = False
            if lvl.pstyle:
                a, b = styles.is_heading(lvl.pstyle)
                by_pstyle = a or b
            own = tuple(node.get(W + "name") or ""
                        for node in para.iter(W + "bookmarkStart"))
            seats.append(Seat(docx=docx, index=index, style=sid,
                              num_id=num_id, ilvl=ilvl, source=source,
                              num_fmt=lvl.num_fmt, lvl_text=lvl.lvl_text,
                              text=flat(_text_of(para)),
                              by_outline=by_outline, by_name=by_name,
                              by_pstyle=by_pstyle, bookmarks=own,
                              route=route))
        out.seats = tuple(seats)
        out.lost = tuple(lost)
        out.mute = tuple(mute)
        out.toc_anchors = _toc_anchors(root)
    return out


def _toc_anchors(root):
    """`w:hyperlink/@w:anchor` 가 `_Toc` 으로 시작하는 것 전부.

    `TOC` 결과 캐시의 항목이다. 캐시 항목을 **가르지 않는다** — 이 도구가
    묻는 것은 "캐시가 **어느 문단**을 가리키는가" 뿐이다. 가름은
    `q65_cache.py` 의 규칙 N 이 하고 그 도구를 건드리지 않는다.
    """
    out = []
    for node in root.iter(W + "hyperlink"):
        anchor = node.get(W + "anchor") or ""
        if anchor.startswith("_Toc"):
            out.append(anchor)
    return tuple(out)


def load(paths):
    return [read(one) for one in paths]


# ────────────────────────────────── 보고


def _census(out, title, docs):
    seats = [s for d in docs for s in d.seats]
    body = [s for s in seats if not s.heading]
    head = [s for s in seats if s.heading]
    out.append("")
    out.append("### %s" % title)
    out.append("")
    out.append("| | 문서 | 문단 | 번호 자리 | 제목 번호 | **본문 목록** |")
    out.append("|---|---:|---:|---:|---:|---:|")
    out.append("| 합 | %d | %d | %d | %d | %d |"
               % (len(docs), sum(d.paras for d in docs), len(seats),
                  len(head), len(body)))
    out.append("")
    out.append("| 꼴 | 본문 목록 자리 | 글자 있다 | 글자 없다 | 문서 "
               "| 제목 번호 자리 |")
    out.append("|---|---:|---:|---:|---:|---:|")
    for name in SHAPES:
        mine = [s for s in body if s.shape == name]
        his = [s for s in head if s.shape == name]
        out.append("| %s | %d | %d | %d | %d | %d |"
                   % (name, len(mine), sum(1 for s in mine if s.text),
                      sum(1 for s in mine if not s.text),
                      len({s.docx for s in mine}), len(his)))
    out.append("| **합** | %d | %d | %d | %d | %d |"
               % (len(body), sum(1 for s in body if s.text),
                  sum(1 for s in body if not s.text),
                  len({s.docx for s in body}), len(head)))
    out.append("")
    out.append("족 × 꾸밈 교차표 — **본문 목록 자리만**. 겹침을 숨기지 "
               "않으려고 따로 찍는다")
    out.append("")
    out.append("| `w:numFmt` | 족 | 꾸밈 | 자리 | 문서 | 자리표시 2개 이상 |")
    out.append("|---|---|---|---:|---:|---:|")
    seat = collections.Counter()
    docs_of = collections.defaultdict(set)
    multi = collections.Counter()
    for s in body:
        key = (s.num_fmt, s.family, s.deco)
        seat[key] += 1
        docs_of[key].add(s.docx)
        multi[key] += 1 if s.multi else 0
    for key in sorted(seat, key=lambda k: (-seat[k], k)):
        out.append("| `%s` | %s | %s | %d | %d | %d |"
                   % (key[0], key[1], key[2], seat[key],
                      len(docs_of[key]), multi[key]))
    out.append("")
    out.append("제목 번호 자리를 세운 **신호**는 겹친다 — 따로 센다")
    out.append("")
    out.append("| 신호 | 자리 | 문서 |")
    out.append("|---|---:|---:|")
    for name, pick in (("(ㄱ) `outlineLvl` 0…8", lambda s: s.by_outline),
                       ("(ㄴ) 붙박이 제목 이름", lambda s: s.by_name),
                       ("(ㄷ) 수준 선언의 `w:pStyle`",
                        lambda s: s.by_pstyle)):
        mine = [s for s in head if pick(s)]
        out.append("| %s | %d | %d |"
                   % (name, len(mine), len({s.docx for s in mine})))
    only = [s for s in head if s.by_outline and not s.by_name
            and not s.by_pstyle]
    out.append("| (ㄱ) 만으로 선 자리 | %d | %d |"
               % (len(only), len({s.docx for s in only})))
    only = [s for s in head if s.by_name and not s.by_outline
            and not s.by_pstyle]
    out.append("| (ㄴ) 만으로 선 자리 | %d | %d |"
               % (len(only), len({s.docx for s in only})))
    only = [s for s in head if s.by_pstyle and not s.by_outline
            and not s.by_name]
    out.append("| (ㄷ) 만으로 선 자리 | %d | %d |"
               % (len(only), len({s.docx for s in only})))
    out.append("")
    out.append("수준 선언에 **어느 길로** 닿았는가 — `styleLink` 길은 제품이 "
               "따라가지 않는 길이다")
    out.append("")
    out.append("| 길 | 번호 자리 | 제목 번호 | **본문 목록** | 문서 |")
    out.append("|---|---:|---:|---:|---:|")
    for route in ("직접", "styleLink", "styles.xml"):
        mine = [s for s in seats if s.route == route]
        out.append("| %s | %d | %d | %d | %d |"
                   % (route, len(mine),
                      sum(1 for s in mine if s.heading),
                      sum(1 for s in mine if not s.heading),
                      len({s.docx for s in mine})))
    lost = [(d.docx, one) for d in docs for one in d.lost]
    mute = [(d.docx, one) for d in docs for one in d.mute]
    out.append("| **닿지 못함** (자리에서 뺐다) | %d | — | — | %d |"
               % (len(lost), len({x[0] for x in lost})))
    out.append("| `bullet`·`none` (자동 번호가 아니다) | %d | — | — | %d |"
               % (len(mute), len({x[0] for x in mute})))
    out.append("")
    out.append("`bullet`·`none` 자리도 **길마다** 센다 — `styleLink` 길로만 "
               "닿는 자리가 자동 번호인지 아닌지가 ① 에 걸린다")
    out.append("")
    out.append("| 길 | `w:numFmt` | 자리 | 문서 |")
    out.append("|---|---|---:|---:|")
    seat = collections.Counter()
    docs_of = collections.defaultdict(set)
    for docx, one in mute:
        key = (one[3], one[2])
        seat[key] += 1
        docs_of[key].add(docx)
    for key in sorted(seat, key=lambda k: (-seat[k], k)):
        out.append("| %s | `%s` | %d | %d |"
                   % (key[0], key[1], seat[key], len(docs_of[key])))
    if not seat:
        out.append("| (없다) | — | 0 | 0 |")
    return body


def classes(seats):
    """꼴 묶음 — `(numFmt, 꾸밈)`. 요청 문서를 고르는 단위다."""
    return {(s.num_fmt, s.deco) for s in seats}


def _pick(out, docs, count, skip, ban=()):
    """덮이지 않은 꼴을 **새로 덮는** 문서를 욕심껏 고른다.

    고르는 기준은 **자리 수가 아니라 새로 덮는 꼴 수**이고, 같으면 **작은
    파일**이 이긴다 (사람이 Word 로 열어 저장하는 비용).

    `skip` 과 `ban` 은 **다른 것이다.** `skip` 은 **이미 정답이 있는**
    문서여서 그 꼴을 덮인 것으로 센다. `ban` 은 **사용자가 받지 않기로 한**
    문서여서 고르지 않을 뿐이고 그 꼴은 **덮이지 않은 채로 남는다** —
    둘을 섞으면 정답이 없는 꼴이 덮인 것으로 보인다.
    """
    body = {}
    for one in docs:
        mine = [s for s in one.seats if not s.heading and s.text]
        if mine:
            body[one.docx] = mine
    universe = set()
    for mine in body.values():
        universe |= classes(mine)
    covered = set()
    for name in skip:
        covered |= classes(body.get(name, ()))
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| 본문 목록 자리를 가진 문서 | %d |" % len(body))
    out.append("| 꼴 묶음 `(numFmt, 꾸밈)` 전체 | %d |" % len(universe))
    out.append("| 이미 정답이 있는 문서가 덮는 꼴 | %d |" % len(covered))
    out.append("| 덮이지 않은 꼴 | %d |" % len(universe - covered))
    out.append("")
    out.append("이미 정답이 있다고 보고 뺀 문서 (그 꼴을 **덮인 것으로** "
               "센다):")
    for name in skip:
        out.append("- `%s` — 본문 목록 자리 %d · 꼴 %d"
                   % (name, len(body.get(name, ())),
                      len(classes(body.get(name, ())))))
    out.append("")
    out.append("고르지 않기로 한 문서 (그 꼴은 **덮이지 않은 채로** 남는다):")
    if not ban:
        out.append("- (없다)")
    for name in ban:
        out.append("- `%s` — 본문 목록 자리 %d · 꼴 %d"
                   % (name, len(body.get(name, ())),
                      len(classes(body.get(name, ())))))
    rows = []
    sizes = {one.docx: one.size for one in docs}
    pages = {one.docx: one.pages for one in docs}
    chosen = list(skip) + list(ban)
    while len(rows) < count:
        best = None
        for name, mine in sorted(body.items()):
            if name in chosen:
                continue
            new = classes(mine) - covered
            if not new:
                continue
            key = (-len(new), sizes.get(name, 0), name)
            if best is None or key < best[0]:
                best = (key, name, new, mine)
        if best is None:
            break
        _key, name, new, mine = best
        covered |= new
        chosen.append(name)
        rows.append((name, mine, new))
    out.append("")
    out.append("| # | 경로 | 본문 목록 자리 | **새로 덮는 꼴** | 새 꼴 "
               "| 크기 | 쪽 | 앞 문서와 겹치는 꼴 |")
    out.append("|---:|---|---:|---|---:|---:|---:|---:|")
    for seat, (name, mine, new) in enumerate(rows, 1):
        over = len(classes(mine)) - len(new)
        out.append("| %d | `%s` | %d | %s | %d | %s | %s | %d |"
                   % (seat, name, len(mine),
                      " · ".join("`%s`+%s" % (f, d)
                                 for f, d in sorted(new)),
                      len(new), _kb(sizes.get(name, 0)),
                      pages.get(name) or "?", over))
    out.append("")
    out.append("| | 꼴 |")
    out.append("|---|---:|")
    out.append("| 다섯이 덮는 꼴 (이미 있는 정답 포함) | %d |" % len(covered))
    out.append("| 그래도 남는 꼴 | %d |" % len(universe - covered))
    out.append("")
    if universe - covered:
        out.append("남는 꼴 전수와 그 자리 수:")
        rest = collections.Counter()
        where = collections.defaultdict(set)
        for mine in body.values():
            for s in mine:
                key = (s.num_fmt, s.deco)
                if key in covered:
                    continue
                rest[key] += 1
                where[key].add(s.docx)
        for key in sorted(rest, key=lambda k: (-rest[k], k)):
            out.append("- `%s` + %s — 자리 %d · 문서 %d"
                       % (key[0], key[1], rest[key], len(where[key])))
    else:
        out.append("남는 꼴 **0** — 다섯이 전부 덮는다.")
    return rows


def _kb(size):
    return "%.0f KB" % (size / 1024.0) if size else "?"


def run(paths, pick=0, skip=(), dump=False, ban=()):
    out = []
    docs = load(paths)
    good = [d for d in docs if not d.note]
    bad = [d for d in docs if d.note]
    out.append("# Q-77 · 본문 목록 자리 — 선언에서 센다")
    out.append("")
    out.append("## 0. 분모 사다리")
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| 목록 | %d |" % len(paths))
    out.append("| 읽지 못함 | %d |" % len(bad))
    out.append("| 견준 | %d |" % len(good))
    for one in bad:
        out.append("")
        out.append("- 읽지 못한 문서: `%s` — %s" % (one.docx, one.note))

    inside = [d for d in good if d.docx.startswith("00_test/")]
    outside = [d for d in good if not d.docx.startswith("00_test/")]
    out.append("")
    out.append("## 1. 꼴마다 — `00_test` 와 코퍼스 전체")
    _census(out, "`00_test` %d문서" % len(inside), inside)
    _census(out, "견준 %d문서 (= `00_test` %d + 외부 %d)"
            % (len(good), len(inside), len(outside)), good)
    _census(out, "외부 %d문서만" % len(outside), outside)

    if pick:
        out.append("")
        out.append("## 2. 요청할 문서 — 덮이지 않은 꼴을 새로 덮는 쪽")
        _pick(out, good, pick, skip, ban)

    if dump:
        out.append("")
        out.append("## 3. 본문 목록 자리 전수")
        out.append("")
        out.append("| 문서 | 문단 # | 스타일 | numId | ilvl | `numFmt` "
                   "| `lvlText` | 꼴 | 글자 |")
        out.append("|---|---:|---|---|---:|---|---|---|---|")
        for one in good:
            for s in one.seats:
                if s.heading:
                    continue
                out.append("| `%s` | %d | `%s` | %s | %d | `%s` | `%s` "
                           "| %s | %s |"
                           % (os.path.basename(s.docx), s.index, s.style,
                              s.num_id, s.ilvl, s.num_fmt, s.lvl_text,
                              s.shape, s.text[:40] or "(비었다)"))
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", help="경로 목록 파일. 공백 든 이름 때문에 있다")
    ap.add_argument("--docx", action="append", default=[])
    ap.add_argument("--pick", type=int, default=0)
    ap.add_argument("--skip", action="append", default=[],
                    help="이미 정답이 있는 문서 경로")
    ap.add_argument("--skip-paths",
                    help="이미 정답이 있는 문서의 **목록 파일**. 공백 든 "
                         "이름과 긴 목록 때문에 있다")
    ap.add_argument("--ban-paths",
                    help="고르지 않을 문서의 **목록 파일**. `--skip` 과 "
                         "달리 그 꼴을 덮인 것으로 세지 않는다")
    ap.add_argument("--dump", action="store_true")
    args = ap.parse_args(argv)
    paths = list(args.docx)
    if args.paths:
        with io.open(args.paths, encoding="utf-8") as handle:
            paths += [x.rstrip("\n") for x in handle if x.strip()]
    skip = list(args.skip)
    if args.skip_paths:
        with io.open(args.skip_paths, encoding="utf-8") as handle:
            skip += [x.rstrip("\n") for x in handle if x.strip()]
    ban = []
    if args.ban_paths:
        with io.open(args.ban_paths, encoding="utf-8") as handle:
            ban += [x.rstrip("\n") for x in handle if x.strip()]
    sys.stdout.write(run(paths, args.pick, tuple(skip), args.dump,
                         tuple(ban)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
