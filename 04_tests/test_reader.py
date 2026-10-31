"""reader.py 단위 테스트.

리더는 OOXML 을 IR 로 옮기기만 한다. 삭제·이동·병합·판정은 전부 패스 소관이다
(AGENTS.md 4). 그래서 여기서 확인하는 것은 "빠짐없이, 순서대로, 해석 없이
옮겼는가" 하나다.

AGENTS.md 6.2 에 따라 최소 `.docx` 를 zipfile 로 만들어 입력한다. 픽스처는
test_integration.py 에서만 쓴다.
"""

from __future__ import annotations

import os
import tempfile
import unittest
import zipfile

from word2md import model, reader

NS = (
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
)
RELS_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
IMAGE_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"
LINK_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"
LINK_URL = "https://spec.commonmark.org/0.31.2/"

_PARTS = {"styles": "word/styles.xml", "numbering": "word/numbering.xml",
          "rels": "word/_rels/document.xml.rels", "header": "word/header1.xml",
          "footer": "word/footer1.xml"}


def _image(rid, cx, cy):
    """`<w:drawing>` 최소형. 실제 문서는 pic:pic 을 한 겹 더 두른다."""
    return ('<w:r><w:drawing><wp:inline>'
            '<wp:extent cx="%s" cy="%s"/>'
            '<a:graphic><a:graphicData><a:blip r:embed="%s"/></a:graphicData>'
            '</a:graphic></wp:inline></w:drawing></w:r>' % (cx, cy, rid))


def _rels(*entries):
    body = "".join('<Relationship Id="%s" Type="%s" Target="%s"%s/>'
                   % (rid, kind, target,
                      ' TargetMode="External"' if external else "")
                   for rid, kind, target, external in entries)
    return '<Relationships xmlns="%s">%s</Relationships>' % (RELS_NS, body)


def _texts(document):
    """문서 전체의 평문. 머리말·꼬리말 누출 확인용."""
    parts = []
    for block in document.blocks:
        if isinstance(block, model.Table):
            for row in block.rows:
                for cell in row:
                    parts.extend(b.text for b in cell.blocks
                                 if isinstance(b, model.Paragraph))
        else:
            parts.append(block.text)
    return "\n".join(parts)


