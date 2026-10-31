"""model.py 단위 테스트.

model.py 는 순수 자료구조이므로 검증할 것이 많지 않다. 필드를 하나씩
나열해 확인하는 테스트는 가치가 없어 쓰지 않았고, 설계가 내세운 주장만
골라 검증한다.

  1. 불변이다                    — 정규화 패스가 원본을 훼손할 수 없다
  2. 깊은 구조 비교가 된다        — 멱등성 테스트(RQ-NM-10)가 이것에 의존한다
  3. merge_key 가 링크를 포함한다 — 빠뜨리면 하이퍼링크가 평문으로 흡수된다
  4. Meta 선언 순서 == golden     — 작성기 직렬화 순서의 근거 (RQ-MT-06)
  5. 셀이 블록을 담는다           — 표 안의 표가 표현 가능하다
  6. Length 가 원본 단위를 보존한다 — 리더가 환산해 저장하면 손실이 된다
"""

from __future__ import annotations

import dataclasses
import os
import re
import unittest

from word2md import model

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLDEN = os.path.join(ROOT, "00_test", "L1_naive_spec.golden.md")

# 픽스처 5장의 유일한 하이퍼링크.
LINK_URL = "https://spec.commonmark.org/0.31.2/"


def _golden_frontmatter_keys():
    """golden.md frontmatter 의 키를 등장 순서대로 돌려준다."""
    with open(GOLDEN, encoding="utf-8") as fh:
        body = fh.read().split("---\n")[1]
    return [m.group(1) for m in re.finditer(r"(?m)^([A-Za-z_]+):", body)]


def _sample_document(cell_text="SoC", title=""):
    """헤딩 1개 + 표 1개짜리 최소 문서. 픽스처 표1 의 첫 셀을 흉내낸다."""
    return model.Document(
        blocks=(
            model.Paragraph(inlines=(model.Run(text="1. 개요"),), level=2),
            model.Table(rows=((
                model.Cell(blocks=(
                    model.Paragraph(inlines=(model.Run(text=cell_text),)),
                )),
            ),)),
        ),
        meta=model.Meta(doc_id="DOC-SE100-SPEC-012", doc_title=title),
    )


class ImmutabilityTest(unittest.TestCase):
    """정규화 패스는 새 객체를 만들어야 하며 원본을 건드릴 수 없다."""

    def test_run_is_frozen(self):
        """[RQ-NF-04] 전역 가변 상태 없이 순수 함수로 다루려면 불변이어야 한다."""
        run = model.Run(text="가")
        with self.assertRaises(dataclasses.FrozenInstanceError):
            run.text = "나"

    def test_paragraph_is_frozen(self):
        """[RQ-NF-04] 문단도 같다."""
        para = model.Paragraph()
        with self.assertRaises(dataclasses.FrozenInstanceError):
            para.quote = True

    def test_replace_leaves_original_intact(self):
        """[RQ-NF-04] dataclasses.replace 가 패스의 표준 변경 수단이다."""
        before = model.Paragraph(inlines=(model.Run(text="인용문"),))
        after = dataclasses.replace(before, quote=True)
        self.assertTrue(after.quote)
        self.assertFalse(before.quote, "원본이 함께 바뀌면 패스 간 별칭 버그가 생긴다")


class EqualityTest(unittest.TestCase):
    """RQ-NM-10 멱등성 테스트가 구조적 동등성에 의존한다."""

    def test_same_values_are_equal(self):
        """[RQ-NM-10] 값이 같으면 같아야 한다."""
        first, second = _sample_document(), _sample_document()
        self.assertIsNot(first, second)
        self.assertEqual(first, second)

    def test_shallow_difference_is_detected(self):
        """[RQ-NM-10] 위 테스트가 공허하지 않음을 보장한다."""
        self.assertNotEqual(_sample_document(), _sample_document(title="다른 제목"))

    def test_deep_difference_is_detected(self):
        """[RQ-NM-10] 표 셀 안쪽 4단계 깊이의 차이도 잡아야 한다.

        비교가 얕으면 멱등성 테스트가 통과하면서도 정규화 버그를 놓친다.
        """
        self.assertNotEqual(_sample_document("SoC"), _sample_document("DVFS"))


