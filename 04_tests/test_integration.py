"""실제 픽스처에 대고 돌리는 통합 테스트.

단위 테스트는 픽스처에 의존하지 않는다(AGENTS.md 6.2). 하지만 요구사항의
검증 기준 여러 개가 픽스처 실측값으로 적혀 있다 — "레벨별 1/6/7/1개",
"등폭 런 정확히 2개", "rId9 가 media/12c6a0... 를 가리킨다". 그 기준을
실제로 확인하는 자리가 여기다.

지금까지 만든 package·styles·numbering 세 모듈이 함께 돌아가는지도 같이 본다.
"""

from __future__ import annotations

import os
import unittest
import xml.etree.ElementTree as ET

from word2md import model, normalize, numbering, package, reader, styles

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = os.path.join(ROOT, "00_test", "L1_naive_spec.docx")
TREE = os.path.join(ROOT, "00_test", "L1_naive")


def _para_style(para):
    node = para.find(W + "pPr/" + W + "pStyle")
    return "" if node is None else (node.get(W + "val") or "")


class FixtureTestBase(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not os.path.exists(DOCX):
            raise unittest.SkipTest("픽스처가 없습니다: %s" % DOCX)
        cls.pkg = package.Package(DOCX)
        cls.styles = styles.Styles(cls.pkg.read("word/styles.xml"))
        cls.numbering = numbering.Numbering(cls.pkg.read("word/numbering.xml"))
        cls.body = ET.fromstring(cls.pkg.read("word/document.xml")).find(W + "body")


class ReaderOnFixtureTest(FixtureTestBase):
    """리더가 픽스처를 빠짐없이, 순서대로, 해석 없이 옮겼는지 본다."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.ir = reader.read(DOCX)

    def _paragraphs(self, blocks=None):
        """표 셀 안쪽까지 포함한 모든 문단."""
        out = []
        for block in (self.ir.blocks if blocks is None else blocks):
            if isinstance(block, model.Table):
                for row in block.rows:
                    for cell in row:
                        out.extend(self._paragraphs(cell.blocks))
            else:
                out.append(block)
        return out

    def _inlines(self):
        for para in self._paragraphs():
            for inline in para.inlines:
                yield inline

    def test_block_count_invariant(self):
        """[RQ-RD-10] 최상위 블록 72개(문단 65 + 표 7)가 그대로 나와야 한다."""
        kinds = [type(b).__name__ for b in self.ir.blocks]
        self.assertEqual(len(kinds), 72)
        self.assertEqual(kinds.count("Paragraph"), 65)
        self.assertEqual(kinds.count("Table"), 7)

    def test_all_paragraphs_including_cells(self):
        """[RQ-RD-10] 표 내부까지 합치면 문단이 157개다."""
        self.assertEqual(len(self._paragraphs()), 157)

    def test_table_shapes(self):
        """[RQ-RD-06] 표 7개의 모양이 실측과 같아야 한다."""
        shapes = [(len(t.rows), len(t.rows[0]))
                  for t in self.ir.blocks if isinstance(t, model.Table)]
        self.assertEqual(shapes, [(5, 2), (6, 3), (6, 5), (2, 2),
                                  (3, 3), (3, 3), (4, 3)])

    def test_exactly_one_layout_table(self):
        """[RQ-RD-06 · F20] 테두리가 전부 none 인 표가 1개이고 이미지 2장을 담는다."""
        layout = [t for t in self.ir.blocks
                  if isinstance(t, model.Table) and t.borderless]
        self.assertEqual(len(layout), 1)
        images = [i for p in self._paragraphs(
                      [b for row in layout[0].rows for cell in row
                       for b in cell.blocks])
                  for i in p.inlines if isinstance(i, model.Image)]
        self.assertEqual(len(images), 2)

    def test_images(self):
        """[RQ-RD-07] 이미지 7개. 원본 EMU 를 그대로 담았는지 본다."""
        images = [i for i in self._inlines() if isinstance(i, model.Image)]
        self.assertEqual(len(images), 7)
        self.assertEqual([i.width.emu for i in images],
                         [5334000, 4191000, 2524125, 2524125,
                          4000500, 4095750, 190500])
        self.assertEqual(images[-1].width.px, 20.0, "장식 아이콘")
        self.assertEqual(images[0].width.px, 560.0, "그림 1")
        for image in images:
            self.assertTrue(image.rid.startswith("rId"))
            self.assertEqual(image.alt, "", "alt 는 패스 6 소관이다")
            self.assertEqual(image.src, "", "src 는 media 소관이다")

    def test_page_breaks(self):
        """[RQ-RD-05] 페이지 나눔 런 2개. 문단을 쪼개지 않았다."""
        breaks = [r for r in self._inlines()
                  if isinstance(r, model.Run) and r.break_page]
        self.assertEqual(len(breaks), 2)

    def test_hyperlink(self):
        """[RQ-RD-08 · F27] 링크 1개. 관계를 거쳐 URL 이 붙어야 한다."""
        linked = [r for r in self._inlines()
                  if isinstance(r, model.Run) and r.link]
        self.assertEqual(len(linked), 1)
        self.assertEqual(linked[0].link, "https://spec.commonmark.org/0.31.2/")

    def test_mono_runs(self):
        """[RQ-STY-06 · F06] 등폭 런 2개 — `SE100_FW_MAIN`, `SE100_BL`."""
        mono = [r.text for r in self._inlines()
                if isinstance(r, model.Run) and r.mono]
        self.assertEqual(sorted(mono), ["SE100_BL", "SE100_FW_MAIN"])

    def test_single_indented_paragraph(self):
        """[RQ-RD-02 · F26] 들여쓴 문단 1개(504 twip). 인용 승격 대상이다."""
        indented = [p for p in self._paragraphs() if p.indent.emu > 0]
        self.assertEqual(len(indented), 1)
        self.assertEqual(indented[0].indent.twip, 504.0)

    def test_lists(self):
        """[RQ-RD-02 · RQ-NUM-02·03] 목록 4개 x 3항목. 번호 문자는 본문에 없다."""
        items = [p for p in self._paragraphs() if p.list_id]
        self.assertEqual(len(items), 12)
        by_id = {}
        for item in items:
            by_id.setdefault(item.list_id, []).append(item.ordered)
        self.assertEqual({k: (len(v), v[0]) for k, v in sorted(by_id.items())},
                         {2: (3, False), 3: (3, False),
                          4: (3, True), 5: (3, True)})
        for item in items:
            for marker in ("[", "]", "\u2022", "\u2013"):
                self.assertNotIn(marker, item.text,
                                 "번호 문자가 본문에 들어갔다: %r" % item.text)

    def test_whitespace_is_preserved(self):
        """[RQ-RD-04] 4.1절 경고문의 선행 공백 2칸이 살아 있어야 한다.

        축약은 패스 9 소관이다. 리더가 깎으면 복구할 수 없다.
        """
        warnings = [p for p in self._paragraphs()
                    if "공급 전압이 3.13" in p.text]
        self.assertEqual(len(warnings), 1)
        self.assertTrue(warnings[0].text.startswith("  "),
                        repr(warnings[0].text[:12]))

    def test_blank_paragraphs_are_kept(self):
        """[RQ-RD-10 · F30 · F31] 공백뿐인 문단도 남는다. 제거는 패스 1·2 소관이다.

        스페이서 문단은 `<w:t></w:t>` 를 가진 런을 품고 있다 — `inlines` 가
        비어 있지 않다. 그래서 빈 문단 판정은 런 존재 여부가 아니라 텍스트
        내용으로 해야 한다. F31 프로브가 과거에 걸렸던 함정이 이것이다.
        """
        blanks = [b for b in self.ir.blocks
                  if isinstance(b, model.Paragraph) and not b.text.strip()
                  and not any(isinstance(i, model.Image) for i in b.inlines)]
        # 스페이서 1개(3.2절) + 페이지 나눔 전용 2개.
        self.assertEqual(len(blanks), 3)
        page_breaks = [b for b in blanks
                       if any(getattr(i, "break_page", False) for i in b.inlines)]
        self.assertEqual(len(page_breaks), 2)
        spacer = [b for b in blanks if b not in page_breaks]
        self.assertEqual(len(spacer), 1)
        self.assertTrue(spacer[0].inlines, "스페이서는 빈 런을 품고 있다")

    def test_no_header_or_footer_leaked(self):
        """[RQ-RD-09 · F28 · F29] 머리말·꼬리말이 본문에 없어야 한다."""
        text = "\n".join(p.text for p in self._paragraphs())
        for leaked in ("Confidential", "NUMPAGES", "PAGE"):
            self.assertNotIn(leaked, text, "%s 가 새어 들어왔다" % leaked)

    def test_reader_does_not_decide_headings(self):
        """[RQ-RD-02 · D-09] 리더가 나온 직후 `level` 은 전부 0 이어야 한다."""
        self.assertEqual({p.level for p in self._paragraphs()}, {0})

    def test_heading_count_after_pass(self):
        """[RQ-NM-00 · F03] 패스를 거치면 헤딩 15개가 나온다."""
        classified = normalize.detect_headings(self.ir)
        levels = [b.level for b in classified.blocks
                  if isinstance(b, model.Paragraph) and b.level]
        self.assertEqual(len(levels), 15)
        self.assertEqual({lv: levels.count(lv) for lv in (1, 2, 3, 4)},
                         {1: 1, 2: 6, 3: 7, 4: 1})

    def test_docx_and_directory_give_identical_ir(self):
        """[RQ-PKG-01] 두 입력이 **같은 IR** 이어야 한다.

        XML 바이트는 다르다 — 트리는 보기 좋게 들여쓴 상태다. IR 이 불변
        dataclass 라 구조적 동등성 비교가 그대로 성립한다.
        """
        if not os.path.isdir(TREE):
            self.skipTest("OOXML 트리가 없습니다")
        self.assertEqual(reader.read(TREE), self.ir)

    def test_reading_is_deterministic(self):
        """[RQ-NF-02] 같은 입력은 항상 같은 결과다."""
        self.assertEqual(reader.read(DOCX), self.ir)


class HeadingsOnFixtureTest(FixtureTestBase):
    """리더가 할 일(증거 수집)과 패스가 할 일(판정)을 함께 거쳐 검증한다."""

    def _levels(self):
        """픽스처 문단의 증거를 모아 패스를 통과시킨 뒤 수준 목록을 돌려준다.

        리더(4단계)가 할 일을 여기서 최소한으로 흉내낸다 — 문단 자신의
        `w:outlineLvl` 이 있으면 그것을, 없으면 스타일의 것을 쓴다.
        """
        paragraphs = []
        for para in self.body.iter(W + "p"):
            style = _para_style(para)
            direct = para.find(W + "pPr/" + W + "outlineLvl")
            outline = (int(direct.get(W + "val")) if direct is not None
                       else self.styles.outline_level(style))
            paragraphs.append(model.Paragraph(
                style=style,
                style_name=self.styles.style_name(style),
                outline_level=outline))
        classified = normalize.detect_headings(
            model.Document(blocks=tuple(paragraphs)))
        return [block.level for block in classified.blocks]

    def test_heading_level_counts(self):
        """[RQ-NM-00 · F03] 레벨별 1/6/7/1개, 합 15개여야 한다."""
        levels = self._levels()
        counts = {level: levels.count(level) for level in (1, 2, 3, 4)}
        self.assertEqual(counts, {1: 1, 2: 6, 3: 7, 4: 1})
        self.assertEqual(sum(counts.values()), 15)

    def test_no_spurious_headings(self):
        """[RQ-NM-00] 나머지 문단은 전부 본문이어야 한다."""
        levels = self._levels()
        self.assertEqual(sorted(set(levels)), [0, 1, 2, 3, 4])

    def test_fixture_has_no_outline_levels(self):
        """[RQ-STY-07] 이 픽스처는 `w:outlineLvl` 이 0건이다.

        따라서 위 집계는 전부 `style_name` 경로로 나온 결과다. 실제 워드
        문서에서는 `outlineLvl` 경로가 먼저 걸린다.
        """
        for style_id in ("Title", "Heading1", "Heading2", "Heading3"):
            self.assertEqual(self.styles.outline_level(style_id), -1, style_id)

    def test_style_name_path_is_what_carries_this_fixture(self):
        """[RQ-STY-07] `w:name` 이 `styleId` 와 다르다. 조회가 맞아야 한다."""
        self.assertEqual(self.styles.style_name("Heading1"), "Heading 1")
        self.assertEqual(self.styles.style_name("Title"), "Title")


class StylesOnFixtureTest(FixtureTestBase):

    def test_dangling_based_on_is_real(self):
        """[RQ-STY-03] `Normal` 이 정의되지 않았는데 전 스타일이 그것을 가리킨다.

        기존 엔진 3종이 구조 점수 0점을 받은 원인이다.
        """
        root = ET.fromstring(self.pkg.read("word/styles.xml"))
        defined = {s.get(W + "styleId") for s in root.findall(W + "style")}
        referenced = {b.get(W + "val") for b in root.iter(W + "basedOn")}
        self.assertNotIn("Normal", defined)
        self.assertIn("Normal", referenced)
        self.assertEqual(sorted(referenced - defined),
                         ["DefaultParagraphFont", "Normal"])

    def test_mono_run_count(self):
        """[RQ-STY-06 · F06] 등폭 런이 정확히 2개다 (`SE100_FW_MAIN`, `SE100_BL`)."""
        mono = []
        for para in self.body.iter(W + "p"):
            style = _para_style(para)
            for run in para.iter(W + "r"):
                fmt = self.styles.run_format(para_style=style,
                                             direct=run.find(W + "rPr"))
                if fmt.mono:
                    mono.append("".join(t.text or "" for t in run.iter(W + "t")))
        self.assertEqual(len(mono), 2, "등폭 런 %r" % mono)
        self.assertEqual(sorted(mono), ["SE100_BL", "SE100_FW_MAIN"])


class NumberingOnFixtureTest(FixtureTestBase):

    def test_four_lists_classified(self):
        """[RQ-NUM-02 · RQ-NUM-03] numId 2·3 은 기호, 4·5 는 번호다."""
        got = {num_id: self.numbering.list_format(num_id).ordered
               for num_id in (2, 3, 4, 5)}
        self.assertEqual(got, {2: False, 3: False, 4: True, 5: True})

    def test_body_uses_four_num_ids_three_items_each(self):
        """[RQ-NUM-01] 본문이 쓰는 numId 가 4개이고 각 3항목이다."""
        used = {}
        for para in self.body.iter(W + "p"):
            node = para.find(W + "pPr/" + W + "numPr/" + W + "numId")
            if node is not None:
                used[node.get(W + "val")] = used.get(node.get(W + "val"), 0) + 1
        self.assertEqual(used, {"2": 3, "3": 3, "4": 3, "5": 3})

    def test_defined_but_unused_num_id_resolves(self):
        """[RQ-NUM-01] numId 1 은 정의만 되고 쓰이지 않는다. 해석은 되어야 한다."""
        self.assertIsNotNone(self.numbering.list_format(1))


class PackageOnFixtureTest(FixtureTestBase):

    def test_image_relationship(self):
        """[RQ-PKG-03] 요구사항이 명시한 실측값."""
        rels = self.pkg.rels("word/document.xml")
        self.assertEqual(
            rels["rId9"],
            "word/media/12c6a0e645772d6ee375d9233b2b7589e2641118.png")

    def test_hyperlink_relationship_is_external(self):
        """[RQ-PKG-04 · F27] 픽스처의 유일한 하이퍼링크."""
        rels = self.pkg.rels("word/document.xml")
        urls = [v for v in rels.values() if v.startswith("http")]
        self.assertEqual(urls, ["https://spec.commonmark.org/0.31.2/"])

    def test_docx_and_directory_agree(self):
        """[RQ-PKG-01] 커밋된 OOXML 트리와 docx 가 같은 문서여야 한다.

        두 쪽의 XML 바이트는 다르다 — 트리는 보기 좋게 들여쓴 상태다. 그래서
        해석 결과가 같은지를 본다. 바이너리인 이미지는 바이트가 같아야 한다.
        하네스의 `--check-fixtures` 는 같은 것을 정규화 비교로 확인한다.
        """
        if not os.path.isdir(TREE):
            self.skipTest("OOXML 트리가 없습니다")
        tree = package.Package(TREE)

        # 스타일 상속 체인을 실제로 타는 값으로 비교한다.
        from_zip = styles.Styles(self.pkg.read("word/styles.xml"))
        from_dir = styles.Styles(tree.read("word/styles.xml"))
        for style_id in ("Title", "Heading1", "ListParagraph", "Hyperlink"):
            self.assertEqual(from_zip.run_format(para_style=style_id),
                             from_dir.run_format(para_style=style_id),
                             "%s 서식 해석이 두 입력에서 다르다" % style_id)

        num_zip = numbering.Numbering(self.pkg.read("word/numbering.xml"))
        num_dir = numbering.Numbering(tree.read("word/numbering.xml"))
        for num_id in (1, 2, 3, 4, 5):
            self.assertEqual(num_zip.list_format(num_id),
                             num_dir.list_format(num_id),
                             "numId %d 해석이 두 입력에서 다르다" % num_id)

        # 이미지는 바이트까지 같아야 한다.
        for target in self.pkg.rels("word/document.xml").values():
            if target.startswith("word/media/"):
                self.assertEqual(self.pkg.read(target), tree.read(target),
                                 "%s 바이트가 다르다" % target)

    def test_media_bytes_match(self):
        """[RQ-PKG-01 · RQ-MD-01] 이미지 바이트가 무변형이어야 한다."""
        rels = self.pkg.rels("word/document.xml")
        images = [v for v in rels.values() if v.startswith("word/media/")]
        self.assertEqual(len(images), 7)
        for target in images:
            self.assertTrue(self.pkg.read(target).startswith(b"\x89PNG"),
                            "%s 가 PNG 가 아니다" % target)


if __name__ == "__main__":
    unittest.main()
