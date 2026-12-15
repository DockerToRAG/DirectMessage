# -*- coding: utf-8 -*-
"""OOXML → IR0.

**전사만 한다.** 판정도, 정규화도, 번역도 하지 않는다. 문서가 선언한 것을
IR0 노드로 옮기는 것이 전부다.

이 모듈의 유일한 정책은 "무엇을 담는가"이고, 그 답은 **전부**다. 서식 속성은
해석하지 않고 `props` 에 원문째 넣는다 (다섯 문서에서 57종).

`styles.xml` 은 **조회한다**. `document.xml` 에는 `styleId` 밖에 없고 그 ID 는
문서마다 흩어지므로(`heading 2` 가 `11`·`2`·`Heading2`), 조회 없이는 아무것도
알 수 없다. 조회해서 건지는 것은 `w:name`·`outlineLvl`·`keepNext` 셋뿐이다 —
근거는 `styles.py` 의 머리말에 있다.
"""

from __future__ import annotations

import dataclasses
import os
import re
import xml.etree.ElementTree as ET
import zipfile
from typing import Dict, List, Optional, Tuple

from . import ir0
from .charts import Charts
from .numbering import Numbering
from .rels import Rels
from .styles import Styles, indent

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
WP = ("{http://schemas.openxmlformats.org/drawingml/2006/"
      "wordprocessingDrawing}")
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
O = "{urn:schemas-microsoft-com:office:office}"
V = "{urn:schemas-microsoft-com:vml}"

# 본문 흐름 밖에서 읽는 파트의 **관계 종류**. 파일 이름으로 찾지 않는다 —
# 이름은 관례일 뿐이고 묶음이 `document2.xml` 처럼 달리 쓸 수 있다. 실측: 이름
# 정규식이 `word/comments.xml` 을 못 잡아 `L1_naive_spec` 의 주석 파트를 잃고
# 있었다.
#
# `glossaryDocument`(`sample` 의 `word/glossary/document.xml`)는 넣지 않는다 —
# 문서 조각 모음이고 본문 흐름이 아니다.
_PART_KINDS = ("header", "footer", "footnotes", "endnotes", "comments")

# 속성 묶음. 키는 "pPr/spacing" 처럼 묶음 이름을 접두어로 붙인다.
_GROUPS = {W + "pPr": "pPr", W + "rPr": "rPr", W + "tblPr": "tblPr",
           W + "tcPr": "tcPr", W + "trPr": "trPr"}


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _prop(node: ET.Element) -> ir0.Prop:
    """원소 하나를 속성으로. **자식을 재귀로 담아 손실을 0 으로 둔다.**"""
    attrs = tuple(sorted((_local(k), v) for k, v in node.attrib.items()))
    kids = tuple((_local(child.tag), _prop(child)) for child in node)
    return ir0.Prop(attrs=attrs, children=kids)


def _props(owner: ET.Element) -> Dict[str, ir0.Prop]:
    """`pPr`·`rPr` 같은 묶음 안의 선언을 전부 거둔다.

    **해석하지 않는다.** `w:spacing` 이 속성 다섯 개를 들고 있어도 그대로 담고,
    쓰는 쪽이 꺼내 읽는다.
    """
    out: Dict[str, ir0.Prop] = {}
    for child in owner:
        group = _GROUPS.get(child.tag)
        if group is None:
            continue
        for item in child:
            if item.tag == W + "rPr":        # pPr 안의 rPr — 문단 표식 서식
                for inner in item:
                    out["pPr/rPr/%s" % _local(inner.tag)] = _prop(inner)
            else:
                out["%s/%s" % (group, _local(item.tag))] = _prop(item)
    return out


def _twip(node: Optional[ET.Element], name: str = "val") -> ir0.Length:
    if node is None:
        return ir0.Length()
    try:
        return ir0.Length(int(node.get(W + name, "0")), "twip")
    except ValueError:
        return ir0.Length()


def _int(text: Optional[str]) -> Optional[int]:
    try:
        return int(text)
    except (TypeError, ValueError):
        return None


# ── 인라인 ───────────────────────────────────────────────────────────────


def _drawing(node: ET.Element):
    """`w:drawing` 하나를 `Drawing` 또는 **`Chart`** 로.

    차트도 `w:drawing` 안에 있지만 `a:blip` 이 아니라 `c:chart/@r:id` 를 쓴다.
    그래서 `blip` 만 찾으면 차트가 **rid 없는 빈 `Drawing`** 이 된다 — 실측
    `00_test/Chart/` 의 27개가 그렇게 사라졌다.
    """
    anchor = node.find(WP + "anchor")
    frame = anchor if anchor is not None else node.find(WP + "inline")
    if frame is None:
        return None
    extent = frame.find(WP + "extent")
    doc_pr = frame.find(WP + "docPr")
    width = ir0.Length(_int(extent.get("cx")) or 0 if extent is not None else 0)
    height = ir0.Length(_int(extent.get("cy")) or 0 if extent is not None
                        else 0)
    name = doc_pr.get("name", "") if doc_pr is not None else ""

    chart = frame.find(".//" + C + "chart")
    if chart is not None:
        rid = chart.get(R + "id", "")
        part = _RELS.target(rid).path
        found = _CHARTS.chart(part)
        base = found if found is not None else ir0.Chart()
        return dataclasses.replace(base, rid=rid, part=part, width=width,
                                   height=height, anchored=anchor is not None,
                                   name=name)

    blip = frame.find(".//" + A + "blip")
    rid = blip.get(R + "embed", "") if blip is not None else ""
    return ir0.Drawing(
        rid=rid,
        target=_RELS.target(rid).path,
        width=width, height=height,
        anchored=anchor is not None, name=name)


class _Marks:
    """한 **루트**(본문 또는 파트)를 읽는 동안의 필드 스택과 책갈피 대기열.

    `_STYLES`·`_RELS` 와 같은 지위의 문서 단위 상태다 (D-35 가 적은 "문서
    단위 계산" 과 같은 꼴). 루트마다 `_reset_marks()` 로 비우므로 본문에서
    열린 필드가 파트로 **새지 않는다**.
    """

    def __init__(self) -> None:
        self.stack: List[dict] = []     # 열려 있는 필드. 문단을 넘는다
        self.count = 0                  # 다음 `ident`
        self.pending: List[tuple] = []  # 문단 밖 책갈피 — 다음 문단에 붙인다
        self.tail: List[ir0.BookMark] = []   # 붙일 문단이 없던 것


_MARKS = _Marks()


def _reset_marks() -> None:
    _MARKS.stack = []
    _MARKS.count = 0
    _MARKS.pending = []


def _kind_of(code: str) -> str:
    """필드 종류는 **코드의 첫 낱말**이다. 명세가 정한 식별자다."""
    head = (code or "").split()
    return head[0].upper() if head else ""


