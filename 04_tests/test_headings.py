"""헤딩 판정 패스 단위 테스트.

리더는 증거만 기록하고 이 패스가 판정한다 (AGENTS.md 4: 리더는 정책 판단 금지).
증거는 세 가지이고 우선순위가 있다.

  1. `outline_level` — OOXML 이 정의한 헤딩 의미 자체. 가장 믿을 수 있다
  2. `style_name`    — 워드는 UI 언어와 무관하게 영어 정식 이름을 적는다
  3. `style`         — styleId. 현지화·사용자 정의에서 깨지므로 마지막 수단

픽스처에 의존하지 않는다 (AGENTS.md 6.2). 패스는 IR -> IR 순수 함수이므로
입력 IR 을 직접 구성하면 된다.
"""

from __future__ import annotations

import unittest

from word2md import model, normalize


def _para(**evidence):
    return model.Paragraph(inlines=(model.Run(text="본문"),), **evidence)


def _doc(*paragraphs):
    return model.Document(blocks=tuple(paragraphs))


def _level(**evidence):
    return normalize.detect_headings(_doc(_para(**evidence))).blocks[0].level


class OutlineLevelTest(unittest.TestCase):
    """`w:outlineLvl` 은 문서가 '나는 N수준 헤딩이다'라고 선언한 값이다."""

    def test_maps_to_heading_level(self):
        """[RQ-NM-00] `outlineLvl 0` = `Heading1` = `##` 이므로 +2 다."""
        for outline, want in ((0, 2), (1, 3), (2, 4), (3, 5), (4, 6)):
            self.assertEqual(_level(outline_level=outline), want,
                             "outlineLvl %d" % outline)

    def test_deep_level_is_clamped(self):
        """[RQ-NM-00] 마크다운에는 헤딩이 6단계뿐이다."""
        for outline in (5, 6, 7, 8):
            self.assertEqual(_level(outline_level=outline), 6,
                             "outlineLvl %d" % outline)

    def test_nine_means_body(self):
        """[RQ-NM-00] OOXML 이 9 를 '본문 텍스트'로 정의한다.

        이름이 헤딩처럼 보여도 9 면 본문이다.
        """
        self.assertEqual(_level(outline_level=9, style_name="Heading 1"), 0)

    def test_wins_over_style_name(self):
        """[RQ-NM-00] 구조적 선언이 이름 추측보다 우선한다."""
        self.assertEqual(
            _level(outline_level=0, style_name="Body Text", style="BodyText"), 2)

    def test_absent_falls_through_to_name(self):
        """[RQ-NM-00] -1 은 '지정 없음'이다. 이 픽스처가 전부 그렇다."""
        self.assertEqual(_level(outline_level=-1, style_name="Heading 2"), 3)


class StyleNameTest(unittest.TestCase):

    def test_spacing_and_case_variants(self):
        """[RQ-NM-00] 표기가 문서마다 다르다. 실제 워드는 `"heading 1"` 을 적고
        이 픽스처는 `"Heading 1"` 을 적는다.
        """
        for name in ("Heading 1", "heading 1", "Heading1", "HEADING 1"):
            self.assertEqual(_level(style_name=name), 2, "%r" % name)

    def test_title(self):
        """[RQ-NM-00 · F01] Title 은 `#` 하나 + frontmatter 다."""
        self.assertEqual(_level(style_name="Title"), 1)
        self.assertEqual(_level(style_name="title"), 1)

    def test_heading_four_to_six(self):
        """[RQ-NM-00] 픽스처 styles.xml 에 정의돼 있다(본문 미사용).

        이전 보고에서 '명세에 없어 임의로 정하지 않은 것'으로 올린 건이다.
        """
        self.assertEqual(_level(style_name="Heading 4"), 5)
        self.assertEqual(_level(style_name="Heading 5"), 6)
        self.assertEqual(_level(style_name="Heading 6"), 6)

    def test_heading_nine_is_clamped_not_dropped(self):
        """[RQ-NM-00] 워드 헤딩은 9단계까지 있다. 본문으로 떨구면 안 된다."""
        self.assertEqual(_level(style_name="Heading 9"), 6)

    def test_heading_zero_is_not_a_heading(self):
        """[RQ-NM-00] `Heading 0` 은 워드에 없다. 숫자 범위를 확인해야 한다."""
        self.assertEqual(_level(style_name="Heading 0"), 0)

    def test_style_id_is_the_last_resort(self):
        """[RQ-NM-00] `w:name` 을 못 읽은 문서 대비."""
        self.assertEqual(_level(style="Heading3"), 4)
        self.assertEqual(_level(style="Title"), 1)

    def test_unknown_style_is_body(self):
        """[RQ-NM-00 · RQ-STY-02] 모르는 스타일은 본문이다. 예외가 아니다."""
        for name in ("", "Normal", "List Paragraph", "MyCustomStyle",
                     "Heading", "Heading 1 Char"):
            self.assertEqual(_level(style_name=name), 0, "%r" % name)


