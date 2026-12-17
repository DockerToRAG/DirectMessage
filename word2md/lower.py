# -*- coding: utf-8 -*-
"""ℓ — IR₁ 트리를 IR₂ 로 내린다 (D-122 · 회의록 §7-4·§7-5).

**GFM 이 무엇을 담을 수 있는가에 관한 결정은 여기서** 한다. E
(`emit._write`)는 판단 없이 찍기만 한다.

## 블록은 전부 여기서 내린다 (Q-90b · Q-90c)

```text
각주 정의      FootnoteDef — 쓴 절의 끝, 절 밖에서 쓰였으면 문서 끝
절            펼친다 — IR₂ 에는 절 노드가 없다. 칸 안에는 절이 없다 (D-129)
칸 안 제목     칸 글자 안의 Strong (D-129) — `_plain` 판정 뒤에 넣는다
쪽 표식        PageMark — 블록 앞. 목록은 묶음 앞 — 맨 위 가운데 글자 항목이
              쪽을 열면 그 앞에서 끊는다 (D-160) · 표는 캡션 앞 — 앞 캡션과
              표가 둘 다 쪽을 열면 표식 하나로 합친다 (F-112) · 앞 표식이
              이미 알린 쪽만 다시 알리는 내용 없는 표식은 내지 않는다 (D-175)
제목          Heading — 수준 1~6 접기 · 접힘 기록 · 번호 앞붙임
문단 · 캡션    Paragraph — 캡션은 Strong(표) · Emph(그 밖)
그림          Paragraph 안의 Image — 글자와 한 줄, 또는 블록 둘
수식 블록      MathBlock — 수식 하나와 식 번호뿐인 문단
인용          BlockQuote
목록          List · ListItem — 표지 고르기
표            Table(align, head, rows) — 표로 남는 표만 · 조각 · 머리 · 전폭 행 · 칸
풀리는 표      IR₁ 이 이미 펼쳤다 (D-145) — 표 노드 잎은 쪽 표식만 낸다
꺼낸 가장자리 행 IR₁ 이 표 밖에 두었다 (D-146) — 칸 안 문단마다 평문 한 문단 (D-152)
행 묶음       Paragraph — 한 행을 한 줄 (D-18 · D-73)
차트          Paragraph(제목 줄) + Table
그림 묶음      담은 블록을 차례로
글상자 묶음    상자 둘 이상이면 List — 상자 하나가 항목 하나 (D-138). 하나이거나
              닻이 IR₀ 표 칸 안이면 담은 블록을 차례로 (㉢)
```

## 인라인도 여기서 내린다 (Q-90d)

IR₀ 의 인라인 열을 `Text` · `Emph` · `Strong` · `Code` · `Link` ·
`FootnoteRef` · `MathInline` · `RawInline` 으로 (`_inline`). 런 합치기 ·
공백 접기 · 문자 정규화 · 강조 벗기기는 ℓ 의 판단이다. **이스케이프는 하지
않는다** — E 가 위치(블록의 줄 머리 · 표 칸 안 · 강조 런의 머리 · 꼬리)만 보고
한다.

## 행 한 줄은 찍은 글자 위에서 정한다

행 묶음(`_row` · `_row_pipe`)은 칸의 블록을 **E 로 찍은 글자**를 잇는다. 그
규칙 — 빈 글자를 빼고, `[Page_` 로 시작하는 줄을 표식으로 앞에 두고, 칸마다
한 줄일 때만 `' | '` 로 잇는다 — 이 찍은 글자 위에서 정의돼 있기 때문이다.
구조로 다시 적으면 판단이 바뀐다. 그래서 **ℓ 은 E 를 `_printed` 하나로만
부른다** — 행 한 줄과, 같은 까닭으로 "찍은 글이 없다" 를 E 의 글자로 보는
내용 없는 표식(`_told` · D-175)이 쓴다.

이은 줄은 **같은 바이트를 내는 구조**가 있으면 구조로 둔다 — 이은 블록이 모두
문단이면 그 인라인을 구분자 글자로 잇는다. 없으면(문단 아닌 블록이 끼었거나,
줄 가운데 붙은 블록의 머리가 따로 피해져 있으면) 이은 글자를 임시 인라인으로
둔다 (`_joined`).

## 순서가 출력의 일부다

`_Pen.image` 는 그림 이름(`img001…`)을 **부른 순서로** 매기고, 각주의 보이는
번호와 정의의 자리는 `_inline` 과 `_Pen.pending` 을 **부른 순서와 자리**에서
나온다. 그래서 `render` 가 걷던 순서를 그대로 걷는다 — 루트의 member 를
차례로, 절 안에서는 member 를 차례로 걸은 뒤 그 절의 각주를 낸다. 문단
하나 안에서는 글자(`_inline`)를 먼저 만들고 그림 이름을 그 뒤에 매긴다.
표 안에서는 행을 차례로, 행 안에서는 열을 차례로 칸 글자를 만든다 — 칸 안
그림 이름도 그 순서다. 순서를 바꾸면 이름과 번호가 바뀐다.
"""

from __future__ import annotations

import dataclasses
import os
import re
from typing import Dict, List, Optional, Tuple

from . import canon, ir0, ir2, omml
from .dla import refined
from .ir1 import tree


# 주석 파트의 종류 → 참조의 종류 (`ir0.FootnoteRef.kind`). 각주와 미주는
# `w:id` 공간이 따로라 표는 (종류, id) 로 찾는다 (D-140). `emit.render` 도
# 이 표로 각주 · 미주 표를 만든다
NOTE_KINDS = {"footnotes": "footnote", "endnotes": "endnote"}
NoteKey = Tuple[str, str]          # (종류, w:id)

# 미디어의 꼴 — **바이트 머리(서명)로 안다** (F-43 · Q-41).
#
# `(서명, 그 꼴의 확장자, 그 꼴로 맞다고 보는 확장자)`. 서명은 `(자리, 바이트)`
# 의 묶음이고 **모두** 맞아야 그 꼴이다.
#
# 이름의 확장자는 `Target` 이 선언한 것을 쓴다. 바이트가 알려진 꼴인데
# 확장자가 그 꼴의 것이 아니거나 없을 때**만** 그 꼴의 확장자로 바꾼다 —
# 선언이 바이트와 실제로 어긋난 자리에서만 "선언을 믿는다" 를 넘는다. 맞으면
# 이름 그대로이고(`.jpeg` 를 `.jpg` 로 바꾸지 않는다 · 대소문자를 가리지
# 않는다), 꼴을 모르면 `Target` 의 확장자다. `[Content_Types].xml` 은 보지
# 않는다 — 그 선언도 바이트와 어긋난 실례가 있다 (F-43)
MEDIA_KINDS = (
    (((0, b"\x89PNG\r\n\x1a\n"),), ".png", (".png",)),
    (((0, b"\xff\xd8\xff"),), ".jpg", (".jpg", ".jpeg", ".jpe", ".jfif")),
    (((0, b"GIF87a"),), ".gif", (".gif",)),
    (((0, b"GIF89a"),), ".gif", (".gif",)),
    (((0, b"BM"),), ".bmp", (".bmp", ".dib")),
    (((0, b"II*\x00"),), ".tif", (".tif", ".tiff")),
    (((0, b"MM\x00*"),), ".tif", (".tif", ".tiff")),
    (((0, b"RIFF"), (8, b"WEBP")), ".webp", (".webp",)),
    (((0, b"\x01\x00\x00\x00"), (40, b" EMF")), ".emf", (".emf",)),
    (((0, b"\xd7\xcd\xc6\x9a"),), ".wmf", (".wmf",)),    # 배치형 머리
    (((0, b"\x01\x00\x09\x00"),), ".wmf", (".wmf",)),    # 일반 머리 · 메모리
    (((0, b"\x02\x00\x09\x00"),), ".wmf", (".wmf",)),    # 일반 머리 · 디스크
)


def _extension(target: str, blob: Optional[bytes]) -> str:
    """미디어 이름의 확장자. 규칙은 `MEDIA_KINDS` 의 주석이다."""
    ext = os.path.splitext(target)[1]
    for marks, own, accept in MEDIA_KINDS:
        if blob and all(blob[at:at + len(sign)] == sign
                        for at, sign in marks):
            return ext if ext.lower() in accept else own
    return ext or ".png"


class _Pen:
    """ℓ 의 상태. **세는 것**만 담는다.

    문서 수준 상태는 둘이다 — 그림 번호(내보낸 순서대로 1씩)와 각주 번호
    (각주 파트의 순서). 둘 다 **노드를 읽지 않는다.** 세는 것뿐이다.
    """

    def __init__(self, source, tables, footnotes, nodes=(),
                 prefix: str = "media", numbers=(), read=None):
        self.prefix = prefix            # 이미지 링크 접두사 (D-38)
        # 미디어 파트의 바이트를 주는 함수 (`target → bytes | None`). 이름의
        # 확장자를 정하는 데만 쓴다 (F-43). 없으면 `Target` 의 확장자다
        self.read = read
        # 자동 번호의 글자 (S-2). `DN` 이 만든 라벨이고 **여기서 만들지
        # 않는다** — 표지를 두 곳에서 세면 한쪽만 고쳐진다
        self.numbers = {one.path: one for one in numbers}
        # h7 이상이 접힌 자리. `heading` 한 곳에서만 적는다
        self.folded: List[Tuple[str, int]] = []
        # 절 머리 경로 → IR₁ 절 깊이 (D-132). `lower` 가 트리에서 채운다
        self.depth: Dict[str, int] = {}
        self.source = source            # path → ir0.Paragraph
        self.node = {n.path: n for n in nodes}   # path → refined.Node
        self.tables = tables            # path → ir0.Table
        self.footnotes = footnotes      # (종류, id) → (보이는 이름, 글자)
        self.media: List[Tuple[str, str]] = []
        self._seen: Dict[str, str] = {}
        # 각주·미주 — 쓰인 순서와 이미 낸 것. **세는 것뿐**이고 노드를 읽지
        # 않는다
        self.used: List[NoteKey] = []
        self.done: set = set()

    def number_of(self, path: str) -> str:
        """그 블록의 번호 글자. 없거나 **보이지 않는 번호**면 빈 값이다.

        글머리표는 빈 값을 돌려준다 — 제목 앞에 `•` 를 붙이지 않는다.
        목록 표지는 `list_node` 와 `_cell_mark` 가 따로 읽는다.
        """
        one = self.numbers.get(path)
        if one is None or not one.text or one.fmt == "bullet":
            return ""
        return one.text

    def pending(self) -> List[NoteKey]:
        """아직 정의를 내지 않은 각주·미주를 **쓰인 순서로** 꺼낸다."""
        out = [x for x in self.used if x not in self.done]
        self.done.update(out)
        return out

    def image(self, target: str) -> str:
        """미디어 이름을 **내보낸 순서로** 준다. 같은 그림은 같은 이름이다.

        접두사는 `render(prefix=...)` 가 준다 — `--media` 가 가리키는 자리를
        출력 `.md` 기준 상대 경로로 받는다 (D-38). 못박아 두면 `--media` 에
        다른 이름을 줬을 때 **링크가 깨진다.**

        확장자는 바이트 머리가 선언과 어긋날 때 바이트를 따른다 (F-43 ·
        `MEDIA_KINDS`).
        """
        if target not in self._seen:
            blob = self.read(target) if self.read is not None else None
            ext = _extension(target, blob)
            name = "%s/img%03d%s" % (self.prefix, len(self._seen) + 1, ext)
            self._seen[target] = name
            self.media.append((target, name))
        return self._seen[target]


def _attr(node: refined.Node, name: str, fallback: str = "") -> str:
    for key, value in node.attrs:
        if key == name:
            return value
    return fallback


# ── 인라인 ──────────────────────────────────────────────────────────────

# **장식 아이콘을 제거하지 않는다.** 가를 선언 신호가 없다.
#
# 측정(2026-11-16): 제거 대상(20×20 · 16×16)과 유지 대상(48×48 · 300×8)을
# 가르는 선언이 하나도 없다.
#
#     wp:inline / wp:anchor   넷 다 inline
#     같은 문단에 글자          20×20 있음 · 16×16 있음 · **48×48 있음**
#     같은 미디어 반복 횟수      넷 다 1
#     docPr/@descr · @title   **문서 전체에서 0 건**
#
# "두 변 모두 40px 미만" 은 정답지에 맞춘 **수치 임계값**이고, 그것을 떠받칠
# 선언이 없다. 그래서 전부 내보내고 정답지와의 차이를 의도적 차이 목록에
# 등록한다 (`materialize.md` §3-0).

# 고정폭 글꼴 이름. **사전이고 판정이 아니다.**
#
# OOXML 에는 "이 글꼴은 고정폭이다" 라는 선언이 없다. 고정폭은 글꼴의 성질이고
# 문서의 성질이 아니므로, 이름으로 아는 것 말고는 길이 없다 — 수식 기호 표와
# 같은 종류의 사전이다. 실측: `L1_naive` 는 `Consolas`, `L1_spec02` 는
# `D2Coding` 을 쓰고 정답지가 둘 다 백틱으로 감싼다 (`:84` · `:18`).
MONO = frozenset((
    "consolas", "courier new", "courier", "menlo", "monaco", "d2coding",
    "nanumgothiccoding", "sourcecodepro", "source code pro", "dejavu sans mono",
    "lucida console", "sf mono", "roboto mono", "ibm plex mono", "fixedsys",
))