def _lift(events: List[tuple], base: int, cap: int = -1) -> List[tuple]:
    """자리를 담은 사건의 offset 을 감싼 쪽 기준으로 올린다.

    `cap` 이 음수가 아니면 그 값으로 자른다 — 하이퍼링크 안의 `w:sdt` 처럼
    **글자가 부모 `text` 에 들어가지 않는** 컨테이너에서 offset 이
    `len(text)` 를 넘지 않게 한다 (`_inlines` 의 `page_marks` 와 같은 규약).
    """
    out: List[tuple] = []
    for event in events:
        tag = event[0]
        if tag == "instr":
            out.append(event)
            continue
        off = event[-1]
        if cap >= 0:
            off = min(off, cap)
        out.append(event[:-1] + (base + off,))
    return out


def _marks_of(events: List[tuple],
              length: int) -> Tuple[Tuple[ir0.FieldMark, ...],
                                    Tuple[ir0.BookMark, ...]]:
    """문단 하나의 `(필드 조각, 책갈피)`. **스택이 문단을 넘는다.**

    문단에 들어올 때 이미 열려 있던 필드는 offset `0` 에서 조각을 열고,
    문단이 끝날 때 닫히지 않은 조각은 `len(text)` 에서 `closes=False` 로
    닫는다. 그래서 조각을 `ident` 로 모으면 원문 구간이 복원된다.
    """
    books: List[ir0.BookMark] = []
    for name, ident, kind in _MARKS.pending:
        books.append(ir0.BookMark(name=name, ident=ident, kind=kind,
                                  at=0, outside=True))
    _MARKS.pending = []
    rows: List[tuple] = []
    live: dict = {}
    for item in _MARKS.stack:
        live[item["ident"]] = [item["part"], 0, False]

    def shut(item: dict, at: int, closes: bool) -> None:
        if item["ident"] not in live:
            return
        part, start, opens = live.pop(item["ident"])
        rows.append((start, item["depth"], item["ident"],
                     ir0.FieldMark(ident=item["ident"], kind=item["kind"],
                                   code=item["code"], depth=item["depth"],
                                   simple=item["simple"], part=part,
                                   start=start, end=at, opens=opens,
                                   closes=closes)))

    for event in events:
        tag = event[0]
        if tag in ("begin", "sbegin"):
            simple = tag == "sbegin"
            body = (event[1] or "").strip() if simple else ""
            at = event[-1]
            item = {"ident": _MARKS.count, "kind": _kind_of(body),
                    "code": body, "depth": len(_MARKS.stack),
                    "simple": simple,
                    "part": "result" if simple else "code"}
            _MARKS.count += 1
            _MARKS.stack.append(item)
            live[item["ident"]] = [item["part"], at, True]
        elif tag == "instr":
            if _MARKS.stack:
                top = _MARKS.stack[-1]
                top["code"] = top["code"] + (event[1] or "")
                top["kind"] = _kind_of(top["code"])
        elif tag == "sep":
            if _MARKS.stack:
                top = _MARKS.stack[-1]
                top["code"] = top["code"].strip()
                shut(top, event[-1], False)
                top["part"] = "result"
                live[top["ident"]] = ["result", event[-1], False]
        elif tag in ("end", "send"):
            if _MARKS.stack:
                shut(_MARKS.stack.pop(), event[-1], True)
        elif tag == "bstart":
            books.append(ir0.BookMark(name=event[1], ident=event[2],
                                      kind="start", at=event[3]))
        elif tag == "bend":
            books.append(ir0.BookMark(ident=event[1], kind="end",
                                      at=event[2]))
    for item in list(_MARKS.stack):
        shut(item, length, False)
    rows.sort(key=lambda row: (row[0], row[1], row[2]))
    return tuple(row[3] for row in rows), tuple(books)


def _hangs() -> List[ir0.BookMark]:
    """대기열에 남은 책갈피 — 뒤에 문단이 없었다. 버리면 수가 안 맞는다."""
    out = [ir0.BookMark(name=name, ident=ident, kind=kind, at=0,
                        outside=True)
           for name, ident, kind in _MARKS.pending]
    _MARKS.pending = []
    return out


def _book_event(child: ET.Element, base: int) -> tuple:
    if child.tag == W + "bookmarkStart":
        return ("bstart", child.get(W + "name", ""),
                child.get(W + "id", ""), base)
    return ("bend", child.get(W + "id", ""), base)


def _hold(child: ET.Element) -> None:
    """문단 **밖**의 책갈피를 대기열에 둔다 — 다음 문단에 붙는다."""
    if child.tag == W + "bookmarkStart":
        _MARKS.pending.append((child.get(W + "name", ""),
                               child.get(W + "id", ""), "start"))
    else:
        _MARKS.pending.append(("", child.get(W + "id", ""), "end"))


