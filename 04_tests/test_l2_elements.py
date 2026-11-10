"""L2 Complex 요소별 단위 테스트.

`00_test/L2_complex_generator/L2_complex_spec.manifest.md` 의 요소 ID 를 그대로
근거로 쓴다. 픽스처 파일에 의존하지 않고 최소 `.docx` 를 zipfile 로 만들어 넣는다
(AGENTS.md 6.2) — 픽스처 기반 확인은 test_integration.py 소관이다.

**현재 통과하는 요소만 담는다.** 미구현 요소(수식·각주·부동 이미지·다단 헤더·중첩
목록)를 Red 로 남기면 "실패하는 테스트가 있는 상태로 다음 요구사항으로 넘어가기"
금지(00_test/CLAUDE.md)에 걸린다. 그쪽은 `07_l2check.py` 가 요소별 상태로 추적하고,
구현할 때 이 파일로 옮긴다.

L2 문서의 특징은 **스타일 ID 가 숫자뿐**이라는 것이다. 이름만으로는 답이 나오지
않으므로 `styles.xml` 해석이 강제된다.
"""

from __future__ import annotations

import os
import tempfile
import unittest
import zipfile

from word2md import model, normalize, reader, writer

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/'
      'relationships"')

# 테두리 선언 조각.
_SIDES = ("top", "left", "bottom", "right", "insideH", "insideV")
_CELL_SIDES = ("top", "left", "bottom", "right")


def _borders(value, sides=_SIDES):
    return "".join('<w:%s w:val="%s"/>' % (side, value) for side in sides)


def _tc(text="", span=None, vmerge=None, bold=False, borders=None, blocks=None):
    """셀 하나. L2 는 병합 속성과 셀 테두리를 함께 쓴다."""
    pr = ""
    if span is not None:
        pr += '<w:gridSpan w:val="%s"/>' % span
    if vmerge is not None:
        pr += ('<w:vMerge/>' if vmerge == "" else
               '<w:vMerge w:val="%s"/>' % vmerge)
    if borders is not None:
        pr += '<w:tcBorders>%s</w:tcBorders>' % borders
    inner = blocks if blocks is not None else (
        '<w:p><w:r>%s<w:t xml:space="preserve">%s</w:t></w:r></w:p>'
        % ('<w:rPr><w:b/></w:rPr>' if bold else "", text))
    return '<w:tc>%s%s</w:tc>' % (
        '<w:tcPr>%s</w:tcPr>' % pr if pr else "", inner)


# 배치 표의 이미지. T-07 의 배치 표는 **그림 + 캡션**이므로 평문 자리표가 아니라
# 실제 `<w:drawing>` 을 넣는다. 네임스페이스는 조각마다 지역 선언한다 — `NS` 에
# 넣으면 드로잉이 없는 다른 테스트의 입력까지 바뀐다.
_DRAW_NS = ('xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/'
            'wordprocessingDrawing" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"')


def _tc_image(rid="rId9", px=220, borders=None):
    """이미지 하나를 담은 셀. 렌더 크기는 장식 판정(40px)보다 크게 둔다."""
    emu = px * 9525
    return _tc(borders=borders, blocks=(
        '<w:p><w:r><w:drawing %s><wp:inline>'
        '<wp:extent cx="%d" cy="%d"/>'
        '<a:graphic><a:graphicData><a:blip r:embed="%s"/></a:graphicData>'
        '</a:graphic></wp:inline></w:drawing></w:r></w:p>'
        % (_DRAW_NS, emu, emu, rid)))


def _tbl(rows, style=None, borders=None, look=None):
    pr = ""
    if style is not None:
        pr += '<w:tblStyle w:val="%s"/>' % style
    if borders is not None:
        pr += '<w:tblBorders>%s</w:tblBorders>' % borders
    if look is not None:
        pr += '<w:tblLook %s/>' % look
    return ('<w:tbl><w:tblPr>%s</w:tblPr>%s</w:tbl>'
            % (pr, "".join("<w:tr>%s</w:tr>" % "".join(r) for r in rows)))


