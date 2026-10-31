"""numbering.py 단위 테스트.

핵심은 두 가지다.

  1. `numId` 에서 `abstractNumId` 로 가는 간접 참조를 제대로 따라가는가.
     픽스처는 일부러 항등이 아니다 — numId 3 은 abstract 5 를, numId 4 는
     abstract 3 을, numId 5 는 abstract 4 를 가리킨다.
  2. 글머리 기호 문자(`•` `–` `%1.` `[%1]`)를 본문에 흘리지 않는가.
     기존 엔진 3종이 전부 여기서 틀렸다.
"""

from __future__ import annotations

import dataclasses
import unittest

from word2md import numbering

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def _abstract(abstract_id, num_fmt, lvl_text):
    return ('<w:abstractNum w:abstractNumId="%s"><w:lvl w:ilvl="0">'
            '<w:numFmt w:val="%s"/><w:lvlText w:val="%s"/>'
            '</w:lvl></w:abstractNum>' % (abstract_id, num_fmt, lvl_text))


# 픽스처와 같은 간접 참조 구조.
# `% W` 를 첫 조각에만 쓴다. lvlText 의 `%1.` 과 `[%1]` 이 포맷 지정자로
# 해석되기 때문이다 — 테스트 대상인 번호 문자가 바로 그 함정이다.
NUMBERING = ('<w:numbering %s>' % W
             + _abstract(2, "bullet", "•")
             + _abstract(3, "decimal", "%1.")
             + _abstract(4, "decimal", "[%1]")
             + _abstract(5, "bullet", "–")
             + '<w:num w:numId="2"><w:abstractNumId w:val="2"/></w:num>'
             + '<w:num w:numId="3"><w:abstractNumId w:val="5"/></w:num>'
             + '<w:num w:numId="4"><w:abstractNumId w:val="3"/></w:num>'
             + '<w:num w:numId="5"><w:abstractNumId w:val="4"/></w:num>'
             + '</w:numbering>')


class ListFormatTest(unittest.TestCase):

    def setUp(self):
        self.num = numbering.Numbering(NUMBERING.encode("utf-8"))

    def test_indirection_is_followed(self):
        """[RQ-NUM-01] numId -> abstractNumId -> numFmt 두 단계를 거친다.

        numId 5 는 abstract 4(`[%1]`, decimal)를 가리킨다. 항등으로 착각하면
        abstract 5(`–`, bullet)를 집어 글머리 기호 목록이 된다.
        """
        self.assertTrue(self.num.list_format(5).ordered)
        self.assertFalse(self.num.list_format(3).ordered)

    def test_every_bullet_marker_is_unordered(self):
        """[RQ-NUM-02] `•` 와 `–` 는 둘 다 `-` 로 간다 (F07, F08)."""
        for num_id in (2, 3):
            self.assertFalse(self.num.list_format(num_id).ordered,
                             "numId %d 가 순서 있는 목록으로 잡혔다" % num_id)

    def test_every_decimal_marker_is_ordered(self):
        """[RQ-NUM-03] `%1.` 과 `[%1]` 은 둘 다 `1.` 로 간다 (F09, F10).

        대괄호를 제거하는 것이 아니다. 번호는 본문에 없고 새로 생성된다.
        """
        for num_id in (4, 5):
            self.assertTrue(self.num.list_format(num_id).ordered,
                            "numId %d 가 글머리 기호 목록으로 잡혔다" % num_id)

    def test_marker_text_is_not_exposed(self):
        """[RQ-NUM-04] `lvlText` 를 내보내면 본문에 주입될 길이 열린다.

        기존 엔진 3종이 전부 `[1]` 이나 `–` 를 본문에 남겼다.
        """
        names = {f.name for f in dataclasses.fields(numbering.ListFormat)}
        self.assertEqual(names, {"ordered", "level"})

    def test_level_is_carried(self):
        """[RQ-NUM-01] `ilvl` 은 중첩 깊이다. Layer 1 은 전부 0 이다."""
        self.assertEqual(self.num.list_format(2).level, 0)
        self.assertEqual(self.num.list_format(2, ilvl=2).level, 2)

    def test_unknown_num_id_is_not_a_list(self):
        """[RQ-NUM-01] 정의에 없는 numId 는 목록이 아니다. 예외가 아니다."""
        self.assertIsNone(self.num.list_format(99))

    def test_missing_part_is_tolerated(self):
        """[RQ-NUM-01] 목록이 없는 문서에는 numbering.xml 이 없다."""
        self.assertIsNone(numbering.Numbering(None).list_format(2))

    def test_unused_definition_is_still_resolvable(self):
        """[RQ-NUM-01] 픽스처의 numId 1 처럼 정의만 되고 안 쓰이는 것도 있다."""
        self.assertIsNotNone(self.num.list_format(2))


if __name__ == "__main__":
    unittest.main()
