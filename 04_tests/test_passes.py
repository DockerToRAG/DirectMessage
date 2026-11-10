"""정규화 패스 단위 테스트 (패스 1~9).

패스는 `IR -> IR` 순수 함수이므로 IR 을 직접 구성해 입력한다. 픽스처에 의존하지
않는다 (AGENTS.md 6.2). 픽스처 기반 확인은 test_integration.py 에서 한다.

패스마다 최소 세 가지를 본다 — 정책이 적용되는가, **적용되지 않아야 할 것에
적용되지 않는가**, 멱등인가. 둘째가 빠지면 과도하게 적용하는 구현이 통과한다.
"""

from __future__ import annotations

import unittest

from word2md import model, normalize


def _run(text, **kwargs):
    return model.Run(text=text, **kwargs)


def _para(*inlines, **kwargs):
    return model.Paragraph(inlines=tuple(inlines), **kwargs)


def _doc(*blocks):
    return model.Document(blocks=tuple(blocks))


def _cell(*blocks):
    return model.Cell(blocks=tuple(blocks))


def _table(rows, **kwargs):
    return model.Table(rows=tuple(tuple(r) for r in rows), **kwargs)


def _texts(doc):
    return [b.text for b in doc.blocks if isinstance(b, model.Paragraph)]


class PageBreakRemovalTest(unittest.TestCase):
    """패스 1 — 페이지 나눔 런 제거."""

    def test_break_run_is_removed(self):
        """[RQ-NM-01 · F30] 나눔 런이 사라진다."""
        doc = normalize.remove_page_breaks(
            _doc(_para(_run("", break_page=True))))
        self.assertEqual(doc.blocks[0].inlines, ())

    def test_paragraph_itself_survives(self):
        """[RQ-NM-01] 런만 지운다. 문단 제거는 패스 2 소관이다."""
        doc = normalize.remove_page_breaks(
            _doc(_para(_run("", break_page=True))))
        self.assertEqual(len(doc.blocks), 1)

    def test_text_in_the_same_paragraph_is_kept(self):
        """[RQ-NM-01 · RQ-RD-05] 문단 중간 나눔. 앞뒤 텍스트가 남아야 한다."""
        doc = normalize.remove_page_breaks(
            _doc(_para(_run("앞"), _run("", break_page=True), _run("뒤"))))
        self.assertEqual(doc.blocks[0].text, "앞뒤")
        self.assertEqual(len(doc.blocks[0].inlines), 2)

    def test_run_with_text_and_break_keeps_text(self):
        """[RQ-NM-01] 텍스트와 나눔이 한 런에 같이 있을 수도 있다."""
        doc = normalize.remove_page_breaks(
            _doc(_para(_run("본문", break_page=True))))
        self.assertEqual(doc.blocks[0].text, "본문")
        self.assertFalse(any(r.break_page for r in doc.blocks[0].inlines))

    def test_ordinary_runs_are_untouched(self):
        """[RQ-NM-01] 나눔이 아닌 런에 손대지 않는다."""
        before = _doc(_para(_run("본문", bold=True)))
        self.assertEqual(normalize.remove_page_breaks(before), before)

    def test_table_cells_are_processed(self):
        """[RQ-NM-01] 표 셀 안의 나눔도 지운다."""
        doc = normalize.remove_page_breaks(_doc(_table(
            [[_cell(_para(_run("", break_page=True)))]])))
        self.assertEqual(doc.blocks[0].rows[0][0].blocks[0].inlines, ())

    def test_is_idempotent(self):
        """[RQ-NM-10] 두 번 적용한 결과가 한 번과 같다."""
        doc = _doc(_para(_run("앞"), _run("", break_page=True)))
        once = normalize.remove_page_breaks(doc)
        self.assertEqual(normalize.remove_page_breaks(once), once)


class BlankParagraphRemovalTest(unittest.TestCase):
    """패스 2 — 빈 문단 제거."""

    def _blocks(self, *blocks):
        return normalize.remove_blank_paragraphs(_doc(*blocks)).blocks

    def test_empty_paragraph_is_removed(self):
        """[RQ-NM-02 · F31] 런이 아예 없는 문단."""
        self.assertEqual(len(self._blocks(_para(), _para(_run("본문")))), 1)

    def test_paragraph_with_empty_run_is_removed(self):
        """[RQ-NM-02 · F31] 스페이서 문단은 `<w:t></w:t>` 런을 품고 있다.

        런 존재 여부로 판정하면 이것을 놓친다. 과거 F31 프로브가 걸렸던 함정이고
        리더 통합 테스트에서도 내가 다시 밟았다.
        """
        self.assertEqual(self._blocks(_para(_run("")), _para(_run("본문"))),
                         (_para(_run("본문")),))

    def test_whitespace_only_variants_are_removed(self):
        """[RQ-NM-02] 공백·NBSP·제로폭 문자도 빈 것으로 본다."""
        for blank in (" ", "   ", "\t", "\u00a0", "\u200b", "\ufeff",
                      " \u00a0 \u200b "):
            self.assertEqual(self._blocks(_para(_run(blank))), (),
                             "%r 를 빈 문단으로 보지 못했다" % blank)

    def test_image_only_paragraph_is_kept(self):
        """[RQ-NM-02 · F19] **이미지 전용 문단은 남겨야 한다.**

        텍스트가 없다는 이유로 지우면 단독 이미지 6개가 전부 사라진다.
        """
        kept = self._blocks(_para(model.Image(rid="rId9")))
        self.assertEqual(len(kept), 1)

    def test_paragraph_with_image_and_blank_text_is_kept(self):
        """[RQ-NM-02 · F23] 장식 아이콘 + 공백 문단도 남긴다.

        제거는 패스 7 소관이다. 여기서 지우면 패스 7 이 볼 것이 없어진다.
        """
        self.assertEqual(
            len(self._blocks(_para(model.Image(rid="rId15"), _run("  ")))), 1)

    def test_heading_with_text_is_kept(self):
        """[RQ-NM-02] 내용이 있으면 당연히 남는다."""
        self.assertEqual(len(self._blocks(_para(_run("1. 개요"), level=2))), 1)

    def test_blank_inside_table_cell_is_removed(self):
        """[RQ-NM-02] 셀 안에서도 적용한다. 빈 셀 자체는 표 모양이라 남는다."""
        doc = normalize.remove_blank_paragraphs(_doc(_table(
            [[_cell(_para(_run("")), _para(_run("값")))]])))
        cell = doc.blocks[0].rows[0][0]
        self.assertEqual(len(cell.blocks), 1)
        self.assertEqual(cell.blocks[0].text, "값")

    def test_table_itself_is_never_removed(self):
        """[RQ-NM-02] 표는 이 패스의 대상이 아니다."""
        self.assertEqual(len(self._blocks(_table([[_cell(_para(_run("")))]]))), 1)

    def test_runs_after_page_break_pass(self):
        """[RQ-NM-01 · RQ-NM-02] 패스 1 이 비운 문단을 패스 2 가 치운다.

        둘을 순서대로 적용하면 나눔 전용 문단이 사라진다.
        """
        doc = _doc(_para(_run("앞")),
                   _para(_run("", break_page=True)),
                   _para(_run("뒤")))
        after = normalize.remove_blank_paragraphs(
            normalize.remove_page_breaks(doc))
        self.assertEqual(_texts(after), ["앞", "뒤"])

    def test_is_idempotent(self):
        """[RQ-NM-10]"""
        doc = _doc(_para(_run("")), _para(_run("본문")))
        once = normalize.remove_blank_paragraphs(doc)
        self.assertEqual(normalize.remove_blank_paragraphs(once), once)


class TableClassificationTest(unittest.TestCase):
    """패스 17 — Layout Table / Data Table 판별 (RQ-NM-18).

    판정만 기록하고 블록은 바꾸지 않는다. 해체는 패스 3 소관이다.

    음성 조건을 양성보다 많이 둔다. 데이터 표를 배치용으로 오판하면 행과 열의
    관계가 뒤섞이고, 그것이 표가 남는 것보다 나쁘다 (AGENTS.md 4).
    """

    def _img(self, rid="r1", px=220):
        return model.Image(rid=rid, width=model.Length.from_px(px),
                           height=model.Length.from_px(px))

    def _kinds(self, *blocks):
        after = normalize.classify_tables(_doc(*blocks))
        return [b.layout for b in after.blocks if isinstance(b, model.Table)]

    # --- 양성 조건 ---

    def test_image_grid_is_grid(self):
        """[RQ-NM-18 · F20] 모든 열이 이미지를 담으면 배치 격자다."""
        table = _table([
            [_cell(_para(self._img("a"))), _cell(_para(self._img("b")))],
            [_cell(_para(_run("그림 1."))), _cell(_para(_run("그림 2.")))],
        ], borderless=True)
        self.assertEqual(self._kinds(table), ["grid"])

    def test_punctuation_column_is_keyvalue(self):
        """[RQ-NM-18] 구두점만으로 된 상수열은 조판 구분자다.

        그 열이 모든 행에 같은 구두점을 담는다는 것은 머리 행이 없다는 뜻이고,
        머리 행이 없으면 열은 필드 축이 아니다.
        """
        table = _table([
            [_cell(_para(_run("문서번호"))), _cell(_para(_run(":"))),
             _cell(_para(_run("T-1")))],
            [_cell(_para(_run("과제번호"))), _cell(_para(_run(":"))),
             _cell(_para(_run("P-2")))],
        ], borderless=True)
        self.assertEqual(self._kinds(table), ["keyvalue"])

    # --- 음성 조건 ---

    def test_bordered_table_is_data(self):
        """[RQ-NM-18] 실효 테두리는 데이터 표의 증거다. 배치 증거보다 앞선다.

        측정 근거: 테두리를 관문에서 빼면 전폭 제목 행·전폭 소계 행·셀 안의
        사진을 가진 **테두리 데이터 표**가 해체된다 (적대적 구성 3종).
        """
        table = _table([
            [_cell(_para(self._img("a"))), _cell(_para(self._img("b")))],
        ], borderless=False)
        self.assertEqual(self._kinds(table), [""])

    def test_borderless_without_evidence_is_data(self):
        """[RQ-NM-18] 테두리가 없어도 배치 증거가 없으면 표로 남긴다.

        이것이 RQ-NM-03 과 달라지는 지점이다. 테두리만 보면 테두리 없는
        데이터 표가 해체된다 (AGENTS.md 4 가 기록한 사고).
        """
        table = _table([
            [_cell(_para(_run("문서번호"))), _cell(_para(_run("PN-CY-0207")))],
            [_cell(_para(_run("개정"))), _cell(_para(_run("Rev. 1.0")))],
        ], borderless=True)
        self.assertEqual(self._kinds(table), [""])

    def test_image_in_one_column_is_data(self):
        """[RQ-NM-18] 사진이 든 사양 표. 이미지 **존재**로는 배치가 아니다.

        배치 격자의 목적이 이미지 배치라면 모든 열이 이미지를 놓는다. 3열 중
        1열에만 있으면 그 이미지는 데이터 하나다.
        """
        table = _table([
            [_cell(_para(_run("부품"))), _cell(_para(_run("형상"))),
             _cell(_para(_run("치수")))],
            [_cell(_para(_run("하우징"))), _cell(_para(self._img("a"))),
             _cell(_para(_run("D210")))],
        ], borderless=True)
        self.assertEqual(self._kinds(table), [""])

    def test_decorative_icon_is_not_evidence(self):
        """[RQ-NM-18 · RQ-NM-07] 장식 아이콘은 배치 증거가 아니다.

        주의 박스의 20px 아이콘이 모든 열에 있어도 배치 격자가 아니다.
        """
        table = _table([
            [_cell(_para(self._img("i1", px=20))),
             _cell(_para(self._img("i2", px=20)))],
            [_cell(_para(_run("고온"))), _cell(_para(_run("분해 금지")))],
        ], borderless=True)
        self.assertEqual(self._kinds(table), [""])

    def test_constant_text_column_is_not_keyvalue(self):
        """[RQ-NM-18] 단위 열(`mm` 전부)은 상수지만 구두점이 아니다.

        적대적 구성으로 찾은 반례다 — 머리 행 없는 사양 표에서 상수열만 보면
        데이터 표가 해체된다.
        """
        table = _table([
            [_cell(_para(_run("보어"))), _cell(_para(_run("mm"))),
             _cell(_para(_run("32")))],
            [_cell(_para(_run("외경"))), _cell(_para(_run("mm"))),
             _cell(_para(_run("210")))],
        ], borderless=True)
        self.assertEqual(self._kinds(table), [""])

    def test_single_punctuation_cell_is_not_a_constant_column(self):
        """[RQ-NM-18] 채워진 셀이 하나면 상수열이라고 말할 수 없다."""
        table = _table([
            [_cell(_para(_run("문서번호"))), _cell(_para(_run(":"))),
             _cell(_para(_run("T-1")))],
        ], borderless=True)
        self.assertEqual(self._kinds(table), [""])

    def test_empty_table_is_data(self):
        """[RQ-NM-18] 행이 없는 표도 정상 입력이다."""
        self.assertEqual(self._kinds(_table([], borderless=True)), [""])

    # --- 격자 렌더링 ---

    def test_gridspan_participates_in_every_column_it_covers(self):
        """[RQ-NM-18 · RQ-RD-06] 격자 렌더링 — `gridSpan` 이 덮는 열 전부에 든다.

        전폭 이미지 한 장 아래 캡션 두 개가 오는 배치다. `gridSpan` 을 무시하면
        그 이미지가 0 열에만 들어가고 1 열은 비어, "모든 열이 이미지를 담는다"가
        거짓이 되어 배치 격자를 놓친다.

        렌더링이 필요한 이유의 반대쪽은 `L2_complex_spec` 표2 다 — 원시 셀 수가
        `[2,4,2,4,4,3]` 이지만 점유는 전 행 4 로 균일한 데이터 표다.
        """
        banner = model.Cell(blocks=(_para(self._img("a")),), colspan=2)
        table = _table([
            [banner],
            [_cell(_para(_run("그림 1."))), _cell(_para(_run("그림 2.")))],
        ], borderless=True)
        self.assertEqual(self._kinds(table), ["grid"])

    def test_math_symbol_column_is_not_a_separator(self):
        """[RQ-NM-18] 범위 표의 `~` 열은 구두점이 아니다 (유니코드 범주 `Sm`).

        범주를 `P` 에서 `P`+`S` 로 넓히면 이 표가 해체되어 `10 ~ 20` 과
        `30 ~ 40` 의 좌우 짝이 평문으로 뭉개진다. 그 판단을 뒷받침할 입력을
        보지 못했으므로 범주를 넓히지 않는다.
        """
        table = _table([
            [_cell(_para(_run("10"))), _cell(_para(_run("~"))),
             _cell(_para(_run("20")))],
            [_cell(_para(_run("30"))), _cell(_para(_run("~"))),
             _cell(_para(_run("40")))],
        ], borderless=True)
        self.assertEqual(self._kinds(table), [""])

    # --- 범위와 불변 ---

    def test_blocks_are_not_changed(self):
        """[RQ-NM-18] 판정만 한다. 해체는 패스 3 소관이다."""
        table = _table([
            [_cell(_para(self._img("a"))), _cell(_para(self._img("b")))],
        ], borderless=True)
        after = normalize.classify_tables(_doc(_para(_run("앞")), table))
        self.assertEqual(len(after.blocks), 2)
        self.assertIsInstance(after.blocks[1], model.Table)
        self.assertEqual(after.blocks[1].rows, table.rows)

    def test_cell_inner_table_is_not_classified(self):
        """[RQ-NM-18] 최상위 블록만 본다 (패스 3 과 같은 범위).

        셀 안의 표는 패스 15 가 꺼낸 뒤에야 최상위가 되는데, 그때는 패스 3 이
        이미 지나갔으므로 판정이 쓰일 자리가 없다.
        """
        inner = _table([[_cell(_para(self._img("a")))]], borderless=True)
        outer = _table([[model.Cell(blocks=(inner,))]])
        after = normalize.classify_tables(_doc(outer))
        self.assertEqual(after.blocks[0].rows[0][0].blocks[0].layout, "")

    def test_is_idempotent(self):
        """[RQ-NM-10] 판정은 입력의 순수 함수이므로 두 번째도 같다."""
        table = _table([
            [_cell(_para(self._img("a"))), _cell(_para(self._img("b")))],
        ], borderless=True)
        once = normalize.classify_tables(_doc(table))
        self.assertEqual(normalize.classify_tables(once), once)