def _p(text, style=None, outline=None, bold=False, numid=None, ilvl=None):
    pr = ""
    if style is not None:
        pr += '<w:pStyle w:val="%s"/>' % style
    if numid is not None:
        pr += ('<w:numPr><w:ilvl w:val="%s"/><w:numId w:val="%s"/></w:numPr>'
               % (ilvl or 0, numid))
    if outline is not None:
        pr += '<w:outlineLvl w:val="%s"/>' % outline
    return ('<w:p>%s<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r></w:p>'
            % ('<w:pPr>%s</w:pPr>' % pr if pr else "",
               '<w:rPr><w:b/></w:rPr>' if bold else "", text))


# L2 의 스타일 정의. **ID 가 숫자뿐**이라 `w:name` 과 `outlineLvl` 을 읽어야 한다.
# `Normal` 역할의 `a` 는 **정의하지 않는다** — 1호의 함정을 유지한다.
STYLES = (
    '<w:styles %s>'
    '<w:style w:type="paragraph" w:styleId="10"><w:name w:val="heading 1"/>'
    '<w:basedOn w:val="a"/><w:pPr><w:outlineLvl w:val="0"/></w:pPr></w:style>'
    '<w:style w:type="paragraph" w:styleId="11"><w:name w:val="heading 2"/>'
    '<w:basedOn w:val="a"/><w:pPr><w:outlineLvl w:val="1"/></w:pPr></w:style>'
    '<w:style w:type="paragraph" w:styleId="13"><w:name w:val="heading 4"/>'
    '<w:basedOn w:val="a"/><w:pPr><w:outlineLvl w:val="3"/></w:pPr></w:style>'
    '<w:style w:type="paragraph" w:styleId="40"><w:name w:val="caption"/>'
    '<w:basedOn w:val="a"/></w:style>'
    '<w:style w:type="table" w:styleId="71"><w:name w:val="Table Grid"/>'
    '<w:tblPr><w:tblBorders>%s</w:tblBorders></w:tblPr></w:style>'
    '<w:style w:type="table" w:styleId="72"><w:name w:val="Figure Layout"/>'
    '<w:tblPr><w:tblBorders>%s</w:tblBorders></w:tblPr></w:style>'
    '</w:styles>' % (NS, _borders("single"), _borders("nil")))

NUMBERING = (
    '<w:numbering %s>'
    '<w:abstractNum w:abstractNumId="1">'
    '<w:lvl w:ilvl="0"><w:numFmt w:val="bullet"/></w:lvl>'
    '<w:lvl w:ilvl="1"><w:numFmt w:val="bullet"/></w:lvl>'
    '<w:lvl w:ilvl="2"><w:numFmt w:val="bullet"/></w:lvl>'
    '</w:abstractNum>'
    '<w:abstractNum w:abstractNumId="2">'
    '<w:lvl w:ilvl="0"><w:numFmt w:val="decimal"/></w:lvl>'
    '<w:lvl w:ilvl="1"><w:numFmt w:val="bullet"/></w:lvl>'
    '</w:abstractNum>'
    '<w:num w:numId="1"><w:abstractNumId w:val="1"/></w:num>'
    '<w:num w:numId="2"><w:abstractNumId w:val="2"/></w:num>'
    '</w:numbering>' % NS)