def _run(node: ET.Element) -> Tuple[List[ir0.Inline], Tuple[int, ...],
                                    List[tuple]]:
    """`w:r` 하나. 한 런이 여러 인라인을 낼 수 있다 (글자 + 그림 + 탭).

    둘째 값은 **이 런 안에서** 본 `w:lastRenderedPageBreak` 의 글자
    offset 이다. `_inlines` 가 앞선 인라인의 글자 수를 더해 문단 기준으로
    올린다.

    **글자를 세는 버퍼가 하나다.** `text` 에 담는 그 자리에서 세므로
    `Paragraph.text` 와 어긋날 수 없다 (`DECISIONS.md` D-33 비용 1).
    """
    out: List[ir0.Inline] = []
    props = _props(node)
    style = node.find(W + "rPr/" + W + "rStyle")
    ref = _ref(style.get(W + "val", "") if style is not None else "")
    text: List[str] = []
    marks: List[int] = []
    events: List[tuple] = []       # 필드 경계와 코드 (F8-1)
    count = 0                      # 이 런이 지금까지 낸 글자 수
    for child in node:
        tag = _local(child.tag)
        if child.tag == W + "t":
            body = child.text or ""
            text.append(body)
            count += len(body)
        elif child.tag == W + "tab":
            text.append("\t")
            count += 1
        elif child.tag == W + "lastRenderedPageBreak":
            # **캐시다 — 선언이 아니다.** Word 가 마지막으로 렌더한 자리고,
            # 글자를 담지 않으므로 인라인을 만들지 않는다
            marks.append(count)
        elif child.tag == W + "br":
            if text:
                out.append(ir0.Run(text="".join(text), style=ref, props=props))
                text = []
            out.append(ir0.Break(kind=child.get(W + "type", "textWrapping")))
        elif child.tag == W + "drawing" or tag == "AlternateContent":
            if text:
                out.append(ir0.Run(text="".join(text), style=ref, props=props))
                text = []
            # `mc:AlternateContent` 는 같은 그림을 `Choice`(DrawingML)와
            # `Fallback`(VML) 두 벌로 싼다. **앞의 것만 take 한다** — 둘 다
            # 담으면 그림이 두 번 나온다. 실측: sample 의 떠 있는 그림.
            for node in ([child] if child.tag == W + "drawing"
                         else child.iter(W + "drawing")):
                drawing = _drawing(node)
                if drawing is not None:
                    out.append(drawing)
                    break
        elif child.tag == W + "object":
            # **OLE 개체. 내용을 읽지 않는다** (D-83 · F-34). `w:object`
            # 안에 `w:p` 는 0 개이고 데이터는 `word/embeddings/` 에 있다
            # (`T2_offpath.txt`). 그 파일을 여는 결정은 미뤘으므로 여기서는
            # **XML 의 사실만 옮긴다** — 자리 · ProgID · 포함/연결.
            #
            # 분기가 없어 **개체가 있었다는 사실 자체가 사라지고 있었다.**
            # 실측 324경로에서 12건이고 전부 `Embed` 다. `Link` 는 0 건이나
            # 분기를 빼지 않는다 (D-79) — 연결 개체는 묶음 안에 데이터가
            # 아예 없으므로 표시가 없으면 그 사실도 사라진다
            got = _embed(child)
            if got is not None:
                out.append(got)
        elif child.tag == W + "footnoteReference":
            out.append(ir0.FootnoteRef(ident=child.get(W + "id", "")))
        elif child.tag == W + "endnoteReference":
            # **미주 참조** (D-140). 분기가 없어 참조 표지도 미주 글자도
            # 출력에 없었다 (F-5). 각주와 `w:id` 공간이 따로라 종류를 적는다
            out.append(ir0.FootnoteRef(ident=child.get(W + "id", ""),
                                       kind="endnote"))
        elif child.tag == W + "fldChar":
            # **필드 경계는 글자가 없다** — 캐시(`lastRenderedPageBreak`)와
            # 같은 규약으로 자리만 적는다 (F8-1)
            kind = child.get(W + "fldCharType", "")
            if kind == "begin":
                events.append(("begin", count))
            elif kind == "separate":
                events.append(("sep", count))
            elif kind == "end":
                events.append(("end", count))
        elif child.tag == W + "instrText":
            events.append(("instr", child.text or ""))
        elif tag == "pict":                   # VML. 원문만 남긴다
            out.append(ir0.Math(xml=ET.tostring(child, encoding="unicode")))
    if text:
        out.append(ir0.Run(text="".join(text), style=ref, props=props))
    return out, tuple(marks), events


def _inlines(owner: ET.Element, inside_link: bool = False
             ) -> Tuple[Tuple[ir0.Inline, ...], Tuple[int, ...],
                        List[tuple]]:
    """문단의 자식을 순서대로. **수식과 링크는 런과 같은 층에 있다.**

    둘째 값은 `w:lastRenderedPageBreak` 의 글자 offset 이고, **감싼 쪽의
    `ir0.text_of` 가 세는 글자**를 기준으로 한다.

    ## `inside_link` 가 필요한 이유

    `text_of` 가 컨테이너마다 다르게 센다.

        text_of(Paragraph 의 자식)  Run · Hyperlink · Sdt 를 전부 센다
        text_of(Hyperlink)         **직속 `Run` 만** 센다

    그래서 하이퍼링크 **안**에서 글자를 누적할 때는 직속 런만 세야 한다.
    섞으면 offset 이 `len(para.text)` 를 넘는다 — 실측 반례:

        <w:hyperlink><w:sdt>…1234…</w:sdt><w:r>AB<캐시/></w:r></w:hyperlink>
        text='AB' (len 2) 인데 offset 이 6 이 됐다

    하이퍼링크 안의 `w:sdt`·중첩 `w:hyperlink` 는 글자가 `para.text` 에
    **아예 들어가지 않으므로**, 그 안의 캐시는 가리킬 자리가 없다. 그
    컨테이너가 **시작하는 자리**로 접는다 — 개수를 잃지 않고 불변식을
    지키는 유일한 선택이다.

    외부 코퍼스에서 하이퍼링크 안의 캐시는 0 건이다. 합성 입력으로만
    재현된다.
    """
    out: List[ir0.Inline] = []
    marks: List[int] = []
    events: List[tuple] = []
    base = 0                       # 앞선 인라인이 **감싼 쪽 기준으로** 낸 글자
    for child in owner:
        if child.tag == W + "r":
            got, local, said = _run(child)
            marks.extend(base + off for off in local)
            events.extend(_lift(said, base))
            out.extend(got)
            # 런은 두 컨테이너가 똑같이 센다 — `text_of(Run) == run.text`
            base += sum(len(item.text) for item in got
                        if isinstance(item, ir0.Run))
        elif child.tag == W + "hyperlink":
            rid = child.get(R + "id", "")
            found = _RELS.target(rid)
            inner, inner_marks, inner_events = _inlines(child,
                                                        inside_link=True)
            link = ir0.Hyperlink(
                rid=rid, anchor=child.get(W + "anchor", ""),
                url=found.url or found.path,
                children=inner)
            step = len(ir0.text_of(link))
            marks.extend(base + min(off, step) for off in inner_marks)
            events.extend(_lift(inner_events, base, cap=step))
            out.append(link)
            # 하이퍼링크 안에서는 중첩 하이퍼링크의 글자를 세지 않는다
            base += 0 if inside_link else step
        elif child.tag == M + "oMathPara":
            out.append(ir0.Math(xml=ET.tostring(child, encoding="unicode"),
                                display=True))
        elif child.tag == M + "oMath":
            out.append(ir0.Math(xml=ET.tostring(child, encoding="unicode")))
        elif child.tag == W + "sdt":
            # 인라인 자리의 콘텐츠 컨트롤. 내용을 펼치기만 하면 "이 글자가
            # docProps 에 결속돼 있다"는 사실이 사라진다. 실측: sample 의
            # 제목·주제·회사 3건이 이 꼴이고, 결속된 값은 전부 정확했다.
            #
            # **안쪽의 캐시는 올리지 않는다.** `_sdt_inline` 이 내용을 문단
            # 하나로 감싸므로 그 문단의 `page_marks` 로 들어간다 — 겉 문단
            # offset 으로 환산하려면 `text` 의 Sdt 평탄화 규칙을 복제해야
            # 한다 (`DECISIONS.md` D-33 비용 2). 외부 코퍼스에서 1 건이다
            item = _sdt_inline(child)
            out.append(item)
            # 하이퍼링크 안에서는 `Sdt` 글자가 부모 `text` 에 안 들어간다
            base += 0 if inside_link else len(ir0.text_of(item))
        elif child.tag in (W + "bookmarkStart", W + "bookmarkEnd"):
            events.append(_book_event(child, base))
        elif child.tag in (W + "smartTag", W + "customXml"):
            # **투명한 포장이다** (D-82 · 2026-12-03). Word 2003 의
            # 스마트태그와 사용자 XML 표시이고, 자식이 그냥 런이다.
            # 분기가 없어 글자를 잃고 있었다 — 실측 `w:smartTag`
            # **172건·7문서·1,519자** · `w:customXml` 1건·1문서·85자
            # (`T3_wrap.txt` · 371경로).
            #
            # **중첩한다.** `nested_smart_tags.docx` 가 그 꼴이고
            # `_inlines` 가 재귀라 저절로 풀린다.
            #
            # `w:ins` 와 **같은 꼴로 묶지 않는다** — 그쪽은 변경 추적의
            # 정책 판단(D-81)이고 이쪽은 꾸밈 없는 포장이다. 한 분기로
            # 합치면 `w:del`·`w:moveFrom` 을 버리는 근거가 흐려진다
            inner, inner_marks, inner_events = _inlines(child, inside_link)
            step = sum(len(ir0.text_of(one)) for one in inner)
            marks.extend(base + off for off in inner_marks)
            events.extend(_lift(inner_events, base))
            out.extend(inner)
            base += step
        elif child.tag in (W + "ins", W + "moveTo"):
            # **변경 추적 — "모든 변경 수락" 기준으로 읽는다**
            # (사용자 결정 2026-12-03 · D-81).
            #
            #     w:ins · w:moveTo        최종본에 **있는** 글자 → 통과
            #     w:del · w:moveFrom      최종본에 **없는** 글자 → 버린다
            #
            # 뒤의 둘에 분기를 두지 않는 것이 그 결정이다. `w:del` 안의
            # 글자는 `w:delText` 라서 `_run` 이 애초에 읽지 않지만,
            # `w:moveFrom` 안은 `w:t` 라서 **분기가 없는 것이 곧 정책**
            # 이다. 실측 `w:ins` 129건·9문서·570자 · `w:moveTo` 2건·
            # 2문서·138자 · `w:moveFrom` 2건·2문서·138자 (`T3_wrap.txt`).
            #
            # `w:fldSimple` 과 같은 **투명한 포장**이므로 자식을 그대로
            # 통과시킨다 — 글자가 겉 문단의 `text` 에 들어와야 한다
            inner, inner_marks, inner_events = _inlines(child, inside_link)
            step = sum(len(ir0.text_of(one)) for one in inner)
            marks.extend(base + off for off in inner_marks)
            events.extend(_lift(inner_events, base))
            out.extend(inner)
            base += step
        elif child.tag == W + "fldSimple":
            # **투명한 포장이다** — 결과 글자가 문단 글자에 들어와야 한다.
            # 분기가 없어 글자를 잃고 있었다 (코퍼스 본문 0건 · 파트 4건)
            inner, inner_marks, inner_events = _inlines(child, inside_link)
            step = sum(len(ir0.text_of(one)) for one in inner)
            events.append(("sbegin", child.get(W + "instr", ""), base))
            marks.extend(base + off for off in inner_marks)
            events.extend(_lift(inner_events, base))
            out.extend(inner)
            events.append(("send", base + step))
            base += step
    return tuple(out), tuple(marks), events