class LayoutTableFlatteningTest(unittest.TestCase):
    """패스 3 — `grid` 갈래의 열 우선 순회 (F20, F21).

    **판별은 보지 않는다.** 어느 표가 배치용인지는 패스 17 소관이고
    `TableClassificationTest` 가 본다. 여기서는 판정이 주어졌을 때의 순회만
    본다 — 그래서 입력에 `layout` 을 직접 적는다.
    """

    def _layout(self):
        """픽스처의 배치용 표와 같은 모양 — 2행 x 2열, 1행 이미지 / 2행 캡션."""
        return _table([
            [_cell(_para(model.Image(rid="r3"), align="center")),
             _cell(_para(model.Image(rid="r4"), align="center"))],
            [_cell(_para(_run("그림 3. 무작위 배치"), align="center")),
             _cell(_para(_run("그림 4. 원형 배치"), align="center"))],
        ], borderless=True, layout="grid")

    def _labels(self, doc):
        out = []
        for block in doc.blocks:
            if isinstance(block, model.Table):
                out.append("TABLE")
                continue
            images = [i for i in block.inlines if isinstance(i, model.Image)]
            out.append(images[0].rid if images else block.text)
        return out

    def test_column_major_order(self):
        """[RQ-NM-03 · F20 · F21] **열 우선**. 한 열이 그림 하나다.

        행 우선으로 펼치면 `IMG3, IMG4, 캡션3, 캡션4` 가 되어 그림과 캡션이
        분리된다. golden 은 `IMG3, 캡션3, IMG4, 캡션4` 를 요구한다.
        """
        after = normalize.flatten_layout_tables(_doc(self._layout()))
        self.assertEqual(self._labels(after),
                         ["r3", "그림 3. 무작위 배치", "r4", "그림 4. 원형 배치"])

    def test_table_is_gone(self):
        """[RQ-NM-03 · F20] 표로 남으면 이미지가 셀에 갇힌다."""
        after = normalize.flatten_layout_tables(_doc(self._layout()))
        self.assertFalse(any(isinstance(b, model.Table) for b in after.blocks))

    def test_bordered_table_is_untouched(self):
        """[RQ-NM-03] 데이터 표는 해체하면 안 된다. 표 6개가 남아야 한다."""
        data = _table([[_cell(_para(_run("약어"))), _cell(_para(_run("정의")))]])
        before = _doc(data)
        self.assertEqual(normalize.flatten_layout_tables(before), before)

    def test_position_in_the_block_flow_is_kept(self):
        """[RQ-NM-03 · F25] 펼친 내용이 표가 있던 자리에 들어가야 한다."""
        after = normalize.flatten_layout_tables(_doc(
            _para(_run("앞 문단")), self._layout(), _para(_run("뒤 문단"))))
        self.assertEqual(self._labels(after)[0], "앞 문단")
        self.assertEqual(self._labels(after)[-1], "뒤 문단")

    def test_single_row_layout(self):
        """[RQ-NM-03] 1행 N열에서는 열 우선과 행 우선이 같다."""
        table = _table([[_cell(_para(model.Image(rid="a"))),
                         _cell(_para(model.Image(rid="b"))),
                         _cell(_para(model.Image(rid="c")))]],
                       borderless=True, layout="grid")
        self.assertEqual(
            self._labels(normalize.flatten_layout_tables(_doc(table))),
            ["a", "b", "c"])

    def test_single_column_layout(self):
        """[RQ-NM-03] N행 1열도 같다."""
        table = _table([[_cell(_para(_run("가")))],
                        [_cell(_para(_run("나")))]],
                       borderless=True, layout="grid")
        self.assertEqual(
            self._labels(normalize.flatten_layout_tables(_doc(table))),
            ["가", "나"])

    def test_empty_cell_contributes_nothing(self):
        """[RQ-NM-03] 빈 셀은 블록을 만들지 않는다."""
        table = _table([[_cell(), _cell(_para(_run("값")))]],
                       borderless=True, layout="grid")
        self.assertEqual(
            self._labels(normalize.flatten_layout_tables(_doc(table))), ["값"])

    def test_ragged_rows(self):
        """[RQ-NM-03] 행마다 셀 수가 다를 수도 있다. 범위 밖을 건드리면 안 된다."""
        table = _table([[_cell(_para(_run("a1"))), _cell(_para(_run("b1")))],
                        [_cell(_para(_run("a2")))]],
                       borderless=True, layout="grid")
        self.assertEqual(
            self._labels(normalize.flatten_layout_tables(_doc(table))),
            ["a1", "a2", "b1"])

    def test_empty_table(self):
        """[RQ-NM-03] 행이 없는 표도 정상 입력이다."""
        after = normalize.flatten_layout_tables(
            _doc(_table([], borderless=True, layout="grid")))
        self.assertEqual(after.blocks, ())


    def test_borderless_without_a_verdict_is_untouched(self):
        """[RQ-NM-03 · RQ-NM-18] 판정이 없으면 테두리가 없어도 손대지 않는다.

        판별은 패스 17 소관이다. 패스 3 이 테두리를 다시 보면 같은 정책이 두
        곳에 생기고, 배치 증거 없는 무테두리 데이터 표가 해체된다.
        """
        table = _table([[_cell(_para(_run("문서번호"))),
                         _cell(_para(_run("PN-CY-0207")))]],
                       borderless=True)
        before = _doc(table)
        self.assertEqual(normalize.flatten_layout_tables(before), before)

    def test_is_idempotent(self):
        """[RQ-NM-10] 해체 후에는 배치용 표가 없으므로 두 번째는 무변화다."""
        once = normalize.flatten_layout_tables(_doc(self._layout()))
        self.assertEqual(normalize.flatten_layout_tables(once), once)


class LayoutKeyValueTest(unittest.TestCase):
    """패스 3 — `keyvalue` 갈래의 행 결합 (RQ-NM-03).

    표지의 `라벨 | : | 값` 표가 대상이다. 열 우선으로 펼치면 라벨 6개·콜론
    6개·값 6개가 세 덩어리로 갈려 키와 값의 짝이 깨진다 (실측: `sample.docx`
    표지 16블록, 기준 문서는 6블록).
    """

    def _cover(self):
        return _table([
            [_cell(_para(_run("문서번호"))), _cell(_para(_run(":"))),
             _cell(_para(_run("Tech-2026-12121")))],
            [_cell(_para(_run("과제번호"))), _cell(_para(_run(":"))),
             _cell(_para(_run("PJT-2026-1234")))],
        ], borderless=True, layout="keyvalue")

    def test_each_row_becomes_one_block(self):
        """[RQ-NM-03] 한 행이 한 블록이다. 행이 레코드이기 때문이다."""
        after = normalize.flatten_layout_tables(_doc(self._cover()))
        self.assertEqual(len(after.blocks), 2)

    def test_punctuation_attaches_to_the_left(self):
        """[RQ-NM-03] 구분자는 앞 조각에 공백 없이 붙는다.

        조판에서 구두점 구분자가 왼쪽에 붙는 관례다. 콜론 전용 규칙이 아니다 —
        `_is_punctuation` 이 참인 셀 전부에 적용된다.
        """
        after = normalize.flatten_layout_tables(_doc(self._cover()))
        self.assertEqual(_texts(after),
                         ["문서번호: Tech-2026-12121",
                          "과제번호: PJT-2026-1234"])

    def test_value_is_separated_by_one_space(self):
        """[RQ-NM-03] 구두점이 아닌 셀 사이에는 공백 한 칸이 들어간다."""
        table = _table([[_cell(_para(_run("보고자"))),
                         _cell(_para(_run("연구1팀"))),
                         _cell(_para(_run("박철수")))]],
                       borderless=True, layout="keyvalue")
        after = normalize.flatten_layout_tables(_doc(table))
        self.assertEqual(_texts(after), ["보고자 연구1팀 박철수"])

    def test_empty_row_makes_no_block(self):
        """[RQ-NM-03] 빈 행은 블록을 만들지 않는다. 표지 표에 실제로 있다."""
        table = _table([[_cell(_para(_run("가"))), _cell(_para(_run(":")))],
                        [_cell(), _cell()]],
                       borderless=True, layout="keyvalue")
        after = normalize.flatten_layout_tables(_doc(table))
        self.assertEqual(_texts(after), ["가:"])

    def test_table_is_gone(self):
        """[RQ-NM-03] 표로 남으면 콜론 열이 그대로 출력된다."""
        after = normalize.flatten_layout_tables(_doc(self._cover()))
        self.assertFalse(any(isinstance(b, model.Table) for b in after.blocks))

    def test_position_in_the_block_flow_is_kept(self):
        """[RQ-NM-03] 결합한 블록이 표가 있던 자리에 들어간다."""
        after = normalize.flatten_layout_tables(_doc(
            _para(_run("앞")), self._cover(), _para(_run("뒤"))))
        self.assertEqual(_texts(after)[0], "앞")
        self.assertEqual(_texts(after)[-1], "뒤")

    def test_is_idempotent(self):
        """[RQ-NM-10] 결합 후에는 표가 없으므로 두 번째는 무변화다."""
        once = normalize.flatten_layout_tables(_doc(self._cover()))
        self.assertEqual(normalize.flatten_layout_tables(once), once)