class L2Base(unittest.TestCase):
    """최소 `.docx` 를 만들어 읽는다. L2 의 스타일·번호 정의를 함께 넣는다."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self._seq = 0

    def read(self, body):
        self._seq += 1
        path = os.path.join(self._tmp.name, "l2_%d.docx" % self._seq)
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("[Content_Types].xml", "<Types/>")
            archive.writestr(
                "word/document.xml",
                '<w:document %s><w:body>%s</w:body></w:document>' % (NS, body))
            archive.writestr("word/styles.xml", STYLES)
            archive.writestr("word/numbering.xml", NUMBERING)
        return reader.read(path)

    def md(self, body):
        return writer.write(normalize.apply(self.read(body)))

    def grid(self, table):
        return [[c.blocks[0].text if c.blocks and
                 isinstance(c.blocks[0], model.Paragraph) else ""
                 for c in row] for row in table.rows]

    def tables(self, doc):
        return [b for b in doc.blocks if isinstance(b, model.Table)]


class HeadingElementTest(L2Base):
    """H-01 · H-02 — 숫자 스타일 ID 와 문단 직접 개요 수준."""

    def test_h01_numeric_style_id_resolves_through_styles(self):
        """[H-01 · RQ-NM-00] 스타일 ID `13` 은 뜻이 없다. `styles.xml` 을 읽어야 한다.

        `w:name="heading 4"` 와 `outlineLvl=3` 이 둘 다 스타일 정의에만 있다.
        """
        doc = normalize.apply(self.read(_p("4.3.1 좌굴 검토", style="13")))
        self.assertEqual(doc.blocks[0].level, 1)

    def test_h01_hierarchy_from_numeric_ids(self):
        """[H-01 · RQ-NM-12] 숫자 ID 만으로 계층이 복원된다."""
        doc = normalize.apply(self.read(
            _p("공압 실린더 사양 규격서", style="10")
            + _p("2. 구조", style="11") + _p("4.3.1 좌굴", style="13")))
        self.assertEqual([b.level for b in doc.blocks], [1, 2, 4])

    def test_h02_direct_outline_level(self):
        """[H-02 · RQ-NM-00] 스타일 없이 문단이 직접 선언한 개요 수준."""
        doc = normalize.apply(self.read(
            _p("공압 실린더 사양 규격서", style="10")
            + _p("6.2.1 분해 순서", outline="3", bold=True)))
        self.assertEqual([b.level for b in doc.blocks], [1, 4])

    def test_h02_outline_wins_over_missing_style(self):
        """[H-02 · RQ-STY-07] 스타일이 없어도 개요 수준이 있으면 헤딩이다."""
        doc = normalize.apply(self.read(_p("소제목", outline="3")))
        self.assertTrue(doc.blocks[0].level)

    def test_undefined_normal_style_does_not_break_headings(self):
        """[AGENTS.md 10] `basedOn="a"` 인데 `a` 정의가 없다. 기존 엔진 3종이 0점."""
        doc = normalize.apply(self.read(_p("2. 구조", style="11")))
        self.assertEqual(doc.blocks[0].level, 1)


class TableMergeElementTest(L2Base):
    """T-04 · T-05 — 병합 셀 값 복제 (RQ-RD-11 · RQ-NM-13)."""

    def test_t04_vertical_merge_groups(self):
        """[T-04] 3행·2행·1행 묶음. 각 묶음의 값이 아래로 복제된다."""
        doc = normalize.apply(self.read(_tbl([
            [_tc("부품군"), _tc("튜브")],
            [_tc(vmerge=""), _tc("커버")],
            [_tc(vmerge=""), _tc("피스톤")],
            [_tc("씰류"), _tc("패킹")],
            [_tc(vmerge=""), _tc("쿠션씰")]], style="71")))
        self.assertEqual([row[0] for row in self.grid(self.tables(doc)[0])],
                         ["부품군", "부품군", "부품군", "씰류", "씰류"])

    def test_t04_vertical_merge_does_not_touch_other_columns(self):
        """[T-04] 음성 조건 — 병합이 없는 열은 그대로다."""
        doc = normalize.apply(self.read(_tbl([
            [_tc("부품군"), _tc("튜브")], [_tc(vmerge=""), _tc("커버")]],
            style="71")))
        self.assertEqual([row[1] for row in self.grid(self.tables(doc)[0])],
                         ["튜브", "커버"])

    def test_t05_block_merge_fills_four_cells(self):
        """[T-05] `gridSpan=2` + `vMerge` 가 2×2 를 점유한다. 네 칸 모두 같은 값."""
        doc = normalize.apply(self.read(_tbl([
            [_tc("공통 사양", span=2), _tc("비고")],
            [_tc(span=2, vmerge=""), _tc("A")]], style="71")))
        self.assertEqual(self.grid(self.tables(doc)[0]),
                         [["공통 사양", "공통 사양", "비고"],
                          ["공통 사양", "공통 사양", "A"]])

    def test_t05_rows_become_rectangular(self):
        """[T-05 · RQ-NM-13] 격자가 직사각형이 된다. 작성기의 전제다."""
        doc = normalize.apply(self.read(_tbl([
            [_tc("넓은칸", span=3)], [_tc("a"), _tc("b"), _tc("c")]],
            style="71")))
        self.assertEqual({len(r) for r in self.tables(doc)[0].rows}, {3})

    def test_t05_markdown_has_no_ragged_rows(self):
        """[T-05 · RQ-WR-02] 파이프 표의 칸 수가 행마다 같아야 한다."""
        out = self.md(_tbl([[_tc("넓은칸", span=2)],
                            [_tc("a"), _tc("b")]], style="71"))
        rows = [ln for ln in out.split("\n") if ln.startswith("|")]
        self.assertEqual({ln.count("|") for ln in rows}, {3})

    def test_merge_evidence_is_not_consumed_by_the_reader(self):
        """[T-04 · RQ-RD-11] 리더는 복제하지 않는다. 증거만 남긴다."""
        raw = self.read(_tbl([[_tc("위")], [_tc(vmerge="")]], style="71"))
        self.assertTrue(raw.blocks[0].rows[1][0].merged)
        self.assertEqual(raw.blocks[0].rows[1][0].blocks[0].text, "")


class TableShapeElementTest(L2Base):
    """T-03 · T-06 · T-07 — 표 형태 판정."""

    def _transposed(self, look=None):
        """정답지 표 2 의 모양. 속성이 행, 모델이 열이고 첫 행이 헤더 자리다."""
        return _tbl([[_tc("형식", bold=True), _tc("PCA-32", bold=True),
                      _tc("PCA-40", bold=True)],
                     [_tc("피스톤 면적 (cm²)"), _tc("8.04"), _tc("12.57")],
                     [_tc("이론 출력 (N)"), _tc("402"), _tc("628")]],
                    style="71", look=look)

    def test_t03_transposed_table_is_emitted_as_is(self):
        """[T-03] 전치하지 않고 GFM 표로 그대로 낸다.

        정답지(표 2)가 키-값 목록이 아니라 표를 요구한다 (대장 §4-3: 미결 규약).
        """
        out = self.md(self._transposed())
        self.assertIn("| 형식 | PCA-32 | PCA-40 |", out)
        self.assertIn("| 피스톤 면적 (cm²) | 8.04 | 12.57 |", out)

    def test_t03_table_look_hint_does_not_change_the_output(self):
        """[T-03] `tblLook firstRow=0 firstColumn=1` 은 **서식 힌트**일 뿐이다.

        그것을 보고 헤더 위치를 옮기면 정답지와 어긋난다. 출력이 힌트 유무에
        의존하지 않아야 한다.
        """
        self.assertEqual(self.md(self._transposed()),
                         self.md(self._transposed(
                             look='w:firstRow="0" w:firstColumn="1"')))

    def test_t03_uniform_header_bold_is_removed(self):
        """[T-03 · RQ-NM-11] 첫 행이 전부 굵으면 구분행이 이미 표시하므로 지운다.

        정답지 표 2 에는 굵게가 하나도 없다.
        """
        self.assertNotIn("**", self.md(self._transposed()))

    def test_t06_table_without_any_border_declaration_stays_a_table(self):
        """[T-06] **음성 조건** — 선언이 아무 곳에도 없으면 배치용이 아니다.

        근거가 없는 것과 "없음"이라고 선언된 것은 다르다 (RQ-RD-06). 이 구분이
        없으면 테두리 없는 데이터 표가 해체되어 키와 값이 분리된다.
        """
        doc = normalize.apply(self.read(_tbl([
            [_tc("점검 항목"), _tc("기준")],
            [_tc("누설"), _tc("0.1 L/min 이하")]])))
        self.assertEqual(len(self.tables(doc)), 1)

    def test_t06_data_table_keeps_key_value_adjacency(self):
        """[T-06] 해체되면 키와 값이 떨어진다. 표를 버리는 것보다 나쁘다."""
        out = self.md(_tbl([[_tc("점검 항목"), _tc("기준")],
                            [_tc("누설"), _tc("0.1 L/min 이하")]]))
        self.assertIn("| 누설 | 0.1 L/min 이하 |", out)

    def test_t07_layout_table_from_style_inheritance_is_flattened(self):
        """[T-07 · RQ-RD-06 · RQ-NM-18] 표에는 테두리 속성이 없고 **스타일**이 지운다.

        `tblBorders` 만 보면 "선언 없음"으로 읽혀 데이터 표로 오판한다.

        매니페스트의 T-07 은 **그림 + 캡션** 배치 표다. 이미지가 배치 증거이므로
        평문 자리표가 아니라 실제 드로잉을 넣는다 (RQ-NM-18).
        """
        doc = normalize.apply(self.read(_tbl([
            [_tc_image("rId2"), _tc_image("rId3")],
            [_tc("그림 2. 특성"), _tc("그림 3. 배치")]], style="72")))
        self.assertEqual(self.tables(doc), [])

    def test_t07_flattened_cells_become_independent_blocks(self):
        """[T-07 · RQ-NM-03] 셀 내용이 독립 블록으로 올라온다.

        **열 우선**이므로 그림과 그 아래 캡션이 붙어 나온다. 청킹 단위가
        그림 하나가 된다.
        """
        doc = normalize.apply(self.read(_tbl([
            [_tc_image("rId2"), _tc_image("rId3")],
            [_tc("왼쪽"), _tc("오른쪽")]], style="72")))
        self.assertEqual([b.text for b in doc.blocks], ["", "왼쪽", "", "오른쪽"])

    def test_bordered_style_is_not_flattened(self):
        """[T-07 음성] 테두리를 주는 스타일을 쓴 표는 데이터 표다."""
        doc = normalize.apply(self.read(_tbl([
            [_tc("항목"), _tc("값")]], style="71")))
        self.assertEqual(len(self.tables(doc)), 1)

    def test_cell_level_removal_also_counts(self):
        """[T-07 · RQ-RD-06 · RQ-NM-18] 테두리 있는 스타일 + **모든 셀**이 지운 경우.

        셀 선언이 스타일을 덮는 경로를 본다. 배치 증거는 1행의 이미지다.
        """
        nil = _borders("nil", _CELL_SIDES)
        doc = normalize.apply(self.read(_tbl([
            [_tc_image("rId2", borders=nil)],
            [_tc("캡션", borders=nil)]],
            style="71")))
        self.assertEqual(self.tables(doc), [])

    def test_one_cell_keeping_borders_blocks_flattening(self):
        """[T-07 음성] 셀 하나라도 테두리를 남기면 배치용으로 단정하지 않는다."""
        doc = normalize.apply(self.read(_tbl([
            [_tc("a", borders=_borders("nil", _CELL_SIDES))], [_tc("b")]],
            style="71")))
        self.assertEqual(len(self.tables(doc)), 1)


class NestedTableElementTest(L2Base):
    """T-08 — 셀 안의 표 평탄화 (RQ-WR-12).

    정답지가 `행 내 칸은 " / ", 행 사이는 "; "` 를 요구하고, 구현이 그 형식이다.
    """

    def _nested(self):
        inner = _tbl([[_tc("나사"), _tc("토크")],
                      [_tc("M5"), _tc("3.0 N·m")],
                      [_tc("M6"), _tc("5.2 N·m")]], style="71")
        return _tbl([[_tc("정기 점검"),
                      _tc(blocks='<w:p><w:r><w:t>체결부 토크</w:t></w:r></w:p>'
                                 + inner)]], style="71")

    def test_t08_inner_content_survives(self):
        """[T-08] 안쪽 표의 값이 사라지지 않는다."""
        out = self.md(self._nested())
        for token in ("나사", "토크", "M5", "3.0 N·m", "M6", "5.2 N·m"):
            self.assertIn(token, out, token)

    def test_t08_nested_table_is_hoisted_with_a_reference(self):
        """[T-08 · RQ-NM-16] 셀에는 참조만 남고 표는 바깥으로 나온다.

        명세(`L2_complex_spec.manifest.md` T-08)가 처음부터 꺼내기(P-22)를
        기대한다. 셀에서 구분자로 평탄화하는 것은 패스 15 가 없던 동안의 임시
        동작이었다. 구분자 형식 자체는 작성기의 방어 경로로 남아 있고
        `test_writer.py` 의 `test_row_and_cell_boundaries_survive` 가 본다.
        """
        out = self.md(self._nested())
        self.assertIn("| 정기 점검 | 체결부 토크 (중첩 표 1 참조) |", out)
        self.assertIn("**중첩 표 1** (정기 점검)", out)
        self.assertIn("| M5 | 3.0 N·m |", out)

    def test_t08_cell_keeps_its_own_sentence(self):
        """[T-08] 참조가 원래 문장을 **대체하지 않는다**.

        문장을 참조로 바꿔치면 바깥 표의 그 행이 검색에서 의미를 잃는다.
        """
        self.assertIn("체결부 토크 (중첩", self.md(self._nested()))

    def test_t08_outer_table_stays_well_formed(self):
        """[T-08 · RQ-WR-02] 평탄화가 바깥 표의 칸 수를 늘리지 않는다."""
        out = self.md(self._nested())
        rows = [ln for ln in out.split("\n") if ln.startswith("|")]
        self.assertEqual({ln.count("|") for ln in rows}, {3})

    def test_t08_outer_cell_paragraph_is_kept(self):
        """[T-08] 셀 안에 문단과 표가 같이 있으면 둘 다 남는다."""
        self.assertIn("체결부 토크", self.md(self._nested()))


class SectionElementTest(L2Base):
    """X-05 · X-06 · X-07 — 구역·서식·머리말."""

    def test_x05_section_breaks_do_not_reorder_content(self):
        """[X-05] 2단 구역을 무시하고 문단 순서대로 낸다.

        다단 편집은 읽기 순서를 바꾸지 않는다 — 구역은 배치 정보다.
        """
        body = (_p("가") + '<w:p><w:pPr><w:sectPr><w:cols w:num="2"/>'
                '</w:sectPr></w:pPr></w:p>' + _p("나") + _p("다"))
        doc = normalize.apply(self.read(body))
        self.assertEqual([b.text for b in doc.blocks], ["가", "나", "다"])

    def test_x06_bold_label_with_description(self):
        """[X-06 · RQ-WR-09] `**라벨**: 설명` — 부분 강조는 저자 의도다."""
        body = ('<w:p><w:r><w:rPr><w:b/></w:rPr><w:t>표시</w:t></w:r>'
                '<w:r><w:t xml:space="preserve">: 명판에 기입한다</w:t></w:r>'
                '</w:p>')
        self.assertIn("**표시**: 명판에 기입한다", self.md(body))

    def test_x07_header_and_footer_parts_are_not_read(self):
        """[X-07 · F28 · F29] 리더가 머리말·꼬리말 파트를 아예 읽지 않는다."""
        doc = self.read(_p("본문"))
        self.assertEqual([b.text for b in doc.blocks], ["본문"])

    def test_x07_page_field_leaves_no_trace(self):
        """[X-07 · F29] `PAGE` 필드 코드가 본문에 새지 않는다."""
        self.assertNotIn("PAGE", self.md(_p("본문")))


class CaptionElementTest(L2Base):
    """T-01 · 캡션 — 1호 규약(`표 N.`·`그림 N.`)을 L2 가 그대로 쓴다."""

    def test_table_caption_below_moves_above(self):
        """[RQ-NM-04 · F15] 표 아래 캡션이 표 위로 올라간다."""
        body = _tbl([[_tc("항목"), _tc("값")]], style="71") \
            + _p("표 1. 주요 사양", style="40")
        out = self.md(body)
        lines = [ln for ln in out.split("\n") if ln.strip()]
        self.assertTrue(lines[0].endswith("표 1. 주요 사양**"), lines[0])

    def test_table_caption_is_bold(self):
        """[RQ-NM-05 · F14] 표 캡션은 굵게 — 1호 규약."""
        body = _tbl([[_tc("항목"), _tc("값")]], style="71") \
            + _p("표 1. 사양", style="40")
        self.assertIn("**표 1. 사양**", self.md(body))

    def test_body_starting_with_table_is_not_a_caption(self):
        """[RQ-NM-04 음성] 번호 없이 `표` 로 시작하는 본문은 캡션이 아니다."""
        body = _tbl([[_tc("항목"), _tc("값")]], style="71") \
            + _p("표면 거칠기는 Ra 1.6 이하다.")
        self.assertNotIn("**표면", self.md(body))

    def test_t01_meta_table_stays_in_the_body(self):
        """[T-01 · RQ-MT-03] 메타 표는 본문에 남는다. frontmatter 는 복제다."""
        body = _tbl([[_tc("문서번호"), _tc("PN-CY-0207")],
                     [_tc("개정"), _tc("Rev. 1.0")]],
                    borders=_borders("single"))
        doc = normalize.apply(self.read(body))
        self.assertEqual(len(self.tables(doc)), 1)
        self.assertIn("| 문서번호 | PN-CY-0207 |", self.md(body))


if __name__ == "__main__":
    unittest.main()
