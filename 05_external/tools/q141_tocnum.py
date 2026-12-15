# -*- coding: utf-8 -*-
"""Q-141 — 목차 필드의 캐시 번호(Word)와 우리 제목 번호를 견준다. 측정 전용.

    python3 -I -B 05_external/tools/q141_tocnum.py --src <사본의 03_src> \\
        --tree <묶음 해시> [--paths <목록 파일>] [문서 …] \\
        [--tsv <항목 .tsv>] [--report <요약 .txt>]
    python3 -I -B 05_external/tools/q141_tocnum.py --src … --tree … --witness
    python3 -I -B 05_external/tools/q141_tocnum.py --word-only \\
        [--paths <목록 파일>] [문서 …]

제품 · 검사기 · 정답지를 바꾸지 않는다. **세고 나열한다** — 어긋남이 제품
결함인지 · 목차가 낡았는지 · 정책 갈림길인지는 감독이 가른다. 끝값은 0 이다
(`--witness` 만 증인이 어긋나면 1).

**제목 글을 찍지 않는다.** 찍는 것은 경로 · 블록 경로 · 목차 수준 · 번호
문자열(Word 의 것과 우리 것) · 꼴 · 번호 근거 신호뿐이다. 저장소 밖 문서에도
돈다 — 목록 파일과 인자의 상대 경로는 저장소 뿌리에서, 절대 경로는 그대로
연다. 목록 파일은 한 줄에 경로 하나다 (공백 든 파일명이 있다). 문서 차례는
NFC 로 고친 경로의 차례다.

## 두 쪽

**Word 쪽(오라클)** — `zipfile` + `xml.etree` 로 원문을 읽는다. `word2md` 를
import 하지 않는다 — 제품을 베끼면 자명하게 같아진다. 이 파일에서 `word2md`
는 `_Ours.__init__` 안에서만 import 되고, `--word-only` 는 Word 쪽만 돌고 끝에
올라온 `word2md` 모듈 수를 찍는다.

- 본문 파트 — 뿌리 관계(`_rels/.rels`)의 `officeDocument` 대상 가운데 Id
  차례로 첫 것으로 묶음에 있는 것. 없으면 `word/document.xml` (Q-137 의
  규칙을 따로 짰다). 스타일 · 번호 파트도 본문 파트의 관계(`styles` ·
  `numbering`)로 찾고, 없으면 관례의 이름이다
- **제목 목차 필드** — 복합 필드(`w:fldChar` begin · `w:instrText` ·
  separate · end — 여러 문단에 걸친다)와 `w:fldSimple` 가운데 지시의 첫
  낱말이 `TOC` 인 것. 따옴표 밖 낱말에 `\\c` · `\\a` 가 있으면 그림 · 표
  목록이므로 따로 세고 뺀다
- **항목** — 필드 결과 구역에서 글자 있는 문단 하나. 대상 책갈피는 결과 구역
  안의 `w:hyperlink/@w:anchor` 와 `PAGEREF` 지시의 둘째 낱말을 문서 차례로
  모은 것의 첫째다
- **목차 수준** — 항목 문단 스타일 **자신의** `w:name` 이 `toc N` 이거나
  `styleId` 가 `TOCN` 꼴이면 N. 아니면 `-` (D-66 — `basedOn` 으로 물려받은
  이름은 세지 않는다)
- **Word 번호** — 항목 글자의 첫 `w:tab` 앞 토막이 번호 꼴이면 그것(자리
  `탭`), 아니면 첫 공백 앞 토막이 번호 꼴이면 그것(자리 `공백`), 아니면 없음
- **번호 꼴** (`NUMBER`) — 숫자 · 로마 숫자 · 라틴 글자 한 자의 마디가 `.` ·
  `-` 로 이어지고 끝에 `.` · `)` 가 붙을 수 있는 꼴. 앞의 `제` 와 뒤의
  `장` · `절` · `조` 를 허용한다. 과업 카드의 글자로 적었고 제품 상수를 읽지
  않는다 (AGENTS §6.5)
- **쪽** — `PAGEREF` 결과가 든 탭 조각 전체다. `PAGEREF` 가 없는 항목은
  마지막 탭 뒤 조각이 쪽 꼴(`_PAGE` — 숫자 또는 로마 숫자)이면 그것이다
  (필드 없이 글자로 적힌 쪽). 쪽 조각은 번호와 제목 글에서 뺀다 (`_parts`)

**우리 쪽(제품)** — `--src` 사본의 `convert` 를 그대로 돌리고 ℓ
(`lower.lower`) 이 낸 IR₂ 를 붙잡는다. 대상 문단의 블록 경로는 Word 쪽이
**원문에서 따로 센다** (아래). IR₂ 를 앞에서부터 걸어 `src` 가 그 경로인 첫
블록(제목 · 문단 · 목록 항목 · 인용 · 수식)을 찾는다. **우리 번호**는 그 블록
첫 글자 토막이 번호 꼴이면 그것이다. 목록 항목은 표지가 글머리(`-` · `*`)가
아니면 표지가 줄 머리이므로 첫 토막이다.

## 경로 매김 — `body[N]` 을 원문에서 센다

블록은 `w:p` · `w:tbl` · `w:sdt` 셋이다. 문단에 앵커된 글상자
(`w:txbxContent` — `mc:Fallback` 쪽과 더 안쪽 문단의 상자는 뺀다)의 블록은
앵커 문단 **바로 뒤**에 같은 컨테이너의 블록으로 끼운다 (D-53). `w:sdt` 안은
`<경로>sdt[k]`, 표 칸 안은 `<경로>.r<행>c<칸>[k]` 이고 행 · 칸을 싼 `w:sdt`
는 벗겨 센다. 결과의 "경로 매김 확인" 절이 이 셈을 제품 IR₀
(`walk.paragraphs`)의 문단 경로 열 · 문단 글자 · 책갈피 자리와 문서마다
맞대 본다.

## 잇기 — 항목마다 방법을 적는다

- `책갈피` — 대상 책갈피의 `w:bookmarkStart` 가 든 문단. 문단 밖(본문 · 칸 ·
  `w:sdt` 자리)의 시작은 문서 차례로 다음 문단에 붙는다
- `제목 글` — 대상 책갈피가 없는 항목. 항목의 제목 글(번호 · 쪽 뺌)을 NFC ·
  공백 제거로 고쳐, 앞 항목이 이은 자리 뒤에서 처음 같은 문단에 잇는다.
  견줄 문단은 목차 항목이 아닌 글자 있는 문단이고 같음은 아래 "낡음 의심" 과
  같은 눈이다

## 꼴 — 항목 하나의 판정 (닫힌 집합 · `classify` 한 곳)

    같음         두 번호 문자열이 같다 (둘 다 없음도 같다 — 결과가 가른다)
    앞자리 소실  마디로 나눠 우리 것이 Word 것의 뒤쪽 진부분 (6.1.1 → 1.1)
    뒷자리 소실  우리 것이 Word 것의 앞쪽 진부분
    값 다름      마디 수가 같고 값이 다르다
    깊이 다름    그 밖에 마디 수가 다르다
    꼴 다름      마디는 같고 글자가 다르다 (`1.` 과 `1` · `제1장` 과 `1`)
    우리 없음    Word 에 번호가 있고 우리에 없다
    Word 없음    우리에 번호가 있고 Word 에 없다
    못 이음      대상 문단을 찾지 못했다 · 그 경로의 IR₂ 블록이 없다

마디는 `제` · `장/절/조` · 끝의 `.` `)` 를 떼고 `.` · `-` 로 나눈 글자다.
뒤쪽이면서 앞쪽 진부분인 것(`1.1.1 → 1.1`)은 표의 차례대로 앞자리 소실에
두고 결과가 따로 센다.

**낡음 의심** — 항목의 제목 글(번호 · 쪽 뺌)이 대상 문단의 글과도, 그 글의
번호 뒤와도 같지 않다 (NFC · 공백 제거). 자동 번호는 본문 글자에 없고 손으로
적은 번호는 있으므로 둘 다 본다. 꼴과 따로 센다.

**번호 근거 신호** — 대상 문단의 `numPr`. 문단 직접이면 `직접`, 없으면 문단
스타일(없거나 모르는 스타일이면 기본 문단 스타일)부터 `basedOn` 을 따라 처음
`numPr` 을 선언한 스타일의 것이 `스타일`, 어디도 없으면 `없음`. `numId` ·
`ilvl` 은 선언 그대로(없으면 `-`)이고 `abstractNumId` 는 번호 파트에서
`numId` 로 찾은 값이다. **해석하지 않는다.**

## 증인 (`--witness`)

`witness_docx` 가 메모리에서 합성 문서 하나를 만들어 임시 자리에서 재고 지운다
(저장소에 두지 않는다). 기댓값(`WITNESS_ROWS` · `WITNESS_COUNTS`)은 그
짜임에서 손으로 끌어낸 글자다. 목차 캐시 `6.1.1` 인 항목이 `6.1.1` 로 읽히고
`body[7]` 에 이어지는가, 세 가지 잇기(앵커와 `PAGEREF` · `PAGEREF` 만 · 앵커만)와
제목 글 잇기, `\c` 목록 빼기, `w:sdt` · 글상자(`mc:Fallback` 사본 포함) · 표 ·
문단 밖 책갈피가 있는 경로 매김을 묻는다. 우리 번호는 묻지 않는다 — 제품이
무엇을 내든 그 블록을 잇기만 하면 된다.

## §6.6 — 이 도구는 출력 횟수를 세지 않는다

묻는 것은 번호 **값**이고 글자가 몇 번 나갔는가(0번 손실 · 1번 · 2번 이상
중복)를 세지 않는다. 다만 대상 문단의 IR₂ 블록이 **없는** 자리는 `못 이음`
으로 따로 센다.
"""

