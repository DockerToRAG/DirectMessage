"""styles.py 단위 테스트.

픽스처에 의존하지 않고 최소 `<w:styles>` 문서를 테스트 코드에서 만든다
(AGENTS.md 6.2). 다만 픽스처가 실제로 가진 함정은 그대로 재현한다 —
`Normal` 스타일이 정의되지 않았는데 모든 문단 스타일이 그것을 `basedOn`
으로 가리킨다. 기존 엔진 3종이 구조 점수 0점을 받은 원인이다.
"""

from __future__ import annotations

import dataclasses
import unittest
import xml.etree.ElementTree as ET

from word2md import styles

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'

# 픽스처와 같은 모양: docDefaults 는 있고, Normal 은 없고, 전 스타일이
# basedOn="Normal" 을 가리킨다. w:name 이 styleId 와 다른 것도 그대로다.
DANGLING = ('<w:styles %s>'
            '<w:docDefaults><w:rPrDefault><w:rPr>'
            '<w:rFonts w:ascii="맑은 고딕"/><w:sz w:val="20"/>'
            '</w:rPr></w:rPrDefault></w:docDefaults>'
            '<w:style w:type="paragraph" w:styleId="Title">'
            '<w:name w:val="Title"/><w:basedOn w:val="Normal"/>'
            '<w:rPr><w:b/><w:color w:val="1F3864"/><w:sz w:val="40"/></w:rPr>'
            '</w:style>'
            '<w:style w:type="paragraph" w:styleId="Heading1">'
            '<w:name w:val="Heading 1"/>'
            '<w:basedOn w:val="Normal"/><w:rPr><w:b/></w:rPr></w:style>'
            '<w:style w:type="paragraph" w:styleId="Heading2">'
            '<w:name w:val="Heading 2"/>'
            '<w:basedOn w:val="Normal"/><w:rPr><w:b/></w:rPr></w:style>'
            '<w:style w:type="paragraph" w:styleId="Heading3">'
            '<w:name w:val="Heading 3"/>'
            '<w:basedOn w:val="Normal"/><w:rPr><w:b/></w:rPr></w:style>'
            '<w:style w:type="paragraph" w:styleId="ListParagraph">'
            '<w:name w:val="List Paragraph"/>'
            '<w:basedOn w:val="Normal"/></w:style>'
            '<w:style w:type="character" w:styleId="Hyperlink">'
            '<w:name w:val="Hyperlink"/>'
            '<w:basedOn w:val="DefaultParagraphFont"/>'
            '<w:rPr><w:color w:val="0563C1"/><w:u w:val="single"/></w:rPr>'
            '</w:style>'
            '</w:styles>') % W


def _rpr(inner):
    """`<w:rPr>` 조각. 리더가 넘기는 것과 같은 Element 로 돌려준다."""
    return ET.fromstring('<w:rPr %s>%s</w:rPr>' % (W, inner))