class DegenerateTableUnwrapTest(unittest.TestCase):
    """패스 14 — 퇴화 표 포장 해제 (RQ-NM-15).

    행이 하나이거나 모든 행의 셀이 하나면 행×열 관계가 없다. 표를 벗겨도 잃는
    정보가 없으므로 **테두리와 무관하게** 해제한다. 판별을 테두리가 아니라
    격자 모양으로 하는 것이 패스 3 과 다른 점이다.
    """

    def _labels(self, doc):
        return ["TABLE" if isinstance(b, model.Table) else b.text
                for b in doc.blocks]

    def test_single_cell_is_unwrapped(self):
        """[RQ-NM-15] 1×1 은 행도 열도 관계가 없다."""
        table = _table([[_cell(_para(_run("주의: 잔압을 배기한다.")))]])
        after = normalize.unwrap_degenerate_tables(_doc(table))
        self.assertEqual(self._labels(after), ["주의: 잔압을 배기한다."])

    def test_single_row_is_kept(self):
        """[RQ-NM-15] **음성 조건** — 1행 N열은 벗기지 않는다.

        행 관계는 없지만 **열 관계가 남아 있다.** `| 항목 | 값 |` 을 벗기면
        `항목` 과 `값` 이 별개 블록이 되어 필드 짝이 깨진다 — AGENTS.md §4 가
        경고하는 "의미가 뒤섞인다"가 이것이다. 판별은 패스 3 소관이다.
        """
        before = _doc(_table([[_cell(_para(_run("항목"))),
                               _cell(_para(_run("값")))]]))
        self.assertEqual(normalize.unwrap_degenerate_tables(before), before)

    def test_single_column_is_kept(self):
        """[RQ-NM-15] **음성 조건** — N행 1열도 벗기지 않는다.

        테두리 선언이 데이터 표라는 증거일 수 있다. 테두리와 셀 내용을 함께 보는
        판별은 패스 3 소관이다.
        """
        before = _doc(_table([[_cell(_para(_run("가")))],
                              [_cell(_para(_run("나")))]]))
        self.assertEqual(normalize.unwrap_degenerate_tables(before), before)

    def test_grid_is_kept(self):
        """[RQ-NM-15] 음성 조건 — 2×2 는 행과 열 관계가 모두 있다.

        이것이 빠지면 표를 전부 해체하는 구현이 통과한다.
        """
        before = _doc(_table([
            [_cell(_para(_run("약어"))), _cell(_para(_run("정의")))],
            [_cell(_para(_run("SAT"))), _cell(_para(_run("위성")))],
        ]))
        self.assertEqual(normalize.unwrap_degenerate_tables(before), before)

    def test_borders_do_not_matter(self):
        """[RQ-NM-15] 테두리를 보지 않는다. `borderless=False` 인 1×1 도 벗긴다.

        실측: `L2_complex_spec @77` 이 `tblStyle=71`(테두리 있음)인 1×1 주의
        박스다. 이것이 표로 남아 패스 4 의 `after_is_table` 이 참이 되고, 그래서
        표 6 의 캡션이 표 위로 올라가지 못했다.
        """
        table = _table([[_cell(_para(_run("주의")))]], borderless=False)
        after = normalize.unwrap_degenerate_tables(_doc(table))
        self.assertEqual(self._labels(after), ["주의"])

    def test_ragged_rows_are_kept(self):
        """[RQ-NM-15] 셀 수가 행마다 다르면 퇴화가 아니다.

        실측: `sample.docx` 의 Abstract 표가 `4×[1,1,2,2]` 다. 전부 1열이
        아니므로 유지해야 한다. 행이 여럿이면 병합을 펼치기 전에 보아도
        퇴화가 아니다 — 그래서 이 패스는 패스 12 앞에 둘 수 있다.
        """
        before = _doc(_table([
            [_cell(_para(_run("Abstract")))],
            [_cell(_para(_run("본문")))],
            [_cell(_para(_run("키"))), _cell(_para(_run("값")))],
        ]))
        self.assertEqual(normalize.unwrap_degenerate_tables(before), before)

    def test_full_width_single_cell_is_unwrapped(self):
        """[RQ-NM-15] `gridSpan` 으로 전폭을 차지하는 셀 하나도 셀 하나다.

        AGENTS.md §4 의 문구는 "셀이 하나뿐인 표"이고, 선언된 셀이 하나이므로
        해당한다. 병합을 펼친 뒤에 보면 1행 3열이 되어 놓친다 — 순서 의존성은
        PipelineOrderTest 가 따로 본다.
        """
        table = _table([[model.Cell(
            blocks=(_para(_run("주의: 잔압을 배기한다.")),), colspan=3)]])
        after = normalize.unwrap_degenerate_tables(_doc(table))
        self.assertEqual(self._labels(after), ["주의: 잔압을 배기한다."])

    def test_multi_block_cell_keeps_order(self):
        """[RQ-NM-15] 셀이 블록 여러 개를 담으면 순서대로 나온다."""
        table = _table([[_cell(_para(_run("앞")), _para(_run("뒤")))]])
        after = normalize.unwrap_degenerate_tables(_doc(table))
        self.assertEqual(self._labels(after), ["앞", "뒤"])

    def test_position_in_the_block_flow_is_kept(self):
        """[RQ-NM-15] 벗긴 내용이 표가 있던 자리에 들어가야 한다."""
        after = normalize.unwrap_degenerate_tables(_doc(
            _para(_run("앞 문단")),
            _table([[_cell(_para(_run("속")))]]),
            _para(_run("뒤 문단"))))
        self.assertEqual(self._labels(after), ["앞 문단", "속", "뒤 문단"])

    def test_empty_table_vanishes(self):
        """[RQ-NM-15] 행이 없는 표는 담은 것이 없으므로 사라진다."""
        after = normalize.unwrap_degenerate_tables(_doc(_table([])))
        self.assertEqual(after.blocks, ())

    def test_nested_table_is_out_of_scope(self):
        """[RQ-NM-15] 최상위 블록만 본다.

        셀 안쪽은 패스 15 가 꺼낸 **뒤**에 최상위가 되는데 그때는 이 패스가 이미
        지나갔다. 패스 3 과 같은 범위로 맞추고, 셀 안의 퇴화 표는 다루지 않는다.
        """
        inner = _table([[_cell(_para(_run("안쪽")))]])
        before = _doc(_table([
            [_cell(_para(_run("키"))), _cell(_para(_run("값")))],
            [_cell(_para(_run("표"))), _cell(inner)],
        ]))
        self.assertEqual(normalize.unwrap_degenerate_tables(before), before)

    def test_is_idempotent(self):
        """[RQ-NM-10] 벗긴 뒤에는 퇴화 표가 없으므로 두 번째는 무변화다."""
        once = normalize.unwrap_degenerate_tables(
            _doc(_table([[_cell(_para(_run("주의")))]])))
        self.assertEqual(normalize.unwrap_degenerate_tables(once), once)


class NestedTableHoistTest(unittest.TestCase):
    """패스 15 — 셀 안의 표를 바깥으로 꺼낸다 (RQ-NM-16).

    셀에는 **참조만** 남기고 표는 부모 직후로 올린다. 꺼낸 표에는 부모·행·열을
    적은 캡션을 붙여 **청크 하나로 자립**하게 만든다. 참조만 남기면 임베딩에
    실릴 의미가 없어 검색으로 도달할 수 없다.
    """

    def _inner(self):
        return _table([[_cell(_para(_run("나사", bold=True))),
                        _cell(_para(_run("토크", bold=True)))],
                       [_cell(_para(_run("M5"))), _cell(_para(_run("3.0 N·m")))]])

    def _parent(self, inner=None, caption="표 6. 점검 구분 및 내용"):
        """픽스처 `L2_complex_spec @79` 와 같은 모양. 캡션은 패스 4 가 올려 둔다."""
        inner = self._inner() if inner is None else inner
        table = _table([
            [_cell(_para(_run("점검 구분"))), _cell(_para(_run("내용")))],
            [_cell(_para(_run("정기 점검"))),
             model.Cell(blocks=(_para(_run("6개월마다 확인한다.")), inner))],
        ])
        if caption is None:
            return _doc(table)
        return _doc(_para(_run(caption, bold=True), caption="table"), table)

    def _kinds(self, doc):
        return ["TABLE" if isinstance(b, model.Table) else b.text
                for b in doc.blocks]

    def _cell_text(self, doc, index=2):
        table = [b for b in doc.blocks if isinstance(b, model.Table)][0]
        return " ".join(b.text for b in table.rows[1][1].blocks
                        if isinstance(b, model.Paragraph))

    def test_nested_table_leaves_the_cell(self):
        """[RQ-NM-16] 셀에 표가 남아 있으면 작성기가 한 줄로 뭉갠다."""
        after = normalize.hoist_nested_tables(self._parent())
        parent = [b for b in after.blocks if isinstance(b, model.Table)][0]
        self.assertFalse(any(isinstance(b, model.Table)
                             for row in parent.rows for cell in row
                             for b in cell.blocks))

    def test_hoisted_table_lands_right_after_the_parent(self):
        """[RQ-NM-16] 부모 직후여야 읽는 순서와 참조가 맞는다."""
        self.assertEqual(
            self._kinds(normalize.hoist_nested_tables(self._parent())),
            ["표 6. 점검 구분 및 내용", "TABLE",
             "중첩 표 6-1 (표 6 · 정기 점검 · 내용)", "TABLE"])

    def test_caption_names_parent_row_and_column(self):
        """[RQ-NM-16] 부모 번호·행 라벨·열 머리글을 적는다.

        꺼낸 표가 청크 하나로 자립해야 한다. `중첩 표 6-1` 만 적으면 식별자에
        의미가 없어 `체결부 토크 기준` 같은 질의에 걸릴 것이 없다. 행과 열을
        모두 적는 것은 행·열 구분이 전치된 표에서도 자리를 잃지 않기 위해서다.
        """
        after = normalize.hoist_nested_tables(self._parent())
        self.assertEqual(after.blocks[2].text,
                         "중첩 표 6-1 (표 6 · 정기 점검 · 내용)")

    def test_only_the_identifier_is_bold(self):
        """[RQ-NM-16] `**중첩 표 6-1** (표 6 · …)` — 뒤쪽 문맥은 평문이다."""
        after = normalize.hoist_nested_tables(self._parent())
        runs = [(r.text, r.bold) for r in after.blocks[2].inlines
                if isinstance(r, model.Run)]
        self.assertEqual(runs, [("중첩 표 6-1", True),
                                (" (표 6 · 정기 점검 · 내용)", False)])

    def test_reference_is_appended_to_the_cell(self):
        """[RQ-NM-16] 셀의 원래 문장은 남고 참조만 덧붙는다.

        문장을 참조로 바꿔치면 바깥 표의 그 행이 검색에서 의미를 잃는다.
        """
        after = normalize.hoist_nested_tables(self._parent())
        self.assertEqual(self._cell_text(after),
                         "6개월마다 확인한다. (중첩 표 6-1 참조)")

    def test_reference_goes_to_the_last_text_bearing_paragraph(self):
        """[RQ-NM-16] 빈 문단이 뒤에 있어도 글이 있는 문단에 붙인다."""
        inner = self._inner()
        doc = _doc(_para(_run("표 6. 사양", bold=True), caption="table"),
                   _table([[_cell(_para(_run("키"))),
                            model.Cell(blocks=(_para(_run("앞")), inner,
                                               _para(_run(""))))]]))
        after = normalize.hoist_nested_tables(doc)
        parent = [b for b in after.blocks if isinstance(b, model.Table)][0]
        texts = [b.text for b in parent.rows[0][1].blocks]
        self.assertEqual(texts, ["앞 (중첩 표 6-1 참조)", ""])

    def test_row_label_is_dropped_when_it_is_the_cell_itself(self):
        """[RQ-NM-16] 첫 열에 표가 있으면 그 행의 라벨이 자기 자신이다."""
        doc = _doc(_para(_run("표 6. 사양", bold=True), caption="table"),
                   _table([[_cell(_para(_run("머리글"))), _cell(_para(_run("둘")))],
                           [model.Cell(blocks=(_para(_run("설명")),
                                               self._inner())),
                            _cell(_para(_run("값")))]]))
        after = normalize.hoist_nested_tables(doc)
        self.assertEqual(after.blocks[2].text, "중첩 표 6-1 (표 6 · 머리글)")

    def test_column_header_is_dropped_in_the_first_row(self):
        """[RQ-NM-16] 첫 행에 표가 있으면 열 머리글이 자기 자신이다."""
        doc = _doc(_para(_run("표 6. 사양", bold=True), caption="table"),
                   _table([[_cell(_para(_run("키"))),
                            model.Cell(blocks=(_para(_run("설명")),
                                               self._inner()))]]))
        after = normalize.hoist_nested_tables(doc)
        self.assertEqual(after.blocks[2].text, "중첩 표 6-1 (표 6 · 키)")

    def test_parent_without_a_caption_gets_a_bare_identifier(self):
        """[RQ-NM-16] 부모에 캡션이 없으면 번호를 만들어내지 않는다."""
        after = normalize.hoist_nested_tables(self._parent(caption=None))
        self.assertEqual(after.blocks[1].text, "중첩 표 1 (정기 점검 · 내용)")

    def test_two_nested_tables_are_numbered_in_document_order(self):
        """[RQ-NM-16] 한 부모에 둘이면 `6-1`, `6-2` 가 된다."""
        doc = _doc(
            _para(_run("표 6. 사양", bold=True), caption="table"),
            _table([[_cell(_para(_run("가"))),
                     model.Cell(blocks=(_para(_run("첫째")), self._inner()))],
                    [_cell(_para(_run("나"))),
                     model.Cell(blocks=(_para(_run("둘째")), self._inner()))]]))
        after = normalize.hoist_nested_tables(doc)
        # 문맥 라벨은 다른 테스트가 본다. 여기서는 번호 순서만 못 박는다.
        self.assertEqual([b.text.split(" (")[0] for b in after.blocks
                          if isinstance(b, model.Paragraph)
                          and b.text.startswith("중첩")],
                         ["중첩 표 6-1", "중첩 표 6-2"])

    def test_two_levels_of_nesting_are_all_hoisted(self):
        """[RQ-NM-16] 표 안의 표 안의 표도 남기지 않는다.

        한 번만 돌면 안쪽 표가 꺼낸 표의 셀에 그대로 남는다.
        """
        deep = _table([[model.Cell(blocks=(_para(_run("깊은 셀")),
                                           self._inner()))]])
        after = normalize.hoist_nested_tables(self._parent(inner=deep))
        for block in after.blocks:
            if not isinstance(block, model.Table):
                continue
            self.assertFalse(any(isinstance(b, model.Table)
                                 for row in block.rows for cell in row
                                 for b in cell.blocks), "중첩이 남았다")

    def test_table_without_nesting_is_untouched(self):
        """[RQ-NM-16] **음성 조건** — 중첩이 없으면 아무것도 바뀌지 않는다."""
        before = _doc(_table([[_cell(_para(_run("가"))), _cell(_para(_run("나")))]]))
        self.assertEqual(normalize.hoist_nested_tables(before), before)

    def test_is_idempotent(self):
        """[RQ-NM-10] 꺼낸 뒤에는 중첩이 없으므로 참조가 두 번 붙지 않는다."""
        once = normalize.hoist_nested_tables(self._parent())
        self.assertEqual(normalize.hoist_nested_tables(once), once)