class ReaderTestBase(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self._seq = 0

    def read(self, body, **parts):
        """`<w:body>` 조각을 최소 docx 로 감싸 읽는다."""
        self._seq += 1
        path = os.path.join(self._tmp.name, "t%d.docx" % self._seq)
        contents = {
            "[Content_Types].xml": "<Types/>",
            "word/document.xml": '<w:document %s><w:body>%s</w:body></w:document>'
                                 % (NS, body),
        }
        for key, data in parts.items():
            contents[_PARTS[key]] = data
        with zipfile.ZipFile(path, "w") as archive:
            for name, data in contents.items():
                archive.writestr(name, data.encode("utf-8"))
        return reader.read(path)


class BlockOrderTest(ReaderTestBase):

    def test_top_level_order_is_preserved(self):
        """[RQ-RD-01] `w:body` 자식의 문서 순서를 그대로 옮긴다."""
        document = self.read(
            '<w:p><w:r><w:t>첫</w:t></w:r></w:p>'
            '<w:tbl><w:tr><w:tc><w:p/></w:tc></w:tr></w:tbl>'
            '<w:p><w:r><w:t>끝</w:t></w:r></w:p>')
        self.assertEqual([type(b).__name__ for b in document.blocks],
                         ["Paragraph", "Table", "Paragraph"])
        self.assertEqual(document.blocks[0].text, "첫")
        self.assertEqual(document.blocks[2].text, "끝")

    def test_block_count_is_preserved(self):
        """[RQ-RD-10] **불변식** — 리더는 블록을 추가하거나 삭제하지 않는다.

        빈 문단도, 페이지 나눔 문단도 그대로 남는다. 제거는 패스 소관이다.
        """
        body = ("".join('<w:p><w:r><w:t>%d</w:t></w:r></w:p>' % i for i in range(4))
                + '<w:p/>'
                + '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
                + '<w:tbl><w:tr><w:tc><w:p/></w:tc></w:tr></w:tbl>')
        self.assertEqual(len(self.read(body).blocks), 7)

    def test_empty_body(self):
        """[RQ-RD-01] 빈 본문도 정상 입력이다."""
        self.assertEqual(self.read("").blocks, ())


class ParagraphTest(ReaderTestBase):

    STYLES = ('<w:styles %s>'
              '<w:style w:type="paragraph" w:styleId="Heading1">'
              '<w:name w:val="Heading 1"/>'
              '<w:pPr><w:outlineLvl w:val="0"/></w:pPr></w:style>'
              '</w:styles>') % NS

    def test_evidence_is_recorded_without_verdict(self):
        """[RQ-RD-02 · D-09] 증거는 담되 `level` 은 채우지 않는다.

        헤딩 판정은 `RQ-NM-00` 패스 소관이다. 리더가 여기서 판정하면
        AGENTS.md 4("리더는 정책 판단 일체 금지")를 깬다.
        """
        document = self.read(
            '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>'
            '<w:r><w:t>개요</w:t></w:r></w:p>', styles=self.STYLES)
        para = document.blocks[0]
        self.assertEqual(para.style, "Heading1")
        self.assertEqual(para.style_name, "Heading 1")
        self.assertEqual(para.outline_level, 0)
        self.assertEqual(para.level, 0, "리더가 헤딩을 판정했다")

    def test_direct_outline_level_wins_over_style(self):
        """[RQ-RD-02] 문단에 직접 적힌 `w:outlineLvl` 이 스타일보다 우선한다."""
        document = self.read(
            '<w:p><w:pPr><w:pStyle w:val="Heading1"/>'
            '<w:outlineLvl w:val="3"/></w:pPr>'
            '<w:r><w:t>개요</w:t></w:r></w:p>', styles=self.STYLES)
        self.assertEqual(document.blocks[0].outline_level, 3)

    def test_no_style_is_not_an_error(self):
        """[RQ-RD-02 · RQ-STY-02] 스타일 없는 문단이 본문의 대부분이다."""
        para = self.read('<w:p><w:r><w:t>본문</w:t></w:r></w:p>').blocks[0]
        self.assertEqual(para.style, "")
        self.assertEqual(para.style_name, "")
        self.assertEqual(para.outline_level, -1)

    def test_indent_and_alignment(self):
        """[RQ-RD-02] 들여쓰기는 twip, 정렬은 `w:jc` 값 그대로."""
        para = self.read('<w:p><w:pPr><w:ind w:left="504"/>'
                         '<w:jc w:val="center"/></w:pPr>'
                         '<w:r><w:t>인용</w:t></w:r></w:p>').blocks[0]
        self.assertEqual(para.indent.twip, 504.0)
        self.assertEqual(para.align, "center")

    def test_indent_default_is_zero_length(self):
        """[RQ-IR-02] 들여쓰기가 없으면 길이 0 이다. `None` 이 아니다."""
        para = self.read('<w:p><w:r><w:t>본문</w:t></w:r></w:p>').blocks[0]
        self.assertIsInstance(para.indent, model.Length)
        self.assertEqual(para.indent.emu, 0)


class ListTest(ReaderTestBase):

    NUMBERING = ('<w:numbering %s>'
                 '<w:abstractNum w:abstractNumId="3"><w:lvl w:ilvl="0">'
                 '<w:numFmt w:val="decimal"/></w:lvl></w:abstractNum>'
                 '<w:abstractNum w:abstractNumId="5"><w:lvl w:ilvl="0">'
                 '<w:numFmt w:val="bullet"/></w:lvl></w:abstractNum>'
                 '<w:num w:numId="4"><w:abstractNumId w:val="3"/></w:num>'
                 '<w:num w:numId="3"><w:abstractNumId w:val="5"/></w:num>'
                 '</w:numbering>') % NS

    def _item(self, num_id):
        return self.read(
            '<w:p><w:pPr><w:numPr><w:ilvl w:val="0"/>'
            '<w:numId w:val="%s"/></w:numPr></w:pPr>'
            '<w:r><w:t>항목</w:t></w:r></w:p>' % num_id,
            numbering=self.NUMBERING).blocks[0]

    def test_ordered_list(self):
        """[RQ-RD-02 · RQ-NUM-03] numId 4 는 abstract 3(decimal)을 가리킨다."""
        para = self._item(4)
        self.assertEqual(para.list_id, 4)
        self.assertTrue(para.ordered)

    def test_unordered_list(self):
        """[RQ-RD-02 · RQ-NUM-02] numId 3 은 abstract 5(bullet)를 가리킨다."""
        para = self._item(3)
        self.assertEqual(para.list_id, 3)
        self.assertFalse(para.ordered)

    def test_marker_text_is_not_injected(self):
        """[RQ-NUM-04] 번호 문자를 본문에 넣지 않는다. 기존 엔진 3종이 틀린 지점."""
        self.assertEqual(self._item(4).text, "항목")

    def test_non_list_paragraph(self):
        """[RQ-RD-02] 목록이 아니면 list_id 가 0 이다."""
        para = self.read('<w:p><w:r><w:t>본문</w:t></w:r></w:p>').blocks[0]
        self.assertEqual(para.list_id, 0)


class RunTest(ReaderTestBase):

    def test_formatting(self):
        """[RQ-RD-03] 런마다 굵게·기울임·등폭을 해석한다."""
        runs = self.read(
            '<w:p>'
            '<w:r><w:rPr><w:b/></w:rPr><w:t>굵게</w:t></w:r>'
            '<w:r><w:rPr><w:i/></w:rPr><w:t>기울임</w:t></w:r>'
            '<w:r><w:rPr><w:rFonts w:ascii="Consolas"/></w:rPr><w:t>CODE</w:t></w:r>'
            '<w:r><w:t>보통</w:t></w:r>'
            '</w:p>').blocks[0].inlines
        self.assertEqual([r.text for r in runs], ["굵게", "기울임", "CODE", "보통"])
        self.assertEqual([r.bold for r in runs], [True, False, False, False])
        self.assertEqual([r.italic for r in runs], [False, True, False, False])
        self.assertEqual([r.mono for r in runs], [False, False, True, False])

    def test_runs_are_not_merged_by_the_reader(self):
        """[RQ-RD-10] 병합은 리더의 일이 아니다. 런을 쪼개지도 합치지도 않는다."""
        runs = self.read('<w:p><w:r><w:t>SAT</w:t></w:r>'
                         '<w:r><w:t>-EDGE-100</w:t></w:r></w:p>').blocks[0].inlines
        self.assertEqual(len(runs), 2)

    def test_preserved_whitespace(self):
        """[RQ-RD-04] `xml:space="preserve"` 의 공백을 깎지 않는다.

        픽스처 4.1절 경고문이 선행 공백 2칸으로 시작한다. 축약은 패스 소관이다.
        """
        para = self.read('<w:p><w:r><w:t xml:space="preserve">  공급 전압</w:t>'
                         '</w:r></w:p>').blocks[0]
        self.assertEqual(para.text, "  공급 전압")

    def test_multiple_text_nodes_in_one_run(self):
        """[RQ-RD-04] 한 런에 `w:t` 가 여러 개 올 수 있다."""
        para = self.read('<w:p><w:r><w:t>가</w:t><w:t>나</w:t></w:r></w:p>').blocks[0]
        self.assertEqual(para.text, "가나")

    def test_tab_becomes_whitespace(self):
        """[RQ-RD-04] `w:tab` 을 탭 문자로 옮긴다.

        **이 픽스처에는 `w:tab` 이 0건이다.** 명세에도 없다. 그런데 무시하면
        `항목<w:tab/>값` 이 `항목값` 으로 붙어 단어가 합쳐지는 손실이 생기고,
        실제 워드 문서에서 탭은 흔하다. 그래서 공백 문자로 보존하고 축약은
        패스 9(RQ-NM-09) 에 맡긴다. 보고 대상 항목이다.
        """
        para = self.read('<w:p><w:r><w:t>가</w:t><w:tab/><w:t>나</w:t></w:r>'
                         '</w:p>').blocks[0]
        self.assertIn("\t", para.text)


class PageBreakTest(ReaderTestBase):

    def test_is_a_run_flag_not_a_block(self):
        """[RQ-RD-05] 페이지 나눔 전용 문단도 문단 하나로 남는다."""
        document = self.read('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
        self.assertEqual(len(document.blocks), 1)
        self.assertTrue(document.blocks[0].inlines[0].break_page)

    def test_mid_paragraph_break_does_not_split(self):
        """[RQ-RD-05] 문단 중간 나눔. 블록으로 만들면 문단을 쪼개야 한다."""
        document = self.read('<w:p><w:r><w:t>앞</w:t></w:r>'
                             '<w:r><w:br w:type="page"/></w:r>'
                             '<w:r><w:t>뒤</w:t></w:r></w:p>')
        self.assertEqual(len(document.blocks), 1)
        self.assertEqual(document.blocks[0].text, "앞뒤")
        self.assertEqual([r.break_page for r in document.blocks[0].inlines],
                         [False, True, False])

    def test_line_break_is_not_a_page_break(self):
        """[RQ-RD-05] `w:br` 기본값은 줄바꿈이다. 페이지 나눔이 아니다."""
        para = self.read('<w:p><w:r><w:br/></w:r></w:p>').blocks[0]
        self.assertFalse(para.inlines[0].break_page)


class TableTest(ReaderTestBase):

    def _table(self, borders, rows=1, cols=2):
        cells = "".join('<w:tc><w:p><w:r><w:t>칸</w:t></w:r></w:p></w:tc>'
                        for _ in range(cols))
        body = ('<w:tbl><w:tblPr><w:tblBorders>%s</w:tblBorders></w:tblPr>%s</w:tbl>'
                % (borders, "".join('<w:tr>%s</w:tr>' % cells for _ in range(rows))))
        return self.read(body).blocks[0]

    def test_shape_and_cell_contents(self):
        """[RQ-RD-06] 행 → 셀 → 블록 구조로 옮긴다."""
        table = self._table('<w:top w:val="single"/>', rows=3, cols=2)
        self.assertEqual(len(table.rows), 3)
        self.assertEqual(len(table.rows[0]), 2)
        self.assertEqual(table.rows[0][0].blocks[0].text, "칸")

    def test_bordered_table_is_not_layout(self):
        """[RQ-RD-06] 테두리가 있으면 데이터 표다."""
        self.assertFalse(self._table('<w:top w:val="single"/>').borderless)

    def test_borderless_table_is_flagged(self):
        """[RQ-RD-06 · F20] 테두리가 전부 none 이면 배치용 표다.

        판정 자체는 하지 않고 사실만 담는다. 평탄화는 패스 3 소관이다.
        """
        borders = "".join('<w:%s w:val="none"/>' % side for side in
                          ("top", "left", "bottom", "right", "insideH", "insideV"))
        self.assertTrue(self._table(borders).borderless)

    def test_partially_bordered_table_is_not_layout(self):
        """[RQ-RD-06] 하나라도 테두리가 있으면 배치용이 아니다."""
        borders = ('<w:top w:val="none"/><w:left w:val="none"/>'
                   '<w:bottom w:val="single"/>')
        self.assertFalse(self._table(borders).borderless)

    def test_table_without_borders_element(self):
        """[RQ-RD-06] `tblBorders` 가 없는 표도 있다. 배치용으로 단정하면 안 된다."""
        table = self.read('<w:tbl><w:tr><w:tc><w:p/></w:tc></w:tr></w:tbl>').blocks[0]
        self.assertFalse(table.borderless)


class ImageTest(ReaderTestBase):

    RELS = _rels(("rId9", IMAGE_REL, "media/pic.png", False))

    def test_inline_image(self):
        """[RQ-RD-07] `<w:drawing>` 은 런 안에 있으므로 인라인으로 담는다."""
        inlines = self.read('<w:p>%s</w:p>' % _image("rId9", 5334000, 2066925),
                            rels=self.RELS).blocks[0].inlines
        self.assertEqual(len(inlines), 1)
        image = inlines[0]
        self.assertIsInstance(image, model.Image)
        self.assertEqual(image.rid, "rId9")
        self.assertEqual(image.width.emu, 5334000)
        self.assertEqual(image.width.px, 560.0)
        self.assertEqual(image.height.emu, 2066925)

    def test_position_within_paragraph_is_preserved(self):
        """[RQ-RD-07 · F23] 4.1절의 `아이콘 + 경고문` 문단이 이 모양이다."""
        inlines = self.read(
            '<w:p>%s<w:r><w:t>  공급 전압</w:t></w:r></w:p>'
            % _image("rId9", 190500, 190500), rels=self.RELS).blocks[0].inlines
        self.assertIsInstance(inlines[0], model.Image)
        self.assertIsInstance(inlines[1], model.Run)
        self.assertEqual(inlines[0].width.px, 20.0)

    def test_decorative_image_is_not_removed_by_the_reader(self):
        """[RQ-RD-10] 20px 아이콘도 그대로 담는다. 제거는 패스 7 소관이다."""
        inlines = self.read('<w:p>%s</w:p>' % _image("rId9", 190500, 190500),
                            rels=self.RELS).blocks[0].inlines
        self.assertEqual(len(inlines), 1)

    def test_alt_and_src_are_left_empty(self):
        """[RQ-RD-07] `alt` 는 패스 6, `src` 는 media 가 채운다."""
        image = self.read('<w:p>%s</w:p>' % _image("rId9", 190500, 190500),
                          rels=self.RELS).blocks[0].inlines[0]
        self.assertEqual(image.alt, "")
        self.assertEqual(image.src, "")

    def test_image_in_table_cell(self):
        """[RQ-RD-06 · F20] 배치용 표의 셀에 이미지가 들어간다."""
        table = self.read(
            '<w:tbl><w:tr><w:tc><w:p>%s</w:p></w:tc></w:tr></w:tbl>'
            % _image("rId9", 2524125, 1943100), rels=self.RELS).blocks[0]
        self.assertIsInstance(table.rows[0][0].blocks[0].inlines[0], model.Image)


class HyperlinkTest(ReaderTestBase):

    RELS = _rels(("rId20", LINK_REL, LINK_URL, True))

    def test_link_target_is_resolved(self):
        """[RQ-RD-08 · F27] 관계를 거쳐 URL 을 런에 붙인다."""
        runs = self.read(
            '<w:p><w:hyperlink r:id="rId20">'
            '<w:r><w:t>CommonMark 규격</w:t></w:r></w:hyperlink></w:p>',
            rels=self.RELS).blocks[0].inlines
        self.assertEqual(runs[0].text, "CommonMark 규격")
        self.assertEqual(runs[0].link, LINK_URL)

    def test_surrounding_runs_keep_no_link(self):
        """[RQ-RD-08] 링크 밖 런에는 대상이 붙지 않는다.

        런 병합 키에 link 가 들어가는 근거다 — 서식이 같아도 합치면 링크가 사라진다.
        """
        runs = self.read(
            '<w:p><w:r><w:t>앞</w:t></w:r>'
            '<w:hyperlink r:id="rId20"><w:r><w:t>링크</w:t></w:r></w:hyperlink>'
            '<w:r><w:t>뒤</w:t></w:r></w:p>', rels=self.RELS).blocks[0].inlines
        self.assertEqual([r.link for r in runs], ["", LINK_URL, ""])
        self.assertEqual(runs[0].merge_key, runs[2].merge_key)
        self.assertNotEqual(runs[0].merge_key, runs[1].merge_key)

    def test_unknown_relationship_is_tolerated(self):
        """[RQ-PKG-02] 관계가 없는 링크도 있다. 텍스트는 살려야 한다."""
        runs = self.read('<w:p><w:hyperlink r:id="rId99">'
                         '<w:r><w:t>본문</w:t></w:r></w:hyperlink></w:p>'
                         ).blocks[0].inlines
        self.assertEqual(runs[0].text, "본문")
        self.assertEqual(runs[0].link, "")


class IgnoredPartsTest(ReaderTestBase):

    def test_header_and_footer_are_not_read(self):
        """[RQ-RD-09 · F28 · F29] 머리말·꼬리말은 본문으로 읽지 않는다.

        규약상 제거 대상이다. 분류 표시 추출은 meta 소관이다.
        """
        header = ('<w:hdr %s><w:p><w:r>'
                  '<w:t>SAT-EDGE-100 기술 규격서 | 사내 기밀 (Confidential)</w:t>'
                  '</w:r></w:p></w:hdr>') % NS
        footer = ('<w:ftr %s><w:p><w:r><w:t>-  /  -     Rev. 1.2</w:t></w:r>'
                  '<w:r><w:instrText>PAGE</w:instrText></w:r></w:p></w:ftr>') % NS
        document = self.read('<w:p><w:r><w:t>본문</w:t></w:r></w:p>',
                             header=header, footer=footer)
        text = _texts(document)
        self.assertEqual(text, "본문")
        for leaked in ("Confidential", "Rev. 1.2", "PAGE"):
            self.assertNotIn(leaked, text, "%s 가 본문으로 새어 들어왔다" % leaked)



# 표 테두리 선언 조각. OOXML 은 `nil` 과 `none` 을 모두 "테두리 없음"으로 본다.
_SIDES = ("top", "left", "bottom", "right", "insideH", "insideV")
_CELL_SIDES = ("top", "left", "bottom", "right")


def _borders(value, sides=_SIDES):
    return "".join('<w:%s w:val="%s"/>' % (side, value) for side in sides)


def _table_styles(*defs):
    body = "".join(
        '<w:style w:type="table" w:styleId="%s">%s%s</w:style>'
        % (sid, '<w:basedOn w:val="%s"/>' % based if based else "",
           '<w:tblPr><w:tblBorders>%s</w:tblBorders></w:tblPr>' % borders
           if borders is not None else "")
        for sid, based, borders in defs)
    return '<w:styles %s>%s</w:styles>' % (NS, body)


def _cell(text, borders=None):
    pr = ('<w:tcPr><w:tcBorders>%s</w:tcBorders></w:tcPr>' % borders
          if borders is not None else "")
    return ('<w:tc>%s<w:p><w:r><w:t>%s</w:t></w:r></w:p></w:tc>'
            % (pr, text))


def _table(cells, style=None, borders=None):
    pr = ""
    if style is not None:
        pr += '<w:tblStyle w:val="%s"/>' % style
    if borders is not None:
        pr += '<w:tblBorders>%s</w:tblBorders>' % borders
    return ('<w:tbl><w:tblPr>%s</w:tblPr><w:tr>%s</w:tr></w:tbl>'
            % (pr, "".join(cells)))


class TableBorderTest(ReaderTestBase):
    """RQ-RD-06 — 테두리 없음의 근거는 세 곳이다.

    `AGENTS.md` §4 가 판별 근거로 `tblBorders`, `tcBorders`, 테이블 스타일 상속
    셋을 든다. 하나만 보면 스타일 상속으로 테두리를 없앤 배치용 표와, 스타일은
    테두리를 주지만 셀에서 지운 배치용 표를 놓친다.
    """

    GRID = ("TableGrid", None, _borders("single"))
    LAYOUT = ("FigureLayout", None, _borders("nil"))

    def test_direct_none_is_borderless(self):
        """[RQ-RD-06] 직접 선언이 전부 none (1호 레이아웃 표의 형태)."""
        doc = self.read(_table([_cell("a", _borders("none", _CELL_SIDES))],
                               borders=_borders("none")))
        self.assertTrue(doc.blocks[0].borderless)

    def test_direct_single_is_not_borderless(self):
        """[RQ-RD-06] 직접 선언에 실제 테두리가 있으면 데이터 표다."""
        doc = self.read(_table([_cell("a")], borders=_borders("single")))
        self.assertFalse(doc.blocks[0].borderless)

    def test_style_inheritance_makes_it_borderless(self):
        """[RQ-RD-06 · AGENTS.md 4] 표 자체에는 테두리 속성이 없고 **스타일**이 지운다.

        2호 레이아웃 표 A 의 형태다. `tblBorders` 만 보면 "선언 없음"으로 읽혀
        데이터 표로 오판한다.
        """
        doc = self.read(_table([_cell("a")], style="FigureLayout"),
                        styles=_table_styles(self.GRID, self.LAYOUT))
        self.assertTrue(doc.blocks[0].borderless)

    def test_style_with_borders_is_not_borderless(self):
        """[RQ-RD-06] 스타일이 테두리를 주면 데이터 표다.

        2호 데이터 표 5개가 이 형태이므로 음성 조건이 중요하다.
        """
        doc = self.read(_table([_cell("a")], style="TableGrid"),
                        styles=_table_styles(self.GRID, self.LAYOUT))
        self.assertFalse(doc.blocks[0].borderless)

    def test_cells_override_a_bordered_style(self):
        """[RQ-RD-06 · AGENTS.md 4] 스타일은 테두리를 주지만 **모든 셀**이 지운다.

        2호 레이아웃 표 B 의 형태다.
        """
        doc = self.read(
            _table([_cell("a", _borders("nil", _CELL_SIDES)),
                    _cell("b", _borders("nil", _CELL_SIDES))],
                   style="TableGrid"),
            styles=_table_styles(self.GRID, self.LAYOUT))
        self.assertTrue(doc.blocks[0].borderless)

    def test_one_cell_keeping_borders_is_enough(self):
        """[RQ-RD-06] 셀 하나라도 테두리를 남기면 배치용으로 단정하지 않는다."""
        doc = self.read(
            _table([_cell("a", _borders("nil", _CELL_SIDES)), _cell("b")],
                   style="TableGrid"),
            styles=_table_styles(self.GRID, self.LAYOUT))
        self.assertFalse(doc.blocks[0].borderless)

    def test_direct_declaration_beats_the_style(self):
        """[RQ-RD-06] 직접 선언이 스타일을 이긴다. OOXML 의 우선순위다."""
        doc = self.read(_table([_cell("a")], style="FigureLayout",
                               borders=_borders("single")),
                        styles=_table_styles(self.GRID, self.LAYOUT))
        self.assertFalse(doc.blocks[0].borderless)

    def test_no_declaration_anywhere_is_not_borderless(self):
        """[RQ-RD-06] 아무 선언이 없으면 배치용이라고 단정하지 않는다.

        1호의 판정을 보존한다 — 근거가 없는 것과 "없음"이라고 선언된 것은 다르다.
        """
        doc = self.read(_table([_cell("a")]))
        self.assertFalse(doc.blocks[0].borderless)

    def test_inherited_through_based_on(self):
        """[RQ-RD-06 · RQ-STY-03] `basedOn` 체인으로 물려받은 테두리도 본다."""
        doc = self.read(
            _table([_cell("a")], style="Child"),
            styles=_table_styles(self.LAYOUT,
                                 ("Child", "FigureLayout", None)))
        self.assertTrue(doc.blocks[0].borderless)

    def test_undefined_style_is_defended(self):
        """[RQ-STY-03] 정의 없는 표 스타일을 참조해도 터지지 않는다.

        `Normal` 이 참조만 되고 정의가 없는 함정과 같은 꼴이다.
        """
        doc = self.read(_table([_cell("a")], style="Missing"),
                        styles=_table_styles(self.GRID))
        self.assertFalse(doc.blocks[0].borderless)

    def test_nearest_declaration_in_the_chain_wins(self):
        """[RQ-RD-06 · RQ-STY-03] 체인에서 **가장 가까운** 선언이 이긴다.

        조상이 테두리를 주고 자식이 지운 경우, 먼 쪽을 쓰면 배치용 표를 놓친다.
        """
        doc = self.read(
            _table([_cell("a")], style="Child"),
            styles=_table_styles(("Base", None, _borders("single")),
                                 ("Child", "Base", _borders("nil"))))
        self.assertTrue(doc.blocks[0].borderless)

    def test_empty_border_element_is_not_a_declaration(self):
        """[RQ-RD-06] 자식이 없는 `<w:tblBorders/>` 는 선언이 아니다.

        빈 원소를 "전부 없음"으로 읽으면 (빈 전체집합이 참이므로) 테두리가 있는
        표까지 배치용이 된다.
        """
        doc = self.read(_table([_cell("a")], borders=""))
        self.assertFalse(doc.blocks[0].borderless)

    def test_table_without_cells_needs_a_declaration(self):
        """[RQ-RD-06] 셀이 없는 표도 근거 없이는 배치용으로 보지 않는다.

        셀 순회가 돌지 않으므로 마지막 반환값이 그대로 판정이 된다.
        """
        empty = '<w:tbl><w:tblPr/></w:tbl>'
        self.assertFalse(self.read(empty).blocks[0].borderless)
        declared = ('<w:tbl><w:tblPr><w:tblBorders>%s</w:tblBorders>'
                    '</w:tblPr></w:tbl>' % _borders("nil"))
        self.assertTrue(self.read(declared).blocks[0].borderless)

    def test_styles_part_missing_is_defended(self):
        """[RQ-PKG-02] `styles.xml` 이 없는 묶음에서도 읽는다."""
        doc = self.read(_table([_cell("a")], style="TableGrid"))
        self.assertFalse(doc.blocks[0].borderless)


def _mcell(text, span=None, vmerge=None):
    """병합 속성을 가진 셀."""
    pr = ""
    if span is not None:
        pr += '<w:gridSpan w:val="%s"/>' % span
    if vmerge is not None:
        pr += ('<w:vMerge/>' if vmerge == "" else
               '<w:vMerge w:val="%s"/>' % vmerge)
    return ('<w:tc>%s<w:p><w:r><w:t>%s</w:t></w:r></w:p></w:tc>'
            % ('<w:tcPr>%s</w:tcPr>' % pr if pr else "", text))


def _mtable(rows):
    body = "".join("<w:tr>%s</w:tr>" % "".join(row) for row in rows)
    return '<w:tbl><w:tblPr/>%s</w:tbl>' % body


class MergedCellEvidenceTest(ReaderTestBase):
    """RQ-RD-11 — 병합 증거를 기록한다. 복제는 하지 않는다.

    `w:gridSpan` 은 셀이 차지하는 격자 열 수이고, `w:vMerge` 는 위 셀의 연장임을
    나타낸다. 둘 다 문서가 **선언한 사실**이므로 리더가 기록한다. "덮인 자리에
    무엇을 넣을지"는 정책이므로 패스가 정한다 (AGENTS.md 4).

    `rowspan` 을 따로 두지 않는다 — 연속한 `merged` 셀을 세면 나오므로 같은 사실을
    두 곳에 적는 셈이다.
    """

    def test_grid_span_is_recorded(self):
        """[RQ-RD-11] `w:gridSpan` → `colspan`."""
        doc = self.read(_mtable([[_mcell("넓은칸", span=3)]]))
        self.assertEqual(doc.blocks[0].rows[0][0].colspan, 3)

    def test_default_colspan_is_one(self):
        """[RQ-RD-11] 선언이 없으면 1. 음성 조건이다."""
        doc = self.read(_mtable([[_mcell("보통칸")]]))
        cell = doc.blocks[0].rows[0][0]
        self.assertEqual(cell.colspan, 1)
        self.assertFalse(cell.merged)

    def test_bare_vmerge_means_continue(self):
        """[RQ-RD-11] 값 없는 `<w:vMerge/>` 는 OOXML 상 `continue` 다.

        `val` 이 있을 때만 보면 흔한 표기를 놓친다.
        """
        doc = self.read(_mtable([[_mcell("위")], [_mcell("", vmerge="")]]))
        self.assertTrue(doc.blocks[0].rows[1][0].merged)

    def test_explicit_continue(self):
        """[RQ-RD-11] `w:val="continue"` 도 같다."""
        doc = self.read(_mtable([[_mcell("위")],
                                 [_mcell("", vmerge="continue")]]))
        self.assertTrue(doc.blocks[0].rows[1][0].merged)

    def test_restart_is_not_merged(self):
        """[RQ-RD-11] `restart` 는 병합의 **시작**이므로 내용을 가진 셀이다."""
        doc = self.read(_mtable([[_mcell("위", vmerge="restart")],
                                 [_mcell("", vmerge="continue")]]))
        rows = doc.blocks[0].rows
        self.assertFalse(rows[0][0].merged)
        self.assertTrue(rows[1][0].merged)

    def test_broken_grid_span_is_defended(self):
        """[RQ-PKG-02] 숫자가 아닌 `gridSpan` 에서 터지지 않는다."""
        doc = self.read(_mtable([[_mcell("칸", span="abc")]]))
        self.assertEqual(doc.blocks[0].rows[0][0].colspan, 1)

    def test_non_positive_grid_span_is_defended(self):
        """[RQ-PKG-02] 0 이나 음수 `gridSpan` 도 1 로 본다.

        음수를 그대로 두면 패스가 셀을 하나도 만들지 않아 열이 사라진다.
        """
        for bad in ("0", "-2"):
            doc = self.read(_mtable([[_mcell("칸", span=bad)]]))
            self.assertEqual(doc.blocks[0].rows[0][0].colspan, 1,
                             "gridSpan=%s" % bad)

    def test_reader_does_not_duplicate(self):
        """[RQ-RD-11 · AGENTS.md 4] 리더는 증거만 적는다.

        덮인 셀을 채우는 것은 정책이므로 패스 소관이다. 리더가 하면 "증거"와
        "판정"의 경계가 무너진다.
        """
        doc = self.read(_mtable([[_mcell("위")],
                                 [_mcell("", vmerge="continue")]]))
        self.assertEqual(doc.blocks[0].rows[1][0].blocks[0].text, "")

if __name__ == "__main__":
    unittest.main()
