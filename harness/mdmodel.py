"""마크다운 -> 블록 모델.

변환기 출력을 비교 가능한 형태로 만드는 것이 목적이므로 CommonMark 전체를
구현하지 않는다. 변환기가 실제로 뱉는 부분집합(ATX 헤딩, 파이프 표, 목록,
인용, 펜스 코드, 이미지, frontmatter)만 다룬다.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

IMG_RE = re.compile(r"!\[(?P<alt>[^\]]*)\]\((?P<src>[^)\s]*)(?:\s+\"[^\"]*\")?\)")
# pandoc 등은 크기 정보를 살리려고 이미지를 raw HTML로 뱉는다. 이것도 이미지다.
HTML_IMG_RE = re.compile(r"<img\b[^>]*?>", re.I)
_ATTR_RE = re.compile(r"(\w+)\s*=\s*\"([^\"]*)\"")


def _html_img(tag: str) -> Tuple[str, str]:
    attrs = dict(_ATTR_RE.findall(tag))
    return (attrs.get("alt", ""), attrs.get("src", ""))


def find_images(text: str) -> List[Tuple[str, str]]:
    """마크다운 이미지 + raw HTML 이미지를 등장 순서대로."""
    hits = [(m.start(), m.group("alt"), m.group("src")) for m in IMG_RE.finditer(text)]
    hits += [(m.start(),) + _html_img(m.group(0)) for m in HTML_IMG_RE.finditer(text)]
    return [(a, s_) for _, a, s_ in sorted(hits, key=lambda t: t[0])]
LINK_RE = re.compile(r"(?<!!)\[(?P<text>[^\]]*)\]\((?P<url>[^)\s]*)(?:\s+\"[^\"]*\")?\)")
CODE_RE = re.compile(r"`([^`]+)`")
ATX_RE = re.compile(r"^(?P<hashes>#{1,6})\s+(?P<text>.*?)\s*#*\s*$")
UL_RE = re.compile(r"^(?P<indent>\s*)(?P<bullet>[-*+])\s+(?P<text>.*)$")
OL_RE = re.compile(r"^(?P<indent>\s*)(?P<num>\d+)[.)]\s+(?P<text>.*)$")
FENCE_RE = re.compile(r"^\s*(?P<fence>```+|~~~+)\s*(?P<lang>\S*)\s*$")
DELIM_RE = re.compile(r"^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$")


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


_ESCAPED_RE = re.compile(r"\\([\\`*_{}\[\]()#+\-.!|~])")
_EMPH_RULES = (
    re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", re.S),
    re.compile(r"(?<![\w_])__(?=\S)(.+?)(?<=\S)__(?![\w_])", re.S),
    re.compile(r"~~(?=\S)(.+?)(?<=\S)~~", re.S),
    re.compile(r"(?<![\w*])\*(?=\S)([^*]+?)(?<=\S)\*(?![\w*])", re.S),
    re.compile(r"(?<![\w_])_(?=\S)([^_]+?)(?<=\S)_(?![\w_])", re.S),
)


def strip_emphasis(s: str) -> str:
    """비교 목적의 정규화. 강조/코드 마커와 링크 문법을 걷어낸다.

    ``SE100_FW_MAIN`` 이나 ``V_DD`` 처럼 식별자 안에 든 ``_`` 는 강조가 아니므로
    남긴다. GFM 이스케이프(``SE100\_FW\_MAIN``)는 먼저 센티널로 치환해 두고
    강조 제거가 끝난 뒤 되돌린다 — 그래야 이스케이프를 푼 결과가 다시 강조로
    오인되지 않는다.
    """
    s = IMG_RE.sub(lambda m: m.group("alt"), s)
    s = HTML_IMG_RE.sub(lambda m: _html_img(m.group(0))[0], s)
    s = LINK_RE.sub(lambda m: m.group("text"), s)
    s = CODE_RE.sub(r"\1", s)
    s = _ESCAPED_RE.sub(lambda m: "\x00%d\x00" % ord(m.group(1)), s)
    for rx in _EMPH_RULES:
        prev = None
        while prev != s:
            prev, s = s, rx.sub(r"\1", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: chr(int(m.group(1))), s)


def norm_text(s: str, *, keep_emphasis: bool = False) -> str:
    """텍스트 유사도 비교용 정규화: NFC + 공백 축약 (+ 강조 제거)."""
    s = nfc(s)
    if not keep_emphasis:
        s = strip_emphasis(s)
    return re.sub(r"\s+", " ", s).strip()


@dataclass
class Block:
    kind: str  # heading | para | list | table | image | quote | code
    text: str = ""
    level: int = 0
    ordered: bool = False
    items: List[str] = field(default_factory=list)
    rows: List[List[str]] = field(default_factory=list)
    aligns: List[str] = field(default_factory=list)
    header_blank: bool = False
    alt: str = ""
    src: str = ""
    lang: str = ""
    inline_images: List[Tuple[str, str]] = field(default_factory=list)
    line: int = 0

    @property
    def shape(self) -> Tuple[int, int]:
        return (len(self.rows), max((len(r) for r in self.rows), default=0))

    def signature(self) -> Tuple:
        """블록 정렬(alignment)용 키. 같은 블록이면 같은 키가 나와야 한다."""
        if self.kind == "heading":
            return ("heading", self.level, norm_text(self.text))
        if self.kind == "table":
            return ("table", self.shape)
        if self.kind == "image":
            return ("image", norm_text(self.alt))
        if self.kind == "list":
            return ("list", self.ordered, len(self.items))
        return (self.kind, norm_text(self.text))

    def plain(self) -> str:
        """블록의 텍스트 내용(유사도 비교 대상)."""
        if self.kind == "table":
            return " | ".join(norm_text(c) for row in self.rows for c in row)
        if self.kind == "list":
            return " / ".join(norm_text(i) for i in self.items)
        if self.kind == "image":
            return norm_text(self.alt)
        return norm_text(self.text)

    def describe(self) -> str:
        if self.kind == "heading":
            return "h%d: %s" % (self.level, norm_text(self.text)[:60])
        if self.kind == "table":
            return "table %dx%d [%s]" % (self.shape[0], self.shape[1], ",".join(self.aligns))
        if self.kind == "image":
            return "image alt=%r src=%r" % (norm_text(self.alt)[:40], self.src)
        if self.kind == "list":
            return "%s list (%d items)" % ("ordered" if self.ordered else "bullet", len(self.items))
        return "%s: %s" % (self.kind, norm_text(self.text)[:60])


@dataclass
class Doc:
    blocks: List[Block] = field(default_factory=list)
    frontmatter: Dict[str, str] = field(default_factory=dict)
    raw: str = ""
    has_frontmatter: bool = False

    def of(self, *kinds: str) -> List[Block]:
        return [b for b in self.blocks if b.kind in kinds]

    @property
    def headings(self) -> List[Block]:
        return self.of("heading")

    @property
    def tables(self) -> List[Block]:
        return self.of("table")

    @property
    def images(self) -> List[Block]:
        return self.of("image")

    @property
    def lists(self) -> List[Block]:
        return self.of("list")

    def all_images(self) -> List[Tuple[str, str]]:
        """블록 이미지 + 문단 내 인라인 이미지를 문서 순서대로."""
        out: List[Tuple[str, str]] = []
        for b in self.blocks:
            if b.kind == "image":
                out.append((b.alt, b.src))
            out.extend(b.inline_images)
        return out

    def find(self, pattern: str, *kinds: str) -> Optional[Block]:
        rx = re.compile(pattern)
        for b in self.blocks:
            if kinds and b.kind not in kinds:
                continue
            if rx.search(b.plain()) or rx.search(b.text):
                return b
        return None

    def find_all(self, pattern: str, *kinds: str) -> List[Block]:
        rx = re.compile(pattern)
        return [
            b
            for b in self.blocks
            if (not kinds or b.kind in kinds) and (rx.search(b.plain()) or rx.search(b.text))
        ]

    def index_of(self, block: Optional[Block]) -> int:
        if block is None:
            return -1
        for i, b in enumerate(self.blocks):
            if b is block:
                return i
        return -1

    def between(self, start: int, end: int) -> List[Block]:
        return self.blocks[max(start, 0):max(end, 0)]

    def text(self) -> str:
        return "\n".join(b.plain() for b in self.blocks)


REFDEF_RE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*<?(\S+?)>?(?:\s+[\"'(].*?[\"')])?\s*$", re.M)
SETEXT_H1 = re.compile(r"^\s{0,3}=+\s*$")
SETEXT_H2 = re.compile(r"^\s{0,3}-+\s*$")
HTML_TABLE_RE = re.compile(r"<table\b.*?</table>", re.I | re.S)
HTML_TR_RE = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.I | re.S)
HTML_CELL_RE = re.compile(r"<(t[dh])\b[^>]*>(.*?)</\1>", re.I | re.S)
TAG_RE = re.compile(r"<[^>]+>")


def resolve_reference_links(md: str) -> str:
    """`[텍스트][ref]` + `[ref]: url` 을 인라인 링크로 펼친다.

    참조식을 그대로 두면 링크가 전부 사라진 것처럼 보여 F27 이 헛되이 실패한다.
    """
    defs = {m.group(1).lower(): m.group(2) for m in REFDEF_RE.finditer(md)}
    if not defs:
        return md
    md = REFDEF_RE.sub("", md)

    def collapsed(m):
        key = m.group(1).lower()
        return "[%s](%s)" % (m.group(1), defs[key]) if key in defs else m.group(0)

    def full(m):
        key = (m.group(2) or m.group(1)).lower()
        return "[%s](%s)" % (m.group(1), defs[key]) if key in defs else m.group(0)

    md = re.sub(r"\[([^\]]+)\]\[([^\]]*)\]", full, md)
    return re.sub(r"(?<!\])\[([^\]]+)\](?!\s*[\[(])", collapsed, md)


def _html_table_to_block(html: str, line: int) -> Optional[Block]:
    rows = []
    for tr in HTML_TR_RE.findall(html):
        cells = [TAG_RE.sub("", c).strip() for _, c in HTML_CELL_RE.findall(tr)]
        if cells:
            rows.append(cells)
    if not rows:
        return None
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    blk = Block(kind="table", rows=rows, aligns=["none"] * width,
                header_blank=all(not c for c in rows[0]), line=line)
    blk.inline_images = [img for row in rows for c in row for img in find_images(c)]
    return blk


def unsupported_constructs(md: str) -> List[str]:
    """파서가 모델링하지 않는 구문. 조용히 오답을 내느니 경고를 낸다."""
    out = []
    if re.search(r"^\s*\+[-=+]{3,}\+\s*$", md, re.M):
        out.append("grid 표(+---+ 형식) — 표로 인식되지 않음")
    if re.search(r"^\[\^[^\]]+\]:", md, re.M):
        out.append("각주 정의 — 문단으로 취급됨")
    # 4칸 들여쓰기는 목록 항목의 연속 행일 때가 훨씬 흔하다. CommonMark 상
    # 들여쓰기 코드 블록은 문단을 가로챌 수 없으므로 '빈 줄 뒤'로 한정하고,
    # 직전 블록이 목록이면 연속 행으로 보고 넘긴다.
    lines = md.split("\n")
    for idx, ln in enumerate(lines):
        if not re.match(r"^(?: {4}|\t)\S", ln):
            continue
        if idx == 0 or lines[idx - 1].strip():
            continue  # 빈 줄로 시작하지 않음 = 연속 행
        prev = next((x for x in reversed(lines[:idx]) if x.strip()), "")
        if re.match(r"^\s*([-*+]|\d+[.)])\s+", prev) or re.match(r"^(?: {2,}|\t)\S", prev):
            continue  # 목록 문맥
        out.append("4칸 들여쓰기 코드 블록 — 문단으로 취급될 수 있음")
        break
    if re.search(r"<(blockquote|ul|ol|h[1-6])\b", md, re.I):
        out.append("raw HTML 블록(blockquote/list/heading) — 문단으로 취급됨")
    return out


def _split_table_row(line: str) -> List[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, cur, esc = [], [], False
    for ch in s:
        if esc:
            cur.append(ch)
            esc = False
        elif ch == "\\":
            cur.append(ch)
            esc = True
        elif ch == "|":
            cells.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    cells.append("".join(cur).strip())
    return cells


def _parse_aligns(delim: str) -> List[str]:
    out = []
    for cell in _split_table_row(delim):
        c = cell.strip()
        left, right = c.startswith(":"), c.endswith(":")
        if left and right:
            out.append("center")
        elif right:
            out.append("right")
        elif left:
            out.append("left")
        else:
            out.append("none")
    return out


def _parse_frontmatter(lines: List[str]) -> Tuple[Dict[str, str], int]:
    if not lines or lines[0].strip() != "---":
        return {}, 0
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            fm: Dict[str, str] = {}
            for ln in lines[1:i]:
                if ":" not in ln or ln.lstrip().startswith("#"):
                    continue
                k, _, v = ln.partition(":")
                fm[k.strip()] = v.strip().strip('"').strip("'")
            return fm, i + 1
    return {}, 0


def _flush_para(buf: List[str], lineno: int, blocks: List[Block]) -> None:
    if not buf:
        return
    text = "\n".join(buf).strip()
    buf.clear()
    if not text:
        return
    # 문단 전체가 이미지뿐이면 이미지 블록으로 승격.
    # pandoc 은 크기 정보를 살리려고 raw HTML <img> 로 뱉으므로 그쪽도 이미지로 본다.
    stripped = HTML_IMG_RE.sub("", IMG_RE.sub("", text)).strip()
    imgs = find_images(text)
    if imgs and not stripped:
        for alt, src in imgs:
            blocks.append(Block(kind="image", alt=alt, src=src, line=lineno))
        return
    blocks.append(Block(kind="para", text=text, line=lineno, inline_images=imgs))


def parse(md: str) -> Doc:
    md = nfc(md.replace("\r\n", "\n").replace("\r", "\n"))
    md = resolve_reference_links(md)
    lines = md.split("\n")
    fm, start = _parse_frontmatter(lines)
    doc = Doc(frontmatter=fm, raw=md, has_frontmatter=start > 0)
    blocks = doc.blocks
    buf: List[str] = []
    i, para_line = start, start

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            _flush_para(buf, para_line, blocks)
            i += 1
            continue

        fence = FENCE_RE.match(line)
        if fence:
            _flush_para(buf, para_line, blocks)
            marker, body = fence.group("fence"), []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(marker[0] * len(marker)):
                body.append(lines[i])
                i += 1
            i += 1
            blocks.append(Block(kind="code", lang=fence.group("lang"), text="\n".join(body), line=para_line))
            para_line = i
            continue

        # setext 헤딩: 바로 다음 줄이 ===/--- 이면 앞 줄이 제목이다.
        # 표 구분선(| 포함)과 frontmatter 는 앞서 걸러지므로 여기서는 안전하다.
        if buf and i < len(lines) and "|" not in line:
            if SETEXT_H1.match(line) or SETEXT_H2.match(line):
                title = " ".join(x.strip() for x in buf).strip()
                if title:
                    buf.clear()
                    blocks.append(Block(kind="heading",
                                        level=1 if SETEXT_H1.match(line) else 2,
                                        text=title, line=para_line))
                    i += 1
                    para_line = i
                    continue

        if stripped.lower().startswith("<table"):
            _flush_para(buf, para_line, blocks)
            chunk = "\n".join(lines[i:])
            m_tbl = HTML_TABLE_RE.match(chunk)
            if m_tbl:
                blk = _html_table_to_block(m_tbl.group(0), i)
                if blk is not None:
                    blocks.append(blk)
                i += m_tbl.group(0).count("\n") + 1
                para_line = i
                continue

        atx = ATX_RE.match(line)
        if atx:
            _flush_para(buf, para_line, blocks)
            blocks.append(
                Block(kind="heading", level=len(atx.group("hashes")), text=atx.group("text"), line=i)
            )
            i += 1
            para_line = i
            continue

        if stripped.startswith(">"):
            _flush_para(buf, para_line, blocks)
            body = []
            first = i
            while i < len(lines) and (lines[i].strip().startswith(">") or (body and lines[i].strip())):
                body.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            blocks.append(Block(kind="quote", text="\n".join(body).strip(), line=first))
            para_line = i
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and DELIM_RE.match(lines[i + 1]) and "|" in lines[i + 1]:
            _flush_para(buf, para_line, blocks)
            first = i
            header = _split_table_row(lines[i])
            aligns = _parse_aligns(lines[i + 1])
            rows = [header]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_split_table_row(lines[i]))
                i += 1
            blk = Block(
                kind="table",
                rows=rows,
                aligns=aligns,
                header_blank=all(not c.strip() for c in header),
                line=first,
            )
            blk.inline_images = [img for row in rows for c in row for img in find_images(c)]
            blocks.append(blk)
            para_line = i
            continue

        if UL_RE.match(line) or OL_RE.match(line):
            _flush_para(buf, para_line, blocks)
            first = i
            ordered = OL_RE.match(line) is not None
            items: List[str] = []
            while i < len(lines):
                m = OL_RE.match(lines[i]) if ordered else UL_RE.match(lines[i])
                other = UL_RE.match(lines[i]) if ordered else OL_RE.match(lines[i])
                if m:
                    items.append(m.group("text").strip())
                    i += 1
                elif other:
                    break
                elif not lines[i].strip():
                    # loose list: 빈 줄 뒤에도 같은 종류의 항목이 이어지면 같은 목록이다.
                    k = i
                    while k < len(lines) and not lines[k].strip():
                        k += 1
                    nxt = (OL_RE if ordered else UL_RE).match(lines[k]) if k < len(lines) else None
                    if nxt is None:
                        break
                    i = k
                elif items and lines[i].startswith((" ", "\t")):
                    items[-1] += " " + lines[i].strip()  # 들여쓴 연속 행
                    i += 1
                elif items:
                    # 들여쓰기 없는 연속 행 = CommonMark lazy continuation.
                    items[-1] += " " + lines[i].strip()
                    i += 1
                else:
                    break
            blk = Block(kind="list", ordered=ordered, items=items, line=first)
            blk.inline_images = [img for it in items for img in find_images(it)]
            blocks.append(blk)
            para_line = i
            continue

        if not buf:
            para_line = i
        buf.append(line)
        i += 1

    _flush_para(buf, para_line, blocks)
    # 위에서 `line` 은 `lines` 의 0-based 인덱스로 쌓인다. 밖에서는 파일 행으로
    # 읽히는 값이므로 1-based 로 바꿔 돌려준다. spec.tree.json 의 구간 선언이
    # 이 값을 쓴다.
    for block in blocks:
        block.line += 1
    return doc


def load(path: str) -> Doc:
    with open(path, "r", encoding="utf-8") as fh:
        return parse(fh.read())