class RunTest(unittest.TestCase):

    def test_merge_key_matches_for_same_format(self):
        """[RQ-RD-03 · F04] 워드가 임의로 쪼갠 같은 서식 런은 합쳐져야 한다.

        합치지 않으면 `**SAT****-EDGE-100**` 같은 출력이 나온다.
        """
        self.assertEqual(model.Run(text="SAT", bold=True).merge_key,
                         model.Run(text="-EDGE-100", bold=True).merge_key)

    def test_merge_key_separates_link(self):
        """[RQ-RD-08 · F27] 서식이 같아도 링크가 다르면 합쳐서는 안 된다.

        픽스처에서 서식이 동일한 인접 런 2쌍이 모두 하이퍼링크 경계였다.
        링크를 키에서 빠뜨리면 문서의 유일한 링크가 평문으로 흡수된다(F27).
        """
        plain = model.Run(text="CommonMark 규격, ")
        linked = model.Run(text=LINK_URL, link=LINK_URL)
        self.assertEqual(plain.merge_key[:3], linked.merge_key[:3],
                         "굵게·기울임·등폭이 같다는 전제가 깨졌다")
        self.assertNotEqual(plain.merge_key, linked.merge_key)


class ParagraphTest(unittest.TestCase):

    def test_text_skips_images_and_keeps_spaces(self):
        """[RQ-RD-04 · F23] 평문은 런 텍스트만 모은다.

        픽스처 4.1절의 `20px 아이콘 + 선행 공백 2칸 + 경고문` 문단이다.
        공백 제거는 정규화(RQ-NM-09) 소관이므로 여기서 깎으면 안 된다.
        """
        para = model.Paragraph(inlines=(
            model.Image(rid="rId15",
                        width=model.Length.from_emu(190500),
                        height=model.Length.from_emu(190500)),
            model.Run(text="  공급 전압이 3.13 V", bold=True),
        ))
        self.assertEqual(para.text, "  공급 전압이 3.13 V")

    def test_text_is_empty_for_image_only_paragraph(self):
        """[RQ-RD-07 · F19] 단독 이미지 문단. 픽스처에 6개 있다."""
        para = model.Paragraph(inlines=(model.Image(rid="rId9"),))
        self.assertEqual(para.text, "")

    def test_indent_is_a_length(self):
        """[RQ-IR-02] 들여쓰기는 twip 이다. 단위가 타입에 드러나야 한다."""
        para = model.Paragraph(indent=model.Length.from_twip(504))
        self.assertEqual(para.indent.twip, 504.0)
        # RQ-NM-08 인용 승격의 판정 조건.
        self.assertGreater(para.indent.emu, 0)


class MetaTest(unittest.TestCase):

    def test_field_order_matches_golden(self):
        """[RQ-MT-06] 선언 순서가 golden frontmatter 의 키 순서와 같아야 한다.

        작성기가 dataclasses.fields() 순서로 직렬화하므로, 둘이 어긋나면
        출력이 golden 과 불일치한다. golden 을 고치면 이 테스트가 깨진다.
        """
        declared = [f.name for f in dataclasses.fields(model.Meta)]
        self.assertEqual(declared, _golden_frontmatter_keys())

    def test_page_count_is_absent(self):
        """[RQ-MT-05 · D-01] 패키지에서 도출할 수 없어 frontmatter 에서 제외했다."""
        self.assertNotIn("page_count",
                         [f.name for f in dataclasses.fields(model.Meta)])


class TableTest(unittest.TestCase):

    def test_cell_holds_blocks_recursively(self):
        """[RQ-RD-06] 셀이 블록 목록을 담으므로 표 안의 표가 표현 가능하다."""
        inner = model.Table(rows=((model.Cell(blocks=(model.Paragraph(),)),),))
        outer = model.Table(rows=((model.Cell(blocks=(inner,)),),))
        self.assertIsInstance(outer.rows[0][0].blocks[0], model.Table)