from __future__ import annotations

import collections
import hashlib
import io
import os
import posixpath
import re
import sys
import tempfile
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"

# 번호 꼴 — 과업 카드의 글자다
_SEG = r"(?:[0-9]+|[IVXLCDM]+|[ivxlcdm]+|[A-Za-z])"
NUMBER = re.compile(r"제?%s(?:[.\-]%s)*[.)]?(?:장|절|조)?" % (_SEG, _SEG))

# 필드 없이 글자로 적힌 쪽 — 숫자 또는 한 벌 대소문자의 로마 숫자, `-` 로 이은 것
_PAGE = re.compile(r"(?:[0-9]+|[ivxlcdm]+|[IVXLCDM]+)"
                   r"(?:[-\u2013](?:[0-9]+|[ivxlcdm]+|[IVXLCDM]+))*")
_TOC_NAME = re.compile(r"toc ([1-9])", re.IGNORECASE)
_TOC_ID = re.compile(r"toc ?([1-9])", re.IGNORECASE)
_WORDS = re.compile(r'"[^"]*"|\S+')

# 글자를 담지 않는 속성 묶음 — `w:pPr/w:tabs/w:tab` 은 탭 글자가 아니다
_PROPS = frozenset(W + name for name in (
    "pPr", "rPr", "tblPr", "tblGrid", "trPr", "tcPr", "sdtPr", "sdtEndPr",
    "sectPr"))
# 읽지 않는 것 — `w:del` · `w:moveFrom` 은 최종본에 없는 글자(변경 추적은
# "모두 수락" 으로 읽는다 · D-81 과 같은 눈), `mc:Fallback` 은 `mc:Choice` 와
# 같은 내용의 사본이다 (D-53)
_GONE = frozenset((W + "del", W + "moveFrom", MC + "Fallback"))

CLASSES = ("같음", "앞자리 소실", "뒷자리 소실", "값 다름", "깊이 다름",
           "꼴 다름", "우리 없음", "Word 없음", "못 이음")


# ── 공통 ─────────────────────────────────────────────────────────────────


def norm(text: str) -> str:
    """견주기용 — NFC 로 고치고 공백을 모두 지운다."""
    return "".join(unicodedata.normalize("NFC", text).split())


def split_number(text: str):
    """`(번호, 자리, 번호 뒤 글자)`. 자리는 `탭` · `공백` · `-` 다."""
    head, tab, tail = text.partition("\t")
    if tab and NUMBER.fullmatch(head.strip()):
        return head.strip(), "탭", tail
    words = text.split(None, 1)
    if words and NUMBER.fullmatch(words[0]):
        return words[0], "공백", words[1] if len(words) > 1 else ""
    return "", "-", text


def segments(number: str):
    """번호의 마디 — `제` · `장/절/조` · 끝의 `.` `)` 를 떼고 `.` `-` 로 나눈다."""
    core = number[1:] if number.startswith("제") else number
    if core[-1:] in ("장", "절", "조"):
        core = core[:-1]
    if core[-1:] in (".", ")"):
        core = core[:-1]
    return tuple(re.split(r"[.\-]", core))


def classify(word: str, ours: str, joined: bool) -> str:
    """항목 하나의 꼴. **판정은 여기 한 곳이다.**"""
    if not joined:
        return "못 이음"
    if word == ours:
        return "같음"
    if not ours:
        return "우리 없음"
    if not word:
        return "Word 없음"
    a, b = segments(word), segments(ours)
    if a == b:
        return "꼴 다름"
    if len(b) < len(a) and a[len(a) - len(b):] == b:
        return "앞자리 소실"
    if len(b) < len(a) and a[:len(b)] == b:
        return "뒷자리 소실"
    if len(a) == len(b):
        return "값 다름"
    return "깊이 다름"


def _val(node, name: str = "val"):
    return node.get(W + name) if node is not None else None


# ── Word 쪽 — word2md 를 import 하지 않는다 ─────────────────────────────


class Package:
    """`.docx` 묶음 — zip 또는 풀어놓은 디렉터리."""

    def __init__(self, path: str) -> None:
        self.path = path
        self.folder = os.path.isdir(path)
        self.names = set()
        self._zip = None
        if self.folder:
            for top, _, files in os.walk(path):
                for name in files:
                    rel = os.path.relpath(os.path.join(top, name), path)
                    self.names.add(rel.replace(os.sep, "/"))
        else:
            self._zip = zipfile.ZipFile(path)
            self.names = set(self._zip.namelist())

    def read(self, name: str):
        if name not in self.names:
            return None
        if self.folder:
            with open(os.path.join(self.path, *name.split("/")), "rb") as fh:
                return fh.read()
        return self._zip.read(name)


def _relations(pkg: Package, part: str):
    """`part` 의 내부 관계 — `[(Id, 종류, 대상)]` Id 차례. 뿌리는 `""`."""
    folder, leaf = posixpath.split(part)
    data = pkg.read(posixpath.join(folder, "_rels", leaf + ".rels"))
    out = []
    if not data:
        return out
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return out
    for node in root.findall(PR + "Relationship"):
        if (node.get("TargetMode") or "Internal") == "External":
            continue
        raw = node.get("Target") or ""
        where = raw if raw.startswith("/") else posixpath.join(folder, raw)
        out.append((node.get("Id") or "",
                    (node.get("Type") or "").rsplit("/", 1)[-1],
                    posixpath.normpath(where).lstrip("/")))
    out.sort()
    return out


def _part(pkg: Package, owner: str, kind: str, fallback: str) -> str:
    for _, got, target in _relations(pkg, owner):
        if got == kind and target in pkg.names:
            return target
    return fallback


def _numpr(node):
    """`w:numPr` → `(numId, ilvl)` 선언 그대로. 없으면 `None`."""
    if node is None:
        return None
    return (_val(node.find(W + "numId")), _val(node.find(W + "ilvl")))