class TableCaptionPositionTest(unittest.TestCase):
    """패스 4 — 표 캡션 식별과 위치 정규화 (F15)."""

    def _data(self, label="값"):
        return _table([[_cell(_para(_run(label)))]])

    def _labels(self, doc):
        return ["TABLE" if isinstance(b, model.Table) else b.text
                for b in doc.blocks]

    def _marks(self, doc):
        return [b.caption for b in doc.blocks if isinstance(b, model.Paragraph)]

    def test_caption_above_is_marked_not_moved(self):
        """[RQ-NM-04 · F14] 표 1·표 3 처럼 이미 위에 있는 경우."""
        after = normalize.normalize_table_captions(
            _doc(_para(_run("표 1. 약어")), self._data()))
        self.assertEqual(self._labels(after), ["표 1. 약어", "TABLE"])
        self.assertEqual(self._marks(after), ["table"])

    def test_caption_below_is_moved_above(self):
        """[RQ-NM-04 · F15] 표 2 처럼 아래에 있는 경우 위로 옮긴다."""
        after = normalize.normalize_table_captions(
            _doc(self._data(), _para(_run("표 2. 하드웨어 사양"))))
        self.assertEqual(self._labels(after), ["표 2. 하드웨어 사양", "TABLE"])
        self.assertEqual(self._marks(after), ["table"])

    def test_shared_caption_moves_above_the_whole_group(self):
        """[RQ-NM-04 · D-07] `표 4 및 표 5` 는 연속 표 묶음 **맨 앞**으로 간다.

        픽스처에서 이 캡션은 표 6 아래에 있고 두 표를 함께 가리킨다. 직전 표
        하나만 보고 옮기면 표 5 와 표 6 사이에 끼어 버린다.
        """
        after = normalize.normalize_table_captions(_doc(
            _para(_run("저온 구간과 고온 구간의 특성은")),
            self._data("저온"), self._data("고온"),
            _para(_run("표 4 및 표 5. 저온 및 고온 특성"))))
        self.assertEqual(self._labels(after), [
            "저온 구간과 고온 구간의 특성은",
            "표 4 및 표 5. 저온 및 고온 특성", "TABLE", "TABLE"])

    def test_caption_between_two_tables_is_treated_as_above(self):
        """[RQ-NM-04] 양쪽이 표면 이동하지 않는다. 이미 위에 있는 쪽으로 본다."""
        after = normalize.normalize_table_captions(
            _doc(self._data("앞"), _para(_run("표 7. 가운데")), self._data("뒤")))
        self.assertEqual(self._labels(after),
                         ["TABLE", "표 7. 가운데", "TABLE"])

    def test_paragraph_not_adjacent_to_a_table_is_untouched(self):
        """[RQ-NM-04] 표와 붙어 있지 않으면 캡션이 아니다."""
        before = _doc(_para(_run("표 8. 떨어진 문단")), _para(_run("본문")))
        self.assertEqual(normalize.normalize_table_captions(before), before)

    def test_figure_caption_is_not_touched(self):
        """[RQ-NM-04 · F21] 그림 캡션은 패스 6 소관이다."""
        before = _doc(_para(model.Image(rid="r1")),
                      _para(_run("그림 1. 블록도")))
        self.assertEqual(normalize.normalize_table_captions(before), before)

    def test_ordinary_paragraph_after_table_is_not_a_caption(self):
        """[RQ-NM-04 · F16] 표 직후 본문이 캡션으로 잡히면 안 된다.

        픽스처의 표 1 아래 '위 표에 정의되지 않은 약어는...' 이 이 경우다.
        """
        before = _doc(self._data(),
                      _para(_run("위 표에 정의되지 않은 약어는 산업 표준을 따른다.")))
        self.assertEqual(normalize.normalize_table_captions(before), before)

    def test_caption_needs_a_number(self):
        """[RQ-NM-04] `표` 로만 시작하는 문단은 캡션이 아니다."""
        before = _doc(self._data(), _para(_run("표의 단위는 밀리미터다.")))
        self.assertEqual(normalize.normalize_table_captions(before), before)

    def test_works_after_blank_removal(self):
        """[RQ-NM-02 · RQ-NM-04] 스페이서가 남아 있으면 묶음이 끊긴다.

        픽스처는 표 5 와 표 6 사이에 빈 문단이 있다. 패스 2 가 먼저 돌아야
        두 표가 이웃으로 보인다.
        """
        doc = _doc(self._data("저온"), _para(_run("")), self._data("고온"),
                   _para(_run("표 4 및 표 5. 특성")))
        after = normalize.normalize_table_captions(
            normalize.remove_blank_paragraphs(doc))
        self.assertEqual(self._labels(after),
                         ["표 4 및 표 5. 특성", "TABLE", "TABLE"])

    def test_is_idempotent(self):
        """[RQ-NM-10] 옮긴 뒤 다시 돌려도 그대로여야 한다."""
        doc = _doc(self._data(), _para(_run("표 2. 사양")))
        once = normalize.normalize_table_captions(doc)
        self.assertEqual(normalize.normalize_table_captions(once), once)


class TableCaptionFormatTest(unittest.TestCase):
    """패스 5 — 표 캡션 서식 (F14).

    실측: 픽스처의 캡션 8개가 **전부 원문에서 기울임**이다. golden 은 표 캡션을
    `**굵게**`, 그림 캡션을 `*기울임*` 으로 적으므로 표 캡션만 뒤집는다.
    """

    def _marks(self, para):
        return [(r.bold, r.italic) for r in para.inlines
                if isinstance(r, model.Run)]

    def test_italic_caption_becomes_bold(self):
        """[RQ-NM-05 · F14] 기울임을 끄고 굵게를 켠다."""
        after = normalize.format_table_captions(_doc(
            _para(_run("표 1. 약어", italic=True), caption="table")))
        self.assertEqual(self._marks(after.blocks[0]), [(True, False)])

    def test_plain_caption_becomes_bold(self):
        """[RQ-NM-05] 원문에 서식이 없어도 굵게가 된다."""
        after = normalize.format_table_captions(_doc(
            _para(_run("표 1. 약어"), caption="table")))
        self.assertEqual(self._marks(after.blocks[0]), [(True, False)])

    def test_all_runs_in_the_caption_are_formatted(self):
        """[RQ-NM-05] 워드가 캡션을 여러 런으로 쪼갰을 수도 있다."""
        after = normalize.format_table_captions(_doc(
            _para(_run("표 1. "), _run("약어", italic=True), caption="table")))
        self.assertEqual(self._marks(after.blocks[0]), [(True, False)] * 2)

    def test_figure_caption_keeps_italic(self):
        """[RQ-NM-05 · F19] 그림 캡션은 `*기울임*` 으로 남는다."""
        before = _doc(_para(_run("그림 1. 블록도", italic=True),
                            caption="figure"))
        self.assertEqual(normalize.format_table_captions(before), before)

    def test_unmarked_paragraph_is_untouched(self):
        """[RQ-NM-05] 표시가 없으면 손대지 않는다. 패스 4 가 표시를 남긴다."""
        before = _doc(_para(_run("본문", italic=True)))
        self.assertEqual(normalize.format_table_captions(before), before)

    def test_body_italic_is_preserved(self):
        """[RQ-NM-05 · F05] 5장 본문의 `*Cortex-M7 ...*` 가 살아야 한다."""
        before = _doc(_para(_run("ARM Ltd., "),
                            _run("Cortex-M7 Technical Reference Manual",
                                 italic=True)))
        self.assertEqual(normalize.format_table_captions(before), before)

    def test_runs_after_pass_four(self):
        """[RQ-NM-04 · RQ-NM-05] 두 패스를 이어 돌리면 아래 캡션도 굵게가 된다."""
        doc = _doc(_table([[_cell(_para(_run("값")))]]),
                   _para(_run("표 2. 사양", italic=True)))
        after = normalize.format_table_captions(
            normalize.normalize_table_captions(doc))
        self.assertEqual(self._marks(after.blocks[0]), [(True, False)])

    def test_is_idempotent(self):
        """[RQ-NM-10]"""
        doc = _doc(_para(_run("표 1. 약어", italic=True), caption="table"))
        once = normalize.format_table_captions(doc)
        self.assertEqual(normalize.format_table_captions(once), once)


class FigureCaptionTest(unittest.TestCase):
    """패스 6 — 그림 캡션을 이미지 대체 텍스트로 복제 (F22)."""

    def _alts(self, doc):
        return [i.alt for b in doc.blocks if isinstance(b, model.Paragraph)
                for i in b.inlines if isinstance(i, model.Image)]

    def test_caption_below_image_fills_alt(self):
        """[RQ-NM-06 · F19 · F22] 캡션 텍스트를 alt 로 복제한다."""
        after = normalize.copy_figure_captions(_doc(
            _para(model.Image(rid="r1")),
            _para(_run("그림 1. SAT-EDGE-100 신호 처리 경로 블록도"))))
        self.assertEqual(self._alts(after),
                         ["그림 1. SAT-EDGE-100 신호 처리 경로 블록도"])

    def test_caption_paragraph_stays(self):
        """[RQ-NM-06 · F19] 캡션은 이미지 아래 문단으로 남는다. 복제이지 이동이 아니다."""
        after = normalize.copy_figure_captions(_doc(
            _para(model.Image(rid="r1")), _para(_run("그림 1. 블록도"))))
        self.assertEqual(len(after.blocks), 2)
        self.assertEqual(after.blocks[1].text, "그림 1. 블록도")
        self.assertEqual(after.blocks[1].caption, "figure")

    def test_image_without_caption_keeps_empty_alt(self):
        """[RQ-NM-06] 캡션이 없으면 비워 둔다. 지어내지 않는다."""
        after = normalize.copy_figure_captions(_doc(
            _para(model.Image(rid="r1")), _para(_run("본문입니다."))))
        self.assertEqual(self._alts(after), [""])

    def test_table_caption_is_not_used(self):
        """[RQ-NM-06] `표 N` 은 패스 4 소관이다."""
        after = normalize.copy_figure_captions(_doc(
            _para(model.Image(rid="r1")), _para(_run("표 1. 약어"))))
        self.assertEqual(self._alts(after), [""])

    def test_caption_needs_a_number(self):
        """[RQ-NM-06] `그림` 으로만 시작하는 본문은 캡션이 아니다."""
        after = normalize.copy_figure_captions(_doc(
            _para(model.Image(rid="r1")),
            _para(_run("그림과 같이 네 블록으로 구성된다."))))
        self.assertEqual(self._alts(after), [""])

    def test_existing_alt_is_not_overwritten(self):
        """[RQ-NM-06] 이미 들어 있으면 덮지 않는다."""
        after = normalize.copy_figure_captions(_doc(
            _para(model.Image(rid="r1", alt="원래 설명")),
            _para(_run("그림 1. 블록도"))))
        self.assertEqual(self._alts(after), ["원래 설명"])

    def test_paragraph_with_two_images_is_left_alone(self):
        """[RQ-NM-06] 어느 이미지의 캡션인지 명세에 없다. 보고 대상이다."""
        after = normalize.copy_figure_captions(_doc(
            _para(model.Image(rid="r1"), model.Image(rid="r2")),
            _para(_run("그림 1. 블록도"))))
        self.assertEqual(self._alts(after), ["", ""])

    def test_caption_not_immediately_after_is_ignored(self):
        """[RQ-NM-06] 사이에 본문이 끼면 짝이 아니다."""
        after = normalize.copy_figure_captions(_doc(
            _para(model.Image(rid="r1")), _para(_run("본문")),
            _para(_run("그림 1. 블록도"))))
        self.assertEqual(self._alts(after), [""])

    def test_works_after_layout_flattening(self):
        """[RQ-NM-03 · RQ-NM-06 · F21] 평탄화된 그림 3·4 도 같은 규칙을 받는다."""
        layout = _table([
            [_cell(_para(model.Image(rid="r3"))),
             _cell(_para(model.Image(rid="r4")))],
            [_cell(_para(_run("그림 3. 무작위 배치"))),
             _cell(_para(_run("그림 4. 원형 배치")))],
        ], borderless=True, layout="grid")
        after = normalize.copy_figure_captions(
            normalize.flatten_layout_tables(_doc(layout)))
        self.assertEqual(self._alts(after),
                         ["그림 3. 무작위 배치", "그림 4. 원형 배치"])

    def test_is_idempotent(self):
        """[RQ-NM-10]"""
        doc = _doc(_para(model.Image(rid="r1")), _para(_run("그림 1. 블록도")))
        once = normalize.copy_figure_captions(doc)
        self.assertEqual(normalize.copy_figure_captions(once), once)


class DecorativeImageTest(unittest.TestCase):
    """패스 7 — 장식 이미지 제거 (F23)."""

    def _icon(self, px=20):
        return model.Image(rid="r7", width=model.Length.from_px(px),
                           height=model.Length.from_px(px))

    def _big(self):
        return model.Image(rid="r1", width=model.Length.from_px(560),
                           height=model.Length.from_px(217))

    def test_small_icon_is_removed(self):
        """[RQ-NM-07 · F23] 20px 아이콘. 가로·세로 모두 40px 미만."""
        after = normalize.remove_decorative_images(_doc(
            _para(self._icon(), _run("  공급 전압이 3.13 V"))))
        self.assertEqual(after.blocks[0].inlines,
                         (_run("  공급 전압이 3.13 V"),))

    def test_paragraph_text_is_kept(self):
        """[RQ-NM-07 · F23] 본문 텍스트는 남긴다. 공백 정리는 패스 9 소관이다."""
        after = normalize.remove_decorative_images(_doc(
            _para(self._icon(), _run("  경고문"))))
        self.assertEqual(after.blocks[0].text, "  경고문")

    def test_body_image_is_kept(self):
        """[RQ-NM-07 · F19] 본문 그림을 지우면 6장이 사라진다."""
        before = _doc(_para(self._big()))
        self.assertEqual(normalize.remove_decorative_images(before), before)

    def test_threshold_is_forty_pixels(self):
        """[RQ-NM-07] 경계값. 40px 은 남고 39px 은 지운다."""
        kept = normalize.remove_decorative_images(_doc(_para(self._icon(40))))
        self.assertEqual(len(kept.blocks[0].inlines), 1)
        gone = normalize.remove_decorative_images(_doc(_para(self._icon(39))))
        self.assertEqual(gone.blocks[0].inlines, ())

    def test_tall_narrow_image_is_kept(self):
        """[RQ-NM-07] **한 변만** 작은 것은 장식이 아니다. 구분선 등이 그렇다."""
        rule = model.Image(rid="r9", width=model.Length.from_px(400),
                           height=model.Length.from_px(4))
        before = _doc(_para(rule))
        self.assertEqual(normalize.remove_decorative_images(before), before)

    def test_table_cells_are_processed(self):
        """[RQ-NM-07] 셀 안의 장식도 지운다."""
        after = normalize.remove_decorative_images(_doc(_table(
            [[_cell(_para(self._icon(), _run("값")))]])))
        cell = after.blocks[0].rows[0][0]
        self.assertEqual(cell.blocks[0].text, "값")
        self.assertEqual(len(cell.blocks[0].inlines), 1)

    def test_is_idempotent(self):
        """[RQ-NM-10]"""
        doc = _doc(_para(self._icon(), _run("경고문")))
        once = normalize.remove_decorative_images(doc)
        self.assertEqual(normalize.remove_decorative_images(once), once)


