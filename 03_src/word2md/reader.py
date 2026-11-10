"""OOXML → IR.

리더는 **옮기기만** 한다. 삭제·이동·병합·판정은 전부 패스 소관이다
(AGENTS.md 4). 지키는 불변식은 하나다 — 최상위 블록 수가 그대로 유지된다
(RQ-RD-10). 빈 문단도, 페이지 나눔 문단도, 20px 장식 아이콘도 그대로 담는다.

머리말·꼬리말·각주·미주·주석 파트는 **읽지 않는다**. `word/document.xml` 만
읽으므로 그 내용이 본문으로 새어 들어올 길이 없다 (RQ-RD-09). 머리말의 분류
표시를 frontmatter 로 옮기는 일은 meta 소관이다.

스타일·번호 해석은 `styles.py`·`numbering.py` 에 맡긴다. 둘은 조회만 하고
판정하지 않으므로 여기서 정책이 생기지 않는다.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import List, Optional, Tuple

from . import model, numbering, package, styles

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

DOCUMENT_PART = "word/document.xml"


def _int(value) -> Optional[int]:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _val(parent: Optional[ET.Element], tag: str) -> str:
    """`<tag w:val="...">` 의 값. 요소가 없으면 빈 문자열."""
    node = None if parent is None else parent.find(tag)
    return "" if node is None else (node.get(W + "val") or "")


# OOXML 은 `nil` 과 `none` 을 모두 "테두리 없음"으로 쓴다. 한쪽만 보면 생성기에
# 따라 판정이 갈린다.
NO_BORDER = frozenset({"none", "nil"})


def _all_none(borders: Optional[ET.Element]) -> Optional[bool]:
    """선언된 테두리가 전부 없음인지. **선언 자체가 없으면 `None`.**

    "없다고 선언됨"과 "선언이 없음"을 구별해야 상속을 타고 내려갈 수 있다.
    """
    if borders is None:
        return None
    values = [(child.get(W + "val") or "") for child in borders]
    if not values:
        return None
    return all(value in NO_BORDER for value in values)


class _Reader:
    """한 묶음을 읽는 동안의 상태. 스타일·번호·관계를 들고 있는다."""

    def __init__(self, pkg: package.Package):
        self.pkg = pkg
        self.styles = styles.Styles(pkg.read("word/styles.xml"))
        self.numbering = numbering.Numbering(pkg.read("word/numbering.xml"))
        self.rels = pkg.rels(DOCUMENT_PART)

    def document(self) -> model.Document:
        data = self.pkg.read(DOCUMENT_PART)
        if data is None:
            raise ValueError("%s 가 없습니다" % DOCUMENT_PART)
        body = ET.fromstring(data).find(W + "body")
        return model.Document(blocks=() if body is None else self._blocks(body))

    def _blocks(self, parent: ET.Element) -> Tuple[model.Block, ...]:
        """직계 자식만 본다. 표 셀 안의 문단은 셀을 읽을 때 따로 처리한다."""
        out: List[model.Block] = []
        for child in parent:
            if child.tag == W + "p":
                out.append(self._paragraph(child))
            elif child.tag == W + "tbl":
                out.append(self._table(child))
        return tuple(out)

    # ----- 문단 -----

    def _paragraph(self, node: ET.Element) -> model.Paragraph:
        ppr = node.find(W + "pPr")
        style_id = _val(ppr, W + "pStyle")
        list_id, ordered = self._list(ppr)
        return model.Paragraph(
            inlines=self._inlines(node, style_id),
            style=style_id,
            style_name=self.styles.style_name(style_id),
            outline_level=self._outline(ppr, style_id),
            list_id=list_id,
            ordered=ordered,
            indent=self._indent(ppr),
            align=_val(ppr, W + "jc"),
        )

    def _outline(self, ppr: Optional[ET.Element], style_id: str) -> int:
        """문단에 직접 적힌 개요 수준이 스타일의 것보다 우선한다."""
        direct = _int(_val(ppr, W + "outlineLvl"))
        if direct is not None:
            return direct
        return self.styles.outline_level(style_id)

    def _list(self, ppr: Optional[ET.Element]) -> Tuple[int, bool]:
        """목록 정보. 목록이 아니면 `(0, False)`.

        `numId` 가 정의에 없어도 목록 표시 자체는 남긴다 — 문서가 목록이라고
        적어 둔 사실이므로 버리면 손실이다.
        """
        numpr = None if ppr is None else ppr.find(W + "numPr")
        if numpr is None:
            return 0, False
        num_id = _int(_val(numpr, W + "numId"))
        if num_id is None:
            return 0, False
        ilvl = _int(_val(numpr, W + "ilvl")) or 0
        fmt = self.numbering.list_format(num_id, ilvl)
        return num_id, bool(fmt is not None and fmt.ordered)

    def _indent(self, ppr: Optional[ET.Element]) -> model.Length:
        ind = None if ppr is None else ppr.find(W + "ind")
        left = None if ind is None else _int(ind.get(W + "left"))
        return model.Length() if left is None else model.Length.from_twip(left)

    # ----- 인라인 -----

    def _inlines(self, para: ET.Element, style_id: str) -> Tuple[model.Inline, ...]:
        out: List[model.Inline] = []
        for child in para:
            if child.tag == W + "r":
                out.extend(self._run(child, style_id, link=""))
            elif child.tag == W + "hyperlink":
                target = self.rels.get(child.get(R + "id") or "", "")
                for run in child.findall(W + "r"):
                    out.extend(self._run(run, style_id, link=target))
            elif child.tag in (M + "oMath", M + "oMathPara"):
                out.append(self._math(child))
        return tuple(out)

    def _math(self, node: ET.Element) -> model.Run:
        """수식을 **원문 그대로** 담는다 (RQ-RD-12). 번역은 패스 소관이다.

        `m:oMath` 와 `m:oMathPara` 는 `w:r` 의 형제이므로, `w:r` 만 읽던 동안
        수식이 통째로 유실됐다 — 인라인은 빈칸이 되고 블록은 블록째 사라졌다.

        **감싼 원소까지** 직렬화한다. 인라인(`oMath`)과 블록(`oMathPara`)의
        구분이 그 태그에만 있으므로, 안쪽만 담으면 패스가 복원할 수 없다.
        """
        return model.Run(omml=ET.tostring(node, encoding="unicode"))

    def _run(self, node: ET.Element, style_id: str,
             link: str) -> List[model.Inline]:
        """한 런이 이미지와 텍스트를 함께 담을 수 있으므로 목록을 돌려준다.

        런을 합치지도 쪼개지도 않는다. 같은 서식의 인접 런 병합은 작성기
        소관이고, 그때 키에 링크가 반드시 들어가야 한다.
        """
        rpr = node.find(W + "rPr")
        fmt = self.styles.run_format(para_style=style_id,
                                     char_style=_val(rpr, W + "rStyle"),
                                     direct=rpr)
        out: List[model.Inline] = []
        texts: List[str] = []
        break_page = False
        for child in node:
            if child.tag == W + "t":
                texts.append(child.text or "")
            elif child.tag == W + "tab":
                texts.append("\t")
            elif child.tag == W + "br":
                break_page = break_page or child.get(W + "type") == "page"
            elif child.tag == W + "drawing":
                image = self._image(child)
                if image is not None:
                    out.append(image)
        if texts or break_page or not out:
            out.append(model.Run(text="".join(texts), bold=fmt.bold,
                                 italic=fmt.italic, mono=fmt.mono,
                                 link=link, break_page=break_page))
        return out

    def _image(self, drawing: ET.Element) -> Optional[model.Image]:
        """렌더 크기는 원본 EMU 그대로 담는다. 픽셀 환산은 읽는 쪽에서 한다."""
        anchor = drawing.find(WP + "inline")
        floating = anchor is None
        if anchor is None:
            anchor = drawing.find(WP + "anchor")
        if anchor is None:
            return None
        extent = anchor.find(WP + "extent")
        blip = anchor.find(".//" + A + "blip")
        if extent is None or blip is None:
            return None
        return model.Image(
            rid=blip.get(R + "embed") or "",
            width=model.Length.from_emu(_int(extent.get("cx")) or 0),
            height=model.Length.from_emu(_int(extent.get("cy")) or 0),
            floating=floating,
        )

    # ----- 표 -----

    def _cell(self, node: ET.Element) -> model.Cell:
        """셀 하나. 병합 증거를 기록하고 복제는 하지 않는다 (RQ-RD-11).

        `w:gridSpan` 은 셀이 차지하는 격자 열 수, `w:vMerge` 는 위 셀의 연장임을
        나타낸다. 값 없는 `<w:vMerge/>` 는 OOXML 상 `continue` 이고, `restart` 는
        병합의 **시작**이므로 내용을 가진 셀이다.

        덮인 셀을 채우는 것은 정책이므로 패스 소관이다 (AGENTS.md 4).
        """
        span = _int(_val(node.find(W + "tcPr"), W + "gridSpan"))
        vmerge = node.find(W + "tcPr/" + W + "vMerge")
        merged = (vmerge is not None
                  and (vmerge.get(W + "val") or "continue") == "continue")
        return model.Cell(blocks=self._blocks(node),
                          colspan=span if span and span > 0 else 1,
                          merged=merged)

    def _table(self, node: ET.Element) -> model.Table:
        rows = tuple(
            tuple(self._cell(cell) for cell in row.findall(W + "tc"))
            for row in node.findall(W + "tr"))
        return model.Table(rows=rows, borderless=self._borderless(node))

    def _borderless(self, node: ET.Element) -> bool:
        """테두리가 전부 없다고 **선언된** 표인지 돌려준다.

        근거는 세 곳이다 (AGENTS.md 4):

          1. 표 스타일이 물려주는 `tblBorders` (`basedOn` 체인 포함)
          2. 표가 직접 쓴 `tblBorders` — 1 을 덮는다
          3. 셀의 `tcBorders` — 그 셀에 대해 1·2 를 덮는다

        **모든 셀**이 테두리 없음으로 귀결될 때만 참이다. 셀 하나라도 테두리를
        남기면 배치용으로 단정하지 않는다.

        선언이 아무 곳에도 없으면 거짓이다 — 근거가 없는 것과 "없음"이라고
        선언된 것은 다르다. 평탄화 여부는 패스 3 이 정한다.
        """
        table_none = _all_none(node.find(W + "tblPr/" + W + "tblBorders"))
        if table_none is None:
            style = node.find(W + "tblPr/" + W + "tblStyle")
            if style is not None:
                table_none = _all_none(
                    self.styles.table_borders(style.get(W + "val") or ""))
        saw_declaration = table_none is not None
        for row in node.findall(W + "tr"):
            for cell in row.findall(W + "tc"):
                cell_none = _all_none(
                    cell.find(W + "tcPr/" + W + "tcBorders"))
                if cell_none is None:
                    cell_none = table_none
                else:
                    saw_declaration = True
                if cell_none is not True:
                    return False
        return saw_declaration


def read(src: str) -> model.Document:
    """docx 파일 또는 풀어놓은 OOXML 디렉터리를 IR 로 읽는다."""
    return _Reader(package.Package(src)).document()