def _styles(data):
    """`styleId → (자기 이름, basedOn, numPr)` 와 기본 문단 스타일."""
    table, default = {}, ""
    if not data:
        return table, default
    for node in ET.fromstring(data).findall(W + "style"):
        ident = node.get(W + "styleId") or ""
        if ident not in table:
            table[ident] = (_val(node.find(W + "name")) or "",
                            _val(node.find(W + "basedOn")) or "",
                            _numpr(node.find(W + "pPr/" + W + "numPr")))
        if (not default and node.get(W + "type") == "paragraph"
                and node.get(W + "default") in ("1", "true", "on")):
            default = ident
    return table, default


def _abstracts(data):
    """`numId → abstractNumId`."""
    out = {}
    if not data:
        return out
    for node in ET.fromstring(data).findall(W + "num"):
        out.setdefault(node.get(W + "numId") or "",
                       _val(node.find(W + "abstractNumId")) or "")
    return out


def _signal(para, styles, default, abstracts):
    """번호 근거 신호 `(출처, numId, abstractNumId, ilvl)` — 선언 그대로."""
    got = _numpr(para.find(W + "pPr/" + W + "numPr"))
    source = "직접" if got is not None else "없음"
    if got is None:
        ident = _val(para.find(W + "pPr/" + W + "pStyle")) or ""
        if not ident or ident not in styles:
            ident = default
        seen = []
        while ident in styles and ident not in seen:
            seen.append(ident)
            _, based, num = styles[ident]
            if num is not None:
                source, got = "스타일", num
                break
            ident = based
    num_id, ilvl = got if got is not None else (None, None)
    abstract = abstracts.get(num_id) if num_id is not None else None
    return (source, num_id or "-", abstract or "-", ilvl or "-")


def _toc_level(para, styles) -> str:
    ident = _val(para.find(W + "pPr/" + W + "pStyle")) or ""
    own = styles.get(ident, ("", "", None))[0]
    found = _TOC_NAME.fullmatch(own) or _TOC_ID.fullmatch(ident)
    return found.group(1) if found else "-"


def _boxes(para):
    """그 문단에 앵커된 글상자 — 문서 차례. `mc:Fallback` 과 안쪽 문단은 뺀다."""
    out = []

    def down(node):
        for kid in node:
            if kid.tag == MC + "Fallback" or kid.tag == W + "p":
                continue
            if kid.tag == W + "txbxContent":
                out.append(kid)
                continue
            down(kid)

    down(para)
    return out


def _blocks(owner):
    """컨테이너의 블록 열 — 글상자의 블록을 앵커 문단 바로 뒤에 끼운다."""
    out = []
    for kid in owner:
        if kid.tag == W + "p":
            out.append(kid)
            for box in _boxes(kid):
                out.extend(_blocks(box))
        elif kid.tag in (W + "tbl", W + "sdt"):
            out.append(kid)
    return out


def _unwrap(owner, tag):
    """`w:tr` · `w:tc` 열 — 그것을 싼 `w:sdt` 를 벗긴다."""
    out = []
    for kid in owner:
        if kid.tag == tag:
            out.append(kid)
        elif kid.tag == W + "sdt":
            content = kid.find(W + "sdtContent")
            if content is not None:
                out.extend(_unwrap(content, tag))
    return out


def block_paths(body):
    """`w:p` 원소 → 블록 경로. 경로 매김 규칙은 머리말이다."""
    out = {}

    def number(items, prefix):
        for index, node in enumerate(items):
            here = "%s[%d]" % (prefix, index)
            if node.tag == W + "p":
                out[node] = here
            elif node.tag == W + "tbl":
                for r, row in enumerate(_unwrap(node, W + "tr")):
                    for c, cell in enumerate(_unwrap(row, W + "tc")):
                        number(_blocks(cell), "%s.r%dc%d" % (here, r, c))
            else:
                content = node.find(W + "sdtContent")
                number(_blocks(content) if content is not None else [],
                       here + "sdt")

    number(_blocks(body), "body")
    return out


class _Field:
    """열린 필드 하나."""

    def __init__(self, para, in_toc: bool) -> None:
        self.instr = ""
        self.result = False
        self.kind = ""            # heading | figure | pageref | ""
        self.para = para          # 필드가 열린 문단 기록
        self.in_toc = in_toc      # 목차 결과 구역 안에서 열렸다
        self.record = None        # 목차 필드면 그 기록

    def settle(self, walk) -> None:
        """지시가 끝났다 — 종류를 정한다."""
        words = _WORDS.findall(self.instr)
        head = words[0].upper() if words else ""
        if head == "TOC":
            switches = [w.lower() for w in words if not w.startswith('"')]
            self.kind = ("figure" if "\\c" in switches or "\\a" in switches
                         else "heading")
            self.record = {"kind": self.kind, "index": len(walk.fields) + 1}
            walk.fields.append(self.record)
        elif head == "PAGEREF":
            self.kind = "pageref"
            if self.in_toc and self.para is not None and len(words) > 1:
                walk.add_ref(self.para, words[1].strip('"'))


class _Walk:
    """본문을 문서 차례로 걷는다 — 문단 · 필드 · 책갈피 · 목차 토막."""

    def __init__(self) -> None:
        self.stacks = [[]]        # 이야기(본문 · 글상자)마다 필드 더미
        self.paras = []           # 문단 기록 — 문서 차례
        self.open = []            # 열린 문단 기록 (글상자 문단은 겉 문단 안)
        self.pending = []         # 문단 밖 책갈피 — 다음 문단에 붙는다
        self.links = []           # 열린 `w:hyperlink` 의 anchor
        self.fields = []          # 목차 필드 기록 — 문서 차례
        self.unclosed = 0         # 이야기 끝까지 닫히지 않은 목차 필드

    # 문단 기록: el · text(보이는 글자) · toc(목차 토막) · field · refs · marks

    def add_ref(self, record, name: str) -> None:
        if name and name not in record["refs"]:
            record["refs"].append(name)

    def _toc(self):
        """지금 자리를 덮은 목차 결과 구역 — 가장 바깥 것. 없으면 `None`."""
        for field in self.stacks[-1]:
            if field.record is not None and field.result:
                return field.record
        return None

    def _visible(self) -> bool:
        return all(field.result for field in self.stacks[-1])

    def _in_pageref(self) -> bool:
        return any(field.kind == "pageref" and field.result
                   for field in self.stacks[-1])

    def _token(self, kind: str, text: str = "") -> None:
        if not self.open or not self._visible():
            return
        record = self.open[-1]
        record["text"].append("\t" if kind == "tab" else text)
        toc = self._toc()
        if toc is None:
            return
        if record["field"] is None and text.strip():
            record["field"] = toc
        record["toc"].append((kind, text, self._in_pageref()))
        if self.links and self.links[-1]:
            self.add_ref(record, self.links[-1])

    def _close_story(self) -> None:
        for field in self.stacks[-1]:
            if field.record is not None:
                self.unclosed += 1

    def visit(self, node) -> None:
        tag = node.tag
        if tag in _PROPS or tag in _GONE:
            return
        if tag == W + "txbxContent":
            self.stacks.append([])
            for kid in node:
                self.visit(kid)
            self._close_story()
            self.stacks.pop()
            return
        if tag == W + "p":
            record = {"el": node, "text": [], "toc": [], "field": None,
                      "refs": [], "marks": self.pending,
                      "box": len(self.stacks) > 1}
            self.pending = []
            self.paras.append(record)
            self.open.append(record)
            for kid in node:
                self.visit(kid)
            self.open.pop()
            return
        if tag == W + "bookmarkStart":
            name = node.get(W + "name") or ""
            (self.open[-1]["marks"] if self.open else self.pending).append(
                name)
            return
        if tag == W + "hyperlink":
            self.links.append(node.get(W + "anchor") or "")
            for kid in node:
                self.visit(kid)
            self.links.pop()
            return
        if tag == W + "fldSimple":
            field = _Field(self.open[-1] if self.open else None,
                           self._toc() is not None)
            field.instr = node.get(W + "instr") or ""
            field.settle(self)
            field.result = True
            self.stacks[-1].append(field)
            for kid in node:
                self.visit(kid)
            self.stacks[-1].pop()
            return
        if tag == W + "fldChar":
            self._fld_char(node.get(W + "fldCharType") or "")
            return
        if tag == W + "instrText":
            stack = self.stacks[-1]
            if stack and not stack[-1].result:
                stack[-1].instr += node.text or ""
            return
        if tag == W + "t":
            self._token("t", node.text or "")
            return
        if tag == W + "tab":
            self._token("tab")
            return
        if tag in (W + "br", W + "cr"):
            self._token("t", "\n")
            return
        for kid in node:
            self.visit(kid)

    def _fld_char(self, kind: str) -> None:
        stack = self.stacks[-1]
        if kind == "begin":
            stack.append(_Field(self.open[-1] if self.open else None,
                                self._toc() is not None))
        elif kind == "separate" and stack and not stack[-1].result:
            stack[-1].settle(self)
            stack[-1].result = True
        elif kind == "end" and stack:
            field = stack.pop()
            if not field.result:
                field.settle(self)       # 결과 없이 닫힌 필드