# 문자 정규화. **표기 대응이고 판정이 아니다.** 정답지가 ASCII 로 적는다 —
# `-0.03 %/°C`(`L1_naive:161`, 원문은 U+2212)와 `"모듈은…"`(`:151`, 원문은
# 둥근 따옴표).
NORMALIZE = {
    "−": "-",      # 빼기 기호 → 하이픈
    "“": '"', "”": '"',
    "‘": "'", "’": "'",
    " ": " ",      # 줄바꿈 없는 공백
}

# OLE 개체의 자리 표시. **내용이 아니라 자리와 종류를 알린다** (D-83).
# 표기를 상수로 둔다 — 두 곳에서 조립하면 한쪽만 고쳐진다. 굵게는
# `Strong` 노드가 맡는다 (`_embed_mark`)
EMBED_MARK = "[개체: %s]"


def _bold(run: ir0.Run) -> bool:
    prop = run.props.get("rPr/b")
    if prop is not None:
        return prop.val not in ("0", "false")
    return bool(run.style.bold)


def _italic(run: ir0.Run) -> bool:
    prop = run.props.get("rPr/i")
    if prop is not None:
        return prop.val not in ("0", "false")
    return False


def _code(run: ir0.Run) -> bool:
    """코드 글꼴. `rStyle` 이 코드를 선언했거나 고정폭 글꼴이다."""
    key = (run.style.name or "").lower().replace(" ", "")
    if "code" in key or "sourcecode" in key or "verbatim" in key:
        return True
    font = run.props.get("rPr/rFonts")
    if font is None:
        return False
    return (font.get("ascii") or font.get("hAnsi") or "").lower() in MONO


def _merge(items):
    """**같은 서식의 인접 런을 합친다.** 합치지 않으면 강조가 깨진다.

    런마다 따로 감싸면 `**1. **` + `**연구 배경**` 이 되어
    `**1. ****연구 배경**` 가 된다. 가운데 `****` 는 Markdown 에서 **빈
    강조**이고, 그 줄을 다시 벗기려 해도 겉의 한 쌍만 떨어져 `1. ****연구 배경`
    이 남는다.

    실측 `sample` 에서 다섯 자리가 그렇게 깨졌다 — `# 1.** **연구 배경` ·
    `# 2.** **연구** **목적` · `**Abstract** **:**` ·
    `단계****별 설계전략` · `**225g/45-Layer 점보** **페이스트리**`.

    Word 가 런을 쪼개는 이유는 맞춤법 검사·언어 표시 같은 **서식과 무관한**
    것이고, 쪼갠 자리가 뜻을 가지지 않는다. 합치는 것이 원문에 더 가깝다.

    런이 아닌 인라인은 그대로 흘려보낸다 — 순서를 지킨다.
    """
    out = []
    for item in items:
        if not isinstance(item, ir0.Run):
            out.append(item)
            continue
        if not item.text:
            continue
        here = (_bold(item), _italic(item), _code(item))
        if out and isinstance(out[-1], tuple) and out[-1][1:] == here:
            text, *rest = out[-1]
            out[-1] = (text + item.text, *rest)
        else:
            out.append((item.text, *here))
    return out


def _wrap(text: str, bold: bool, italic: bool,
          code: bool) -> List[ir2.Inline]:
    """합친 런 하나를 노드로. **앞뒤 공백은 감싸지 않는다** — 밖에 둔다.

    공백뿐인 런은 서식이 있어도 감싸지 않는다. 감싸는 순서는 안에서부터
    코드 · 굵게 · 기울임이다.
    """
    if not text.strip():
        return [ir2.Text(text=text)]
    head = text[:len(text) - len(text.lstrip())]
    tail = text[len(text.rstrip()):]
    body = text.strip()
    node: ir2.Inline = ir2.Code(text=body) if code else ir2.Text(text=body)
    if bold:
        node = ir2.Strong(inlines=(node,))
    if italic:
        node = ir2.Emph(inlines=(node,))
    return (([ir2.Text(text=head)] if head else []) + [node]
            + ([ir2.Text(text=tail)] if tail else []))


def _embed_mark(item: ir0.Embed) -> ir2.Inline:
    """OLE 개체 표시. 종류(ProgID)와 **포함/연결**을 구분해 적는다.

    연결 개체는 묶음 안에 데이터가 **아예 없다.** 그래서 바깥 경로를
    함께 적는다 — 그것이 그 개체에 대해 묶음이 가진 정보의 전부다.
    실측 324경로에서 `Link` 는 0 건이나 분기를 빼지 않는다 (D-79).

    `ProgID` 가 비면 종류를 모르는 개체다. 그래도 **자리는 남긴다** —
    지우면 개체가 있었다는 사실이 조용히 사라진다 (F-4 와 같은 논리).
    """
    what = item.prog_id or "종류 미상"
    if item.kind == "Link" or item.external:
        where = item.target or "경로 미상"
        text = EMBED_MARK % ("%s · 연결 → %s" % (what, where))
    else:
        text = EMBED_MARK % ("%s · 포함" % what)
    return ir2.Strong(inlines=(ir2.Text(text=text),))


def _spaced(piece: List[ir2.Inline]) -> bool:
    """그 조각을 찍으면 공백으로 끝나는가. **글자 노드만** 공백으로 끝난다."""
    return (bool(piece) and isinstance(piece[-1], ir2.Text)
            and piece[-1].text.endswith(" "))


def _inline(items, pen: _Pen, inside_table: bool) -> List[ir2.Inline]:
    """인라인 열을 노드로. **글자를 버리지 않는다.**

    `inside_table` 은 줄바꿈의 꼴만 정한다 — 칸 안은 `<br>`, 밖은 줄바꿈
    글자다. `|` 를 피하는 것은 E 다.
    """
    out: List[List[ir2.Inline]] = []
    for item in _merge(items):
        if isinstance(item, tuple):
            text, bold, italic, code = item
            out.append(_wrap(text, bold, italic, code))
        elif isinstance(item, ir0.Hyperlink):
            body = _inline(item.children, pen, inside_table)
            url = item.url or ("#" + item.anchor if item.anchor else "")
            out.append([ir2.Link(url=url, inlines=tuple(_strip(body)))]
                       if url else body)
        elif isinstance(item, ir0.Math):
            tex = omml.to_latex(item.xml)
            if tex:
                # **인라인 수식 뒤에 공백을 둔다.** 정답지가
                # `$\tau = R C$ 는 시정수이다`(`L2_math:148`) ·
                # `$A = …$ 로 계산하며`(`L2_complex:89`)로 적는다. 붙여 쓰면
                # 조사가 수식에 달라붙어 읽기도 나쁘고 토큰도 섞인다
                out.append([ir2.MathInline(tex=tex, display=True)]
                           if item.display
                           else [ir2.MathInline(tex=tex), ir2.Text(text=" ")])
        elif isinstance(item, ir0.Embed):
            out.append([_embed_mark(item)])
        elif isinstance(item, ir0.Break):
            if item.kind != "page":
                out.append([ir2.RawInline(html="<br>")] if inside_table
                           else [ir2.Text(text="\n")])
        elif isinstance(item, ir0.Tab):
            # 정답지는 탭을 **한 칸**으로 접는다
            # (`L1_naive:12` 의 `… | 개정: …`)
            if out and not _spaced(out[-1]):
                out.append([ir2.Text(text=" ")])
        elif isinstance(item, ir0.FootnoteRef):
            key = (item.kind, item.ident)
            mark = pen.footnotes.get(key)
            if mark:
                # **쓰인 것은 `w:id` 로 적는다** (D-62). 전에는 보이는
                # 번호를 적었는데, 짝짓기를 id 로 바꾸자 둘이 갈려 정의
                # 하나가 사라졌다 — 실측 `finance_019` 에서 50 → 49.
                # 미주는 종류가 다른 같은 id 다 (D-140)
                out.append([ir2.FootnoteRef(label=mark[0])])
                if key not in pen.used:
                    pen.used.append(key)
        elif isinstance(item, ir0.Sdt):
            for block in item.blocks:
                if isinstance(block, ir0.Paragraph):
                    out.append(_inline(block.inlines, pen, inside_table))
    return [node for piece in out for node in piece]


def _pictures(para: ir0.Paragraph):
    """그림·차트. **크기로 걸러내지 않는다** (위 장식 아이콘 참조).

    `target` 이 빈 `Drawing` 은 **미디어가 아니다.** `rid` 자체가 없는 도형
    (선·화살표 등)이고 꺼낼 바이트가 없다. 내보내면 **없는 파일을 가리키는
    링크**가 생긴다 — 실측 `sample body[4]` 가 655×0 px 앵커 선 도형이고
    `![](media/img001.png)` 를 냈는데 파일이 없었다.

    `ir0.Drawing` 이 `rid` 와 `target` 을 따로 두는 이유가 여기서 값을 낸다 —
    조회 실패를 알 수 있다.
    """
    out = []
    for item in para.inlines:
        if isinstance(item, ir0.Chart):
            out.append(item)
        elif isinstance(item, ir0.Drawing) and item.target:
            out.append(item)
    return out


def _normalize(text: str) -> str:
    for old, new in NORMALIZE.items():
        text = text.replace(old, new)
    return text


_SPACES = re.compile(r"[ \t]{2,}")


def _fold(text: str) -> str:
    return _SPACES.sub(" ", _normalize(text))


def _merged(nodes) -> List[ir2.Inline]:
    """이웃한 글자 노드를 하나로 잇는다. 찍은 바이트는 같다.

    **가리키는 잎(`src`)이 같을 때만 잇는다** — 묶음의 뒤 문단 글자는 제
    잎을 가리킨다 (D-158 · `_paired`).
    """
    out: List[ir2.Inline] = []
    for node in nodes:
        if (isinstance(node, ir2.Text) and out
                and isinstance(out[-1], ir2.Text)
                and out[-1].src == node.src):
            out[-1] = ir2.Text(text=out[-1].text + node.text, src=node.src)
        else:
            out.append(node)
    return out


def _paired(head: List[ir2.Inline], tail: List[ir2.Inline],
            src: str) -> List[ir2.Inline]:
    """묶음의 글자 (D-158) — 앞 문단 + 공백 하나 + 뒤 문단. 구분자를 넣지 않는다.

    두 조각은 이미 앞뒤 공백을 걷었으므로 잇는 자리의 공백은 하나다. 줄 전체를
    감싼 강조는 **조각마다** 벗겨서 넘긴다 — 이은 뒤에 벗기면 두 조각의 표지가
    짝이 되어 `A** **B` 가 남는다 (F-80 의 꼴). 뒤 문단의 인라인은 그 잎을
    `src` 로 가리킨다 — IR₂ 노드가 두 잎을 모두 가리킨다.
    """
    return (list(head) + [ir2.Text(text=" ")]
            + [dataclasses.replace(node, src=src) for node in tail])


def _folded(nodes) -> List[ir2.Inline]:
    """문자 정규화 + 연속 공백 접기를 **모든 글자 자리**에 건다.

    글자 노드는 먼저 잇는다 — 공백이 두 노드에 걸쳐 이어질 수 있다. 감싼
    노드의 표지(`*` `` ` `` `[` `](` `$` `<br>`)는 공백이 아니므로 공백이
    그 너머로는 이어지지 않는다. 링크 주소와 수식도 찍힌 글자의 일부라서
    같이 접는다.
    """
    out: List[ir2.Inline] = []
    for node in _merged(nodes):
        if isinstance(node, ir2.Text):
            out.append(ir2.Text(text=_fold(node.text)))
        elif isinstance(node, ir2.Code):
            out.append(ir2.Code(text=_fold(node.text)))
        elif isinstance(node, (ir2.Strong, ir2.Emph)):
            out.append(type(node)(inlines=tuple(_folded(node.inlines))))
        elif isinstance(node, ir2.Link):
            out.append(ir2.Link(url=_fold(node.url),
                                inlines=tuple(_folded(node.inlines))))
        elif isinstance(node, ir2.MathInline):
            out.append(ir2.MathInline(tex=_fold(node.tex),
                                      display=node.display))
        else:
            out.append(node)       # 각주 번호 · `<br>` — 접을 글자가 없다
    return out


def _strip(nodes) -> List[ir2.Inline]:
    """앞뒤 공백을 걷는다. **공백으로 시작하거나 끝나는 것은 글자 노드뿐이다.**"""
    out = list(nodes)
    while out and isinstance(out[0], ir2.Text):
        text = out[0].text.lstrip()
        if text:
            out[0] = ir2.Text(text=text)
            break
        out.pop(0)
    while out and isinstance(out[-1], ir2.Text):
        text = out[-1].text.rstrip()
        if text:
            out[-1] = ir2.Text(text=text)
            break
        out.pop()
    return out


def _squeeze(nodes) -> List[ir2.Inline]:
    """연속 공백을 한 칸으로. **탭이 만든 간격**을 접는다.

    근거: 정답지가 `문서번호: … | 개정: … | 작성일: …` 로 한 칸씩 띄운다
    (`L1_naive:12`). 원문은 탭 두 개로 띄워져 있다. 목록의
    `ECSS-E-ST-20C 전기·전자 시스템 설계`(`:45`)도 같다.
    """
    return _strip(_folded(nodes))