class StyleLookupTest(unittest.TestCase):
    """스타일 조회. 헤딩 판정은 normalize 패스 소관으로 옮겼다."""

    def setUp(self):
        self.styles = styles.Styles(DANGLING.encode("utf-8"))

    def test_style_name_differs_from_style_id(self):
        """[RQ-STY-07] 픽스처의 name 은 `"Heading 1"`, styleId 는 `"Heading1"` 이다.

        실제 워드는 `"heading 1"`(소문자)을 적는다. styleId 만 보면 깨진다.
        """
        self.assertEqual(self.styles.style_name("Heading1"), "Heading 1")
        self.assertEqual(self.styles.style_name("ListParagraph"), "List Paragraph")

    def test_style_name_of_unknown_style(self):
        """[RQ-STY-02] 정의에 없는 이름은 빈 문자열이고 예외가 아니다."""
        self.assertEqual(self.styles.style_name("NoSuchStyle"), "")
        self.assertEqual(self.styles.style_name(""), "")

    def test_outline_level_absent_in_this_fixture(self):
        """[RQ-STY-07] 이 픽스처에는 `w:outlineLvl` 이 0건이다.

        합성 픽스처라 그렇다. 실제 워드 문서에는 보통 있다.
        """
        for style_id in ("Title", "Heading1", "Heading3"):
            self.assertEqual(self.styles.outline_level(style_id), -1, style_id)

    def test_outline_level_is_inherited_through_based_on(self):
        """[RQ-STY-07] 사용자 정의 스타일이 Heading1 을 상속하는 흔한 모양."""
        xml = ('<w:styles %s>'
               '<w:style w:type="paragraph" w:styleId="Heading1">'
               '<w:name w:val="heading 1"/>'
               '<w:pPr><w:outlineLvl w:val="0"/></w:pPr></w:style>'
               '<w:style w:type="paragraph" w:styleId="MyHeading">'
               '<w:name w:val="My Heading"/>'
               '<w:basedOn w:val="Heading1"/></w:style>'
               '</w:styles>') % W
        resolved = styles.Styles(xml.encode("utf-8"))
        self.assertEqual(resolved.outline_level("Heading1"), 0)
        self.assertEqual(resolved.outline_level("MyHeading"), 0,
                         "basedOn 으로 상속되지 않았다")

    def test_child_outline_level_overrides_ancestor(self):
        """[RQ-STY-07] 상속 순서가 뒤바뀌면 안 된다."""
        xml = ('<w:styles %s>'
               '<w:style w:type="paragraph" w:styleId="Base">'
               '<w:pPr><w:outlineLvl w:val="0"/></w:pPr></w:style>'
               '<w:style w:type="paragraph" w:styleId="Child">'
               '<w:basedOn w:val="Base"/>'
               '<w:pPr><w:outlineLvl w:val="2"/></w:pPr></w:style>'
               '</w:styles>') % W
        resolved = styles.Styles(xml.encode("utf-8"))
        self.assertEqual(resolved.outline_level("Child"), 2)

    def test_missing_styles_part_is_tolerated(self):
        """[RQ-STY-02] styles.xml 이 없는 묶음도 정상 입력이다."""
        empty = styles.Styles(None)
        self.assertEqual(empty.style_name("Heading1"), "")
        self.assertEqual(empty.outline_level("Heading1"), -1)


class RunFormatTest(unittest.TestCase):

    def setUp(self):
        self.styles = styles.Styles(DANGLING.encode("utf-8"))

    def test_inherited_bold(self):
        """[RQ-STY-03] 직접 서식이 없으면 문단 스타일의 굵게가 상속된다."""
        fmt = self.styles.run_format(para_style="Title")
        self.assertTrue(fmt.bold)

    def test_direct_formatting_wins(self):
        """[RQ-STY-04] `<w:b w:val="0"/>` 는 스타일이 켠 굵게를 끈다."""
        fmt = self.styles.run_format(para_style="Title",
                                     direct=_rpr('<w:b w:val="0"/>'))
        self.assertFalse(fmt.bold, "직접 서식이 상속을 덮지 못했다")

    def test_direct_formatting_adds(self):
        """[RQ-STY-04] 직접 서식으로 켠 기울임."""
        fmt = self.styles.run_format(direct=_rpr("<w:i/>"))
        self.assertTrue(fmt.italic)
        self.assertFalse(fmt.bold)

    def test_mono_font_is_detected(self):
        """[RQ-STY-06] 등폭 글꼴 런은 인라인 코드가 된다 (F06).

        픽스처에 Consolas 런이 2개 있다 — `SE100_FW_MAIN`, `SE100_BL`.
        """
        mono = self.styles.run_format(direct=_rpr('<w:rFonts w:ascii="Consolas"/>'))
        self.assertTrue(mono.mono)
        body = self.styles.run_format(direct=_rpr('<w:rFonts w:ascii="맑은 고딕"/>'))
        self.assertFalse(body.mono, "본문 글꼴이 등폭으로 잡혔다")

    def test_mono_detection_ignores_case(self):
        """[RQ-STY-06] 글꼴 이름 표기가 문서마다 다르다."""
        for name in ("Consolas", "consolas", "Courier New", "COURIER NEW"):
            self.assertTrue(
                self.styles.run_format(
                    direct=_rpr('<w:rFonts w:ascii="%s"/>' % name)).mono,
                "%r 를 등폭으로 보지 못했다" % name)

    def test_color_and_size_are_dropped(self):
        """[RQ-STY-05] 색상·글꼴 크기는 IR 로 옮기지 않는다.

        Title 스타일에 color 와 sz 가 있지만 결과에 남으면 안 된다.
        """
        names = {f.name for f in dataclasses.fields(styles.RunFormat)}
        self.assertEqual(names, {"bold", "italic", "mono"})