class QuotePromotionTest(unittest.TestCase):
    """패스 8 — 들여쓴 문단을 인용으로 승격 (F26)."""

    def _indented(self, twip=504, **kwargs):
        return _para(_run("모듈은 전원 인가 후 최소 200 ms"),
                     indent=model.Length.from_twip(twip), **kwargs)

    def test_indented_paragraph_is_promoted(self):
        """[RQ-NM-08 · F26] 픽스처 4.1절의 인용 문단. 504 twip."""
        after = normalize.promote_quotes(_doc(self._indented()))
        self.assertTrue(after.blocks[0].quote)

    def test_paragraph_without_indent_is_untouched(self):
        """[RQ-NM-08] 본문 대부분이 들여쓰기가 없다."""
        before = _doc(_para(_run("본문")))
        self.assertEqual(normalize.promote_quotes(before), before)

    def test_list_item_is_not_promoted(self):
        """[RQ-NM-08 · F07] 목록 항목은 들여쓰기가 번호 정의에서 온다."""
        before = _doc(self._indented(list_id=2))
        self.assertEqual(normalize.promote_quotes(before), before)

    def test_heading_is_not_promoted(self):
        """[RQ-NM-08 · RQ-NM-00] 들여쓴 헤딩이 인용이 되면 구조가 깨진다.

        패스 0 이 먼저 돌아 `level` 이 채워져 있으므로 조건을 걸 수 있다.
        """
        before = _doc(self._indented(level=2))
        self.assertEqual(normalize.promote_quotes(before), before)

    def test_negative_indent_is_not_promoted(self):
        """[RQ-NM-08] 내어쓰기는 인용이 아니다."""
        before = _doc(self._indented(twip=-200))
        self.assertEqual(normalize.promote_quotes(before), before)

    def test_is_idempotent(self):
        """[RQ-NM-10]"""
        once = normalize.promote_quotes(_doc(self._indented()))
        self.assertEqual(normalize.promote_quotes(once), once)


class CharacterNormalizationTest(unittest.TestCase):
    """패스 9 — 문자 정규화 (F32, F33) 와 공백 정리 (D-08)."""

    def _text(self, *inlines, **kwargs):
        after = normalize.normalize_characters(_doc(_para(*inlines, **kwargs)))
        return after.blocks[0].text

    def test_minus_sign_becomes_hyphen(self):
        """[RQ-NM-09 · F33] `U+2212` -> ASCII `-`. 5장에 1건."""
        self.assertEqual(
            self._text(_run("온도 계수는 \u22120.03 %/\u00b0C")),
            "온도 계수는 -0.03 %/\u00b0C")

    def test_smart_double_quotes_become_ascii(self):
        """[RQ-NM-09 · F32 · D-02] golden 이 ASCII 따옴표를 쓴다."""
        self.assertEqual(self._text(_run("\u201c모듈은 전원 인가 후\u201d")),
                         '"모듈은 전원 인가 후"')

    def test_smart_single_quotes_become_ascii(self):
        """[RQ-NM-09] 홑따옴표도 같은 정책이다.

        픽스처에는 0건이라 golden 으로 검증되지 않는다. 보고 대상.
        """
        self.assertEqual(self._text(_run("\u2018값\u2019")), "'값'")

    def test_preserved_characters(self):
        """[RQ-NM-09 · F18 · F34 · F35] 규약이 원문 유지로 정한 문자들."""
        source = "SPI \u00d72, 25 \u00b0C, 0.8 \u03bcA, \u2014 \u2192 1,000"
        self.assertEqual(self._text(_run(source)), source)

    def test_collapses_repeated_spaces(self):
        """[RQ-NM-09 · D-08] 실측 8건. golden 은 전부 1칸이다."""
        self.assertEqual(
            self._text(_run("DOC-SE100-SPEC-012   |   개정:")),
            "DOC-SE100-SPEC-012 | 개정:")

    def test_space_between_runs_survives(self):
        """[RQ-NM-09] **런마다 `strip()` 하면 단어가 붙는다.**

        `"본 문서는 "` + `"SAT-EDGE-100"` 에서 경계 공백이 사라지면
        `본 문서는SAT-EDGE-100` 이 된다. 실측상 연속 공백 8건은 전부 런 내부이고
        경계에 걸친 것은 0건이므로, 축약은 런 내부에만 적용한다.
        """
        self.assertEqual(
            self._text(_run("본 문서는 "), _run("SAT-EDGE-100", bold=True),
                       _run("의 규격")),
            "본 문서는 SAT-EDGE-100의 규격")

    def test_leading_whitespace_is_trimmed(self):
        """[RQ-NM-09 · F23] 장식 아이콘을 뗀 뒤 드러나는 선행 공백."""
        self.assertEqual(self._text(_run("  공급 전압이 3.13 V")),
                         "공급 전압이 3.13 V")

    def test_trailing_whitespace_is_trimmed(self):
        """[RQ-NM-09] 뒤쪽 공백은 마크다운에서 강제 줄바꿈이 된다."""
        self.assertEqual(self._text(_run("본문입니다.  ")), "본문입니다.")

    def test_trim_continues_past_an_empty_leading_run(self):
        """[RQ-NM-09] 워드가 런을 쪼개 앞 런이 공백뿐일 수 있다."""
        self.assertEqual(self._text(_run("  "), _run("  본문")), "본문")

    def test_trim_does_not_touch_middle_runs(self):
        """[RQ-NM-09] 양끝만 떼어낸다. 가운데 런은 경계 공백을 지킨다."""
        self.assertEqual(
            self._text(_run(" 앞 "), _run("가운데"), _run(" 뒤 ")),
            "앞 가운데 뒤")

    def test_tab_becomes_a_space(self):
        """[RQ-NM-09] `w:tab` 이 탭으로 들어온다. 축약 대상이다."""
        self.assertEqual(self._text(_run("항목\t값")), "항목 값")

    def test_nfc_normalization(self):
        """[RQ-NM-09] 조합형 한글을 완성형으로. 픽스처는 이미 NFC(방어)."""
        decomposed = "\u1100\u1161"          # ㄱ + ㅏ
        self.assertEqual(self._text(_run(decomposed)), "가")

    def test_images_are_untouched(self):
        """[RQ-NM-09] 이미지는 텍스트가 없다. 인라인 순서가 유지돼야 한다."""
        after = normalize.normalize_characters(_doc(
            _para(model.Image(rid="r1", alt="그림 1"), _run(" 설명"))))
        self.assertIsInstance(after.blocks[0].inlines[0], model.Image)
        self.assertEqual(after.blocks[0].inlines[0].alt, "그림 1")

    def test_table_cells_are_processed(self):
        """[RQ-NM-09 · F18] 셀 안의 문자도 정규화한다."""
        after = normalize.normalize_characters(_doc(_table(
            [[_cell(_para(_run("\u22124  0")))]])))
        self.assertEqual(after.blocks[0].rows[0][0].blocks[0].text, "-4 0")

    def test_is_idempotent(self):
        """[RQ-NM-10]"""
        doc = _doc(_para(_run("  \u22120.03   %  ")))
        once = normalize.normalize_characters(doc)
        self.assertEqual(normalize.normalize_characters(once), once)


class PipelineOrderTest(unittest.TestCase):
    """패스 순서 의존성. 무작용 입력이나 멤버십 확인으로는 검증되지 않는다."""

    def _labels(self, doc):
        return ["TABLE" if isinstance(b, model.Table) else b.text
                for b in doc.blocks]

    def _spacer_between_tables(self):
        # 셀이 둘이어야 한다 — 단일 셀 표는 패스 14 가 포장을 벗긴다.
        data = _table([[_cell(_para(_run("항목"))), _cell(_para(_run("값")))]])
        return _doc(data, _para(_run("")), data,
                    _para(_run("표 4 및 표 5. 저온 및 고온 특성")))

    def test_unwrap_must_precede_merge_expansion(self):
        """[RQ-NM-15 · RQ-NM-13] 패스 14 가 패스 12 보다 먼저 와야 한다.

        `gridSpan` 으로 전폭을 차지하는 셀 하나짜리 주의 박스는, 병합을 펼친
        뒤에는 1행 3열로 보여 퇴화 판정을 받지 못한다. 그러면 패스 12 가 복제한
        자리마다 같은 문장이 들어가 한 행에 세 번 반복된다 — 표를 남기는 것보다
        나쁘다.

        순서를 실제로 뒤집어 결과가 달라지는지 본다. 앞쪽 단정은 패스가
        `PASSES` 에 **배선되어 있다는 사실**도 함께 증명한다 — 빼면 여기서 걸린다.
        """
        doc = _doc(_table([[model.Cell(
            blocks=(_para(_run("주의: 잔압을 배기한다.")),), colspan=3)]]))
        self.assertEqual(self._labels(normalize.apply(doc)),
                         ["주의: 잔압을 배기한다."])

        reordered = [p for p in normalize.PASSES
                     if p is not normalize.unwrap_degenerate_tables]
        position = reordered.index(normalize.expand_merged_cells)
        reordered.insert(position + 1, normalize.unwrap_degenerate_tables)
        self.assertEqual(self._labels(normalize.apply(doc, passes=reordered)),
                         ["TABLE"], "순서를 뒤집었는데 포장이 벗겨졌다")

    def test_blank_removal_must_precede_caption_move(self):
        """[RQ-NM-02 · RQ-NM-04] 패스 2 가 패스 4 보다 먼저 와야 한다.

        스페이서가 남아 있으면 표 5·표 6 이 연속 묶음으로 보이지 않아 공유 캡션이
        두 표 사이에 끼인다. 순서를 실제로 뒤집어 결과가 달라지는지 본다 —
        그러지 않으면 `PASSES` 를 어떻게 섞어도 테스트가 통과한다.
        """
        doc = self._spacer_between_tables()
        correct = self._labels(normalize.apply(doc))
        self.assertEqual(correct, ["표 4 및 표 5. 저온 및 고온 특성",
                                   "TABLE", "TABLE"])

        reordered = [p for p in normalize.PASSES
                     if p is not normalize.remove_blank_paragraphs]
        position = reordered.index(normalize.normalize_table_captions)
        reordered.insert(position + 1, normalize.remove_blank_paragraphs)
        self.assertNotEqual(self._labels(normalize.apply(doc, passes=reordered)),
                            correct,
                            "순서를 뒤집었는데 결과가 같다 — 순서 의존성이 없다")

    def test_adjacency_cleanup_must_precede_caption_move(self):
        """[RQ-NM-10a · F14 · F15] 패스 4 가 인접성을 바꾸는 패스들 뒤에 와야 한다.

        표와 캡션 사이에 장식 아이콘 문단이 끼면, 그 문단은 패스 7 이 이미지를
        떼고 패스 9 가 공백을 뗀 **뒤**에야 사라진다. 패스 4 가 그보다 앞에 있으면
        표와 캡션을 이웃으로 보지 못해 F15(캡션 위로)와 F14(굵게)를 함께 놓치고,
        2회 적용에서야 옮겨져 멱등성도 깨진다.
        """
        doc = _doc(
            _table([[_cell(_para(_run("항목"))), _cell(_para(_run("값")))]]),
            _para(_run("  "), model.Image(rid="rId9", width=model.Length.from_px(20),
                                          height=model.Length.from_px(20))),
            _para(_run("표 2. 하드웨어 사양", italic=True)))
        after = normalize.apply(doc)
        self.assertEqual(
            ["TABLE" if isinstance(b, model.Table) else b.text
             for b in after.blocks],
            ["표 2. 하드웨어 사양", "TABLE"])
        caption = after.blocks[0]
        self.assertEqual([(r.bold, r.italic) for r in caption.inlines],
                         [(True, False)])

        reordered = [p for p in normalize.PASSES
                     if p is not normalize.normalize_table_captions]
        position = reordered.index(normalize.flatten_layout_tables)
        reordered.insert(position + 1, normalize.normalize_table_captions)
        early = normalize.apply(doc, passes=reordered)
        self.assertEqual(
            ["TABLE" if isinstance(b, model.Table) else b.text
             for b in early.blocks],
            ["TABLE", "표 2. 하드웨어 사양"],
            "순서를 되돌렸는데 캡션이 위로 올라갔다 — 순서 의존성이 없다")

    def test_pipeline_is_idempotent_with_caption_and_icon(self):
        """[RQ-NM-10 · RQ-NM-10a] 위 입력으로 파이프라인 멱등성을 확인한다."""
        doc = _doc(
            _table([[_cell(_para(_run("항목"))), _cell(_para(_run("값")))]]),
            _para(_run("  "), model.Image(rid="rId9", width=model.Length.from_px(20),
                                          height=model.Length.from_px(20))),
            _para(_run("표 2. 하드웨어 사양", italic=True)))
        once = normalize.apply(doc)
        self.assertEqual(normalize.apply(once), once)

    def test_heading_detection_must_precede_quote_promotion(self):
        """[RQ-NM-00 · RQ-NM-08] 패스 0 이 먼저 와야 들여쓴 헤딩을 지킨다.

        패스 8 이 헤딩을 제외하려면 `level` 이 채워져 있어야 한다.
        """
        indented_heading = _para(_run("1. 개요"), style_name="Heading 1",
                                 indent=model.Length.from_twip(504))
        doc = _doc(indented_heading)
        self.assertFalse(normalize.apply(doc).blocks[0].quote)

        reordered = [p for p in normalize.PASSES
                     if p is not normalize.detect_headings]
        reordered.append(normalize.detect_headings)
        self.assertTrue(normalize.apply(doc, passes=reordered).blocks[0].quote,
                        "순서를 뒤집었는데 헤딩이 인용을 피했다")

    def test_flattening_must_precede_figure_captions(self):
        """[RQ-NM-03 · RQ-NM-06 · F21] 패스 3 이 패스 6 보다 먼저 와야 한다.

        패스 6 은 최상위 블록 흐름만 본다. 평탄화 전이면 그림 3·4 가 셀 안에
        있어 캡션과 짝지어지지 않고 `alt` 가 빈 채로 남는다.
        """
        layout = _table([
            [_cell(_para(model.Image(rid="r3", width=model.Length.from_px(265),
                                     height=model.Length.from_px(204))))],
            [_cell(_para(_run("그림 3. 무작위 배치")))],
        ], borderless=True)
        doc = _doc(layout)
        alts = [i.alt for b in normalize.apply(doc).blocks
                if isinstance(b, model.Paragraph)
                for i in b.inlines if isinstance(i, model.Image)]
        self.assertEqual(alts, ["그림 3. 무작위 배치"])

        reordered = [p for p in normalize.PASSES
                     if p is not normalize.flatten_layout_tables]
        reordered.append(normalize.flatten_layout_tables)
        late = [i.alt for b in normalize.apply(doc, passes=reordered).blocks
                if isinstance(b, model.Paragraph)
                for i in b.inlines if isinstance(i, model.Image)]
        self.assertEqual(late, [""], "순서를 뒤집었는데 alt 가 채워졌다")

    def test_character_pass_must_precede_emphasis_drop(self):
        """[RQ-NM-09 · RQ-NM-11] 패스 9 가 패스 10 보다 먼저 와야 한다.

        균일 판정이 빈 런을 세지 않으므로, 공백뿐인 런이 아직 남아 있으면 그
        런의 서식이 판정을 흔들어 헤딩의 굵게가 남는다. 순서를 실제로 뒤집어
        결과가 달라지는지 본다 — 선언 목록 대조만으로는 검증되지 않는다.
        """
        doc = _doc(_para(_run("제목", bold=True), _run("  "),
                         style_name="Heading 1"))
        self.assertEqual(
            [r.bold for r in normalize.apply(doc).blocks[0].inlines],
            [False, False])

        reordered = [p for p in normalize.PASSES
                     if p is not normalize.drop_structural_emphasis]
        position = reordered.index(normalize.normalize_characters)
        reordered.insert(position, normalize.drop_structural_emphasis)
        self.assertTrue(
            normalize.apply(doc, passes=reordered).blocks[0].inlines[0].bold,
            "순서를 뒤집었는데 굵게가 사라졌다 — 순서 의존성이 없다")

    def test_caption_marking_must_precede_caption_formatting(self):
        """[RQ-NM-04 · RQ-NM-05 · F14] 패스 4 가 패스 5 보다 먼저 와야 한다.

        패스 5 는 패스 4 가 남긴 `caption` 표시를 읽는다. 순서가 뒤집히면 읽을
        표시가 없어 굵게가 적용되지 않는다.
        """
        doc = _doc(_table([[_cell(_para(_run("항목"))),
                            _cell(_para(_run("값")))]]),
                   _para(_run("표 2. 하드웨어 사양", italic=True)))
        marks = [(r.bold, r.italic) for r in normalize.apply(doc).blocks[0].inlines
                 if isinstance(r, model.Run)]
        self.assertEqual(marks, [(True, False)])

        reordered = [p for p in normalize.PASSES
                     if p is not normalize.format_table_captions]
        position = reordered.index(normalize.normalize_table_captions)
        reordered.insert(position, normalize.format_table_captions)
        late = normalize.apply(doc, passes=reordered)
        caption = next(b for b in late.blocks if isinstance(b, model.Paragraph))
        self.assertEqual([(r.bold, r.italic) for r in caption.inlines
                          if isinstance(r, model.Run)], [(False, True)],
                         "순서를 뒤집었는데 굵게가 적용됐다")