def _stars(nodes, last: bool) -> Tuple[int, bool]:
    """맨 앞(`last` 면 맨 뒤)에 이어진 **강조 표지** `*` 의 수 · 그 열이 끝까지 가는가.

    표지로 세는 것은 **감싼 노드**(`Emph` 하나 · `Strong` 둘)뿐이다. 글자
    노드는 표지가 아니다 — 글자가 있으면 거기서 멈춘다. 글자의 `*` 는 원문
    글자이고, 그것을 닫는 표지로 세면 여는 표지와 함께 걷혀 **글자가
    사라진다** (F-84 — 기울임 + 글자 `;*` 에서 끝의 글자 `*` 를 걷었다).
    """
    count = 0
    for node in (reversed(nodes) if last else nodes):
        if isinstance(node, ir2.Text):
            if node.text:
                return count, False
        elif isinstance(node, (ir2.Strong, ir2.Emph)):
            mark = 2 if isinstance(node, ir2.Strong) else 1
            inner, whole = _stars(node.inlines, last)
            count += mark + inner
            if not whole:
                return count, False
            count += mark          # 안이 모두 `*` 면 반대쪽 표지가 이어진다
        else:
            return count, False
    return count, True


def _framed(nodes) -> int:
    """줄 전체를 감싼 강조가 있으면 **걷을 표지 수**(1~3), 없으면 0.

    앞과 뒤에서 같은 수만큼 걷는다 — 둘 가운데 작은 쪽이고 셋을 넘지 않는다.
    앞의 표지와 뒤의 표지가 **다른 노드**일 수 있다 (`**서명** **날짜**`).
    걷고 남는 가운데가 비면 걷지 않는다.
    """
    body = _strip(nodes)
    front, whole = _stars(body, False)
    if whole:                      # 전부 `*` 다
        return max(0, min(3, (front - 1) // 2))
    return min(3, front, _stars(body, True)[0])


def _peel(nodes, count: int, last: bool) -> List[ir2.Inline]:
    """맨 앞(뒤)에서 표지 `*` 를 `count` 개 걷는다.

    감싼 노드의 표지를 걷으려면 그 노드를 **푼다** — 여는 표지와 닫는 표지가
    글자 노드가 되고, 걷을 만큼 걷은 뒤 남은 표지는 글자로 남는다. 찍은
    바이트는 풀기 전과 같다.
    """
    out = list(nodes)
    end = -1 if last else 0
    while count:
        node = out.pop(end)
        if isinstance(node, ir2.Text):
            text = node.text
            rest = text.rstrip("*") if last else text.lstrip("*")
            take = min(count, len(text) - len(rest))
            count -= take
            left = text[:len(text) - take] if last else text[take:]
            if left:
                out.insert(len(out) if last else 0, ir2.Text(text=left))
        else:
            mark = "**" if isinstance(node, ir2.Strong) else "*"
            opened = ([ir2.Text(text=mark)] + list(node.inlines)
                      + [ir2.Text(text=mark)])
            out = out + opened if last else opened + out
    return out


def _unmark(nodes) -> List[ir2.Inline]:
    """줄 전체를 감싼 강조를 **벗긴다.** 캡션 · 제목 · 머리행 · 인용이 쓴다.

    **노드 단위로 한다** — 맨 앞과 맨 뒤에서 표지를 같은 수만큼 걷는다. 짝이
    다른 노드에 있으면 걷고 남은 표지가 글자로 남는다 — `**서명** **날짜**`
    가 글자 `서명** **날짜` 가 된다 (F-80 · 여기서 고치지 않는다). 그 글자
    `*` 는 E 가 `\\*` 로 막아 찍는다 (D-170).

    글자 `*` 는 표지로 세지 않는다 (`_stars` · F-84). 그래서 글자로만 된 인용
    줄 `* * * *` 는 벗길 것이 없다 — 따로 막는 가드를 두지 않는다.
    """
    body = _strip(nodes)
    count = _framed(body)
    if not count:
        return body
    return _strip(_merged(_peel(_peel(body, count, False), count, True)))


def lower(doc: ir0.Document, result, pen: _Pen) -> ir2.Document:
    """IR₁ 트리(`result.tree`)를 IR₂ 문서로. **`render` 가 걷던 순서 그대로.**

    `pen` 은 세는 상태(그림 이름 · 쓰인 각주 · 접힌 제목)다. 부르는 쪽이
    만들어 넘기고, 걷고 난 뒤 그 상태를 읽는다.
    """
    _INDEX.clear()             # 칸 경로 캐시는 문서 하나 동안만 산다
    pen.depth = _depths(result.tree)
    notes = _note_sources(doc, pen)
    blocks: List[ir2.Block] = []
    for member in result.tree.members:
        if isinstance(member, tree.Group) and member.kind == "part":
            # 파트는 본문으로 내보내지 않는다 — 머리말·꼬리말 글자는 내지
            # 않고(D-140 · D-151), 각주는 정의가(`_notes`) 낸다
            continue
        blocks.extend(_member(member, pen, notes))
    # 절에 담기지 못한 각주(절 밖에서 쓰인 것)는 문서 끝에 둔다
    blocks.extend(_notes(pen, notes))
    return ir2.Document(blocks=tuple(_told(_cut(
        _alternate(_flat(blocks)), _list_groups(result.tree), pen))))


def _depths(root) -> Dict[str, int]:
    """절 머리 경로 → IR₁ 절 깊이 (D-132). 뿌리 바로 아래의 절이 1 이다.

    깊이는 그 절을 담은 **절**의 수 + 1 이다 — 표 · 행 · 그림 묶음은 세지
    않는다. 표 칸 안에는 절이 없다 — 칸 안 제목은 절을 열지 않는다
    (D-129). 파트는 내보내지 않으므로 보지 않는다.
    """
    out: Dict[str, int] = {}

    def walk(group, depth: int) -> None:
        for member in group.members:
            if not isinstance(member, tree.Group) or member.kind == "part":
                continue
            if member.kind == "section":
                out[member.head] = depth + 1
                walk(member, depth + 1)
            else:
                walk(member, depth)

    walk(root, 0)
    return out


def _member(item, pen: _Pen,
            notes: Dict[NoteKey, str]) -> List[ir2.Block]:
    """member 하나. 절은 펼치고, 묶음은 종류대로 내리고, 잎은 문단이다.

    표 · 행 · 그림 묶음 **안**에서도 이 함수를 지난다 — 표 칸의 목록 ·
    중첩 표가 표 밖과 같은 규칙으로 내려간다. 칸 안에는 절이 없다 (D-129).
    """
    if isinstance(item, tree.Group) and item.kind == "section":
        out: List[ir2.Block] = []
        for one in item.members:
            out.extend(_member(one, pen, notes))
        # **각주 정의는 그 각주를 쓴 절의 끝에 둔다.** 근거:
        # `L2_complex:23` 의 참조와 `:27` 의 정의 사이에 25 줄이 있고 둘이
        # 같은 절이다. 문서 끝에 모으면 참조와 멀어져 청킹에서 끊긴다
        return out + _notes(pen, notes)
    if isinstance(item, tree.Group) and item.kind == "list":
        # 쪽 표식은 목록 **앞**에서 낸다. 항목 안에서 내면 표식이 항목의
        # 글자 자리를 차지한다 — 실측으로 `- [Page_1]\nUnchecked` 가 나왔다.
        # 가운데 항목이 연 쪽은 `lower` 가 목록을 끊어 낸다 (`_cut` · D-160)
        made = list_node(item, pen, notes)
        return (_marked(pen.node.get(item.head))
                + ([made] if made.items else []))
    if isinstance(item, tree.Group) and item.kind == "table":
        return _table(item, pen, notes)
    if isinstance(item, tree.Group) and item.kind == "row":
        return _row(item, pen, notes)
    if isinstance(item, tree.Group) and item.kind == "box_group":
        return _box_group(item, pen, notes)
    if isinstance(item, tree.Group):
        # 그림 묶음 — 담은 것을 **배치된 순서 그대로** 낸다
        out = []
        for one in item.members:
            out.extend(_member(one, pen, notes))
        return out
    if item.tag == "table":
        # **묶음 밖의 표 노드 잎** — 둘 가운데 하나다.
        #
        #     풀리는 표 (D-145)      칸의 내용은 IR₁ 이 바깥 열에 펼쳤다.
        #                            표 자신은 낼 글자가 없고 쪽 표식만 낸다
        #     앞 토막을 꺼낸 표 (D-146) 꺼낸 행이 표 묶음 앞에 놓였고 표
        #                            노드는 그보다 앞이다. 표 묶음이 맨 앞에
        #                            내던 쪽 표식과 중첩 표 라벨을 여기서 낸다
        #
        # 가르는 것은 자기 노드의 R1 계획이다 — 표로 남는 표만 그것을 싣는다
        label = _nested_label(item) if _r1(item) else None
        return _marked(item) + ([label] if label is not None else [])
    return _marked(item) + paragraph(item, pen)


# 경로가 표 칸 안을 지난다 — `body[3].r0c1[0]` · `body[3].r0c1[0]sdt[2]`
_IN_TABLE = re.compile(r"\.r\d+c\d+")


def _box_group(group: tree.Group, pen: _Pen,
               notes: Dict[NoteKey, str]) -> List[ir2.Block]:
    """글상자 묶음 (D-138 · 회의록 §7-5 하강표).

        상자 둘 이상     글머리 목록 하나 — 상자 하나가 항목 하나 (XML 순서).
                         이름표를 붙이지 않는다. 표지는 `-` 이고 이웃한 글머리
                         목록이면 `_alternate` 가 바꾼다 (D-147)
        상자 하나        상자 안 블록을 그대로 — 지금 꼴
        닻이 IR₀ 표 칸 안  **칸 규칙이 이긴다** (㉢) — 그 표가 IR₁ 에서
                         풀렸어도 지금 꼴. 칸은 인라인만 담는다

    상자 안 블록은 표 밖과 같은 규칙으로 내린다 (`_member`). 쪽 표식은 목록
    **앞**에 둔다 — 항목 안에서 내면 표식이 항목의 글자 자리를 차지한다
    (`_member` 의 목록 갈래와 같은 까닭). 낸 블록이 없는 상자는 항목을 만들지
    않는다.
    """
    if len(group.members) < 2 or _IN_TABLE.search(group.head):
        return [block for one in _unboxed(group.members)
                for block in _member(one, pen, notes)]
    marks: List[ir2.Block] = []
    items: List[ir2.ListItem] = []
    for box in group.members:
        blocks: List[ir2.Block] = []
        for one in box.members:
            for block in _member(one, pen, notes):
                (marks if isinstance(block, ir2.PageMark)
                 else blocks).append(block)
        if blocks:
            items.append(ir2.ListItem(marker=BULLETS[0], blocks=tuple(blocks),
                                      src=box.head))
    return marks + ([ir2.List(items=tuple(items), src=group.head)]
                    if items else [])


def _unboxed(members) -> List[object]:
    """상자 묶음과 상자를 풀어 그 안의 member 를 놓인 순서로 — 지금 꼴."""
    out: List[object] = []
    for item in members:
        if isinstance(item, tree.Group) and item.kind in ("box_group", "box"):
            out.extend(_unboxed(item.members))
        else:
            out.append(item)
    return out


def _flat(blocks) -> List[ir2.Block]:
    """**블록 자리에서는** `UnloweredGlue` 를 풀어 그 블록들로 둔다.

    빈 줄로 이은 한 블록과 같은 블록 여럿은 블록 자리(문서 · 인용)에서
    찍은 바이트가 같다. 바이트가 갈리는 자리(목록 항목 · 행 한 줄)에서는
    풀지 않는다.
    """
    out: List[ir2.Block] = []
    for block in blocks:
        if isinstance(block, ir2.UnloweredGlue):
            out.extend(block.blocks)
        else:
            out.append(block)
    return out


def _marked(node) -> List[ir2.Block]:
    mark = page_mark(node)
    return [mark] if mark is not None else []


def _openers(group: tree.Group, pen: _Pen) -> Dict[str, ir2.PageMark]:
    """목록을 끊을 항목의 경로 → 그 쪽 표식 (D-160 · 사용자 결정).

    목록 묶음의 **가운데 항목**이 쪽을 열면(`page`) 그 항목 앞에서 끊는다.
    그 항목이 아래 둘을 모두 만족할 때만이다.

        트리 맨 위  바깥 목록 묶음의 **직속** 항목이다. 하위 묶음의 항목은
                   끊지 않는다 — 끊으면 표식 줄 뒤의 하위 목록이 맨 위로
                   올라가 들여쓰기가 깨진다. 그 쪽은 표식이 없다
        글자 문단   글자가 있는 문단이다 — 글자와 함께 든 그림은 상관없다.
                   글자 없는 항목은 끊지 않는다

    **수준(ilvl)은 보지 않는다** — 목록이 수준 1 이상에서 시작하면 트리
    맨 위 직속 항목의 수준이 1 이상이지만, 출력에서는 0열이라 위의 까닭이
    걸리지 않는다 (트리 깊이는 D-142 · 감독 결정 2026-12-14).

    머리 항목은 넣지 않는다 — 그 표식은 목록 앞에서 이미 낸다 (`_member`).
    """
    out: Dict[str, ir2.PageMark] = {}
    for member in group.members:
        if isinstance(member, tree.Group) or member.path == group.head:
            continue
        mark = page_mark(member)
        para = pen.source.get(member.path)
        if mark is not None and para is not None and para.text.strip():
            out[member.path] = mark
    return out


def _list_groups(root) -> Dict[str, tree.Group]:
    """바깥 목록 묶음의 머리 경로 → 그 묶음. 목록 안의 하위 목록은 넣지 않는다."""
    out: Dict[str, tree.Group] = {}

    def walk(group) -> None:
        for member in group.members:
            if not isinstance(member, tree.Group) or member.kind == "part":
                continue
            if member.kind == "list":
                out[member.head] = member
            else:
                walk(member)

    walk(root)
    return out


def _cut(blocks, groups: Dict[str, tree.Group],
         pen: _Pen) -> List[ir2.Block]:
    """가운데 항목이 쪽을 연 목록을 그 항목 앞에서 끊고 쪽 표식을 사이에
    둔다 (D-160). 끊을 항목은 `_openers` 가 고른다.

    **문서 맨 위 블록의 목록만 끊는다** — 목록은 `src`(묶음 머리)로 IR₁
    묶음을 찾는다. 상자 항목 안 · 표 칸 안의 목록은 맨 위 블록이 아니다.

    **번갈아 쓰기(`_alternate` · D-147) 뒤에 끊는다.** 끊은 조각은 한 목록이
    받은 글머리 표지를 그대로 가진다 — 끊은 뒤에 번갈아 쓰면 뒤 조각이 쪽
    표식 뒤라 앞 목록과 견주지 않고 처음 표지로 돌아가, 항목 줄의 글자가
    바뀐다. 항목은 `list_node` 가 한 번에 만든 그대로이므로 번호 목록도 제
    번호부터 잇는다. 뒤 조각의 `src` 는 그 첫 항목이다.
    """
    out: List[ir2.Block] = []
    for block in blocks:
        group = (groups.get(block.src) if isinstance(block, ir2.List)
                 else None)
        opens = _openers(group, pen) if group is not None else {}
        if not opens:
            out.append(block)
            continue
        items: List[object] = []
        src = block.src
        for entry in block.items:
            mark = (opens.get(entry.src) if isinstance(entry, ir2.ListItem)
                    else None)
            if mark is not None:
                if items:
                    out.append(ir2.List(items=tuple(items), src=src))
                out.append(mark)
                items, src = [], entry.src
            items.append(entry)
        if items:
            out.append(ir2.List(items=tuple(items), src=src))
    return out


def _told(blocks: List[ir2.Block]) -> List[ir2.Block]:
    """앞 표식이 이미 알린 쪽만 다시 알리는 **내용 없는 표식**을 뺀다 (D-175).

    내용 없는 표식은 뒤에 다음 표식(또는 문서 끝)까지 E 가 찍는 글이 없는
    표식이다 — 출력 없는 블록(빈 문단)이 쪽을 열면 생긴다. 그 표식이 알리는
    쪽이 모두 앞 표식들(범위 표식 포함)이 이미 알린 쪽이면 새 사실이 없으므로
    내지 않는다 — 걸친 블록의 범위 표식이 그 끝 쪽을 이미 알린 자리다. 앞이
    알리지 않은 쪽의 내용 없는 표식은 남긴다 — 그 쪽을 알리는 줄이 그것뿐이다.
    뒤에 글이 있는 표식도 남긴다 — 그 글이 시작하는 쪽을 알린다.

    **표식을 묶지 않는다** (D-108 그대로) — 범위 표식은 블록 하나가 걸친
    쪽이다. 내용 없이 지나간 쪽을 다음 블록의 쪽과 한 범위로 합치면 그 뜻이
    넓어진다. 쪽 라벨 · 경계 · 쪽 수는 그대로이고 표식 줄만 빠진다.

    "찍는 글이 없다" 는 E 가 그 블록을 찍은 글자로 본다 (`_printed`) — E 는
    글자 없는 블록을 건너뛴다. 끊은 목록(`_cut` · D-160) 뒤에 본다 — 목록을
    끊으며 넣은 표식도 표식이다.
    """
    out: List[ir2.Block] = []
    told = 0                    # 앞 표식들이 알린 가장 뒤 쪽
    for at, block in enumerate(blocks):
        if isinstance(block, ir2.PageMark):
            if block.last <= told and _bare(blocks, at + 1):
                continue
            told = max(told, block.last)
        out.append(block)
    return out


def _bare(blocks: List[ir2.Block], start: int) -> bool:
    """`start` 부터 다음 표식(또는 문서 끝)까지 E 가 찍는 글이 없는가."""
    for block in blocks[start:]:
        if isinstance(block, ir2.PageMark):
            return True
        if _printed([block])[0].strip():
            return False
    return True


def page_mark(node) -> Optional[ir2.PageMark]:
    """쪽 표식. 걸친 블록은 범위다. **자신의 속성만 본다.**

    `page` 속성은 Materialize 가 **쪽을 여는 블록에만** 실었다 (D-35).
    그래서 "속성이 있으면 낸다" 로 끝나고 이웃 노드를 견주지 않는다 —
    D-05 의 폴드 원칙이다.

    **두 쪽 이상에 걸친 블록은 범위로 낸다** (D-35 보강 · 사용자 결정
    2026-12-09). 그 범위가 `page_span`(`시작-끝`)이다. 범위를 내면 블록
    **안에서만** 지나간 쪽이 출력에 남는다 — 전에는 번호가 건너뛴 자리로만
    보였다.

    `page` 가 없으면 **내지 않는다.** `page_span` 만 있는 블록은 쪽이 오르지
    않은 블록이고, 그 쪽의 표식은 그 쪽을 연 앞 블록이 이미 냈다 — 여기서
    내면 같은 쪽이 두 번 나간다.

    셀 안 문단에는 이 속성이 붙지 않으므로(본문 블록 `body[N]` 과 블록
    `Sdt` 의 안쪽 첫 노드에만 붙는다 — F-113) 표 안에서는 나오지 않는다.
    """
    page = _attr(node, "page") if node is not None else ""
    if not page:
        return None
    first, _, last = (_attr(node, "page_span") or page).partition("-")
    return ir2.PageMark(first=int(first), last=int(last or first),
                        src=node.path)


def heading(node, body: List[ir2.Inline], number: str,
            pen: _Pen) -> ir2.Heading:
    """제목. **수준을 정하는 자리는 여기 하나다.**

    부르는 곳은 `paragraph` 하나다. 꺼낸 전폭 행의 제목(F-30 · D-74)도
    이제 IR₁ 에서 표 밖의 본문 제목이라(D-146) 같은 자리를 지난다 — 전에는
    `_data_table` 이 따로 불렀고, 두 곳이 따로 세면 한쪽만 고쳐진다 (F-30
    이 바로 그 꼴이었다).

    `#` 개수는 **1 + IR₁ 절 깊이**다 — 본문 제목은 `##` 부터이고 문서
    제목(`title`)만 `#` 이다 (D-128 · D-132 · D-133). 선언 수준을 옮기지
    않는다 — 깊이를 옮겨야 출력을 다시 읽은 절 트리가 IR₁ 절 트리와 같다.

    6 을 넘으면 6 으로 접힌다 (D-124). Markdown 에 `#` 이 여섯까지만
    있으므로 접는 것 자체는 피할 수 없다. D-63 (a)② 가 요구한 것은
    **조용히 접지 않는 것**이므로 `pen.folded` 에 (경로, 접기 전 개수)를
    적는다 (D-85) — 적는 자리도 여기 하나다.
    """
    raw = 1 if node.tag == "title" else 1 + pen.depth[node.path]
    level = min(6, raw)
    if raw > 6:
        pen.folded.append((node.path, raw))
    # **번호가 있으면 앞에 붙인다** (S-2). `1.1.2 측정 방법` 처럼 번호가
    # 제목의 일부로 읽히게 한다 — 번호는 꾸밈이 아니라 내용이다
    if number:
        body = [ir2.Text(text="%s " % number)] + list(body)
    return ir2.Heading(level=level, inlines=tuple(_merged(body)),
                       src=node.path)


def paragraph(node, pen: _Pen) -> List[ir2.Block]:
    """문단 하나. 그림과 글자가 함께면 **두 블록**으로 낸다 (§2-16).

    **쪽 표식은 붙이지 않는다** — 부르는 쪽(`_member`)이 앞에 붙인다.
    여기에 `return` 이 여럿이라 각각에 붙이면 하나를 빠뜨린다 (실측으로
    겪었다). 목록 항목과 이어 붙이는 행(`_row`)은 붙이지 않는다 — 표식이
    항목의 글자 자리를 차지한다.

    차트는 `_chart` 가 내린 블록 하나다 — 표가 있으면 `UnloweredGlue` 이고
    블록 자리에서 풀린다 (`_flat`).

    **줄 머리 이스케이프는 하지 않는다** — E 가 블록의 자리를 보고 한다.
    """
    para = pen.source.get(node.path)
    if para is None:
        return []
    shots = _pictures(para)
    alt = _attr(node, "alt")
    if _attr(node, refined.JOIN_PREV):
        # **묶음의 뒤 문단** (D-158) — 글자는 앞 문단이 제목 줄에 이었다.
        # 그림은 그 줄 뒤의 그림 문단이다 (F-3)
        return _after_line(node, shots, alt, pen)
    body = _squeeze(_inline(para.inlines, pen, False))
    # 묶음의 앞 문단이면 뒤 문단의 글자 — 제목 줄 · 굵은 문단에 잇는다
    tail = _attr(node, refined.JOIN_NEXT)
    after = pen.source.get(tail) if tail else None
    rest = (_unmark(_squeeze(_inline(after.inlines, pen, False)))
            if after is not None else None)
    pointer = _attr(node, "ref_label")
    if pointer:
        body = _strip(_merged(
            body + [ir2.Text(text=" (중첩 표 %s 참조)" % pointer)]))

    if node.tag == "caption":
        after = _after_line(node, shots, alt, pen)
        if not body:
            return after
        # **겹치지 않는다.** 캡션 문단은 Word 에서 이미 굵은 경우가 많고
        # 그대로 감싸면 `****…****` 가 된다. 정답지는 표 캡션을 굵게 한
        # 번, 그림 캡션을 기울임 한 번만 쓴다 (`L1_naive:32 · 57`). 표 캡션은
        # `_strong` 이 감싼다 — 일부만 굵은 런도 풀어 `****Table 2**: …**`
        # 가 되지 않는다 (F-119)
        line = _unmark(body)
        made = (_strong(line) if node.detail == "table"
                else ir2.Emph(inlines=tuple(line)))
        return [ir2.Paragraph(inlines=(made,), src=node.path)] + after

    if node.tag == "title" or node.path in pen.depth:
        # **구조적 굵게를 벗긴다.** `#` 가 이미 제목을 말한다. 정답지도
        # `#### 4.2.1 시험 장비` 로 적는다 (`L1_spec02:123`, 원문은 굵다)
        line = _unmark(body)
        if rest is not None:
            line = _paired(line, rest, tail)
        return ([heading(node, line, pen.number_of(node.path), pen)]
                if body else []) + _after_line(node, shots, alt, pen)
    if node.tag == "heading":
        # **절을 열지 않은 제목** — 글자가 없다 (D-132). `#` 으로 내지 않는다.
        # 글자 아닌 인라인만 있으면 문단으로 낸다 — 제목으로 내면 출력의
        # 절 트리에 IR₁ 에 없는 절이 생긴다
        return ([ir2.Paragraph(inlines=tuple(_unmark(body)), src=node.path)]
                if body else []) + _after_line(node, shots, alt, pen)
    if refined.is_weak(node):
        # **약한 제목 후보는 굵은 문단이다** (D-155) — 절을 열지 않고 글자
        # 전체를 `Strong` 으로 감싼다. 이미 전부 굵으면 겹치지 않는다 —
        # `_bolded` 가 줄 전체를 감싼 강조를 벗기고 감싼다 (칸 안 제목과 같은 꼴).
        # 약한 묶음은 두 문단의 글자를 한 줄에 이어 감싼다 (D-158)
        made = (_bolded(body) if rest is None
                else [_strong(_paired(_unmark(body), rest, tail))])
        return ([ir2.Paragraph(inlines=tuple(made), src=node.path)]
                if body else []) + _after_line(node, shots, alt, pen)

    # **떠 있지 않은 그림은 글자와 한 줄에 둔다.** 정답지가
    # `![](media/img005.png) 공기 누설 시험기 …` 로 적는다
    # (`L1_spec02:125`). 인라인 그림은 글 흐름 **안**에 있다는 선언이므로
    # 블록으로 떼면 그 선언을 버리는 것이다
    if (body and shots and not _attr(node, "anchor")
            and all(isinstance(x, ir0.Drawing) and not x.anchored
                    for x in shots)):
        # 글자가 그림 뒤에 오므로 **줄 머리가 아니다** — E 가 피하지 않는다.
        # 피하면 목록 표지로 읽힐 자리가 아닌데 `1\. ` 이 출력에 남는다
        # (D-05 의 위치 문맥)
        inlines: List[ir2.Inline] = []
        for shot in shots:
            inlines.append(ir2.Image(url=pen.image(shot.target), alt=alt))
            inlines.append(ir2.Text(text=" "))
        return [ir2.Paragraph(inlines=tuple(_merged(inlines + body)),
                              src=node.path)]

    math = _math_block(para, node.path)
    if math is not None:
        return [math]

    # **인용은 서식이다.** 구조를 바꾸지 않는다 — 줄 머리에 `> ` 를 붙일
    # 뿐이고 블록의 자리는 그대로다. 근거: `L1_spec02:29 · 121` ·
    # `L1_naive:151`. 라벨은 DQ 가 붙였다.
    # **줄 전체를 감싼 강조를 벗긴다.** `> ` 가 이미 인용을 말한다.
    # 정답지도 `> "모듈은…"` 으로 적는다 (`L1_naive:151`, 원문은 기울임).
    # 제목과 머리행에서 쓴 것과 같은 규칙이다. 그림 블록은 `![` 로
    # 시작하고 `)` 로 끝나므로 벗길 것이 없다
    #
    # 벗긴 뒤 줄 머리가 새로 드러나도(`**- 항목**` → `- 항목`) E 가 그 자리를
    # 피한다 (F-79)
    quote = node.tag == "quote"
    pieces: List[ir2.Block] = []
    for shot in shots:
        if isinstance(shot, ir0.Chart):
            pieces.append(_chart(shot, quote, node.path))
        else:
            pieces.append(ir2.Paragraph(
                inlines=(ir2.Image(url=pen.image(shot.target), alt=alt),),
                src=node.path))
    blocks = pieces
    if body:
        line = ir2.Paragraph(
            inlines=tuple(_unmark(body) if quote else body),
            src=node.path)
        # `anchor = after_text`(떠 있는 그림이 든 문단)면 **화면 차례**다
        # (D-166) — 첫 글자(공백 아닌 글자)보다 앞에 놓인 그림은 글자 줄
        # 앞, 그 밖은 글자 줄 뒤. 그림마다 가르고 글자 줄은 끊지 않는다.
        # 차례는 IR₀ 인라인에서 읽는다 — M3 는 문단 안의 차례를 받지 않는다.
        # 그 밖은 IR₀ 순서를 따른다
        lead = len(pieces)
        if _attr(node, "anchor") == "after_text":
            lead = 0
            for item in para.inlines:
                if ir0.text_of(item).strip():
                    break
                if item in shots:
                    lead += 1
        blocks = pieces[:lead] + [line] + pieces[lead:]
    if quote:
        return [ir2.BlockQuote(blocks=tuple(_flat([one])), src=node.path)
                for one in blocks]
    return blocks


def _after_line(node, shots, alt: str, pen: _Pen) -> List[ir2.Block]:
    """제목 · 캡션 문단 안의 그림 — 그 줄 **바로 뒤의** 그림 문단 (F-3).

    제목 줄과 캡션 줄에는 그림 문법을 넣지 않는다 — 넣으면 절 경로와 캡션
    글이 그림 문법으로 더럽혀진다. 그렇다고 버리면 그림이 출력에서 사라지고
    미디어도 내보내지 않는다. 그래서 원문에서 그림이 글 앞에 있어도 줄
    뒤에 둔다. 글자가 없어 줄이 없으면 그 자리의 그림 문단만 남는다.
    alt 는 그림 문단 규칙 그대로다(`alt` 속성).

    **차트는 내지 않는다.** 차트는 그림 문단이 아니라 제목 줄과 표다
    (`_chart`) — 이 자리에서 그 꼴은 아직 정하지 않았다.
    """
    return [ir2.Paragraph(
        inlines=(ir2.Image(url=pen.image(shot.target), alt=alt),),
        src=node.path) for shot in shots if isinstance(shot, ir0.Drawing)]


def _chart(chart: ir0.Chart, quote: bool, src: str) -> ir2.Block:
    """차트 캐시를 제목 줄과 표로. **정답지가 없다** (`emitter.md` §3 Q4).

    표가 있으면 제목 줄과 표를 `UnloweredGlue` 하나로 묶는다 — 지금 출력이
    둘을 **한 블록**으로 낸다 (`ir2.UnloweredGlue` 참조).

    **인용 안에서는 줄 전체를 감싼 강조를 벗긴다** (`paragraph` 의 `own`).
    그 벗기기가 차트 블록 **전체**에 걸리므로 벗겨지는 것은 표가 없을 때
    (블록이 제목 줄뿐일 때)뿐이다 — 표가 있으면 블록이 `|` 로 끝나 벗길
    것이 없다. 그 규칙을 그대로 옮긴다.
    """
    title = (chart.title or "").strip()
    text = ir2.Text(text="[차트] %s" % title if title else "[차트]")
    if quote and not chart.series:
        return ir2.Paragraph(inlines=(text,), src=src)
    head = ir2.Paragraph(inlines=(ir2.Strong(inlines=(text,)),), src=src)
    if not chart.series:
        return head
    cats: List[str] = []
    for one in chart.series:
        if one.cat is not None and one.cat.points:
            cats = [str(p.value) for p in one.cat.points]
            break
    names = [(s.name or "계열%d" % (n + 1)) for n, s in
             enumerate(chart.series)]
    depth = max([len(cats)] + [len(s.val.points) if s.val else 0
                               for s in chart.series])
    rows = []
    for index in range(depth):
        row = [cats[index] if index < len(cats) else ""]
        for one in chart.series:
            points = one.val.points if one.val else ()
            row.append(str(points[index].value) if index < len(points) else "")
        rows.append(_text_row(row))
    table = ir2.Table(align=("",) * (len(names) + 1),
                      head=_text_row(["범주"] + names),
                      rows=tuple(rows), src=src)
    return ir2.UnloweredGlue(blocks=(head, table), src=src)


def _text_row(values) -> ir2.Row:
    """글자 열을 표의 행으로 — 차트 캐시의 값이다. `|` 는 E 가 피한다."""
    return ir2.Row(cells=tuple(_cell([ir2.Text(text=value)] if value else [])
                               for value in values))


def _cell(inlines, src: str = "") -> ir2.Cell:
    """판단이 끝난 칸 인라인 → `Cell`. 빈 칸은 인라인이 없다.

    `src` 는 원점 칸 경로다 — 병합으로 되풀이한 칸은 모두 같은 원점을
    가리킨다 (D-136). 차트 캐시의 칸처럼 IR₀ 칸이 없으면 빈 값이다.
    """
    return ir2.Cell(inlines=tuple(inlines), src=src)


_TAG = re.compile(r"^\((\d+)\)$")


def _math_block(para: ir0.Paragraph, src: str) -> Optional[ir2.MathBlock]:
    """수식 **하나와 식 번호**뿐인 문단 → `MathBlock`.

    근거: 정답지가 `$$\\sigma = \\frac{F}{A} \\tag{1}$$` 로 적는다
    (`L2_math:132`). 원문은 인라인 수식 + 탭 + `(1)` 이고, 번호를 버리면
    식을 참조할 수 없다.

    **글자 모양으로 판정하지 않는다** — 문단의 **구성**을 본다. 수식 하나,
    괄호 안 숫자 하나, 그 밖에는 빈 런과 탭뿐이어야 한다.
    """
    maths = [x for x in para.inlines if isinstance(x, ir0.Math)]
    if len(maths) != 1:
        return None
    rest = []
    for item in para.inlines:
        if isinstance(item, (ir0.Math, ir0.Tab)):
            continue
        if isinstance(item, ir0.Run):
            if item.text.strip():
                rest.append(item.text.strip())
            continue
        return None                    # 그림·링크 등이 섞였다
    if len(rest) != 1:
        return None
    found = _TAG.match(rest[0])
    if not found:
        return None
    tex = omml.to_latex(maths[0].xml)
    return (ir2.MathBlock(tex=tex, tag=found.group(1), src=src)
            if tex else None)


# GFM 순서 표지로 쓸 수 있는 번호 글자 — 아라비아 숫자 1~9자리 뒤에 `.` 또는
# `)` (CommonMark 의 순서 목록 표지). 이 꼴만 그대로 표지로 쓴다 (D-137)
_ORDERED = re.compile(r"[0-9]{1,9}[.)]")


def _numbered(number: str, blocks, src: str) -> List[ir2.Block]:
    """번호 글자를 항목 **내용 맨 앞**에 둔다 (D-137 · `- 가. 점검한다`).

    첫 블록이 문단이면 그 인라인 앞에, 아니면 번호 글자만 든 문단을 앞에
    둔다. 내용 줄 머리의 이스케이프는 E 가 한다.
    """
    first = blocks[0]
    if isinstance(first, ir2.Paragraph):
        head = ir2.Paragraph(inlines=tuple(_merged(
            [ir2.Text(text=number + " ")] + list(first.inlines))),
            src=first.src)
        return [head] + list(blocks[1:])
    return ([ir2.Paragraph(inlines=(ir2.Text(text=number),), src=src)]
            + list(blocks))


def _steady(items: List[object]) -> List[object]:
    """번호가 첫 값에서 1씩 늘지 않는 순서 목록은 **모든 항목**을 D-137 꼴로
    바꾼다 (D-167).

    CommonMark 는 순서 목록의 **첫 번호만** 시작값으로 읽고 뒤 항목을 1씩
    다시 매긴다. 틈(`6.` 다음 `8.`) · 되풀이 · 줄어듦이 있는 번호를 순서
    표지로 두면 렌더러 · 파서를 거치며 바뀐다 — 그 목록은 번호를 표지가
    아니라 항목 내용 맨 앞의 글자로 둔다. 틈 뒤 항목만 바꾸면 한 목록 안에서
    표지 종류가 바뀌어 목록이 갈린다. 1씩 느는 목록은 시작값이 1 이
    아니어도 그대로다 — CommonMark 가 시작값을 지킨다.
    """
    values = [int(entry.marker[:-1]) for entry in items
              if isinstance(entry, ir2.ListItem)
              and _ORDERED.fullmatch(entry.marker)]
    if all(value == values[0] + k for k, value in enumerate(values)):
        return items
    out = []
    for entry in items:
        if (isinstance(entry, ir2.ListItem)
                and _ORDERED.fullmatch(entry.marker)):
            entry = dataclasses.replace(entry, marker="-", blocks=tuple(
                _numbered(entry.marker, entry.blocks, entry.src)))
        out.append(entry)
    return out


def list_node(group: tree.Group, pen: _Pen,
              notes: Dict[NoteKey, str]) -> ir2.List:
    """목록 묶음 → `List`. **표지를 고르는 자리는 여기다** — 들여쓰기는 E 다.

    하위 목록은 **앞서 낸 항목**의 블록이 된다 — E 가 그 항목의 표지 폭만큼
    들여 찍는다. 낸 항목이 없는데 나온 하위 목록은 붙을 항목이 없으므로
    `ir2.UnloweredNest` 로 둔다. 폭은 마지막에 낸 표지(없으면 `-`)의
    폭이다 — 지금 출력의 꼴이다.

    IR₁ 은 하위 목록을 늘 항목 뒤에 둔다 (D-142). 그래도 여기에 온다 —
    앞 항목이 모두 **낸 블록이 없는**(글자도 그림도 없는) 번호 문단이면
    `paragraph` 가 그 항목을 내지 않는다. 그 하위 목록의 자리는 아직
    정하지 않았다.
    코퍼스에 나오면 그때 정한다 — 후보는 D-142 원칙대로 부모 수준으로 올리기.

    `notes` 는 목록 안의 목록 아닌 묶음을 내릴 때 넘긴다 (`_member`).
    """
    items: List[object] = []
    mark = "-"
    for member in group.members:
        if isinstance(member, tree.Group):
            if member.kind != "list":
                # **목록 안의 목록 아닌 묶음** — 그 블록을 들여쓰기 없이
                # 목록 블록에 한 줄씩 붙인다. GFM 목록 노드에 못 담는 꼴이고,
                # 꼴을 바꾸는 것은 판단 변경이다 (Q-90b). IR₁ 의 목록 묶음은
                # 항목과 목록만 담으므로(`tree._nest_list`) 지금 트리에서는
                # 오지 않는다
                items.extend(_member(member, pen, notes))
                continue
            inner = list_node(member, pen, notes)
            if items and isinstance(items[-1], ir2.ListItem):
                items[-1] = dataclasses.replace(
                    items[-1], blocks=items[-1].blocks + (inner,))
            else:
                items.append(ir2.UnloweredNest(width=len(mark + " "),
                                               inner=inner,
                                               src=member.head))
            continue
        blocks = paragraph(member, pen)
        if not blocks:
            continue
        # **계산한 번호 글자를 그대로 쓴다** (S-2). Markdown 이 다시
        # 번호를 매기는 `1.` 표지를 쓰지 않는다 — `3)` 은 CommonMark 에서
        # 시작 번호가 3 인 목록이라 값이 보존된다. 번호가 1씩 늘지 않는
        # 목록은 끝에서 `_steady` 가 모든 항목을 D-137 꼴로 바꾼다 (D-167).
        #
        # 글머리표는 지금처럼 `-` 다. **번호 글자가 없으면**(라벨이 없거나
        # 보이지 않는 번호 — `none` 수준 · 빈 `lvlText`) 순서 표지를 세어
        # 지어내지 않는다 — 원문에 없는 번호다. 표지는 글머리표 `-` 이고
        # 내용은 그대로다 (D-164)
        got = pen.numbers.get(member.path)
        number = got.text if got is not None else ""
        if member.detail != "ordered" or not number:
            mark = "-"
        elif _ORDERED.fullmatch(number):
            mark = number
        else:
            # **GFM 순서 표지가 아닌 번호 글자는 내용 맨 앞에 둔다** (D-137).
            # 표지로 두면 GFM 이 목록으로 읽지 못해 평문이 된다. 표지는
            # 글머리표 `-` 이고, 이웃한 글머리 목록이면 `_alternate` 가
            # 바꾼다 (D-147)
            blocks = _numbered(number, blocks, member.path)
            mark = "-"
        items.append(ir2.ListItem(marker=mark, blocks=tuple(blocks),
                                  src=member.path))
    return ir2.List(items=tuple(_steady(items)), src=group.head)


# 글머리 목록의 표지. `list_node` 는 앞의 것을 쓰고, 이웃한 글머리 목록은
# 둘을 번갈아 쓴다 (D-147)
BULLETS = ("-", "*")


def _alternate(blocks) -> List[ir2.Block]:
    """이웃한 글머리 목록은 **앞 목록과 다른 글머리 글자**를 쓴다 (D-147).

    CommonMark 는 빈 줄로 떨어진 두 목록이라도 글머리 글자가 같으면 **한
    목록**으로 읽고, 글자가 바뀌면 새 목록을 연다. 그래서 바로 앞 형제가
    글머리 목록인 글머리 목록은 `-` 다음 `*`, `*` 다음 `-` 를 쓴다 —
    목록 경계가 출력에 남는다.

    같은 컨테이너의 형제 사이만 본다 — 문서 본문 · 항목 안 · 인용 안.
    번호 목록끼리는 다루지 않는다 — 구분자를 바꾸면 번호 글자가 바뀐다.
    항목이 없는 목록은 찍히지 않으므로 사이로 치지 않는다. 그 밖의 블록은
    ℓ 이 찍을 글자가 있을 때만 만든다.
    """
    out: List[ir2.Block] = []
    last = ""                      # 바로 앞 형제가 글머리 목록이면 그 글자
    for block in blocks:
        block = _inside(block)
        if isinstance(block, ir2.List) and not block.items:
            out.append(block)
            continue
        if isinstance(block, ir2.List):
            if last and _bullet(block.items[0]) == last:
                block = _rebullet(block, "*" if last == "-" else "-")
            last = _bullet(block.items[-1])
        else:
            last = ""
        out.append(block)
    return out


def _bullet(entry) -> str:
    """목록 칸 하나가 글머리 항목이면 그 표지, 아니면 빈 값."""
    if isinstance(entry, ir2.ListItem) and entry.marker in BULLETS:
        return entry.marker
    return ""


def _rebullet(block: ir2.List, mark: str) -> ir2.List:
    """그 목록의 글머리 항목 표지를 `mark` 로 바꾼다. 번호 항목은 그대로다."""
    return dataclasses.replace(block, items=tuple(
        dataclasses.replace(entry, marker=mark) if _bullet(entry) else entry
        for entry in block.items))


def _inside(block):
    """블록 안의 컨테이너(항목 · 인용)에도 `_alternate` 를 건다."""
    if isinstance(block, ir2.BlockQuote):
        return dataclasses.replace(
            block, blocks=tuple(_alternate(block.blocks)))
    if not isinstance(block, ir2.List):
        return block
    items = []
    for entry in block.items:
        if isinstance(entry, ir2.ListItem):
            entry = dataclasses.replace(
                entry, blocks=tuple(_alternate(entry.blocks)))
        elif isinstance(entry, ir2.UnloweredNest):
            entry = dataclasses.replace(entry, inner=_inside(entry.inner))
        items.append(entry)
    return dataclasses.replace(block, items=tuple(items))


# ── 표 ──────────────────────────────────────────────────────────────────


def _table(group: tree.Group, pen: _Pen,
           notes: Dict[NoteKey, str]) -> List[ir2.Block]:
    """표 묶음 하나 — **표로 남는 표**다 (D-91).

    풀리는 표(격자 · 키-값 표 · 풀리는 퇴화 표)는 IR₁ 이 이미 풀었다 — 표
    묶음이 없고 캡션과 칸의 내용이 바깥 열에 놓인 순서대로 있다 (D-145).
    그래서 여기서는 표로 낼지 풀지를 다시 묻지 않는다.
    """
    head = next((m for m in group.members
                 if not isinstance(m, tree.Group) and m.path == group.head),
                None)
    # **캡션을 앞뒤로 가른다.** 표가 한 블록이라 그 바깥에 둘 자리가 앞
    # 또는 뒤뿐이기 때문이다 (F-78 · D-92 — 표로 나가는 퇴화 표도 여기 온다)
    #
    # 가르는 것은 **표 자신의 캡션**(칸 밖에서 표를 가리키는 것)뿐이다. 칸
    # 안의 캡션 문단은 칸 글자이고 `_data_table` 이 칸에서 낸다 — 표 캡션
    # 으로 한 번 더 내면 같은 글자가 두 번 나간다 (F-87)
    captions = [m for m in group.members
                if not isinstance(m, tree.Group) and m.tag == "caption"
                and not _in_cell(m.path, group.head)]
    # **배치된 순서**로 가른다. 경로 번호로 보면 Materialize 의 M2′ 가
    # 옮긴 것을 무시한다 — 실측으로 `표 2` 캡션이 표 뒤로 밀렸다
    order = [m.path for m in group.members if not isinstance(m, tree.Group)]
    head_at = order.index(group.head) if group.head in order else 0
    before = [m for m in captions if order.index(m.path) < head_at]
    after = [m for m in captions if m not in before]
    # 표 노드는 `paragraph` 를 거치지 않으므로 여기서 낸다. **묶음 안에
    # 없으면** 앞 토막을 꺼낸 표다 — 표 노드 잎이 이미 냈다 (D-146).
    # 표 앞에 나가는 캡션과 표는 한 묶음이다 — 둘 이상이 쪽을 열면 표식을
    # 하나로 합친다 (`_bundled` · F-112)
    marks = [mark for mark in ([page_mark(m) for m in before]
                               + ([page_mark(pen.node.get(group.head))]
                                  if head is not None else []))
             if mark is not None]
    if len(marks) > 1:
        out: List[ir2.Block] = [_bundled(marks)]
        for item in before:
            out.extend(paragraph(item, pen))
    else:
        out = _marked(pen.node.get(group.head)) if head is not None else []
        for item in before:
            out.extend(_member(item, pen, notes))
    label = _nested_label(head) if head is not None else None
    if label is not None:
        out.append(label)
    out.extend(_data_table(group, pen))
    for item in after:
        out.extend(_member(item, pen, notes))
    return out


def _bundled(marks: List[ir2.PageMark]) -> ir2.PageMark:
    """캡션과 표의 묶음이 낼 표식 하나 (F-112).

    묶음 앞에 나가는 캡션과 표가 **둘 다** 쪽을 열면 표식이 묶음 앞에 둘
    선다 — 표의 것을 캡션 앞에 내므로 캡션이 앞 쪽이면 표식 차례가 줄었다
    (캡션이 2쪽을 열고 표가 3~4쪽이면 `[Page_3-4]` 다음 `[Page_2]`). 그래서
    하나로 합친다 — **가장 앞 쪽부터 가장 뒤 끝 쪽까지**다. 캡션이 표
    아래에서 옮겨진 묶음도 같다. 한 블록만 쪽을 열면 부르지 않는다 — 다른
    블록의 쪽은 앞에서 이미 표식을 받았으므로 범위에 넣으면 같은 쪽이 두 번
    나간다.

    `src` 는 가장 앞 쪽을 연 블록이다.
    """
    first = min(marks, key=lambda mark: mark.first)
    return dataclasses.replace(first, last=max(mark.last for mark in marks))


def _in_cell(path: str, table: str) -> bool:
    """그 경로가 이 표의 칸 안인가 — 표 경로 뒤가 `.rNcM` 으로 이어진다."""
    return path.startswith(table) and bool(_CELL.match(path[len(table):]))


def _nested_label(head) -> Optional[ir2.Paragraph]:
    """중첩 표의 라벨 (`emitter.md` §2-17). 원점 정보가 없으면 없다."""
    seq = _attr(head, "origin_seq")
    if not seq:
        return None
    number = _attr(head, "origin_number")
    bits = [_attr(head, "origin_row"), _attr(head, "origin_col")]
    tail = " · ".join([x for x in ["표 %s" % number if number else ""]
                       + bits if x])
    name = ir2.Strong(inlines=(ir2.Text(
        text="중첩 표 %s" % ("%s-%s" % (number, seq) if number else seq)),))
    inlines: List[ir2.Inline] = [name]
    if tail:
        inlines.append(ir2.Text(text=" (%s)" % tail))
    return ir2.Paragraph(inlines=tuple(inlines), src=head.path)


def _data_table(group: tree.Group, pen: _Pen) -> List[ir2.Block]:
    """데이터 표. **가장자리 행을 뺀 나머지**를 표 하나로 낸다 (D-48).

    맨 앞·맨 뒤의 전폭 행은 표에 넣지 않는다 — 꺼내는 행(`r1_cut`)은 IR₁
    이 표 묶음 앞 · 뒤에 두었고(D-146 · `_edge_row` 가 낸다), 버리는 행
    (`r1_drop`)은 낼 글자가 없다. 사이에서는 자르지 않으므로 표가 **하나로**
    남는다. 조각 단위 계산도 사라져 논리 열은 다시 표 단위다 (A-1 · D-39).

    **나뉜 표**(D-130)는 조각마다 표 묶음이 하나이고 묶음이 담는 행을
    밝힌다(`group.rows`) — 그 행만 표 하나로 낸다. 멤버 경로에서 행을 다시
    추리지 않는다. 논리 열 · 머리 · 빈 머리 행 · 글자 한 번 · 병합 반복은
    표 하나에 쓰는 규칙 그대로다 (`_segment` — 논리 열은 그 행만으로).

    **어느 행을 표로 내고 칸이 어느 자리를 덮는지는 M 이 정했다** — 표
    묶음의 병합 원형(`group.layout` · D-136)이다. ℓ 은 덮는 자리를 IR₀ 의
    `gridSpan` · `vMerge` 에서 다시 재지 않는다 — 전폭 행에서 글자를 남길
    첫 칸만 `_first_cell`(정규형 격자)로 읽는다 (Q-43).
    """
    table = pen.tables.get(group.head)
    if table is None or group.layout is None:
        return []
    node = pen.node.get(group.head)
    once = set(_marks(_r1(node), "r1_keep"))
    return _segment(table, group.layout, once, pen, group.head,
                    _attr(node, "head_src"))


# 원점 칸 경로의 끝 — `body[15].r45c1` → 행 45
_ORIGIN = re.compile(r"\.r(\d+)c\d+$")


def _placed(table: ir0.Table, layout: tree.Layout, owner: str
            ) -> Tuple[List[List[Optional[ir0.Cell]]], List[List[str]]]:
    """원형을 자리 격자로 — `(값을 낼 원점 칸, 원점 경로)` 두 벌.

    덮는 칸마다 원점 값을 되풀이한다 (D-123 · D-136). 다만 **그림이 든
    원점은 아래 행으로 되풀이하지 않는다** (D-39) — 그림은 레코드를
    완결시키는 값이 아니다. 그 자리는 비운다(`None`). 같은 행 안(가로)은
    되풀이한다.

    **원점 경로는 원형이 덮는 자리 전부에 단다** — 비운 그림 칸 아래도,
    글자를 한 번만 내는 전폭 행의 나머지 칸도 그 원점이 덮는 자리다. 칸의
    `src` 가 이것이다 (회의록 §7-5 결정 8 의 주의 2 — 되풀이한 칸은 모두 같은
    원점을 가리킨다). 덮는 칸이 없는 자리는 빈 값이다.
    """
    cells: Dict[str, ir0.Cell] = {}
    for r, row in enumerate(table.rows):
        for c, cell in enumerate(row.cells):
            cells["%s.r%dc%d" % (owner, r, c)] = cell
    at = {row: place for place, row in enumerate(layout.lines)}
    out: List[List[Optional[ir0.Cell]]] = [
        [None] * layout.width for _ in layout.lines]
    src: List[List[str]] = [[""] * layout.width for _ in layout.lines]
    for merge in layout.merges:
        cell = cells[merge.origin]
        top = int(_ORIGIN.search(merge.origin).group(1))
        for row in range(merge.rows[0], merge.rows[1] + 1):
            if row not in at:
                continue
            for column in range(*merge.cols):
                src[at[row]][column] = merge.origin
            if row != top and _picture_cell(cell):
                continue                      # 그림 칸 아래 (D-39)
            for column in range(*merge.cols):
                out[at[row]][column] = cell
    return out, src


def _picture_cell(cell: ir0.Cell) -> bool:
    """칸의 직속 문단에 그림 · 차트가 있는가 — **도형도 센다.**"""
    for block in cell.blocks:
        if isinstance(block, ir0.Paragraph):
            if any(isinstance(item, (ir0.Drawing, ir0.Chart))
                   for item in block.inlines):
                return True
    return False


def _segment(table: ir0.Table, layout: tree.Layout, once: set, pen: _Pen,
             owner: str, head_src: str = "") -> List[ir2.Table]:
    """원형이 밝힌 행을 GFM 표 하나로.

    논리 열은 **이 조각의 행만으로** 잡았다 (D-42 규칙 5 · 원형의 `width`).
    병합 칸은 **논리 열 기준으로 값을 반복한다** (D-39 · D-123) — 폭과
    되풀이 자리를 원형 하나에서 받는다 (`_placed`).
    """
    order = list(layout.lines)
    if not order:
        return []
    shape, src = _placed(table, layout, owner)
    if not shape or not shape[0]:
        return []
    width = len(shape[0])
    lines = []
    marks = []
    for place, line in zip(order, shape):
        cells = []
        heads = []
        for column in range(width):
            cell = line[column] if column < len(line) else None
            paths = (_cell_index(table, cell, owner)
                     if cell is not None else [])
            plain, marked = _cell_text(paths, pen) if paths else ([], None)
            cells.append(plain)
            heads.append(marked)
        if place in once:
            # 자르지 않은 전폭 행 — **글자를 한 번만** 낸다 (규칙 3 · F-21).
            #
            # 남기는 자리는 **그 행의 첫 칸**(`_first_cell`)이 놓인 열이다.
            # 0열로 고정하면 `gridBefore` 로 앞쪽이 행 밖(`·`)인 전폭 행에서
            # 0열이 비어 있어 글자가 **어느 칸에도** 남지 않는다 — 전폭 판정이
            # 행 밖 칸을 고려하므로(D-50) 전폭 행의 칸이 0열에서 시작한다는
            # 보장이 없다. 꺼내는 행(`_edge_row`)도 같은 함수로 첫 칸을 읽는다
            first = _first_cell(table, place)
            at = next((column for column in range(width)
                       if column < len(line) and first is not None
                       and line[column] is first), 0)
            cells = [cells[column] if column == at else []
                     for column in range(width)]
            heads = [heads[column] if column == at else None
                     for column in range(width)]
        lines.append(cells)
        marks.append(heads)
    _plain(lines, width)
    # **칸 안 제목의 표식은 `_plain` 뒤에 넣는다** (D-129 · `_cell_text`).
    # 벗길지는 원문의 런 서식으로 정했고, 제목이 든 칸은 그 판정과 따로
    # 제목 표식 벌을 낸다 — 제목 표식은 구조로 쓰인 굵게가 아니다
    for row, heads in zip(lines, marks):
        for column, marked in enumerate(heads):
            if marked is not None:
                row[column] = marked
    # **한 행뿐이면 머리 근거를 본다** (D-92 · 사용자 결정 2026-12-04).
    #
    #     근거 있다  `tblHeader` 또는 표 스타일 조건부의 머리 서식
    #                → 그 행을 **머리 행**으로 둔다 (지금 모양 그대로)
    #     근거 없다  → **빈 머리 행 + 데이터 행**. GFM 은 첫 행이
    #                머리글이라 그대로 내면 머리만 있고 데이터가 없다
    #
    # **가장자리 떼기 뒤에 1행이 된 표도 여기 온다** — `_data_table` 이
    # 조각마다 `_segment` 를 부르므로 조각이 1행이면 같은 규칙이 걸린다.
    # 근거는 DLA 가 판정해 attrs 로 보냈다 (D-05) — 여기서 테두리 층을
    # 다시 합성하지 않는다
    if len(lines) == 1 and not head_src:
        lines.insert(0, [[] for _ in range(width)])
        src.insert(0, [""] * width)          # IR₀ 행이 아니다 — 원점이 없다
    align = tuple("center" if _centered(table, c, shape) else ""
                  for c in range(width))
    made = [ir2.Row(cells=tuple(_cell(inlines, key)
                                for inlines, key in zip(row, keys)))
            for row, keys in zip(lines, src)]
    # **한 블록이다.** 줄 사이에 빈 줄이 들어가면 GFM 표가 끊긴다
    return [ir2.Table(align=align, head=made[0], rows=tuple(made[1:]),
                      src=owner)]


def _centered(table: ir0.Table, column: int, grid) -> bool:
    """그 열의 **모든 셀**이 `jc=center` 를 선언했는가 (`emitter.md` §2-5)."""
    seen = False
    for row in grid:
        cell = row[column] if column < len(row) else None
        if cell is None:
            continue
        for block in cell.blocks:
            if not isinstance(block, ir0.Paragraph) or not block.text.strip():
                continue
            prop = block.props.get("pPr/jc")
            if prop is None or prop.val != "center":
                return False
            seen = True
    return seen


def _plain(rows: List[List[List[ir2.Inline]]], width: int) -> None:
    """**구조로 쓰인 굵게를 벗긴다.** 머리 행과 머리 열이다.

    근거: 정답지가 `| 약어 | 정의 |`(`L1_naive:34`)와
    `| 피스톤 면적 (cm²) | 8.04 | …`(`L2_complex:66`)로 적는다. 원문은 둘 다
    굵다 — 머리행이고 머리열이라서 굵게 한 것이다.

    **균일할 때만 벗긴다.** 한 행·열의 글자 있는 칸이 전부 감싸여 있으면 그
    굵게는 구조를 말한 것이고, GFM 에서는 머리행 문법과 열 위치가 이미 그것을
    말한다. 균일하지 않으면 **뜻이 있는 강조**이므로 그대로 둔다.
    """
    def marked(cell) -> bool:
        return bool(_framed(cell))

    def filled(cell) -> bool:
        return bool(_strip(cell))

    # **모든 행**에 적용한다. 머리행이 둘인 표가 있다 — `L2_complex` 의
    # `표 1` 은 `vMerge` 로 0·1 행이 함께 머리글이고 정답지가 둘 다 벗긴다
    # (`:50 · 52`)
    for index, row in enumerate(rows):
        if any(filled(c) for c in row) \
                and all(marked(c) for c in row if filled(c)):
            rows[index] = [_unmark(c) if filled(c) else c for c in row]
    for column in range(width):
        here = [row[column] for row in rows if column < len(row)]
        if not any(filled(c) for c in here):
            continue
        if all(marked(c) for c in here if filled(c)):
            for row in rows:
                if column < len(row) and filled(row[column]):
                    row[column] = _unmark(row[column])


def _r1(node) -> Dict[str, str]:
    """표 노드가 실은 R1 조각 계획 (D-42). **Materialize 가 만든 맥락이다.**

    ℓ 은 이웃을 보지 않는다 — 자기 노드의 `attrs` 만 읽는다 (D-05).
    """
    if node is None:
        return {}
    return {key: value for key, value in node.attrs
            if key.startswith("r1_")}


def _marks(plan: Dict[str, str], key: str) -> List[int]:
    got = plan.get(key, "")
    return [int(x) for x in got.split(",") if x]


# 칸 → 그 칸이 담은 문단의 경로. `lower` 가 문서마다 비운다
_INDEX: Dict[int, List[str]] = {}


def _first_cell(table: ir0.Table, index: int) -> Optional[ir0.Cell]:
    """행 하나의 **첫 칸** — 행 밖(`·`)이 아닌 첫 격자 열을 덮은 셀.

    "그 행의 첫 칸" 을 읽는 자리는 이것 하나다 (Q-43). 남기는 전폭 행
    (`_segment`)과 꺼내는 행(`_edge_row`)이 함께 부른다 — 한쪽은 격자
    좌표로, 다른 쪽은 선언 순서(`row.cells[0]`)로 읽으면 `gridBefore` ·
    `vMerge` 에서 두 답이 갈린다. F-42 가 그 갈림에서 태어났다. 격자 열을
    셀로 잇는 것은 `canon.cell_at` 이다 (D-98) — `↑` 칸이면 원점의 셀이다.
    """
    mark, origin, width, _note, cells = canon.build_cells(table)
    for column in range(width):
        cell = canon.cell_at(mark[index], origin[index], cells, column)
        if cell is not None:
            return cell
    return None


def _cell_index(table: ir0.Table, cell: ir0.Cell, head: str) -> List[str]:
    """셀 하나가 담은 문단의 경로. **IR₀ 격자에서 유도한다.**"""
    key = id(cell)
    if key in _INDEX:
        return _INDEX[key]
    for r, row in enumerate(table.rows):
        for c, one in enumerate(row.cells):
            paths = []
            for index, block in enumerate(one.blocks):
                if isinstance(block, ir0.Paragraph):
                    paths.append("%s.r%dc%d[%d]" % (head, r, c, index))
            _INDEX[id(one)] = paths
    return _INDEX.get(key, [])


def _cell_text(paths, pen: _Pen, inside_table: bool = True
               ) -> Tuple[List[ir2.Inline], Optional[List[ir2.Inline]]]:
    """셀 하나의 인라인. 여러 문단은 `<br>` 로 잇는다 (`emitter.md` §3 Q2).

    **두 벌을 돌려준다** — `(글자, 제목 표식)`. 제목 표식은 칸 안 제목
    (`CellHeading`)을 굵게 감싼 꼴이고, 칸에 그런 제목이 없으면 `None`
    이다 (D-129). 가르는 까닭은 `_plain` 이다 — 구조로 쓰인 굵게를 벗길지는
    **원문의 런 서식**으로 정한다. 제목 표식이 그 판정에 섞이면 이웃 칸의
    굵게가 벗겨지거나 제목 표식이 도로 벗겨진다. 제목 표식 벌은 표로 남는
    칸(`_segment`)만 쓴다 — 꺼낸 행(`_edge_row`)은 표 밖이라 칸 안 제목
    규칙이 걸리지 않는다 (D-146).

    `inside_table` 은 문단 **안** 줄바꿈(`w:br`)의 꼴이다 (`_inline`). 표
    밖에 놓이는 칸 글(꺼낸 행 · 사이 행)은 본문 문단의 규칙을 따른다 —
    `<br>` 가 아니라 줄바꿈 글자다 (D-152 보충).
    """
    out: List[ir2.Inline] = []
    alt: List[ir2.Inline] = []
    heads = False
    for path in paths:
        para = pen.source.get(path)
        if para is None:
            continue
        body = _squeeze(_inline(para.inlines, pen, inside_table))
        node = pen.node.get(path)
        head = bool(body) and _cell_heading(node)
        heads = heads or head
        mark = _cell_mark(path, pen)
        # **셀 안에서도 참조를 낸다.** 중첩 표를 꺼낸 자리가 바로 셀이다 —
        # 여기서 빼면 `(중첩 표 6-1 참조)` 가 사라진다 (`L2_complex:195`)
        pointer = _attr(node, "ref_label") if node is not None else ""
        tails: List[ir2.Inline] = []
        for shot in _pictures(para):
            if isinstance(shot, ir0.Chart):
                tails.append(ir2.Strong(inlines=(ir2.Text(text="[차트]"),)))
            else:
                tails.append(ir2.Image(url=pen.image(shot.target)))
        for got, into in ((body, out), (_bolded(body) if head else body,
                                        alt)):
            if mark and got:
                got = [ir2.Text(text="%s " % mark)] + got
            if pointer:
                got = _strip(_merged(
                    got + [ir2.Text(text=" (중첩 표 %s 참조)" % pointer)]))
            for tail in tails:
                got = _strip(got + [ir2.Text(text=" "), tail])
            if got:
                if into:
                    into.append(ir2.RawInline(html="<br>"))
                into.extend(got)
    return _merged(out), (_merged(alt) if heads else None)


def _bolded(body: List[ir2.Inline]) -> List[ir2.Inline]:
    """칸 안 제목을 굵게 감싼다 (D-129). 약한 제목 후보도 이 꼴이다 (D-155).

    **줄 전체를 감싼 강조는 벗기고 감싼다** — 겹치면 `****…****` 다 (캡션과
    같은 꼴). **앞뒤의 칸 안 줄바꿈(`<br>`)과 공백은 감싸지 않고 밖에
    둔다** — 런의 앞뒤 공백을 밖에 두는 것(`_wrap`)과 같은 까닭이다. 감싸는
    것은 `_strong` 이다.
    """
    head, tail = 0, len(body)
    while head < tail and isinstance(body[head], ir2.RawInline):
        head += 1
    while tail > head and isinstance(body[tail - 1], ir2.RawInline):
        tail -= 1
    inner = list(body[head:tail])
    middle = _unmark(inner)
    if not middle:
        return list(body)
    lead, trail = list(body[:head]), list(body[tail:])
    if isinstance(inner[0], ir2.Text):
        text = inner[0].text
        if text[:len(text) - len(text.lstrip())]:
            lead.append(ir2.Text(text=text[:len(text) - len(text.lstrip())]))
    if isinstance(inner[-1], ir2.Text):
        text = inner[-1].text
        if text[len(text.rstrip()):]:
            trail.insert(0, ir2.Text(text=text[len(text.rstrip()):]))
    return lead + [_strong(middle)] + trail


def _strong(middle: List[ir2.Inline]) -> ir2.Strong:
    """`**…**` 로 감싼다.

    **안의 굵게는 푼다** — 줄 전체가 굵으므로 일부만 굵은 런을 그대로 두면
    `****…**…**` 가 된다. 줄 전체를 감싼 강조가 아니라 벗겨지지 않은 일부
    굵게다 (내린 제목 — D-158 · 표 캡션 — F-119).

    글자 머리 · 꼬리의 `*` 는 여기서 막지 않는다 — E 가 강조 런을 감쌀 때
    막는다 (F-110 · D-158 ③). IR₂ 글자 노드는 원문 글자 그대로다 (D-122).
    """
    flat: List[ir2.Inline] = []
    for node in middle:
        flat.extend(node.inlines if isinstance(node, ir2.Strong) else [node])
    middle = _merged(flat)
    return ir2.Strong(inlines=tuple(middle))


def _cell_heading(node) -> bool:
    """칸 안 제목(`CellHeading`)인가 — 칸에 든 **글자 있는 제목** 잎.

    IR₁ 은 칸 안에서 절을 세우지 않으므로 그 제목은 절을 열지 않는 잎이다
    (D-129). 글자 없는 제목은 제목 구실을 하지 않는다 (D-132). 풀리는 표의
    칸(D-145)은 IR₁ 이 바깥 열에 펼쳤으므로 여기 오지 않는다.
    """
    return (node is not None and node.tag == "heading"
            and bool(node.text.strip()))


def _cell_mark(path: str, pen: _Pen) -> str:
    """칸 안 목록의 표지 — `DN` 이 계산한 번호 글자 그대로, 글머리표는 `-` (D-77).

    번호를 세는 곳은 본문 목록(`list_node`)과 같다 — 둘 다 `DN` 의 글자를
    읽고 여기서 세지 않는다. 한쪽만 고쳐지는 사고를 막는다. **표지의 꼴은
    다르다** — 본문은 GFM 순서 표지가 아닌 번호 글자를 항목 내용 앞에 두고
    글머리표를 붙이지만(D-137), 칸 안은 목록이 아니라 `<br>` 로 이은 글자라
    번호 글자를 그대로 둔다.

    **GFM 표 칸에는 중첩 목록이 없다.** 칸 안 문단은 `<br>` 로 이어지므로
    들여쓰기가 계층으로 읽히지 않는다. 그래서 들여쓰지 않고, 계층은
    **번호 글자**가 들고 간다 (`1.` → `가.` → `(3)`).

    글머리표는 수준이 달라도 `-` 라서 **깊이를 잃는다.** 실측 **16문단 ·
    2문서**이고 **16개 전부 원문의 `lvlText` 가 상위 수준과 달랐다**
    (`•` 밑의 `o`). 정보가 있었는데 버리는 몫이라 `emitter.md` §3 Q2 와
    `DEFECTS.md` F-35 에 적었다. 본문과 표기를 갈라 `•` 를 내는 쪽은
    택하지 않았다 — 같은 목록이 표 안팎에서 달리 보인다.
    """
    one = pen.numbers.get(path)
    if one is None or not one.text:
        return ""
    return "-" if one.fmt == "bullet" else one.text


# ── 행 묶음 ──────────────────────────────────────────────────────────────


def _printed(blocks, lead: bool = True) -> List[str]:
    """블록마다 E 가 찍는 글자. **행 한 줄과 내용 없는 표식(`_bare` ·
    D-175)만 쓴다** (머리말 참조).

    `lead` 가 거짓이면 그 블록들의 첫 줄이 **줄 머리가 아니다** — 행 한 줄의
    뒷칸이다. E 가 그 자리를 피하지 않는다.
    """
    # 함수 안에서 가져온다 — `emit` 이 이 모듈을 가져오므로 모듈 수준에서
    # 가져오면 순환이다. ℓ 이 E 를 부르는 자리는 이 함수 하나다
    from . import emit
    return [emit._line(block, lead) for block in blocks]


def _joined(blocks, sep: str, line: str, src: str) -> ir2.Paragraph:
    """이은 한 줄 — **같은 바이트를 내는 구조**가 있으면 구조로 둔다.

    구조는 이은 블록이 **모두 문단**일 때 그 인라인을 `sep` 글자로 이은
    문단이다. E 가 그 문단을 찍은 글자가 이은 글자(`line`)와 같을 때만 쓴다
    — 뒷칸 블록의 머리가 따로 피해져 있으면(행 안의 목록 · 절이 낸 문단)
    줄 가운데에서는 E 가 피하지 않으므로 다르다. 그 밖은 이은 글자를 임시
    인라인으로 둔다 (`ir2.UnloweredInline`).
    """
    if all(isinstance(block, ir2.Paragraph) for block in blocks):
        inlines: List[ir2.Inline] = []
        for index, block in enumerate(blocks):
            if index:
                inlines.append(ir2.Text(text=sep))
            inlines.extend(block.inlines)
        made = ir2.Paragraph(inlines=tuple(_merged(inlines)), src=src)
        if _printed([made])[0] == line:
            return made
    return ir2.Paragraph(inlines=(ir2.UnloweredInline(text=line),), src=src)


def _edge_row(group: tree.Group, owner,
              pen: _Pen) -> Optional[List[ir2.Block]]:
    """표 밖에 놓인 **가장자리 행** 하나 (D-146). 그 행이 아니면 `None`.

    꺼내는 행(`r1_cut`)은 첫 칸의 **문단마다 평문 한 문단**이다 (D-152) —
    표 칸처럼 `<br>` 로 잇지 않는다. 칸이 인라인만 담아 `<br>` 로 잇는 것은
    GFM 표 칸의 제약이고, 이 행은 표 밖이다. 문단 하나의 글자는 칸 글자
    규칙(`_cell_text`)을 따르되 문단 **안** 줄바꿈(`w:br`)은 본문 문단의
    규칙(줄바꿈 글자)이다 — 표 밖이다 (D-152 보충). 표 밖에서는 문단마다 **줄
    머리**가 되므로 E 가 줄 머리를 피한다 (F-79) — 안 피하면 `1. …` 이
    목록 항목으로 읽힌다. 버리는 행(`r1_drop`)은 낼 글자가 없다. **나누는
    행**(`r1_split` · D-130)은 조각 사이의 표 밖이고 꺼내는 행과 같은 꼴로
    낸다 — 빈 것은 낼 글자가 없다.

    행이 **절을 여는 제목 하나뿐**이면 IR₁ 이 묶지 않았다 — 그 제목은 본문
    제목이고 `paragraph` 가 낸다 (D-74 · F-30). 여기 오는 행은 제목으로 내지
    않는다 — 문단이 여럿인 행 안의 제목은 절을 열지 않는다(칸에 문단이
    하나일 때만 제목). 문단마다 따로 내도 그 규칙은 그대로다 (D-152) — `#`
    을 붙이면 IR₁ 에 없는 절이 출력에 생긴다.
    """
    plan = _r1(owner)
    index = int(group.head.rsplit(".r", 1)[1])
    if index in _marks(plan, "r1_drop"):
        return []
    if index not in _marks(plan, "r1_cut") \
            and index not in _marks(plan, "r1_split"):
        return None
    table = pen.tables.get(owner.path)
    first = _first_cell(table, index) if table is not None else None
    if first is None:
        return []
    out: List[ir2.Block] = []
    for path in _cell_index(table, first, owner.path):
        # **글자 벌만 쓴다** — 꺼낸 행은 표 밖이라 칸 안 제목 규칙(D-129)이
        # 걸리지 않는다 (D-146). 문단 하나씩 부른다 — 칸 글자 규칙이 문단
        # 사이에 넣는 `<br>` 가 생기지 않는다 (D-152). 문단 안 줄바꿈도 표
        # 밖의 꼴이다 (D-152 보충)
        plain, _ = _cell_text([path], pen, inside_table=False)
        got = _strip(plain)
        if got:
            out.append(ir2.Paragraph(inlines=tuple(got), src=path))
    return out


def _row(group: tree.Group, pen: _Pen,
         notes: Dict[NoteKey, str]) -> List[ir2.Block]:
    """행 묶음 하나 — **한 행을 한 줄** (D-18)."""
    owner = pen.node.get(group.head.rsplit(".r", 1)[0])
    edge = _edge_row(group, owner, pen)
    if edge is not None:
        # 표 밖에 놓인 가장자리 행 (D-146)
        return edge
    if owner is not None and _attr(owner, "row_pipe"):
        # 퇴화 표 (U-2 규칙 ② · D-73). `key_value` 는 아래로 간다
        return _row_pipe(group, pen, notes)
    # 자식이 낸 블록의 글자를 한 칸 공백으로 이어 붙이기만 한다 — 셀의
    # **내용을 읽지 않는다.** 구분자 셀만 공백을 달리 붙이는 규칙은 넣지
    # 않는다 (폴드 원칙 D-05). 그래서 우리는 `문서번호 : 값` 이고 정답지는
    # `문서번호: 값` 이다 (의도적 차이).
    #
    # 쪽 표식을 붙이지 않고, **뒷칸은 줄 머리가 아니다**(`lead=False`) —
    # 줄 머리 escape 가 `2026. 01` 을 `2026\. 01` 로 만드는 것을 막는다.
    # 묶음(목록 · 절 …)이 낸 블록은 지금처럼 줄 머리로 찍는다
    pieces: List[ir2.Block] = []
    texts: List[str] = []
    # 칸 안의 상자 묶음은 칸 규칙이 이긴다 (㉢) — 그 잎을 지금처럼 하나씩 잇는다
    for item in _unboxed(group.members):
        if isinstance(item, tree.Group):
            got, lead = _member(item, pen, notes), True
        else:
            lead = not texts
            got = paragraph(item, pen)
        for block, text in zip(got, _printed(got, lead)):
            if text.strip():
                pieces.append(block)
                texts.append(text)
    if not texts:
        return []
    return [_joined(pieces, " ", " ".join(texts), group.head)]


_CELL = re.compile(r"^\.r(\d+)c(\d+)")


def _row_pipe(group: tree.Group, pen: _Pen,
              notes: Dict[NoteKey, str]) -> List[ir2.Block]:
    """퇴화 표의 한 행 — **칸마다 블록이 하나뿐이면** `' | '` 로 잇는다 (D-73).

    ## 칸을 경로로 다시 잡는다

    트리에 "칸" 묶음이 **없다** — `ir1/tree.py` 가 `cells[owner]` 에 셀의
    블록을 평평하게 쌓으므로 한 칸의 문단 둘이 **member 둘**로 보인다.
    그대로 세면 "칸마다 블록 하나" 를 **같은 칸의 문단 둘**로 오인한다
    (실측 `331965935cf7 body[1] r0` — `r0c0` 의 문단 2개를 칸 2개로 셌다).
    그래서 경로의 `cM` 로 칸을 다시 묶는다.

    ## 한 번만 내린다 — 쪽 표식을 붙여서

    `key_value` 처럼 쪽 표식을 끄면 **표식이 사라진다.** 안 이을 때 블록이
    같아야 하므로(퇴화 표의 지금 출력이 칸 순서대로다) 잎을 표 밖과 같이
    (`_member`) 내리고, 쪽 표식은 이은 줄 **앞**에 따로 낸다.
    """
    owner = group.head.rsplit(".r", 1)[0]
    order: List[str] = []
    bag: Dict[str, List[Tuple[ir2.Block, str]]] = {}
    flat: List[ir2.Block] = []
    marks: List[ir2.Block] = []
    for item in group.members:
        path = item.head if isinstance(item, tree.Group) else item.path
        found = _CELL.match(path[len(owner):]) if path.startswith(owner) else None
        key = found.group(2) if found else "?"
        got = _member(item, pen, notes)
        flat.extend(got)
        if key not in bag:
            order.append(key)
            bag[key] = []
        for block, text in zip(got, _printed(got)):
            if not text.strip():
                continue
            if text.startswith("[Page_"):
                marks.append(block)
            else:
                bag[key].append((block, text))
    pieces = [bag[key] for key in order]
    if "?" in bag or len(pieces) < 2 or any(len(one) != 1 for one in pieces):
        return flat                              # 칸 순서대로 — 지금과 같다
    line = " | ".join(one[0][1] for one in pieces)
    return marks + ([_joined([one[0][0] for one in pieces], " | ", line,
                             group.head)]
                    if line.strip() else [])


def _notes(pen: _Pen,
           notes: Dict[NoteKey, str]) -> List[ir2.FootnoteDef]:
    """아직 정의를 내지 않은 각주·미주를 **쓰인 순서로**. 부른 자리가 그
    자리다 — 미주도 각주와 같은 자리다 (D-140)."""
    out: List[ir2.FootnoteDef] = []
    for key in pen.pending():
        show, body = pen.footnotes.get(key, ("", ""))
        if body:
            out.append(ir2.FootnoteDef(label=show, text=body,
                                       src=notes.get(key, "")))
    return out


def _note_sources(doc: ir0.Document, pen: _Pen) -> Dict[NoteKey, str]:
    """(종류, `w:id`) → 그 각주·미주에서 **글자가 있는 첫 문단**의 IR₁ 경로.

    `FootnoteDef.src` 다 (감독 결정 · Q-90a 질문). 정의의 글자를 만드는
    `render` 의 각주 표와 같은 각주를 고른다 — 글자가 없는 각주는 건너뛰고,
    같은 `w:id` 가 둘이면 뒤의 것이다. 그 경로의 IR₁ 노드가 없으면 빈 값이다.
    """
    out: Dict[NoteKey, str] = {}
    for part in doc.parts:
        if part.kind not in NOTE_KINDS:
            continue
        # 각주의 블록은 파트의 평평한 블록 열에 **같은 객체로** 들어 있다
        # (`parse._part_blocks`). 경로의 색인은 그 열의 자리다
        place = {id(block): index for index, block in enumerate(part.blocks)}
        for note in part.notes:
            first = next((block for block in note.blocks
                          if isinstance(block, ir0.Paragraph)
                          and block.text.strip()), None)
            if first is None:
                continue
            index = place.get(id(first))
            path = "%s[%d]" % (part.name, index) if index is not None else ""
            out[(NOTE_KINDS[part.kind], note.ident)] = (
                path if path in pen.node else "")
    return out