class BasedOnChainTest(unittest.TestCase):

    def test_chain_is_followed_when_parent_exists(self):
        """[RQ-STY-03] 정의된 부모는 따라가서 상속한다."""
        xml = ('<w:styles %s>'
               '<w:style w:type="paragraph" w:styleId="Base">'
               '<w:rPr><w:b/></w:rPr></w:style>'
               '<w:style w:type="paragraph" w:styleId="Child">'
               '<w:basedOn w:val="Base"/><w:rPr><w:i/></w:rPr></w:style>'
               '</w:styles>') % W
        fmt = styles.Styles(xml.encode("utf-8")).run_format(para_style="Child")
        self.assertTrue(fmt.bold, "부모의 굵게가 상속되지 않았다")
        self.assertTrue(fmt.italic)

    def test_child_overrides_ancestor(self):
        """[RQ-STY-03 · RQ-STY-04] 상속 순서가 뒤바뀌면 안 된다.

        조상이 켠 굵게를 자식이 끈다. 같은 속성을 서로 다르게 지정해야 순서가
        드러난다 — 서로 다른 속성만 쓰면 순서를 뒤집어도 결과가 같다.
        """
        xml = ('<w:styles %s>'
               '<w:style w:type="paragraph" w:styleId="Base">'
               '<w:rPr><w:b/></w:rPr></w:style>'
               '<w:style w:type="paragraph" w:styleId="Child">'
               '<w:basedOn w:val="Base"/><w:rPr><w:b w:val="0"/></w:rPr>'
               '</w:style>'
               '</w:styles>') % W
        resolved = styles.Styles(xml.encode("utf-8"))
        self.assertTrue(resolved.run_format(para_style="Base").bold)
        self.assertFalse(resolved.run_format(para_style="Child").bold,
                         "자식이 조상을 덮지 못했다 — 상속 순서가 뒤집혔다")

    def test_doc_defaults_are_applied(self):
        """[RQ-STY-03] 끊어진 체인의 바닥은 `docDefaults` 다.

        픽스처의 docDefaults 는 글꼴과 크기만 담고 있어 결과에 드러나지 않는다.
        여기서는 드러나는 값으로 넣어 적용 여부를 확인한다.
        """
        xml = ('<w:styles %s>'
               '<w:docDefaults><w:rPrDefault><w:rPr>'
               '<w:b/><w:rFonts w:ascii="Consolas"/>'
               '</w:rPr></w:rPrDefault></w:docDefaults>'
               '<w:style w:type="paragraph" w:styleId="Plain">'
               '<w:basedOn w:val="Normal"/></w:style>'
               '</w:styles>') % W
        fmt = styles.Styles(xml.encode("utf-8")).run_format(para_style="Plain")
        self.assertTrue(fmt.bold, "docDefaults 의 굵게가 적용되지 않았다")
        self.assertTrue(fmt.mono, "docDefaults 의 글꼴이 적용되지 않았다")

    def test_cycle_terminates(self):
        """[RQ-STY-03 · RQ-NF-05] 순환 참조에 매달리면 안 된다.

        조작된 문서는 신뢰할 수 없는 입력이다. 무한 루프는 멈춤 장애다.
        """
        xml = ('<w:styles %s>'
               '<w:style w:type="paragraph" w:styleId="A">'
               '<w:basedOn w:val="B"/><w:rPr><w:b/></w:rPr></w:style>'
               '<w:style w:type="paragraph" w:styleId="B">'
               '<w:basedOn w:val="A"/></w:style>'
               '</w:styles>') % W
        fmt = styles.Styles(xml.encode("utf-8")).run_format(para_style="A")
        self.assertTrue(fmt.bold)


if __name__ == "__main__":
    unittest.main()