def _parts(record):
    """항목 기록 → `(Word 번호, 자리, 제목 글(norm), 쪽 갈래)`.

    탭으로 조각을 가르고 `PAGEREF` 결과가 든 조각을 쪽으로 뺀다. `PAGEREF`
    가 없는 항목은 마지막 탭 뒤 조각이 쪽 꼴(`_PAGE`)이면 그것을 쪽으로 뺀다 —
    필드 없이 글자로 적힌 쪽이다. 쪽 갈래는 `PAGEREF` · `글자` · `없음` 이다.
    """
    pieces = [[]]
    for kind, text, page in record["toc"]:
        if kind == "tab":
            pieces.append([])
        else:
            pieces[-1].append((text, page))
    kept = ["".join(t for t, _ in piece) for piece in pieces
            if not any(page for _, page in piece)]
    page = "PAGEREF" if len(kept) < len(pieces) else "없음"
    if page == "없음" and len(kept) > 1 and _PAGE.fullmatch(kept[-1].strip()):
        kept, page = kept[:-1], "글자"
    number, place, rest = split_number("\t".join(kept))
    return number, place, norm(rest), page


def word_side(path: str):
    """원문 하나의 Word 쪽 — 항목 · 문단 경로 · 필드 셈. 제품을 부르지 않는다."""
    pkg = Package(path)
    main = _part(pkg, "", "officeDocument", "word/document.xml")
    styles, default = _styles(pkg.read(
        _part(pkg, main, "styles", "word/styles.xml")))
    abstracts = _abstracts(pkg.read(
        _part(pkg, main, "numbering", "word/numbering.xml")))
    data = pkg.read(main)
    if data is None:
        raise ValueError("본문 파트가 없다")
    body = ET.fromstring(data).find(W + "body")
    if body is None:
        raise ValueError("w:body 가 없다")
    walk = _Walk()
    walk.visit(body)
    walk._close_story()
    paths = block_paths(body)

    marks = {}                    # 책갈피 이름 → 문단 기록 (첫 것)
    for record in walk.paras:
        for name in record["marks"]:
            marks.setdefault(name, record)
    # 제목 글로 이을 상대 — 항목이 아닌 글자 있는 문단, 문서 차례
    entry_ids = {id(r) for r in walk.paras if r["field"] is not None}
    pool = []
    for at, record in enumerate(walk.paras):
        if id(record) in entry_ids:
            continue
        text = "".join(record["text"])
        if not norm(text):
            continue
        _, _, rest = split_number(text)
        pool.append((at, norm(text), norm(rest), record))

    entries = []
    cursor = -1
    for record in walk.paras:
        field = record["field"]
        if field is None or field["kind"] != "heading":
            continue
        number, place, title, page = _parts(record)
        refs = record["refs"]
        target = None
        if refs:
            method = "책갈피"
            target = marks.get(refs[0])
        else:
            method = "제목 글"
            for at, whole, rest, other in pool:
                if at > cursor and title and title in (whole, rest):
                    target, cursor = other, at
                    break
        stale = "-"
        signal = ("-", "-", "-", "-")
        where = "-"
        empty = False
        if target is not None:
            text = "".join(target["text"])
            _, _, rest = split_number(text)
            empty = not norm(text)
            stale = "아니오" if title in (norm(text), norm(rest)) else "예"
            signal = _signal(target["el"], styles, default, abstracts)
            where = paths.get(target["el"], "경로 없음")
        entries.append({
            "field": field["index"], "level": _toc_level(record["el"], styles),
            "target": where, "method": method, "word": number,
            "place": place, "stale": stale, "signal": signal,
            "refs": len(refs), "page": page, "empty": empty})
    figure = [f for f in walk.fields if f["kind"] == "figure"]
    return {
        "entries": entries,
        "heading_fields": sum(1 for f in walk.fields
                              if f["kind"] == "heading"),
        "figure_fields": len(figure),
        "figure_entries": sum(1 for r in walk.paras
                              if r["field"] is not None
                              and r["field"]["kind"] == "figure"),
        "unclosed": walk.unclosed,
        "paths": [(paths[r["el"]], norm("".join(r["text"])), r["marks"])
                  for r in walk.paras if r["el"] in paths],
        "boxed": sum(1 for r in walk.paras
                     if r["el"] in paths and r["box"]),
    }


# ── 우리 쪽 — 사본의 제품 ────────────────────────────────────────────────

_KINDS = {"Heading": "제목", "Paragraph": "문단", "ListItem": "그 밖(목록 항목)",
          "BlockQuote": "그 밖(인용)", "MathBlock": "그 밖(수식)"}
_BULLETS = ("-", "*")


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    파일은 `blob <길이>\\0<바이트>` 의 SHA-1, 디렉터리는 항목
    `<모드> <이름>\\0<해시>` 를 이름 차례(디렉터리는 이름 뒤에 `/` 를 붙여
    견준다)로 이은 것의 SHA-1 이다. import 가 만드는 `__pycache__` 는 뺀다.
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
        entries.append((name, mode, name, hashlib.sha1(
            b"blob %d\0" % len(data) + data).digest()))
    entries.sort(key=lambda one: one[0].encode("utf-8"))
    body = b"".join(mode + b" " + name.encode("utf-8") + b"\0" + digest
                    for _, mode, name, digest in entries)
    return hashlib.sha1(b"tree %d\0" % len(body) + body).hexdigest()


def _loaded_product():
    """올라온 `word2md` 모듈 — `(이름, 파일)` 이름 차례."""
    return sorted((name, getattr(module, "__file__", None) or "")
                  for name, module in sys.modules.items()
                  if name == "word2md" or name.startswith("word2md."))