class StructuralEmphasisTest(unittest.TestCase):
    """패스 10 — 구조가 이미 표시하는 강조를 지운다.

    원래 작성기에 있던 정책이다. 거울상 정책인 표 캡션 서식(패스 5)은 패스에
    있었으므로 같은 종류의 판단이 두 계층에 나뉘어 있었다. 작성기는 들어온 것을
    그대로 쓴다 (AGENTS.md 4).

    최상위 블록만 본다. `#`·`>`·표 구분행이라는 구조 표시가 생기는 자리가
    최상위뿐이기 때문이다 — 셀 안의 문단은 한 줄로 합쳐지므로 그 자리에 구조
    표시가 없다. 셀에서 강조를 떼면 아무것도 대신 표시해 주지 않는다.
    """

    def test_uniform_bold_heading_is_cleared(self):
        """[RQ-NM-11 · F03] `# **제목**` 은 같은 것을 두 번 쓴 것이다.

        워드의 헤딩 스타일은 보통 굵게를 포함한다. 픽스처의 헤딩 15개가 전부
        그랬다.
        """
        after = normalize.drop_structural_emphasis(
            _doc(_para(_run("제목", bold=True), level=1)))
        self.assertEqual([(r.bold, r.italic) for r in after.blocks[0].inlines],
                         [(False, False)])

    def test_uniform_italic_heading_is_cleared(self):
        """[RQ-NM-11] 굵게뿐 아니라 기울임도 같다."""
        after = normalize.drop_structural_emphasis(
            _doc(_para(_run("제목", italic=True), level=1)))
        self.assertFalse(after.blocks[0].inlines[0].italic)

    def test_uniform_italic_quote_is_cleared(self):
        """[RQ-NM-11 · F26] `>` 가 이미 인용을 표시한다.

        픽스처 4.1절의 인용 문단이 원문 기울임이고 golden 은 기울임 없이 적는다.
        """
        after = normalize.drop_structural_emphasis(
            _doc(_para(_run("인용문입니다.", italic=True), quote=True)))
        self.assertFalse(after.blocks[0].inlines[0].italic)

    def test_uniform_header_row_is_cleared(self):
        """[RQ-NM-11 · F13] 파이프 표는 구분행으로 헤더를 표시한다."""
        after = normalize.drop_structural_emphasis(_doc(_table([
            [_cell(_para(_run("약어", bold=True))),
             _cell(_para(_run("정의", bold=True)))],
            [_cell(_para(_run("SoC"))), _cell(_para(_run("칩")))]])))
        self.assertEqual(
            [c.blocks[0].inlines[0].bold for c in after.blocks[0].rows[0]],
            [False, False])

    def test_partial_heading_emphasis_is_kept(self):
        """[RQ-NM-11] 헤딩 일부만 강조된 것은 저자의 의도다."""
        after = normalize.drop_structural_emphasis(
            _doc(_para(_run("1. 개요 "), _run("중요", bold=True), level=2)))
        self.assertEqual([r.bold for r in after.blocks[0].inlines],
                         [False, True])

    def test_partial_header_emphasis_is_kept(self):
        """[RQ-NM-11] 헤더 행에서 일부만 강조된 경우도 남긴다."""
        after = normalize.drop_structural_emphasis(_doc(_table([
            [_cell(_para(_run("약어", bold=True))), _cell(_para(_run("정의")))],
            [_cell(_para(_run("SoC"))), _cell(_para(_run("칩")))]])))
        self.assertTrue(after.blocks[0].rows[0][0].blocks[0].inlines[0].bold)

    def test_body_paragraph_is_untouched(self):
        """[RQ-NM-11 · F04] 본문은 구조가 강조를 표시하지 않는다.

        픽스처 4.1절 경고문이 문단 전체가 굵은 형태이고 golden 도 그렇게 적는다.
        """
        doc = _doc(_para(_run("공급 전압이 3.13 V 미만으로 하강한 경우",
                              bold=True)))
        self.assertEqual(normalize.drop_structural_emphasis(doc), doc)

    def test_data_row_is_untouched(self):
        """[RQ-NM-11 · F18] 데이터 행의 강조는 내용이다."""
        doc = _doc(_table([
            [_cell(_para(_run("항목"))), _cell(_para(_run("값")))],
            [_cell(_para(_run("중요", bold=True))),
             _cell(_para(_run("3.3 V")))]]))
        self.assertEqual(normalize.drop_structural_emphasis(doc), doc)

    def test_table_caption_is_untouched(self):
        """[RQ-NM-05 · RQ-NM-11 · F14] 패스 5 가 켠 굵게를 되돌리면 안 된다.

        들여쓴 캡션은 패스 8 이 인용으로 승격한다. `quote` 만 보면 패스 5 가 켠
        굵게를 패스 10 이 지워 F14 가 깨진다. 승격 전 캡션(`quote=False`)은 어느
        분기로도 안 걸리므로 그것만 보는 테스트는 공허하다.
        """
        doc = _doc(_para(_run("표 2. 하드웨어 사양", bold=True),
                         caption=normalize.CAPTION_TABLE, quote=True))
        self.assertEqual(normalize.drop_structural_emphasis(doc), doc)

    def test_figure_caption_is_untouched(self):
        """[RQ-NM-05 · RQ-NM-11] 그림 캡션의 기울임은 규약이 요구하는 서식이다."""
        doc = _doc(_para(_run("그림 1. 블록도", italic=True),
                         caption=normalize.CAPTION_FIGURE, quote=True))
        self.assertEqual(normalize.drop_structural_emphasis(doc), doc)

    def test_partial_quote_emphasis_is_kept(self):
        """[RQ-NM-11] 인용 안에서 일부만 강조된 것도 저자 의도다.

        헤딩·헤더 행에는 같은 음성 조건이 있는데 인용에만 없었다.
        """
        after = normalize.drop_structural_emphasis(
            _doc(_para(_run("인용문 "), _run("중요", bold=True), quote=True)))
        self.assertEqual([r.bold for r in after.blocks[0].inlines],
                         [False, True])

    def test_cell_paragraphs_outside_the_header_row_are_untouched(self):
        """[RQ-NM-11] 셀 안 문단은 구조 표시를 받지 못하므로 손대지 않는다.

        평탄화되지 않은 표의 셀에서 굵게를 떼면 대신 표시해 주는 것이 없다.
        """
        doc = _doc(_table([
            [_cell(_para(_run("항목")))],
            [_cell(_para(_run("소제목", bold=True), level=2))]]))
        self.assertEqual(normalize.drop_structural_emphasis(doc), doc)

    def test_data_rows_survive_header_clearing(self):
        """[RQ-NM-11] 헤더를 손볼 때 둘째 행 이후가 밀려나지 않는다.

        변이 검사에서 헤더 행을 전 행에 복제해도 전 테스트가 통과했다 — 데이터
        행의 **내용**을 보는 테스트가 없었다.
        """
        after = normalize.drop_structural_emphasis(_doc(_table([
            [_cell(_para(_run("약어", bold=True))),
             _cell(_para(_run("정의", bold=True)))],
            [_cell(_para(_run("SoC"))), _cell(_para(_run("칩")))]])))
        rows = [[c.blocks[0].text for c in row] for row in after.blocks[0].rows]
        self.assertEqual(rows, [["약어", "정의"], ["SoC", "칩"]])

    def test_empty_run_does_not_block_uniformity(self):
        """[RQ-NM-11] 빈 런의 서식은 균일 판정에 끼어들지 않는다.

        워드는 같은 서식인데도 런을 쪼개고 빈 런을 남긴다. 패스 9 도 공백뿐인
        런을 비운다. 빈 런을 세면 그 하나 때문에 헤딩의 굵게가 남는다.
        """
        after = normalize.drop_structural_emphasis(
            _doc(_para(_run("제목", bold=True), _run(""), level=1)))
        self.assertEqual([r.bold for r in after.blocks[0].inlines],
                         [False, False])

    def test_only_the_uniform_mark_is_cleared(self):
        """[RQ-NM-11] 균일한 쪽만 끈다. 다른 쪽 값은 그대로 둔다.

        기울임이 균일하고 굵게는 일부뿐인 헤딩에서 굵게까지 끄면 저자가 강조한
        부분이 사라진다.
        """
        after = normalize.drop_structural_emphasis(_doc(_para(
            _run("1. ", bold=True, italic=True), _run("개요", italic=True),
            level=2)))
        self.assertEqual([(r.bold, r.italic) for r in after.blocks[0].inlines],
                         [(True, False), (False, False)])

    def test_empty_table_survives(self):
        """[RQ-NM-11] 행이 없는 표에서 터지지 않는다."""
        doc = _doc(_table([]))
        self.assertEqual(normalize.drop_structural_emphasis(doc), doc)

    def test_is_idempotent(self):
        """[RQ-NM-10]"""
        doc = _doc(_para(_run("제목", bold=True), level=1))
        once = normalize.drop_structural_emphasis(doc)
        self.assertEqual(normalize.drop_structural_emphasis(once), once)