def _sdt_inline(node: ET.Element) -> ir0.Sdt:
    """인라인 자리의 `w:sdt`. 내용을 문단 하나로 감싸 블록 모양을 맞춘다."""
    pr = node.find(W + "sdtPr")
    alias = pr.find(W + "alias") if pr is not None else None
    bind = pr.find(W + "dataBinding") if pr is not None else None
    content = node.find(W + "sdtContent")
    inner, marks, events = (_inlines(content) if content is not None
                            else ((), (), []))
    # **안쪽 사건은 안쪽 문단에 붙인다.** 겉 문단 offset 으로 환산하려면
    # `text` 의 `Sdt` 평탄화 규칙을 복제해야 한다 (D-33 비용 2). 인라인
    # `w:sdt` 는 코퍼스에 2건이고 그 안의 필드는 **0건**이다 — 필드가 들어
    # 있으면 조립 순서가 겉 문단보다 앞서는 한계가 있고, 발화하면 보인다
    fields, books = _marks_of(events, sum(len(ir0.text_of(one))
                                          for one in inner))
    return ir0.Sdt(
        alias=(alias.get(W + "val", "") if alias is not None else ""),
        xpath=(bind.get(W + "xpath", "") if bind is not None else ""),
        gallery=_gallery(node),
        blocks=((ir0.Paragraph(inlines=inner, page_marks=marks,
                               fields=fields, bookmarks=books),)
                if inner else ()))


# ── 블록 ────────────────────────────────────────────────────────────────


_STYLES = Styles(None)
_NUMBERING = Numbering(None)   # parse() 가 문서마다 갈아 끼운다
_RELS = Rels(None)             # 같다
_CHARTS = Charts(None)         # 같다


def _ref(ident: str) -> ir0.StyleRef:
    """`styleId` 를 스타일 조회 결과와 함께 담는다."""
    if not ident:
        return ir0.StyleRef()
    found = _STYLES.resolve(ident)
    return ir0.StyleRef(ident=ident, name=found.name, own=found.own,
                        outline=found.outline,
                        size=found.size, bold=found.bold,
                        space_before=found.space_before,
                        keep_next=found.keep_next,
                        page_break_before=found.page_break_before,
                        num_id=found.num_id, num_ilvl=found.num_ilvl,
                        broken=found.broken)


def _format(found) -> ir0.ParaFormat:
    """`styles.Style` 의 서식 필드를 IR₀ 의 `ParaFormat` 으로 (D-157).

    글자 크기(`size`)도 함께 싣는다 — 높이 추정기가 읽는 자리다. 판정(D0 ·
    제목)이 읽는 `StyleRef.size` 에는 `_para_ref` 가 같은 사슬의 값을 싣는다
    (F-151 · D-168 · 보탬 F-155).
    """
    return ir0.ParaFormat(before=found.space_before, after=found.space_after,
                          line=found.line, line_rule=found.line_rule,
                          left=found.ind_left, right=found.ind_right,
                          first_line=found.ind_first_line,
                          hanging=found.ind_hanging, size=found.size)