class _Ours:
    """우리 쪽 — `--src` 사본의 제품. 묶음 해시와 적재 자리를 스스로 본다."""

    def __init__(self, src: str, tree: str) -> None:
        self.src = os.path.realpath(src)
        self.tree = tree_hash(self.src)
        if len(tree) < 7 or not self.tree.startswith(tree.lower()):
            raise SystemExit("--src 의 묶음 해시 %s 가 --tree %s 와 다르다"
                             % (self.tree, tree))
        if _loaded_product():
            raise SystemExit("word2md 가 이미 올라와 있다")
        sys.path.insert(0, self.src)
        from word2md import ir2, lower                      # noqa: E402
        from word2md.__main__ import convert                # noqa: E402
        from word2md.dla import walk                        # noqa: E402
        self.ir2, self.walk, self.convert = ir2, walk, convert
        self.outside()
        self._caught = []
        real = lower.lower

        def spy(doc, result, pen):
            made = real(doc, result, pen)
            self._caught.append((doc, made))
            return made

        lower.lower = spy

    def outside(self):
        """사본 밖에서 올라온 `word2md` 모듈. 있으면 멈춘다."""
        bad = [name for name, where in _loaded_product()
               if where and not os.path.realpath(where).startswith(
                   self.src + os.sep)]
        if bad:
            raise SystemExit("word2md 가 사본 밖에서 왔다: %s" % bad)

    def run(self, path: str):
        """문서 하나를 `convert` 로 변환하고 `(IR₀, IR₂)` 를 낸다."""
        del self._caught[:]
        self.convert(path)
        return self._caught[-1]

    def _nodes(self, blocks):
        ir2 = self.ir2
        for block in blocks:
            yield block
            if isinstance(block, (ir2.BlockQuote, ir2.UnloweredGlue,
                                  ir2.ListItem)):
                yield from self._nodes(block.blocks)
            elif isinstance(block, ir2.List):
                yield from self._nodes(block.items)
            elif isinstance(block, ir2.UnloweredNest):
                yield from self._nodes((block.inner,))

    def _plain(self, inlines) -> str:
        ir2 = self.ir2
        out = []
        for one in inlines:
            if isinstance(one, (ir2.Text, ir2.Code, ir2.UnloweredInline)):
                out.append(one.text)
            elif isinstance(one, (ir2.Strong, ir2.Emph, ir2.Link)):
                out.append(self._plain(one.inlines))
        return "".join(out)

    def _head(self, node) -> str:
        """블록의 줄 머리 글자 — 목록 항목은 번호 표지를 앞에 둔다."""
        name = type(node).__name__
        if name in ("Heading", "Paragraph"):
            return self._plain(node.inlines)
        if name == "ListItem":
            first = self._head(node.blocks[0]) if node.blocks else ""
            if node.marker in _BULLETS:
                return first
            return node.marker + " " + first
        if name == "BlockQuote" and node.blocks:
            return self._head(node.blocks[0])
        return ""

    def blocks(self, made):
        """`src → (블록 종류, 우리 번호)` — 앞에서부터 처음 블록."""
        out = {}
        for node in self._nodes(made.blocks):
            kind = _KINDS.get(type(node).__name__)
            if kind is None or not node.src or node.src in out:
                continue
            words = self._head(node).split(None, 1)
            number = words[0] if words and NUMBER.fullmatch(words[0]) else ""
            out[node.src] = (kind, number)
        return out

    def check_paths(self, doc, mine):
        """Word 쪽 문단 경로를 제품 IR₀ 와 맞댄다 — 문단 경로 열 · 글자 · 책갈피."""
        theirs = [(site.path, norm(site.para.text),
                   [b.name for b in site.para.bookmarks
                    if b.kind == "start" and b.name])
                  for site in self.walk.paragraphs(doc)]
        same_order = [p for p, _, _ in mine] == [p for p, _, _ in theirs]
        text_of = {p: t for p, t, _ in theirs}
        texts = sum(1 for p, t, _ in mine if text_of.get(p) == t)
        a, b = {}, {}
        for path, _, names in mine:
            for name in names:
                a.setdefault(name, path)
        for path, _, names in theirs:
            for name in names:
                b.setdefault(name, path)
        both = [name for name in a if name in b]
        return {"mine": len(mine), "theirs": len(theirs),
                "order": same_order, "texts": texts,
                "marks": len(both),
                "mark_same": sum(1 for n in both if a[n] == b[n]),
                "mark_only_mine": sum(1 for n in a if n not in b),
                "mark_only_theirs": sum(1 for n in b if n not in a),
                "sdt": sum(1 for p, _, _ in mine if "sdt[" in p),
                "cell": sum(1 for p, _, _ in mine if ".r" in p),
                "text_mismatch": [p for p, t, _ in mine
                                  if text_of.get(p) != t]}


# ── 문서 하나 · 보고 ────────────────────────────────────────────────────


class _Failed(Exception):
    """문서 하나를 재지 못했다 — 어느 쪽인지 글자로 든다."""


def measure(path: str, ours: _Ours):
    """문서 하나 — `(항목 행 목록, 경로 확인, 필드 셈)`. 못 재면 `_Failed`."""
    try:
        word = word_side(path)
    except Exception as exc:                 # 측정 도구 — 세어 찍는다
        raise _Failed("Word 쪽 읽기 실패 %s" % type(exc).__name__)
    try:
        doc, made = ours.run(path)
    except Exception as exc:                 # 측정 도구 — 세어 찍는다
        raise _Failed("변환 실패 %s" % type(exc).__name__)
    found = ours.blocks(made)
    rows = []
    for index, entry in enumerate(word["entries"], 1):
        where = entry["target"]
        if where in ("-", "경로 없음"):
            kind, number = "-", ""
        else:
            kind, number = found.get(where, ("없음", ""))
        joined = where not in ("-", "경로 없음") and kind != "없음"
        rows.append(dict(entry, index=index, ours=number, kind=kind,
                         cls=classify(entry["word"], number, joined)))
    counts = {key: word[key] for key in ("heading_fields", "figure_fields",
                                         "figure_entries", "unclosed")}
    check = ours.check_paths(doc, word["paths"])
    check["box"] = word["boxed"]
    return rows, check, counts


_COLUMNS = ("경로", "필드", "항목", "수준", "대상 블록", "이은 방법", "Word 번호",
            "번호 자리", "쪽", "우리 번호", "우리 블록", "꼴", "낡음 의심", "출처",
            "numId", "abstractNumId", "ilvl")


def tsv_lines(shown: str, rows):
    for row in rows:
        yield "\t".join([shown, str(row["field"]), str(row["index"]),
                         row["level"], row["target"], row["method"],
                         row["word"] or "-", row["place"], row["page"],
                         row["ours"] or "-", row["kind"], row["cls"],
                         row["stale"]] + list(row["signal"]))


def _relation(rows, at: int) -> str:
    """앞자리 소실 묶음의 실마리 — 같은 필드의 윗 항목과 견준 `numId`."""
    row = rows[at]
    if row["signal"][0] == "없음":
        return "자기 numPr 없음"
    if not row["level"].isdigit():
        return "수준 모름"
    for other in reversed(rows[:at]):
        if other["field"] != row["field"]:
            break
        if other["level"].isdigit() and int(other["level"]) < int(
                row["level"]):
            if other["signal"][0] in ("없음", "-"):
                return "윗 항목 numPr 없음"
            if other["signal"][1] == row["signal"][1]:
                return "윗 항목과 같은 numId"
            if other["signal"][2] == row["signal"][2]:
                return "윗 항목과 numId 다름 · abstractNumId 같음"
            return "윗 항목과 abstractNumId 다름"
    return "윗 항목 없음"


def _example(row) -> str:
    source, num_id, abstract, ilvl = row["signal"]
    return ("항목 %d · 수준 %s · %s → %s · %s · %s numId %s abs %s ilvl %s"
            " · 낡음 의심 %s" % (row["index"], row["level"],
                               row["word"] or "(없음)", row["ours"] or "(없음)",
                               row["cls"], source, num_id, abstract, ilvl,
                               row["stale"]))