class PipelineInvariantTest(unittest.TestCase):
    """파이프라인 전체에 걸린 요구사항. 패스 하나만 봐서는 드러나지 않는다."""

    def _icon_paragraph(self):
        """장식 아이콘 + 공백뿐인 문단. 어느 패스도 혼자서는 비우지 못한다."""
        return _para(_run("  "),
                     model.Image(rid="rId9",
                                 width=model.Length.from_px(20),
                                 height=model.Length.from_px(20)))

    def test_pipeline_is_idempotent(self):
        """[RQ-NM-10] 패스 7 과 패스 9 가 **함께** 문단을 비운다.

        패스 2 는 이미 지나갔으므로 한 번 적용한 결과에 내용 없는 문단이 남고,
        두 번째 적용이 그것을 치우면 결과가 달라진다 — 멱등이 아니다.
        """
        doc = _doc(self._icon_paragraph())
        once = normalize.apply(doc)
        self.assertEqual(normalize.apply(once), once)

    def test_emptied_paragraph_does_not_survive(self):
        """[RQ-NM-02 · RQ-NM-10] 위 상황에서 문단 자체가 남지 않아야 한다.

        작성기가 빈 블록을 건너뛰어 출력에는 보이지 않지만, IR 에 남으면 트리
        오라클의 노드 수와 청킹 단위가 어긋난다.
        """
        self.assertEqual(
            normalize.apply(_doc(self._icon_paragraph())).blocks, ())

    def test_figure_alt_is_normalized(self):
        """[RQ-NM-06 · RQ-NM-09 · F19] `alt` 도 문자 정규화를 받아야 한다.

        캡션 복제가 정규화보다 먼저 돌면 `alt` 에 `U+2212` 와 스마트 따옴표가
        영구히 남는다. 캡션 문단만 정규화되고 그 복사본은 안 되는 셈이다.
        """
        doc = _doc(
            _para(model.Image(rid="rId3", width=model.Length.from_px(265),
                              height=model.Length.from_px(204))),
            _para(_run("그림 1.  −5 °C “특성”")))
        after = normalize.apply(doc)
        image = after.blocks[0].inlines[0]
        self.assertEqual(image.alt, '그림 1. -5 °C "특성"')
        self.assertEqual(after.blocks[1].text, image.alt)


class TableCaptionRunTest(unittest.TestCase):
    """패스 4 — 표 하나에 캡션이 둘 이상 붙은 경우 (RQ-NM-10b).

    캡션 하나만 보고 이웃을 판정하면, 첫 캡션이 옮겨지면서 둘째 캡션이 표와
    **새로** 이웃이 된다. 그래서 적용할수록 결과가 달라진다. 연속한 캡션을 한
    구간으로 보면 한 번에 끝난다.
    """

    def _data_table(self):
        return _table([[_cell(_para(_run("항목"))), _cell(_para(_run("값")))]])

    def test_two_captions_below_move_together(self):
        """[RQ-NM-04 · RQ-NM-10b] 연속한 두 캡션이 함께 표 위로 올라간다."""
        after = normalize.normalize_table_captions(_doc(
            self._data_table(), _para(_run("표 2. 사양")),
            _para(_run("표 3. 특성"))))
        self.assertEqual(
            ["TABLE" if isinstance(b, model.Table) else b.text
             for b in after.blocks],
            ["표 2. 사양", "표 3. 특성", "TABLE"])

    def test_two_captions_below_are_both_marked(self):
        """[RQ-NM-04 · RQ-NM-05] 둘 다 표시해야 패스 5 가 둘 다 굵게 한다.

        옮긴 것만 표시하면 둘째 캡션이 평문으로 남는다.
        """
        after = normalize.normalize_table_captions(_doc(
            self._data_table(), _para(_run("표 2. 사양")),
            _para(_run("표 3. 특성"))))
        self.assertEqual(
            [b.caption for b in after.blocks
             if isinstance(b, model.Paragraph)],
            [normalize.CAPTION_TABLE, normalize.CAPTION_TABLE])

    def test_two_captions_above_are_both_marked(self):
        """[RQ-NM-04] 이미 위에 있는 연속 캡션도 둘 다 표시한다.

        캡션 하나만 보면 둘째 캡션의 다음만 표여서 첫 캡션이 표시를 못 받는다.
        """
        after = normalize.normalize_table_captions(_doc(
            _para(_run("표 2. 사양")), _para(_run("표 3. 특성")),
            self._data_table()))
        self.assertEqual(
            [b.caption for b in after.blocks
             if isinstance(b, model.Paragraph)],
            [normalize.CAPTION_TABLE, normalize.CAPTION_TABLE])

    def test_below_run_lands_after_the_above_run(self):
        """[RQ-NM-04] 위아래 양쪽에 캡션이 있으면 위쪽 뒤에 붙인다.

        표 묶음 맨 앞에 끼우면 아래쪽 캡션이 위쪽 캡션보다 앞서 버린다.
        """
        after = normalize.normalize_table_captions(_doc(
            _para(_run("표 2. 사양")), self._data_table(),
            _para(_run("표 3. 특성"))))
        self.assertEqual(
            ["TABLE" if isinstance(b, model.Table) else b.text
             for b in after.blocks],
            ["표 2. 사양", "표 3. 특성", "TABLE"])

    def test_caption_between_two_tables_still_does_not_move(self):
        """[RQ-NM-04] 양쪽이 표인 캡션은 이미 어떤 표의 위다. 옮기지 않는다."""
        after = normalize.normalize_table_captions(_doc(
            self._data_table(), _para(_run("표 2. 사양")), self._data_table()))
        self.assertEqual(
            ["TABLE" if isinstance(b, model.Table) else b.text
             for b in after.blocks],
            ["TABLE", "표 2. 사양", "TABLE"])

    def test_captions_not_touching_a_table_are_untouched(self):
        """[RQ-NM-04 · F16] 표와 떨어진 캡션 꼴 문단은 캡션이 아니다."""
        doc = _doc(_para(_run("표 2. 사양")), _para(_run("표 3. 특성")))
        self.assertEqual(normalize.normalize_table_captions(doc), doc)

    def test_run_broken_by_a_body_paragraph(self):
        """[RQ-NM-04] 본문이 끼면 연속이 끊긴다. 뒤쪽 캡션은 남는다."""
        after = normalize.normalize_table_captions(_doc(
            self._data_table(), _para(_run("표 2. 사양")),
            _para(_run("본문입니다.")), _para(_run("표 3. 특성"))))
        self.assertEqual(
            ["TABLE" if isinstance(b, model.Table) else b.text
             for b in after.blocks],
            ["표 2. 사양", "TABLE", "본문입니다.", "표 3. 특성"])

    def test_is_idempotent_with_two_captions(self):
        """[RQ-NM-10b] 캡션이 둘이어도 한 번으로 끝나야 한다."""
        doc = _doc(self._data_table(), _para(_run("표 2. 사양")),
                   _para(_run("표 3. 특성")))
        once = normalize.normalize_table_captions(doc)
        self.assertEqual(normalize.normalize_table_captions(once), once)


class HeadingLevelNormalizationTest(unittest.TestCase):
    """패스 11 — 문서의 최상위 헤딩을 `#` 로 끌어올린다 (RQ-NM-12).

    `Heading N -> N+1` 매핑은 `#` 자리를 `Title` 스타일에 비워 둔다. `Title` 이
    없는 문서(2호 픽스처)에서는 `#` 이 통째로 비어 구조 점수가 0 이 된다. 두
    정답지 **모두** 최상위를 `#` 로 요구하므로, 절대 수준이 아니라 문서 안에서의
    상대 깊이가 기준이어야 한다.

    간격은 보존한다 — `2, 4` 는 `1, 3` 이 된다. 빈 수준을 메우는 것은 저자가
    의도한 깊이 차이를 지우는 것이므로 하지 않는다.
    """

    def test_top_level_is_lifted_to_one(self):
        """[RQ-NM-12 · F03] 최상위가 2 면 전부 한 단계 당긴다."""
        after = normalize.normalize_heading_levels(_doc(
            _para(_run("제목"), level=2), _para(_run("1. 절"), level=3),
            _para(_run("1.1 항"), level=4)))
        self.assertEqual([b.level for b in after.blocks], [1, 2, 3])

    def test_already_at_one_is_untouched(self):
        """[RQ-NM-12] 1호처럼 `Title` 이 있으면 손대지 않는다."""
        doc = _doc(_para(_run("제목"), level=1), _para(_run("1. 절"), level=2))
        self.assertEqual(normalize.normalize_heading_levels(doc), doc)

    def test_gaps_are_preserved(self):
        """[RQ-NM-12] 빈 수준을 메우지 않는다. 깊이 차이는 저자의 의도다."""
        after = normalize.normalize_heading_levels(_doc(
            _para(_run("제목"), level=3), _para(_run("깊은 항"), level=5)))
        self.assertEqual([b.level for b in after.blocks], [1, 3])

    def test_document_without_headings_is_untouched(self):
        """[RQ-NM-12] 음성 조건 — 헤딩이 없으면 아무것도 하지 않는다."""
        doc = _doc(_para(_run("본문입니다.")))
        self.assertEqual(normalize.normalize_heading_levels(doc), doc)

    def test_body_paragraphs_keep_level_zero(self):
        """[RQ-NM-12] 본문(0)은 헤딩이 아니므로 당기지 않는다."""
        after = normalize.normalize_heading_levels(_doc(
            _para(_run("제목"), level=2), _para(_run("본문")),
            _para(_run("절"), level=3)))
        self.assertEqual([b.level for b in after.blocks], [1, 0, 2])

    def test_cell_headings_do_not_set_the_baseline(self):
        """[RQ-NM-12] 기준은 **최상위** 블록이다.

        셀 안의 문단은 한 줄로 합쳐져 `#` 을 받지 못하므로, 그것이 기준을 잡으면
        본문 헤딩이 엉뚱하게 밀린다.
        """
        after = normalize.normalize_heading_levels(_doc(
            _table([[_cell(_para(_run("셀 제목"), level=1))]]),
            _para(_run("제목"), level=2)))
        self.assertEqual(after.blocks[1].level, 1)

    def test_cell_headings_shift_by_the_same_offset(self):
        """[RQ-NM-12] 셀 안 헤딩도 같은 폭으로 당겨 IR 의 일관성을 지킨다.

        평탄화로 올라오면 본문 흐름에 섞이므로 수준 체계가 어긋나면 안 된다.
        """
        after = normalize.normalize_heading_levels(_doc(
            _para(_run("제목"), level=2),
            _table([[_cell(_para(_run("셀 소제목"), level=4))]])))
        self.assertEqual(
            after.blocks[1].rows[0][0].blocks[0].level, 3)

    def test_cell_heading_is_clamped_at_one(self):
        """[RQ-NM-12] 기준보다 얕은 셀 헤딩이 0 으로 내려가면 본문이 된다."""
        after = normalize.normalize_heading_levels(_doc(
            _para(_run("제목"), level=3),
            _table([[_cell(_para(_run("얕은 셀 헤딩"), level=2))]])))
        self.assertEqual(after.blocks[1].rows[0][0].blocks[0].level, 1)

    def test_is_idempotent(self):
        """[RQ-NM-10]"""
        doc = _doc(_para(_run("제목"), level=2), _para(_run("절"), level=3))
        once = normalize.normalize_heading_levels(doc)
        self.assertEqual(normalize.normalize_heading_levels(once), once)

    def test_runs_after_flattening(self):
        """[RQ-NM-03 · RQ-NM-12] 평탄화가 셀 헤딩을 최상위로 올린 뒤에 와야 한다.

        순서가 뒤집히면 올라온 헤딩이 기준 계산에 빠져 수준이 어긋난다.

        `apply` 안에서는 패스 0 이 `level` 을 증거로 다시 채우므로, 수준을 직접
        주지 않고 스타일 이름으로 준다.
        """
        layout = _table(
            [[_cell(_para(_run("올라올 제목"), style_name="Heading 1"))]],
            borderless=True)
        doc = _doc(layout, _para(_run("절"), style_name="Heading 2"))
        self.assertEqual(
            [b.level for b in normalize.apply(doc).blocks], [1, 2])