def _para_ref(ident: str) -> ir0.StyleRef:
    """문단의 스타일 — `_ref` 에 **문단 서식 사슬 값**을 더한다 (D-157).

    pStyle 이 없거나 styles.xml 에 없는 스타일을 가리키면 그 값은 **기본 문단
    스타일**(`w:default` 가 켜진 첫 문단 스타일)의 사슬에서 온다 — Word 가 그
    문단에 거는 스타일이다.

    **글자 크기 `size` 는 `format.size` 와 같은 사슬에서 채운다** (D-168 보탬 ·
    F-155) — 한 문단의 크기가 판정(D0 · 제목)과 높이 추정기에서 갈리지 않게
    한다. 바뀌는 것은 기본 문단 스타일로 떨어지는 갈래뿐이다. 알려진 스타일을
    가리키는 문단은 `_ref` 가 이미 그 스타일의 사슬에서 채웠다 — 사슬이 크기를
    말하지 않으면 Word 는 문서 기본값을 쓰고 기본 문단 스타일을 걸지 않는다.

    **`_ref` 의 다른 필드는 그대로 둔다** — `name` · `bold` · `space_before` 는
    판정이 읽고, 그 값을 바꾸는 것은 이 결정의 범위가 아니다.
    """
    ref = _ref(ident)
    own = ident if _STYLES.known(ident) else _STYLES.default_para
    if not own:
        return ref
    found = _STYLES.resolve(own)
    return dataclasses.replace(ref, size=found.size, format=_format(found),
                               default=own == _STYLES.default_para)


def _table_styles():
    """표 스타일의 테두리 선언을 IR₀ 로 **전사한다** (D-90).

    패스는 IR₀ 만 받으므로(`pipeline.run`) 재료가 여기 있어야 한다.
    **담기만 하고 계산하지 않는다** — `basedOn` 사슬을 걷는 순서와 층을
    덮는 규칙이 곧 정책이고 그것은 패스의 일이다 (AGENTS §4).

    `w:tblStylePr` 는 **문서 순서로** 담는다. 종류의 우선은 ECMA-376 이
    정하지만 그 목록도 패스가 가진다 — 여기서 정렬하면 reader 가 우선을
    정하는 셈이 된다.
    """
    out = []
    for ident, based, node in _STYLES.table_nodes:
        cond = []
        for part in node.findall(W + "tblStylePr"):
            kind = part.get(W + "type", "")
            if not kind:
                continue
            cond.append((kind, _props(part)))
        out.append(ir0.TableStyle(ident=ident, based=based,
                                  props=_props(node),
                                  cond=tuple(cond),
                                  default=bool(ident) and
                                  ident == _STYLES.default_table))
    return tuple(out)


def _lvl_indents(data: Optional[bytes]) -> Dict[Tuple[str, int],
                                                 ir0.ParaFormat]:
    """수준마다 `w:lvl/w:pPr/w:ind` — `{(numId, ilvl): ParaFormat}` (D-157).

    **가까운 선언이 이긴다.** `w:num/w:lvlOverride/w:lvl` 이 있으면 그 정의가
    `abstractNum` 의 수준을 **통째로** 대신한다(ECMA-376 Part 1
    `w:lvlOverride`) — 들여쓰기가 없는 정의면 그 수준의 들여쓰기도 없다.
    `numbering.Numbering` 은 들여쓰기를 읽지 않으므로 여기서 읽는다.
    같은 번호가 둘이면 뒤의 것이다 — `Numbering` 과 같다.
    """
    root = None
    if data:
        try:
            root = ET.fromstring(data)
        except ET.ParseError:
            root = None
    if root is None:
        return {}

    def form(lvl):
        left, right, first, hanging = indent(lvl.find(W + "pPr/" + W + "ind"))
        return ir0.ParaFormat(left=left, right=right, first_line=first,
                              hanging=hanging)

    abstract: Dict[str, Dict[int, ir0.ParaFormat]] = {}
    for node in root.findall(W + "abstractNum"):
        levels = {}
        for lvl in node.findall(W + "lvl"):
            index = _int(lvl.get(W + "ilvl"))
            if index is not None:
                levels[index] = form(lvl)
        abstract[node.get(W + "abstractNumId", "")] = levels
    nums: Dict[str, Dict[int, ir0.ParaFormat]] = {}
    for node in root.findall(W + "num"):
        base = node.find(W + "abstractNumId")
        levels = dict(abstract.get(base.get(W + "val", "")
                                   if base is not None else "", {}))
        for item in node.findall(W + "lvlOverride"):
            index = _int(item.get(W + "ilvl"))
            lvl = item.find(W + "lvl")
            if index is not None and lvl is not None:
                levels[index] = form(lvl)
        nums[node.get(W + "numId", "")] = levels
    return {(ident, index): one for ident, levels in nums.items()
            for index, one in levels.items()}


def _num_defs(data: Optional[bytes]):
    """`numbering.xml` 을 IR₀ 로 **전사한다** (S-1).

    패스는 IR₀ 만 받으므로(`pipeline.run`) 재료가 여기 있어야 한다.
    **담기만 하고 계산하지 않는다** — 카운터도 `%n` 치환도 패스의 일이다.

    `numId` 순서로 낸다 — `set` 순회를 출력에 쓰지 않는다 (AGENTS §2-3).
    """
    indents = _lvl_indents(data)
    out = []
    for num_id in sorted(_NUMBERING.ids(), key=lambda s: (len(s), s)):
        levels = _NUMBERING.levels(num_id)
        # 수준을 가져온 `numId` — `numStyleLink` 를 따라가면 그쪽이다
        source = num_id
        # **`w:numStyleLink` 를 따라간다.** 수준이 비어 있고 링크가 있으면
        # 그 스타일이 가리키는 `numId` 의 수준을 쓴다 — 선언을 따라가는
        # 것이고 추론이 아니다. 실측: `pc_productivity_vol3` 의 164문단이
        # 이 경로이고, 따라가지 않으면 번호가 통째로 빈다
        seen = set()
        ident = _NUMBERING.link_of(num_id) if not levels else ""
        while ident and ident not in seen and len(seen) < 8:
            seen.add(ident)
            other = _STYLES.resolve(ident).num_id
            if not other:
                break
            levels = _NUMBERING.levels(other)
            if levels:
                source = other
                break
            ident = _NUMBERING.link_of(other)
        out.append(ir0.NumDef(
            num_id=num_id,
            abstract=_NUMBERING.abstract(num_id),
            levels=tuple(
                ir0.NumLevel(ilvl=index, start=one.start,
                             start_override=one.start_override,
                             fmt=one.fmt, text=one.text,
                             restart=one.restart, legal=one.legal,
                             suffix=one.suffix, style=one.style,
                             ind=indents.get((source, index),
                                             ir0.ParaFormat()))
                for index, one in sorted(levels.items()))))
    return tuple(out)