def report(tree: str, given: int, docs, failures):
    """요약과 목록. `docs` 는 `[(보이는 경로, 행, 경로 확인, 필드 셈)]` 이다."""
    out = []
    put = out.append
    rows_all = [(shown, row) for shown, rows, _, _ in docs for row in rows]
    put("Q-141 · 목차 캐시 번호(Word) ↔ 우리 제목 번호 — "
        "05_external/tools/q141_tocnum.py")
    put("제품 03_src 묶음 해시 %s" % tree)
    put("경로 %d · 잰 문서 %d · Word 쪽 읽기 실패 %d · 변환 실패 %d" % (
        given, len(docs),
        sum(1 for _, why in failures if why.startswith("Word")),
        sum(1 for _, why in failures if why.startswith("변환"))))
    for shown, why in failures:
        put("  실패 %s — %s" % (shown, why))
    put("")

    put("## 1. 목차 필드와 항목")
    field_docs = [d for d in docs if d[3]["heading_fields"]]
    entry_docs = [d for d in docs if d[1]]
    figure_docs = [d for d in docs if d[3]["figure_fields"]]
    put("제목 목차 필드 %d (문서 %d) · 항목 있는 문서 %d · 항목 %d"
        % (sum(d[3]["heading_fields"] for d in docs), len(field_docs),
           len(entry_docs), len(rows_all)))
    put("그림 · 표 목록(\\c · \\a)으로 뺀 필드 %d (문서 %d) · 그 결과 문단 %d"
        % (sum(d[3]["figure_fields"] for d in docs), len(figure_docs),
           sum(d[3]["figure_entries"] for d in docs)))
    put("이야기 끝까지 닫히지 않은 목차 필드 %d"
        % sum(d[3]["unclosed"] for d in docs))
    for title, key, order in (
            ("이은 방법", "method", ("책갈피", "제목 글")),
            ("Word 번호 자리", "place", ("탭", "공백", "-")),
            ("쪽 갈래", "page", ("PAGEREF", "글자", "없음")),
            ("목차 수준", "level", tuple("123456789") + ("-",))):
        counts = collections.Counter(row[key] for _, row in rows_all)
        put("%s: %s" % (title, " · ".join(
            "%s %d" % (name, counts[name]) for name in order
            if counts[name] or name in order[:2])))
    put("대상 책갈피 이름이 둘 이상인 항목 %d (첫째로 이었다)"
        % sum(1 for _, row in rows_all if row["refs"] > 1))
    put("")

    put("## 2. 꼴별 항목 수 · 문서 수 (낡음 의심 아님 / 의심 / 합)")
    put("낡음 의심 `-` 는 대상 문단을 찾지 못한 항목(못 이음)이고 '아님' 칸에 센다")
    put("%-12s %8s %8s %8s %8s %8s %8s" % ("꼴", "항목 아님", "항목 의심",
                                         "항목 합", "문서 아님", "문서 의심",
                                         "문서 합"))
    for name in CLASSES:
        picked = [(s, r) for s, r in rows_all if r["cls"] == name]
        no = [(s, r) for s, r in picked if r["stale"] != "예"]
        yes = [(s, r) for s, r in picked if r["stale"] == "예"]
        put("%-12s %8d %8d %8d %8d %8d %8d" % (
            name, len(no), len(yes), len(picked),
            len({s for s, _ in no}), len({s for s, _ in yes}),
            len({s for s, _ in picked})))
    put("%-12s %8d %8d %8d %8d %8d %8d" % (
        "합", sum(1 for _, r in rows_all if r["stale"] != "예"),
        sum(1 for _, r in rows_all if r["stale"] == "예"), len(rows_all),
        len({s for s, r in rows_all if r["stale"] != "예"}),
        len({s for s, r in rows_all if r["stale"] == "예"}),
        len({s for s, _ in rows_all})))
    same = [r for _, r in rows_all if r["cls"] == "같음"]
    put("같음의 속: 번호 있음 %d · 둘 다 번호 없음 %d"
        % (sum(1 for r in same if r["word"]),
           sum(1 for r in same if not r["word"])))
    on = [(s, r) for s, r in rows_all if r["cls"] == "같음" and r["word"]
          and r["signal"][0] in ("직접", "스타일")
          and r["signal"][1] not in ("-", "0")]
    put("  번호 있음 가운데 대상 문단의 numPr 이 번호를 켠 것(출처 직접 · 스타일"
        " · numId 가 `0` · `-` 아님) %d (문서 %d) — 나머지는 번호가 글자로 적혀"
        " 양쪽이 같은 글자를 읽는다" % (len(on), len({s for s, _ in on})))
    for shown in sorted({s for s, _ in on}):
        put("    %s %d" % (shown, sum(1 for s, _ in on if s == shown)))
    lead = [r for _, r in rows_all if r["cls"] == "앞자리 소실"]
    put("앞자리 소실 가운데 앞쪽 진부분이기도 한 것 %d" % sum(
        1 for r in lead
        if segments(r["word"])[:len(segments(r["ours"]))]
        == segments(r["ours"])))
    miss = [r for _, r in rows_all if r["cls"] == "못 이음"]
    put("못 이음의 속: 책갈피가 원문에 없음 %d · 제목 글이 맞는 문단 없음 %d"
        " · 대상 문단에 블록 경로 없음 %d · 그 경로의 IR₂ 블록 없음 %d" % (
            sum(1 for r in miss
                if r["method"] == "책갈피" and r["target"] == "-"),
            sum(1 for r in miss
                if r["method"] == "제목 글" and r["target"] == "-"),
            sum(1 for r in miss if r["target"] == "경로 없음"),
            sum(1 for r in miss if r["kind"] == "없음")))
    none = [r for r in miss if r["kind"] == "없음"]
    put("  IR₂ 블록 없음의 속: 표 칸 안 문단 %d · 글자 없는 문단 %d · 그 밖 %d" % (
        sum(1 for r in none if ".r" in r["target"]),
        sum(1 for r in none if ".r" not in r["target"] and r["empty"]),
        sum(1 for r in none if ".r" not in r["target"] and not r["empty"])))
    kinds = collections.Counter(r["kind"] for _, r in rows_all)
    put("우리 블록 종류: %s" % " · ".join(
        "%s %d" % (name, kinds[name]) for name in sorted(kinds)))
    put("꼴 × 번호 근거 출처 (항목 수 · `-` 는 대상 문단을 찾지 못함):")
    sources = ("직접", "스타일", "없음", "-")
    for name in CLASSES:
        got = collections.Counter(r["signal"][0] for _, r in rows_all
                                  if r["cls"] == name)
        if sum(got.values()):
            put("  %-10s %s" % (name, " · ".join(
                "%s %d" % (one, got[one]) for one in sources)))
    put("")

    put("## 3. 앞자리 소실 — 번호 근거 신호로 묶음 (출처 · ilvl 선언 · 윗 항목과의 numId)")
    groups = collections.OrderedDict()
    for shown, rows, _, _ in docs:
        for at, row in enumerate(rows):
            if row["cls"] != "앞자리 소실":
                continue
            key = (row["signal"][0],
                   "ilvl 선언 없음" if row["signal"][3] == "-"
                   else "ilvl 선언",
                   _relation(rows, at))
            groups.setdefault(key, []).append((shown, row))
    if not groups:
        put("(없음)")
    for key in sorted(groups):
        got = groups[key]
        put("%s · %s · %s — 항목 %d · 문서 %d · 낡음 의심 %d" % (
            key + (len(got), len({s for s, _ in got}),
                   sum(1 for _, r in got if r["stale"] == "예"))))
    put("")

    put("## 4. 어긋나는 문서 — 같음 아닌 항목이 있는 문서 전부 (경로 차례)")
    for shown, rows, _, _ in docs:
        bad = [r for r in rows if r["cls"] != "같음"]
        if not bad:
            continue
        counts = collections.Counter(r["cls"] for r in rows)
        stale = sum(1 for r in rows if r["stale"] == "예")
        put(shown)
        put("  항목 %d · %s · 낡음 의심 %d" % (len(rows), " · ".join(
            "%s %d" % (name, counts[name]) for name in CLASSES
            if counts[name]), stale))
        chosen = []
        for name in CLASSES[1:]:
            for r in bad:
                if r["cls"] == name and len(chosen) < 3:
                    chosen.append(r)
                    break
        for r in bad:
            if len(chosen) >= 3:
                break
            if r not in chosen:
                chosen.append(r)
        for r in sorted(chosen, key=lambda one: one["index"]):
            put("  예 " + _example(r))
    put("")

    put("## 5. 경로 매김 확인 — 원문 셈 ↔ 제품 IR₀ (`walk.paragraphs`)")
    checks = [c for _, _, c, _ in docs]
    put("문서 %d · 문단 경로 열이 같은 문서 %d · 다른 문서 %d" % (
        len(checks), sum(1 for c in checks if c["order"]),
        sum(1 for c in checks if not c["order"])))
    put("문단 %d (원문) / %d (제품) · 글자 같은 문단 %d" % (
        sum(c["mine"] for c in checks), sum(c["theirs"] for c in checks),
        sum(c["texts"] for c in checks)))
    put("양쪽에 있는 책갈피 %d · 같은 경로 %d · 다른 경로 %d · 원문에만 %d"
        " · 제품에만 %d" % (
            sum(c["marks"] for c in checks),
            sum(c["mark_same"] for c in checks),
            sum(c["marks"] - c["mark_same"] for c in checks),
            sum(c["mark_only_mine"] for c in checks),
            sum(c["mark_only_theirs"] for c in checks)))
    put("w:sdt 안 문단이 있는 문서 %d · 글상자에서 끼운 문단이 있는 문서 %d"
        " · 표 칸 문단이 있는 문서 %d" % (
            sum(1 for c in checks if c["sdt"]),
            sum(1 for c in checks if c["box"]),
            sum(1 for c in checks if c["cell"])))
    for shown, rows, c, _ in docs:
        if c["sdt"]:
            put("  w:sdt 안 문단 %d · 경로 열 %s · 항목 %d — %s" % (
                c["sdt"], "같음" if c["order"] else "다름", len(rows), shown))
    for shown, _, c, _ in docs:
        if not c["order"] or c["marks"] != c["mark_same"]:
            put("  갈림 %s — 원문 %d · 제품 %d · 책갈피 다른 경로 %d" % (
                shown, c["mine"], c["theirs"], c["marks"] - c["mark_same"]))
        elif c["text_mismatch"]:
            put("  글자만 다름 %s — 문단 %d (%s)" % (
                shown, len(c["text_mismatch"]),
                " ".join(c["text_mismatch"][:5])))
    return "\n".join(out) + "\n"