class MergedCellExpansionTest(unittest.TestCase):
    """패스 12 — 병합 셀을 격자로 펼친다 (RQ-NM-13).

    GFM 파이프 표에 병합 문법이 없다. 선택지는 **복제**, 빈 칸, HTML 표 셋이고
    복제를 쓴다 — 행 하나가 자립적인 레코드가 되어, 청크에 그 행만 들어가도 병합된
    키 값이 함께 간다. 빈 칸은 키를 잃고, HTML 표는 RQ-WR-04 위반이다.

    사람이 읽을 때 "값이 여러 개인 것처럼" 보이는 손해가 있으나, AGENTS.md §1 이
    사람 열람용 아카이브를 비대상으로 명시하므로 이 상충은 정리된다.

    펼친 뒤에는 `colspan=1`·`merged=False` 로 되돌린다. 작성기는 병합을 모르는
    평평한 격자만 보게 된다.
    """

    def _cells(self, table):
        return [[c.blocks[0].text if c.blocks else "" for c in row]
                for row in table.rows]

    def test_partial_span_is_duplicated(self):
        """[RQ-NM-13 · M1] **부분** 가로 병합 — 덮인 자리마다 같은 내용.

        형제 열에 다른 데이터가 있으므로 복제가 행을 자립적으로 만든다. 청크에
        그 행만 들어가도 병합된 키 값이 함께 간다.

        실측 근거: 정답지 세 개가 이 복제를 그대로 요구한다 (`L2_complex` 의
        `0.1~1.0 MPa` 3칸, `0.5 MPa, 상온 및 60 ℃` 2칸 등 낭비 81자가 일치).
        """
        after = normalize.expand_merged_cells(_doc(_table([
            [_cell(_para(_run("항목"))),
             model.Cell(blocks=(_para(_run("보어")),), colspan=2)],
            [_cell(_para(_run("가"))), _cell(_para(_run("나"))),
             _cell(_para(_run("다")))]])))
        self.assertEqual(self._cells(after.blocks[0]),
                         [["항목", "보어", "보어"], ["가", "나", "다"]])

    def test_full_width_span_is_not_duplicated(self):
        """[RQ-NM-13a] **전폭** 병합은 복제하지 않는다. 형제 열이 없다.

        RQ-NM-13 의 근거는 "다른 열에 다른 데이터가 있으니 복제가 행을 자립적으로
        만든다"이다. 전 열을 덮는 셀에는 그 형제가 없으므로 근거가 성립하지 않고,
        복제는 같은 내용을 N번 쓰는 것뿐이다.

        실측: `sample.docx` 의 Abstract 본문 1,500자가 두 열에 복제돼 **1,567자가
        낭비**됐다. 정답지 네 개의 낭비량은 복제 전후가 동일하므로 지표 하락이 없다.
        """
        after = normalize.expand_merged_cells(_doc(_table([
            [model.Cell(blocks=(_para(_run("전폭 제목")),), colspan=3)],
            [_cell(_para(_run("가"))), _cell(_para(_run("나"))),
             _cell(_para(_run("다")))]])))
        self.assertEqual(self._cells(after.blocks[0]),
                         [["전폭 제목", "", ""], ["가", "나", "다"]])

    def test_full_width_span_keeps_the_grid_rectangular(self):
        """[RQ-NM-13a] 빈 칸으로 채워 격자 폭을 지킨다.

        작성기와 뒤 패스가 직사각형 격자를 전제하므로, 복제를 멈추더라도 자리는
        남겨야 한다.
        """
        after = normalize.expand_merged_cells(_doc(_table([
            [model.Cell(blocks=(_para(_run("전폭")),), colspan=3)],
            [_cell(_para(_run("가"))), _cell(_para(_run("나"))),
             _cell(_para(_run("다")))]])))
        self.assertEqual([len(r) for r in after.blocks[0].rows], [3, 3])

    def test_single_column_table_is_not_affected(self):
        """[RQ-NM-13a 음성] 1열 표에서는 전폭이라는 말이 뜻이 없다.

        `colspan=1` 인 셀을 전폭으로 보고 비우면 내용이 사라진다.
        """
        after = normalize.expand_merged_cells(_doc(_table([
            [_cell(_para(_run("가")))], [_cell(_para(_run("나")))]])))
        self.assertEqual(self._cells(after.blocks[0]), [["가"], ["나"]])

    def test_vertical_merge_under_a_full_width_row_still_works(self):
        """[RQ-NM-13a · RQ-NM-13] 전폭 행 **아래**의 세로 병합은 영향받지 않는다.

        전폭 행이 빈 칸을 남기므로, 그 아래 `vMerge` 가 빈 칸을 끌어오면 값을
        잃는다. 전폭 행 자신은 세로 병합의 출처가 아니어야 한다.
        """
        after = normalize.expand_merged_cells(_doc(_table([
            [model.Cell(blocks=(_para(_run("제목")),), colspan=2)],
            [_cell(_para(_run("항목"))), _cell(_para(_run("값1")))],
            [model.Cell(merged=True), _cell(_para(_run("값2")))]])))
        self.assertEqual(self._cells(after.blocks[0]),
                         [["제목", ""], ["항목", "값1"], ["항목", "값2"]])

    def test_span_is_reset_after_expansion(self):
        """[RQ-NM-13] 펼친 뒤 `colspan` 은 1 이어야 한다.

        남겨 두면 같은 사실이 두 번 표현되고, 다시 펼치면 또 늘어난다.
        """
        after = normalize.expand_merged_cells(_doc(_table([
            [model.Cell(blocks=(_para(_run("넓은칸")),), colspan=2)]])))
        self.assertEqual([c.colspan for c in after.blocks[0].rows[0]], [1, 1])

    def test_vertical_merge_takes_the_cell_above(self):
        """[RQ-NM-13 · M3] 세로 병합 — 위 셀의 내용을 끌어온다."""
        after = normalize.expand_merged_cells(_doc(_table([
            [_cell(_para(_run("항목"))), _cell(_para(_run("값1")))],
            [model.Cell(merged=True), _cell(_para(_run("값2")))]])))
        self.assertEqual(self._cells(after.blocks[0]),
                         [["항목", "값1"], ["항목", "값2"]])

    def test_vertical_merge_propagates_three_rows(self):
        """[RQ-NM-13 · M4] 3행 이상도 끝까지 전파된다."""
        after = normalize.expand_merged_cells(_doc(_table([
            [_cell(_para(_run("공통")))],
            [model.Cell(merged=True)],
            [model.Cell(merged=True)]])))
        self.assertEqual(self._cells(after.blocks[0]),
                         [["공통"], ["공통"], ["공통"]])

    def test_merged_flag_is_cleared(self):
        """[RQ-NM-13] 펼친 뒤 `merged` 는 거짓이어야 한다."""
        after = normalize.expand_merged_cells(_doc(_table([
            [_cell(_para(_run("위")))], [model.Cell(merged=True)]])))
        self.assertEqual([c.merged for row in after.blocks[0].rows
                          for c in row], [False, False])

    def test_both_directions_at_once(self):
        """[RQ-NM-13 · M5] 한 셀이 2×2 를 점유하는 경우."""
        after = normalize.expand_merged_cells(_doc(_table([
            [model.Cell(blocks=(_para(_run("블록")),), colspan=2),
             _cell(_para(_run("끝")))],
            [model.Cell(merged=True, colspan=2), _cell(_para(_run("끝2")))]])))
        self.assertEqual(self._cells(after.blocks[0]),
                         [["블록", "블록", "끝"], ["블록", "블록", "끝2"]])

    def test_header_row_merge(self):
        """[RQ-NM-13 · M2 · M7] 헤더 행의 병합도 같다. 다단 헤더의 기초다.

        다단 헤더에서 실제로 쓰이는 모양은 **부분** 병합이다 — `항목` 열은 그대로
        두고 값 열들만 하나로 묶는다. 실측: `L2_complex_spec` 표2 의 1행이
        `항목 | 보어 (mm)[3칸]` 이다.
        """
        after = normalize.expand_merged_cells(_doc(_table([
            [_cell(_para(_run("항목"))),
             model.Cell(blocks=(_para(_run("치수")),), colspan=2)],
            [_cell(_para(_run("부품"))), _cell(_para(_run("규격"))),
             _cell(_para(_run("공차")))]])))
        self.assertEqual(self._cells(after.blocks[0])[0],
                         ["항목", "치수", "치수"])

    def test_rows_become_the_same_width(self):
        """[RQ-NM-13] 격자가 직사각형이 된다. 뒤 패스와 작성기의 전제다."""
        after = normalize.expand_merged_cells(_doc(_table([
            [model.Cell(blocks=(_para(_run("a")),), colspan=3)],
            [_cell(_para(_run("b")))]])))
        widths = {len(row) for row in after.blocks[0].rows}
        self.assertEqual(widths, {3})

    def test_table_without_merges_is_untouched(self):
        """[RQ-NM-13] 음성 조건 — 병합이 없으면 아무것도 하지 않는다.

        픽스처 두 건에 병합이 0개이므로 이 조건이 회귀 방지의 핵심이다.
        """
        doc = _doc(_table([[_cell(_para(_run("가"))), _cell(_para(_run("나")))],
                           [_cell(_para(_run("다"))), _cell(_para(_run("라")))]]))
        self.assertEqual(normalize.expand_merged_cells(doc), doc)

    def test_merged_cell_in_the_first_row_has_nothing_above(self):
        """[RQ-PKG-02] 첫 행이 `merged` 인 모순된 문서에서 터지지 않는다."""
        doc = _doc(_table([[model.Cell(merged=True)]]))
        after = normalize.expand_merged_cells(doc)
        self.assertEqual(self._cells(after.blocks[0]), [[""]])
        # 끌어올 것이 없어도 표시는 지워야 한다. 펼친 뒤의 `merged` 는 가리키는
        # 대상이 없는 낡은 증거이고, 다음 사람이 그것을 믿으면 틀린다.
        self.assertFalse(after.blocks[0].rows[0][0].merged)

    def test_nested_tables_are_expanded_too(self):
        """[RQ-NM-13] 셀 안의 표도 펼친다. 중첩이 병합을 숨기면 안 된다.

        안쪽 표도 **부분** 병합으로 둔다. 전폭이면 RQ-NM-13a 가 복제를 막아
        "펼쳤는지"를 이 테스트가 확인하지 못한다.
        """
        inner = _table([[_cell(_para(_run("좌"))),
                         model.Cell(blocks=(_para(_run("안쪽")),), colspan=2)]])
        after = normalize.expand_merged_cells(_doc(
            _table([[model.Cell(blocks=(inner,))]])))
        got = after.blocks[0].rows[0][0].blocks[0]
        self.assertEqual(self._cells(got)[0], ["좌", "안쪽", "안쪽"])

    def test_is_idempotent(self):
        """[RQ-NM-10]"""
        doc = _doc(_table([
            [model.Cell(blocks=(_para(_run("넓은칸")),), colspan=2)],
            [model.Cell(merged=True), _cell(_para(_run("끝")))]]))
        once = normalize.expand_merged_cells(doc)
        self.assertEqual(normalize.expand_merged_cells(once), once)

if __name__ == "__main__":
    unittest.main()


class FloatingImageLiftTest(unittest.TestCase):
    """패스 16 — 떠 있는 이미지를 매달린 문단 뒤로 들어낸다 (RQ-NM-17).

    `wp:anchor` 는 **매달린 자리**에 적힌다. 그 자리가 문단의 첫 런이면 직렬화가
    `[img(...)]본문...` 으로 붙여 버리는데, Word 는 그 그림을 문단 **옆**에 띄운다
    (실측: `positionH align=right`, `wrapSquare bothSides`).

    선형 마크다운에는 "옆에 떠 있음"이 없으니 앞·뒤를 골라야 한다. **뒤**를
    고른다 — 본문을 읽기 전에 그림이 끼어들지 않고, `본문 → 그림 → 캡션` 순서가
    되어 패스 6 이 캡션을 인식한다.

    더 나은 앵커가 없다는 것도 확인했다: 픽스처 5종에 `w:bookmarkStart`·
    `instrText`(`REF`/`SEQ`)·`w:fldSimple` 이 **전부 0개**이고, 본문이 `그림 N` 을
    지목하는 문장도 없다.
    """

    def _img(self, rid="r1", floating=True):
        return model.Image(rid=rid, floating=floating,
                           width=model.Length.from_px(189),
                           height=model.Length.from_px(157))

    def _kinds(self, doc):
        out = []
        for block in doc.blocks:
            if isinstance(block, model.Table):
                out.append("TABLE")
                continue
            images = [i for i in block.inlines
                      if isinstance(i, model.Image)]
            out.append("IMG:" + images[0].rid if images else block.text)
        return out

    def test_floating_image_moves_after_its_paragraph(self):
        """[RQ-NM-17] 본문과 붙어 있던 것이 뒤 블록으로 선다."""
        after = normalize.lift_floating_images(_doc(
            _para(self._img(), _run("실린더는 풋형 브래킷으로…"))))
        self.assertEqual(self._kinds(after),
                         ["실린더는 풋형 브래킷으로…", "IMG:r1"])

    def test_inline_image_is_left_alone(self):
        """[RQ-NM-17] **음성 조건** — 인라인 이미지는 글 흐름의 일부다.

        이것이 빠지면 모든 이미지를 들어내는 구현이 통과한다.
        """
        before = _doc(_para(self._img(floating=False), _run(" 경고문")))
        self.assertEqual(normalize.lift_floating_images(before), before)

    def test_image_only_paragraph_is_left_alone(self):
        """[RQ-NM-17] 이미 혼자 있으면 옮길 필요가 없다. 빈 문단을 만들지 않는다."""
        before = _doc(_para(self._img()))
        self.assertEqual(normalize.lift_floating_images(before), before)

    def test_position_in_the_block_flow_is_kept(self):
        """[RQ-NM-17] 들어낸 블록이 그 문단 **직후**에 들어가야 한다."""
        after = normalize.lift_floating_images(_doc(
            _para(_run("앞")),
            _para(self._img(), _run("본문")),
            _para(_run("뒤"))))
        self.assertEqual(self._kinds(after), ["앞", "본문", "IMG:r1", "뒤"])

    def test_several_floating_images_keep_their_order(self):
        """[RQ-NM-17] 한 문단에 둘이면 등장 순서대로 뒤에 놓인다."""
        after = normalize.lift_floating_images(_doc(
            _para(self._img("a"), _run("본문"), self._img("b"))))
        self.assertEqual(self._kinds(after), ["본문", "IMG:a", "IMG:b"])

    def test_mixed_paragraph_keeps_the_inline_one(self):
        """[RQ-NM-17] 떠 있는 것만 빼고 인라인은 자리에 남긴다."""
        after = normalize.lift_floating_images(_doc(
            _para(self._img("float"), _run("본문"),
                  self._img("inline", floating=False))))
        kinds = self._kinds(after)
        self.assertEqual(len(kinds), 2)
        self.assertEqual(kinds[1], "IMG:float")

    def test_lifted_image_keeps_its_evidence(self):
        """[RQ-NM-17] 증거를 지우지 않는다 — 묶음 D 가 배치 정보를 쓴다."""
        after = normalize.lift_floating_images(_doc(
            _para(self._img(), _run("본문"))))
        lifted = [i for b in after.blocks
                  if isinstance(b, model.Paragraph)
                  for i in b.inlines if isinstance(i, model.Image)][0]
        self.assertTrue(lifted.floating)
        self.assertEqual(lifted.width.px, 189)

    def test_is_idempotent(self):
        """[RQ-NM-10] 들어낸 뒤에는 혼자 있는 문단이므로 두 번째는 무변화다."""
        once = normalize.lift_floating_images(_doc(
            _para(self._img(), _run("본문"))))
        self.assertEqual(normalize.lift_floating_images(once), once)