def _paragraph(node: ET.Element) -> ir0.Paragraph:
    props = _props(node)
    style = node.find(W + "pPr/" + W + "pStyle")
    outline = node.find(W + "pPr/" + W + "outlineLvl")
    num = node.find(W + "pPr/" + W + "numPr")
    numbering = None
    if num is not None:
        num_id = num.find(W + "numId")
        ilvl = num.find(W + "ilvl")
        num_id = num_id.get(W + "val", "") if num_id is not None else ""
        index = _int(ilvl.get(W + "val") if ilvl is not None else None) or 0
        found = _NUMBERING.level(num_id, index)
        numbering = ir0.NumRef(num_id=num_id, level=index,
                               fmt=found.fmt, lvl_text=found.text)
    inlines, marks, events = _inlines(node)
    fields, books = _marks_of(events, sum(len(ir0.text_of(one))
                                          for one in inlines))
    return ir0.Paragraph(
        inlines=inlines, page_marks=marks, fields=fields, bookmarks=books,
        style=_para_ref(style.get(W + "val", "") if style is not None
                        else ""),
        outline=_int(outline.get(W + "val") if outline is not None else None),
        numbering=numbering, props=props)


def _cell(node: ET.Element,
          binding: Tuple[Tuple[str, str], ...] = (),
          boxes: bool = False) -> ir0.Cell:
    span = node.find(W + "tcPr/" + W + "gridSpan")
    merge = node.find(W + "tcPr/" + W + "vMerge")
    return ir0.Cell(
        blocks=_blocks(node, boxes),
        grid_span=_int(span.get(W + "val") if span is not None else None) or 1,
        v_merge=("" if merge is None
                 else (merge.get(W + "val") or "continue")),
        binding=binding, props=_props(node))


def _binding(node: ET.Element) -> Tuple[str, str]:
    """`w:sdt` 의 (alias, xpath). 결속 유무가 신뢰도 신호다."""
    pr = node.find(W + "sdtPr")
    alias = pr.find(W + "alias") if pr is not None else None
    bind = pr.find(W + "dataBinding") if pr is not None else None
    return ((alias.get(W + "val", "") if alias is not None else ""),
            (bind.get(W + "xpath", "") if bind is not None else ""))


def _rows(node: ET.Element,
          binding: Tuple[Tuple[str, str], ...] = (),
          boxes: bool = False) -> List[ir0.Row]:
    """`w:tr` 을 거둔다. `w:sdt` 로 감싸인 행도 꺼내고 **결속을 행에 붙인다.**"""
    out: List[ir0.Row] = []
    for child in node:
        if child.tag == W + "tr":
            out.append(ir0.Row(cells=tuple(_cells(child, boxes=boxes)),
                               binding=binding, props=_props(child)))
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            if content is not None:
                out.extend(_rows(content, binding + (_binding(child),),
                                 boxes))
        elif child.tag in (W + "bookmarkStart", W + "bookmarkEnd"):
            _hold(child)
    return out


def _cells(row: ET.Element,
           binding: Tuple[Tuple[str, str], ...] = (),
           boxes: bool = False) -> List[ir0.Cell]:
    """`w:tc` 를 거둔다. `w:sdt` 로 감싸인 셀도 꺼내고 **결속을 셀에 붙인다.**

    실측: sample 의 `주제` 가 `tbl/tr/sdt` 자리다. 감싼 `w:sdt` 를 그냥 벗기면
    "이 셀의 값이 `dc:subject` 에 결속돼 있다"는 사실이 사라진다. 그 결속
    유무가 신뢰도 신호이므로 버리면 안 된다.
    """
    out: List[ir0.Cell] = []
    for child in row:
        if child.tag == W + "tc":
            out.append(_cell(child, binding, boxes))
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            if content is not None:
                out.extend(_cells(content, binding + (_binding(child),),
                                  boxes))
        elif child.tag in (W + "bookmarkStart", W + "bookmarkEnd"):
            _hold(child)
    return out

def _table(node: ET.Element, boxes: bool = False) -> ir0.Table:
    style = node.find(W + "tblPr/" + W + "tblStyle")
    grid = tuple(_twip(col, "w")
                 for col in node.findall(W + "tblGrid/" + W + "gridCol"))
    # `w:sdt` 가 행 자리와 셀 자리에도 온다. `findall("tc")` 만 보면 감싸진
    # 셀을 통째로 놓친다. 실측: sample 의 `body/tbl/tr/sdt` 안에 셀 1개.
    rows = tuple(_rows(node, boxes=boxes))
    return ir0.Table(rows=rows, grid=grid, props=_props(node),
                     style=_ref(style.get(W + "val", "")
                                if style is not None else ""))


def _gallery(node: ET.Element) -> str:
    """`w:sdtPr/w:docPartGallery/@w:val` 원문 (F8-2). 없으면 빈 문자열."""
    pr = node.find(W + "sdtPr")
    if pr is None:
        return ""
    for item in pr.iter(W + "docPartGallery"):
        return item.get(W + "val", "")
    return ""


def _sdt(node: ET.Element, boxes: bool = False) -> ir0.Sdt:
    pr = node.find(W + "sdtPr")
    alias = pr.find(W + "alias") if pr is not None else None
    bind = pr.find(W + "dataBinding") if pr is not None else None
    content = node.find(W + "sdtContent")
    return ir0.Sdt(
        alias=(alias.get(W + "val", "") if alias is not None else ""),
        xpath=(bind.get(W + "xpath", "") if bind is not None else ""),
        gallery=_gallery(node),
        blocks=_blocks(content, boxes) if content is not None else ())


MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"


def _embed(node: ET.Element) -> Optional[ir0.Embed]:
    """`w:object` → `ir0.Embed`. **계산하지 않고 옮겨 적는다.**

    `o:OLEObject` 가 없으면 개체가 아니다 — VML 도형만 든 `w:object` 가
    그렇고, 그 경로는 F-4 다.
    """
    ole = node.find(O + "OLEObject")
    if ole is None:
        return None
    rid = ole.get(R + "id", "")
    found = _RELS.target(rid)
    shot = ""
    for picture in node.iter(V + "imagedata"):
        got = _RELS.target(picture.get(R + "id", ""))
        shot = got.path or got.url
    return ir0.Embed(prog_id=ole.get("ProgID", ""),
                     kind=ole.get("Type", "") or "Embed",
                     rid=rid,
                     target=found.path or found.url,
                     external=found.external,
                     preview=shot)