# ── 증인 — 메모리에서 만든 합성 문서 하나 (저장소에 두지 않는다) ─────────

_NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
       'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
       'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/'
       'wordprocessingDrawing" '
       'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
       'xmlns:wps="http://schemas.microsoft.com/office/word/2010/'
       'wordprocessingShape" xmlns:v="urn:schemas-microsoft-com:vml"')
_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"


def _r(body: str) -> str:
    return "<w:r>%s</w:r>" % body


def _t(text: str) -> str:
    return _r('<w:t xml:space="preserve">%s</w:t>' % text)


def _fld(kind: str) -> str:
    return _r('<w:fldChar w:fldCharType="%s"/>' % kind)


def _instr(text: str) -> str:
    return _r('<w:instrText xml:space="preserve">%s</w:instrText>' % text)


def _p(style: str, body: str) -> str:
    head = ('<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style) if style else ""
    return "<w:p>%s%s</w:p>" % (head, body)


def _entry(anchor: str, number: str, title: str, page: str,
           link: bool = True) -> str:
    """목차 줄 — 번호 · 탭 · 제목, 쪽이 있으면 탭 · `PAGEREF`.

    `link` 면 줄을 하이퍼링크로 싼다(`\\h` 꼴). 쪽이 빈 값이면 `PAGEREF` 가
    없다 — 하이퍼링크 앵커만 남는다.
    """
    body = _t(number) + _r("<w:tab/>") + _t(title)
    if page:
        body += (_r("<w:tab/>") + _fld("begin")
                 + _instr(" PAGEREF %s \\h " % anchor) + _fld("separate")
                 + _t(page) + _fld("end"))
    if link:
        body = '<w:hyperlink w:anchor="%s">%s</w:hyperlink>' % (anchor, body)
    return body


def _heading_style(ident: str, name: str, ilvl: int, size: int) -> str:
    return ('<w:style w:type="paragraph" w:styleId="%s"><w:name w:val="%s"/>'
            '<w:basedOn w:val="Normal"/><w:pPr><w:numPr><w:ilvl w:val="%d"/>'
            '<w:numId w:val="1"/></w:numPr><w:outlineLvl w:val="%d"/></w:pPr>'
            '<w:rPr><w:b/><w:sz w:val="%d"/></w:rPr></w:style>'
            % (ident, name, ilvl, ilvl, size))


def witness_docx() -> bytes:
    """증인 문서.

        body[0]   w:sdt — 목차 필드 (항목 셋 · 끝 문단)
        body[1]   그림 목록 필드 (`\\c`) — 항목 하나, 빼고 센다
        body[2]   글상자 앵커 문단 — 상자 문단 둘이 body[3] · body[4]
                  (같은 상자의 `mc:Fallback` 사본은 세지 않는다)
        body[5]   표 1×1
        body[6]   제목 1
        body[7]   제목 3 — 책갈피 `_Toc100` (문단 안) · 목차 캐시 `6.1.1`
        body[8]   제목 1 — 책갈피 없는 목차 줄 `7 Annex` 이 제목 글로 잇는다
        body[9]   제목 2 — 책갈피 `_Toc300` 이 문단 밖(본문 자리)에서 연다.
                  목차 줄은 하이퍼링크 없이 `PAGEREF` 만 가리킨다
        body[10]  제목 2 — 책갈피 `_Toc400`. 목차 줄은 `PAGEREF` 없이
                  하이퍼링크 앵커만 가리킨다
    """
    box = _p("", _t("Box one")) + _p("", _t("Box two"))
    toc = (_p("", _t("Contents"))
           + _p("TOC3", _fld("begin") + _instr(' TOC \\o "1-3" \\h \\z \\u ')
                + _fld("separate") + _entry("_Toc100", "6.1.1", "Scope", "3"))
           + _p("TOC1", _t("7 Annex") + _r("<w:tab/>") + _t("9"))
           + _p("TOC2", _entry("_Toc300", "7.1", "Terms", "9", link=False))
           + _p("TOC2", _entry("_Toc400", "7.2", "Notes", ""))
           + _p("", _fld("end")))
    body = "".join((
        '<w:sdt><w:sdtPr><w:docPartObj><w:docPartGallery w:val="Table of '
        'Contents"/></w:docPartObj></w:sdtPr><w:sdtContent>' + toc
        + "</w:sdtContent></w:sdt>",
        _p("", _fld("begin") + _instr(' TOC \\h \\z \\c "Figure" ')
           + _fld("separate") + _entry("_Toc200", "Figure 1", "Pump", "4")
           + _fld("end")),
        _p("", _t("Box anchor") + _r(
            '<mc:AlternateContent><mc:Choice Requires="wps"><w:drawing>'
            '<wp:anchor><wp:extent cx="914400" cy="914400"/>'
            '<wp:docPr id="1" name="Box"/><a:graphic><a:graphicData>'
            '<wps:wsp><wps:txbx><w:txbxContent>' + box
            + '</w:txbxContent></wps:txbx></wps:wsp></a:graphicData>'
            '</a:graphic></wp:anchor></w:drawing></mc:Choice><mc:Fallback>'
            '<w:pict><v:shape><v:textbox><w:txbxContent>' + box
            + '</w:txbxContent></v:textbox></v:shape></w:pict></mc:Fallback>'
            '</mc:AlternateContent>')),
        '<w:tbl><w:tblPr/><w:tblGrid><w:gridCol w:w="4000"/></w:tblGrid>'
        '<w:tr><w:tc><w:tcPr/>' + _p("", _t("Cell text")) + "</w:tc></w:tr>"
        "</w:tbl>",
        _p("Heading1", _t("Intro")),
        _p("Heading3", '<w:bookmarkStart w:id="1" w:name="_Toc100"/>'
           + _t("Scope") + '<w:bookmarkEnd w:id="1"/>'),
        _p("Heading1", _t("Annex")),
        '<w:bookmarkStart w:id="3" w:name="_Toc300"/>',
        _p("Heading2", _t("Terms")),
        '<w:bookmarkEnd w:id="3"/>',
        _p("Heading2", '<w:bookmarkStart w:id="4" w:name="_Toc400"/>'
           + _t("Notes") + '<w:bookmarkEnd w:id="4"/>'),
        "<w:sectPr/>"))
    styles = ('<w:styles %s><w:style w:type="paragraph" w:default="1" '
              'w:styleId="Normal"><w:name w:val="Normal"/></w:style>' % _NS
              + _heading_style("Heading1", "heading 1", 0, 32)
              + _heading_style("Heading2", "heading 2", 1, 28)
              + _heading_style("Heading3", "heading 3", 2, 26)
              + '<w:style w:type="paragraph" w:styleId="TOC1"><w:name '
              'w:val="toc 1"/><w:basedOn w:val="Normal"/></w:style>'
              '<w:style w:type="paragraph" w:styleId="TOC3"><w:name '
              'w:val="toc 3"/><w:basedOn w:val="Normal"/></w:style>'
              "</w:styles>")
    levels = "".join(
        '<w:lvl w:ilvl="%d"><w:start w:val="1"/><w:numFmt w:val="decimal"/>'
        '<w:lvlText w:val="%s"/></w:lvl>' % (i, text)
        for i, text in enumerate(("%1.", "%1.%2", "%1.%2.%3")))
    numbering = ('<w:numbering %s><w:abstractNum w:abstractNumId="0">%s'
                 '</w:abstractNum><w:num w:numId="1"><w:abstractNumId '
                 'w:val="0"/></w:num></w:numbering>' % (_NS, levels))
    files = (
        ("[Content_Types].xml",
         '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
         'content-types"><Default Extension="rels" ContentType="application/'
         'vnd.openxmlformats-package.relationships+xml"/><Default '
         'Extension="xml" ContentType="application/xml"/><Override '
         'PartName="/word/document.xml" ContentType="application/'
         'vnd.openxmlformats-officedocument.wordprocessingml.document.main+'
         'xml"/></Types>'),
        ("_rels/.rels",
         '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
         '2006/relationships"><Relationship Id="rId1" Type="%sofficeDocument"'
         ' Target="word/document.xml"/></Relationships>' % _REL),
        ("word/_rels/document.xml.rels",
         '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
         '2006/relationships"><Relationship Id="rId1" Type="%sstyles" '
         'Target="styles.xml"/><Relationship Id="rId2" Type="%snumbering" '
         'Target="numbering.xml"/></Relationships>' % (_REL, _REL)),
        ("word/document.xml",
         "<w:document %s><w:body>%s</w:body></w:document>" % (_NS, body)),
        ("word/styles.xml", styles),
        ("word/numbering.xml", numbering))
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, text in files:
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            archive.writestr(info, text.encode("utf-8"))
    return buffer.getvalue()


# 기댓값 — 위 짜임에서 손으로 끌어낸 글자다. 제품 · 이 도구의 함수에서 끌어오지 않는다
WITNESS_ROWS = (
    (1, "3", "body[7]", "책갈피", "6.1.1", "탭", "PAGEREF", "아니오",
     ("스타일", "1", "0", "2")),
    (1, "1", "body[8]", "제목 글", "7", "공백", "글자", "아니오",
     ("스타일", "1", "0", "0")),
    (1, "2", "body[9]", "책갈피", "7.1", "탭", "PAGEREF", "아니오",
     ("스타일", "1", "0", "1")),
    (1, "2", "body[10]", "책갈피", "7.2", "탭", "없음", "아니오",
     ("스타일", "1", "0", "1")),
)
WITNESS_COUNTS = {"heading_fields": 1, "figure_fields": 1,
                  "figure_entries": 1, "unclosed": 0}


def witness(ours: _Ours) -> int:
    """증인을 돌린다. 어긋나면 1."""
    data = witness_docx()
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "q141_witness.docx")
        with open(path, "wb") as handle:
            handle.write(data)
        rows, check, counts = measure(path, ours)
    got = tuple((r["field"], r["level"], r["target"], r["method"], r["word"],
                 r["place"], r["page"], r["stale"], r["signal"])
                for r in rows)
    problems = []
    if got != WITNESS_ROWS:
        problems.append("항목이 기댓값과 다르다")
    if counts != WITNESS_COUNTS:
        problems.append("필드 셈이 기댓값과 다르다: %r" % (counts,))
    if any(r["kind"] in ("-", "없음") for r in rows):
        problems.append("우리 쪽 IR₂ 블록을 잇지 못한 항목이 있다")
    if not check["order"] or check["marks"] != 3 or check["mark_same"] != 3:
        problems.append("경로 매김이 제품 IR₀ 와 갈린다: %r" % (
            {k: v for k, v in sorted(check.items()) if k != "text_mismatch"},))
    print("증인 — 제품 03_src 묶음 해시 %s" % ours.tree)
    print("\t".join(_COLUMNS))
    for line in tsv_lines("(증인)", rows):
        print(line)
    print("경로 매김: 원문 %d · 제품 %d · 경로 열 같음 %s · 책갈피 %d 가운데 같은 "
          "경로 %d" % (check["mine"], check["theirs"], check["order"],
                     check["marks"], check["mark_same"]))
    for problem in problems:
        print("어긋남: " + problem)
    print("증인 %s" % ("통과" if not problems else "실패"))
    return 0 if not problems else 1