class PassInvariantTest(unittest.TestCase):

    def test_structure_is_unchanged(self):
        """[RQ-NM-00] 분류 패스다. 블록을 더하거나 빼거나 섞지 않는다."""
        before = _doc(_para(style_name="Heading 1"), _para(),
                      _para(style_name="Title"))
        after = normalize.detect_headings(before)
        self.assertEqual(len(after.blocks), len(before.blocks))
        self.assertEqual([b.text for b in after.blocks],
                         [b.text for b in before.blocks])

    def test_is_idempotent(self):
        """[RQ-NM-10] 두 번 적용한 결과가 한 번과 같아야 한다."""
        doc = _doc(_para(style_name="Heading 1"), _para(outline_level=0), _para())
        once = normalize.detect_headings(doc)
        self.assertEqual(normalize.detect_headings(once), once)

    def test_input_is_untouched(self):
        """[RQ-NF-04] 불변 IR 이므로 패스가 원본을 훼손할 수 없다."""
        before = _doc(_para(style_name="Heading 1"))
        normalize.detect_headings(before)
        self.assertEqual(before.blocks[0].level, 0)

    def test_table_cell_paragraphs_are_classified(self):
        """[RQ-NM-00] 표 셀 안의 문단도 같은 규칙을 받는다.

        레이아웃 표 평탄화(패스 3)가 셀 내용을 본문 흐름으로 올리므로, 여기서
        분류하지 않으면 올라온 문단이 본문으로 남는다.
        """
        cell = model.Cell(blocks=(_para(style_name="Heading 2"),))
        doc = model.Document(blocks=(model.Table(rows=((cell,),)),))
        after = normalize.detect_headings(doc)
        self.assertEqual(after.blocks[0].rows[0][0].blocks[0].level, 3)


class PassPipelineTest(unittest.TestCase):
    """AGENTS.md 4: 실행 순서를 한 곳에 고정하고 개별로 끌 수 있어야 한다."""

    def test_declared_pass_order(self):
        """[RQ-NM-00] 선언된 순서를 못 박는다. 실수로 섞이면 여기서 걸린다.

        순서 **의존성**(결과가 달라지는지)은 test_passes.py 의
        PipelineOrderTest 가 검증한다. 무작용 입력으로 `apply` 를 비교하면
        어떤 순서로든 통과하므로 그것만으로는 부족하다.
        """
        self.assertEqual([p.__name__ for p in normalize.PASSES], [
            "detect_headings",
            "remove_page_breaks",
            "remove_blank_paragraphs",
            "unwrap_degenerate_tables",
            "expand_merged_cells",
            "flatten_layout_tables",
            "normalize_heading_levels",
            "remove_decorative_images",
            "promote_quotes",
            "normalize_characters",
            "translate_math",
            "remove_blank_paragraphs",
            "normalize_table_captions",
            "format_table_captions",
            "copy_figure_captions",
            "hoist_nested_tables",
            "drop_structural_emphasis",
        ])

    def test_blank_removal_runs_twice(self):
        """[RQ-NM-02 · RQ-NM-10] 두 번 들어있는 것이 실수가 아님을 못 박는다.

        패스 7·9 가 함께 비운 문단은 앞쪽 실행으로 치울 수 없다. 둘 중 하나를
        지우면 PipelineInvariantTest 가 걸리지만, 여기서도 의도를 남겨 둔다.
        """
        self.assertEqual(
            len([p for p in normalize.PASSES
                 if p is normalize.remove_blank_paragraphs]), 2)

    def test_passes_can_be_disabled(self):
        """[RQ-NM-00] 패스를 끄면 아무것도 하지 않는다."""
        doc = _doc(_para(style_name="Heading 1"))
        self.assertEqual(normalize.apply(doc, passes=()), doc)


if __name__ == "__main__":
    unittest.main()