def _textboxes(para: ET.Element) -> List[ET.Element]:
    """그 문단에 앵커된 `w:txbxContent`. **`mc:Fallback` 쪽은 뺀다** (D-53).

    `mc:AlternateContent` 는 같은 상자를 `mc:Choice`(DrawingML)와
    `mc:Fallback`(VML) 로 **두 벌** 적는다. 둘 다 읽으면 글자가 두 벌이
    된다 — 실측 295 / 295 쌍이다. `Choice` 쪽만 읽는다.
    """
    parent = {kid: node for node in para.iter() for kid in node}
    out: List[ET.Element] = []
    for box in para.iter(W + "txbxContent"):
        cursor = parent.get(box)
        skip = False
        while cursor is not None and cursor is not para:
            if cursor.tag == MC + "Fallback":
                skip = True            # 같은 상자의 VML 사본이다
                break
            if cursor.tag in (W + "txbxContent", W + "p"):
                skip = True            # **더 안쪽 문단의 상자**다
                break                  # 그 문단이 자기 차례에 펼친다
            cursor = parent.get(cursor)
        if not skip:
            out.append(box)
    return out


def _boxed(para: ET.Element, at: int, boxes: bool) -> List[ir0.Block]:
    """그 문단에 앵커된 상자의 블록. `at` 은 **앵커 문단의 색인**이다.

    **선형화 규칙** — 블록은 문단 안에 들어갈 수 없으므로 담고 있는 문단
    **바로 뒤**에 펼친다. 화면 위치로 순서를 바꾸지 않는다 (D-53).

    본문(`_blocks`)과 파트(`_blocks_of`)가 **같은 함수를 쓴다.** 두 벌로
    적었을 때 파트 쪽에 분기가 없어 201문단을 잃었다 (F-36).

    `box` 는 `_textboxes` 가 내는 순서의 색인이다 (D-138). 안쪽 상자의
    블록도 여기서 `anchor` 와 함께 **바깥 번호로 덮인다** — 안쪽 상자는
    바깥 상자의 내용으로 접힌다.
    """
    out: List[ir0.Block] = []
    if not boxes:
        return out
    for number, box in enumerate(_textboxes(para)):
        for block in _blocks(box, boxes):
            out.append(dataclasses.replace(block, origin="textbox",
                                           anchor=str(at), box=str(number))
                       if hasattr(block, "origin") else block)
    return out


def _blocks(owner: ET.Element,
            boxes: bool = False) -> Tuple[ir0.Block, ...]:
    """블록 열. `boxes` 가 참이면 **텍스트 상자를 펼친다** (D-53).

    본문과 파트 둘 다 참으로 준다. 파트에서 끄면 **상자 안 문단이 IR₀ 에
    아예 오지 않는다** — reader 의 "원본 정보를 손실 없이 옮긴다" 를 깨는
    것이고, 출력하지 않는 것은 뒤 단계(`emit`)의 정책이다 (F-36).
    """
    out: List[ir0.Block] = []
    for child in owner:
        if child.tag == W + "p":
            out.append(_paragraph(child))
            out.extend(_boxed(child, len(out) - 1, boxes))
        elif child.tag == W + "tbl":
            out.append(_table(child, boxes))
        elif child.tag == W + "sdt":
            out.append(_sdt(child, boxes))
        elif child.tag in (W + "bookmarkStart", W + "bookmarkEnd"):
            _hold(child)            # 문단 밖 책갈피 — 다음 문단에 붙는다
    return tuple(out)


def _part_blocks(root: ET.Element):
    """파트 루트에서 블록을 거둔다.

    `header1.xml`·`footer1.xml` 은 루트 직속이 `w:p` 지만,
    `footnotes.xml`·`endnotes.xml`·`comments.xml` 은 **래퍼가 한 겹 더** 있다
    (`w:footnote`·`w:endnote`·`w:comment`). 직속만 보면 본문을 통째로 잃는다 —
    실측: 세 문서에서 각주 각 4문단.
    """
    out: List[ir0.Block] = []
    notes: List[ir0.Note] = []
    for child in root:
        if child.tag in (W + "footnote", W + "endnote", W + "comment"):
            # **id 를 지킨다** (D-62 · F-1). 래퍼를 펴면서 버리면 참조와
            # 정의를 짝지을 근거가 사라지고, 뒤 단계가 위치로 메우게 된다
            #
            # **상자를 펼친다** (F-36). `anchor` 는 **래퍼 안 색인**이다 —
            # `w:footnote` 가 그 블록을 담은 컨테이너다
            inner = tuple(_blocks(child, True))
            notes.append(ir0.Note(ident=child.get(W + "id", ""),
                                  blocks=inner))
            out.extend(inner)
        else:
            out.extend(_blocks_of(child, True, len(out)))
    return tuple(out), tuple(notes)


def _blocks_of(child: ET.Element, boxes: bool = False,
               at: int = 0) -> List[ir0.Block]:
    """파트 루트의 자식 하나를 블록으로. `at` 은 **담길 컨테이너 안 색인**.

    `_blocks` 와 같은 분기를 쓴다 — 셋 다 `boxes` 를 넘기지 않아 파트 안
    상자 문단 201개가 IR₀ 에 오지 않았다 (F-36 · 직속 198 · 표 칸 2 ·
    `sdt` 1).
    """
    if child.tag == W + "p":
        return [_paragraph(child)] + _boxed(child, at, boxes)
    if child.tag == W + "tbl":
        return [_table(child, boxes)]
    if child.tag == W + "sdt":
        return [_sdt(child, boxes)]
    return []

def _int_attr(node: Optional[ET.Element], name: str, fallback: int) -> int:
    """`node/@name` 을 정수로. 없거나 숫자가 아니면 `fallback`."""
    if node is None:
        return fallback
    try:
        return int(node.get(W + name, "") or fallback)
    except ValueError:
        return fallback


def _section(node: ET.Element, at: int = -1) -> ir0.Section:
    kind = node.find(W + "type")
    size = node.find(W + "pgSz")
    margin = node.find(W + "pgMar")
    cols = node.find(W + "cols")
    return ir0.Section(
        at=at,
        # 선언이 없으면 1 단 · 간격 0 이다 (D-34)
        columns=_int_attr(cols, "num", 1),
        gutter=_int_attr(cols, "space", 0),
        # 선언이 없으면 `nextPage` — ECMA-376 의 기본값이다. 우리가 고른
        # 값이 아니므로 상수로 세지 않는다
        kind=(kind.get(W + "val", "nextPage") if kind is not None
              else "nextPage"),
        page=(_twip(size, "w"), _twip(size, "h")),
        margins=({_local(k): ir0.Prop(attrs=((_local(k), v),))
                  for k, v in margin.attrib.items()} if margin is not None
                 else {}),
        header_refs=tuple((h.get(W + "type", ""), h.get(R + "id", ""))
                          for h in node.findall(W + "headerReference")),
        footer_refs=tuple((f.get(W + "type", ""), f.get(R + "id", ""))
                          for f in node.findall(W + "footerReference")))