# ── 명령줄 ──────────────────────────────────────────────────────────────


def _word_only(order) -> int:
    """Word 쪽만 돈다 — 제품을 import 하지 않음을 끝 줄이 보인다."""
    for given in order:
        shown = unicodedata.normalize("NFC", given)
        try:
            got = word_side(_open_path(given))
        except Exception as exc:             # 측정 도구 — 세어 찍는다
            print("%s\tWord 쪽 읽기 실패 %s" % (shown, type(exc).__name__))
            continue
        for index, e in enumerate(got["entries"], 1):
            print("\t".join([shown, str(e["field"]), str(index), e["level"],
                             e["target"], e["method"], e["word"] or "-",
                             e["place"], e["page"], e["stale"]]
                            + list(e["signal"])))
    print("올라온 word2md 모듈 %d" % len(_loaded_product()))
    return 0


def _open_path(given: str) -> str:
    return given if os.path.isabs(given) else os.path.join(ROOT, given)


def main(argv=None) -> int:
    import argparse
    parser = argparse.ArgumentParser(
        description="목차 캐시 번호(Word)와 우리 제목 번호를 견준다 (Q-141)")
    parser.add_argument("docs", nargs="*", help="문서 경로")
    parser.add_argument("--paths", help="경로 목록 파일 (한 줄에 하나)")
    parser.add_argument("--src", help="git archive 사본의 03_src")
    parser.add_argument("--tree", help="그 묶음 해시 (git rev-parse <커밋>:03_src)")
    parser.add_argument("--tsv", help="항목 전부를 쓸 파일")
    parser.add_argument("--report", help="요약과 목록을 쓸 파일")
    parser.add_argument("--witness", action="store_true", help="증인만 돈다")
    parser.add_argument("--word-only", action="store_true",
                        help="Word 쪽만 돈다 (제품을 import 하지 않는다)")
    args = parser.parse_args(argv)
    given = list(args.docs)
    if args.paths:
        with open(args.paths, encoding="utf-8") as handle:
            given += [line.rstrip("\n") for line in handle if line.strip()]
    order = sorted(given, key=lambda one: unicodedata.normalize("NFC", one))
    if args.word_only:
        return _word_only(order)
    if not args.src or not args.tree:
        parser.error("--src 와 --tree 가 필요하다")
    ours = _Ours(args.src, args.tree)
    if args.witness:
        return witness(ours)
    docs, failures = [], []
    for one in order:
        shown = unicodedata.normalize("NFC", one)
        try:
            rows, check, counts = measure(_open_path(one), ours)
        except _Failed as why:
            failures.append((shown, str(why)))
            continue
        docs.append((shown, rows, check, counts))
    ours.outside()
    text = report(ours.tree, len(given), docs, failures)
    table = "\t".join(_COLUMNS) + "\n" + "".join(
        line + "\n" for shown, rows, _, _ in docs
        for line in tsv_lines(shown, rows))
    for target, body in ((args.report, text), (args.tsv, table)):
        if target:
            with open(target, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(body)
    if not args.report:
        sys.stdout.write(text)
    if not args.tsv:
        sys.stdout.write(table)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