class LengthTest(unittest.TestCase):
    """OOXML 은 길이를 자리마다 다른 단위로 적는다. Length 가 그것을 흡수한다."""

    def test_is_frozen_and_compares_by_value(self):
        """[RQ-IR-01] 불변이고 값으로 비교된다."""
        self.assertEqual(model.Length.from_px(20), model.Length.from_emu(190500))
        with self.assertRaises(dataclasses.FrozenInstanceError):
            model.Length().emu = 1

    def test_emu_is_lossless(self):
        """[RQ-IR-02] 원본 단위로 넣고 같은 단위로 그대로 꺼낼 수 있어야 한다.

        픽스처 4.1절 인용 문단의 들여쓰기가 `w:ind/@left="504"` twip 이다.
        """
        length = model.Length.from_twip(504)
        self.assertEqual(length.emu, 320040)
        self.assertEqual(length.twip, 504.0)

    def test_each_unit_round_trips(self):
        """[RQ-IR-03] 생성 단위와 같은 단위로 꺼내면 값이 보존된다."""
        cases = (
            (model.Length.from_emu(5334000), "emu", 5334000),
            (model.Length.from_twip(504), "twip", 504.0),
            (model.Length.from_twip(-200), "twip", -200.0),   # 내어쓰기
            (model.Length.from_pt(12), "pt", 12.0),
            (model.Length.from_px(20), "px", 20.0),
        )
        for length, unit, want in cases:
            self.assertAlmostEqual(getattr(length, unit), want, places=6,
                                   msg="%s 왕복이 깨졌다" % unit)

    def test_universal_measure_suffixes(self):
        """[RQ-IR-03] 단위 문자열. VML 과 일부 속성이 이 형식을 쓴다."""
        cases = (("1in", 914400), ("12pt", 152400), ("2.5cm", 900000),
                 ("10mm", 360000), ("1pc", 152400), ("1pi", 152400),
                 ("20px", 190500), ("-0.5in", -457200))
        for text, want_emu in cases:
            self.assertEqual(model.Length.from_universal(text).emu, want_emu,
                             "%r 해석이 틀렸다" % text)

    def test_unknown_suffix_is_rejected(self):
        """[RQ-IR-03] 모르는 단위를 0 으로 넘기면 조용히 틀린 길이가 된다."""
        for text in ("10furlong", "10", "abc", ""):
            with self.assertRaises(ValueError, msg="%r 를 받아들였다" % text):
                model.Length.from_universal(text)

    def test_fixture_image_sizes(self):
        """[RQ-IR-03] 픽스처 실측값. 장식 판정(40px)이 이 환산에 의존한다."""
        self.assertEqual(model.Length.from_emu(190500).px, 20.0)    # 장식 아이콘
        self.assertEqual(model.Length.from_emu(5334000).px, 560.0)  # 그림 1

    def test_relative_unit_is_not_supported(self):
        """[RQ-IR-04] `type="pct"` 같은 상대 길이는 EMU 로 표현할 수 없다."""
        self.assertFalse(hasattr(model.Length, "from_pct"))


class ImageTest(unittest.TestCase):

    def test_size_is_a_length(self):
        """[RQ-IR-02] 리더는 원본 EMU 를 그대로 담고, 읽는 쪽이 환산한다."""
        img = model.Image(rid="rId9",
                          width=model.Length.from_emu(5334000),
                          height=model.Length.from_emu(2066925))
        self.assertEqual(img.width.emu, 5334000)
        self.assertEqual(img.width.px, 560.0)

    def test_defaults_are_lengths(self):
        """[RQ-IR-02] 기본값도 Length 여야 한다.

        테스트가 Length 를 직접 넘기면 필드 선언이 int 로 되돌아가도 드러나지
        않는다 (변이 검사에서 실제로 놓쳤다). 기본값을 확인해야 잡힌다.
        """
        self.assertIsInstance(model.Image().width, model.Length)
        self.assertIsInstance(model.Image().height, model.Length)
        self.assertIsInstance(model.Paragraph().indent, model.Length)

    def test_decorative_threshold_reads_px(self):
        """[RQ-NM-07 토대] 20px 아이콘이 40px 미만으로 판정되어야 한다."""
        icon = model.Image(rid="rId15",
                           width=model.Length.from_emu(190500),
                           height=model.Length.from_emu(190500))
        self.assertLess(max(icon.width.px, icon.height.px), 40)

if __name__ == "__main__":
    unittest.main()