def _sections(body: ET.Element) -> Tuple[ir0.Section, ...]:
    """`w:sectPr` 을 **본문 순서**로 거두고 `at` 에 자리를 적는다.

    전에는 `root.iter(W + "sectPr")` 로 평평하게 모아 **어느 block 에 붙은
    것인지를 잃었다.** block 번호는 `_blocks` 과 같은 규칙으로 센다
    (`w:p`·`w:tbl`·`w:sdt` 만 block 이다).

    `w:sectPr` 은 두 자리에 온다.

        문단의 `w:pPr` 안      그 문단에서 절이 끝난다  →  at = 그 block 번호
        `w:body` 직속 (마지막)  문서 끝                  →  at = -1

    `.iter()` 로 block 안쪽까지 보는 이유: 표 셀이나 `w:sdt` 안의 문단에도
    붙을 수 있고, 놓치면 `04_check/roundtrip.py` 의 `절` 수가 어긋난다.
    """
    out: List[ir0.Section] = []
    index = 0
    for child in body:
        if child.tag in (W + "p", W + "tbl", W + "sdt"):
            for node in child.iter(W + "sectPr"):
                out.append(_section(node, at=index))
            index += 1
        elif child.tag == W + "sectPr":
            out.append(_section(node=child, at=-1))
    return tuple(out)


# ── 묶음 ────────────────────────────────────────────────────────────────


def part(src: str, name: str) -> Optional[bytes]:
    """패키지 안의 파트 하나를 바이트로. **`.docx` 와 풀어놓은 트리를 다 받는다.**

    `_read` 의 공개 이름이다. 미디어를 꺼내는 쪽(CLI)이 같은 길을 써야 한다 —
    `zipfile` 만 쓰면 하네스가 넘기는 **풀어놓은 OOXML 트리**에서 미디어가
    하나도 안 나온다 (실측: 자산 회수 0/6).
    """
    return _read(src, name)


def _read(src: str, name: str) -> Optional[bytes]:
    if os.path.isdir(src):
        path = os.path.join(src, *name.split("/"))
        if not os.path.isfile(path):
            return None
        with open(path, "rb") as handle:
            return handle.read()
    with zipfile.ZipFile(src) as archive:
        try:
            return archive.read(name)
        except KeyError:
            return None


def _names(src: str) -> List[str]:
    if os.path.isdir(src):
        out = []
        for root, _, files in os.walk(src):
            for name in files:
                rel = os.path.relpath(os.path.join(root, name), src)
                out.append(rel.replace(os.sep, "/"))
        return sorted(out)
    with zipfile.ZipFile(src) as archive:
        return sorted(archive.namelist())


def _doc_props(src: str) -> Dict[str, ir0.Prop]:
    """`docProps` 3종. 값만 거두고 신뢰도는 판단하지 않는다."""
    out: Dict[str, ir0.Prop] = {}
    for part in ("core", "app", "custom"):
        data = _read(src, "docProps/%s.xml" % part)
        if data is None:
            continue
        try:
            root = ET.fromstring(data)
        except ET.ParseError:
            continue
        for el in root.iter():
            if el is root:
                continue
            name = el.get("name") or _local(el.tag)
            text = (el.text or "").strip()
            if text:
                out["%s/%s" % (part, name)] = ir0.Prop(
                    attrs=(("value", text),))
    return out


def parse(src: str) -> ir0.Document:
    """`.docx` 또는 풀어놓은 디렉터리를 IR0 으로."""
    global _STYLES
    _STYLES = Styles(_read(src, "word/styles.xml"))
    global _NUMBERING
    numbering = _read(src, "word/numbering.xml")
    _NUMBERING = Numbering(numbering)
    global _RELS
    # 파트마다 따로 있다. 실측상 파트 안의 Drawing·Hyperlink 는 0 건이라 지금
    # 쓰이는 것은 `document.xml.rels` 뿐이지만, 같은 코드를 파트마다 적용하는
    # 것이므로 쓰이지 않는 분기가 아니다.
    # `word/_rels/` 만 보면 `word/charts/_rels/chart1.xml.rels` 를 놓친다.
    # `rels.py` 의 `_owner` 는 어느 깊이든 처리한다.
    #
    # **뿌리의 `_rels/.rels` 도 담는다** — 본문 파트를 그 관계로 찾는다
    # (`Rels.main` · F-11). 뿌리 이름에는 앞 슬래시가 없어 `"/_rels/" in
    # name` 만으로는 빠진다 (Q-40)
    names = _names(src)
    blobs = {}
    for name in names:
        if "/_rels/" in "/" + name and name.endswith(".rels"):
            blob = _read(src, name)
            if blob:
                blobs[name] = blob
    _RELS = Rels(blobs, set(names))

    global _CHARTS
    parts = {}
    for name in _names(src):
        if name.startswith("word/charts/") and name.endswith(".xml"):
            blob = _read(src, name)
            if blob:
                parts[name] = blob
    _CHARTS = Charts(parts)
    data = _read(src, _RELS.main)
    if data is None:
        raise ValueError("%s 이 없다: %s" % (_RELS.main, src))
    root = ET.fromstring(data)
    body = root.find(W + "body")
    if body is None:
        raise ValueError("w:body 가 없다: %s" % src)

    sections = _sections(body)
    # 파트를 **관계로** 찾는다. 이름 정규식은 쓰지 않는다 — `_PART_KINDS` 주석
    # 참조. `rId` 순서가 아니라 경로 순서로 담아 결정성을 고정한다.
    parts = []
    found = []
    hangs: List[ir0.BookMark] = []       # 붙일 문단이 없던 책갈피 (F8-1)
    for rid, target in _RELS.by_kind(_RELS.main, _PART_KINDS):
        found.append((target.path, rid))
    for path, rid in sorted(set(found)):
        raw = _read(src, path)
        if raw is None:
            continue
        try:
            sub = ET.fromstring(raw)
        except ET.ParseError:
            continue
        # **루트마다 필드 스택과 책갈피 대기열을 비운다** (F8-1) — 본문에서
        # 열린 필드가 파트로 새면 구간이 엉킨다
        _reset_marks()
        blocks, notes = _part_blocks(sub)
        tail = list(_hangs())
        parts.append(ir0.Part(name=path,
                              kind=_RELS.target(rid).kind,
                              blocks=blocks,
                              notes=notes))
        hangs.extend(tail)

    _reset_marks()
    made = _blocks(body, True)
    hangs.extend(_hangs())
    name = os.path.basename(os.path.normpath(src))
    return ir0.Document(body=made, sections=sections,
                        parts=tuple(parts), props=_doc_props(src),
                        bookmarks=tuple(hangs),
                        source=name + ".docx" if os.path.isdir(src) else name,
                        default_size=_STYLES.default_size,
                        numbering_defs=_num_defs(numbering),
                        table_styles=_table_styles(),
                        para_defaults=_format(_STYLES.defaults))
