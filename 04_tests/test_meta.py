"""메타데이터 추출 단위 테스트 (RQ-MT-01~06, F01 F02 F28).

머리말을 읽어야 하므로 최소 묶음을 `zipfile` 로 만든다 (AGENTS.md 6.2).
"""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest
import zipfile

from word2md import meta, model, package

RELS = (
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
    'relationships">'
    '<Relationship Id="rId1" Target="header1.xml" Type="x/header"/>'
    '</Relationships>')


def _header(text):
    return (
        '<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/'
        '2006/main"><w:p><w:r><w:t xml:space="preserve">%s</w:t></w:r>'
        '</w:p></w:hdr>' % text)


def _run(text, **kwargs):
    return model.Run(text=text, **kwargs)


def _para(*inlines, **kwargs):
    return model.Paragraph(inlines=tuple(inlines), **kwargs)


def _doc(*blocks):
    return model.Document(blocks=tuple(blocks))


TITLE = "SAT-EDGE-100 엣지 추론 모듈 기술 규격서"
META_LINE = "문서번호: DOC-SE100-SPEC-012 | 개정: Rev. 1.2 | 작성일: 2026-03-14"
HEADER = "SAT-EDGE-100 기술 규격서   |   사내 기밀 (Confidential)"


class MetaTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.docx = os.path.join(self.tmp, "L1_naive_spec.docx")
        self._build(header=HEADER)

    def _build(self, header=None):
        with zipfile.ZipFile(self.docx, "w") as zf:
            zf.writestr("word/_rels/document.xml.rels", RELS)
            if header is not None:
                zf.writestr("word/header1.xml", _header(header))
        self.pkg = package.Package(self.docx)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _collect(self, *blocks):
        return meta.collect(_doc(*blocks), self.pkg, self.docx).meta

    def _full(self):
        return self._collect(_para(_run(TITLE), style_name="Title", level=1),
                             _para(_run(META_LINE)))

    def test_source_file_is_the_input_name(self):
        """[RQ-MT-02] 입력 파일명."""
        self.assertEqual(self._full().source_file, "L1_naive_spec.docx")

    def test_source_file_for_a_directory_input(self):
        """[RQ-MT-02 · RQ-CLI-01 · D-11] 디렉터리는 `<이름>.docx` 로 본다.

        디렉터리는 묶음을 푼 형태이므로 묶음 이름을 되돌린다. 하네스가 변환기를
        `{ooxml}` 로 부르기 때문에 이 경로가 실제로 쓰인다.
        """
        tree = os.path.join(self.tmp, "L1_naive_spec")
        os.makedirs(os.path.join(tree, "word", "_rels"))
        with open(os.path.join(tree, "word", "_rels",
                               "document.xml.rels"), "w") as handle:
            handle.write(RELS)
        got = meta.collect(_doc(), package.Package(tree), tree).meta
        self.assertEqual(got.source_file, "L1_naive_spec.docx")

    def test_doc_title_from_the_title_style(self):
        """[RQ-MT-01 · F01] `Title` 스타일 문단의 텍스트."""
        self.assertEqual(self._full().doc_title, TITLE)

    def test_doc_title_ignores_headings(self):
        """[RQ-MT-01] 음성 조건 — `Heading 1` 은 제목이 아니다.

        `Title` 만 `#` 1개가 되므로 수준으로 구분하면 헷갈릴 일이 없지만, 근거는
        스타일 증거다.
        """
        got = self._collect(_para(_run("1. 개요"), style_name="Heading 1",
                                  level=2))
        self.assertEqual(got.doc_title, "")

    def test_doc_title_does_not_trust_the_heading_verdict(self):
        """[RQ-MT-01] 근거는 스타일 증거다. 다른 단계의 **판정**이 아니다.

        현재 파이프라인에서는 `level == 1` 이 `Title` 과 같은 뜻이지만, 그것은
        패스 0 의 매핑이 그렇기 때문일 뿐이다. 매핑이 바뀌면 제목이 엉뚱한
        문단으로 옮겨간다 — meta 는 증거만 본다.
        """
        got = self._collect(_para(_run("아무 문단"), level=1))
        self.assertEqual(got.doc_title, "")

    def test_empty_value_does_not_claim_the_field(self):
        """[RQ-MT-03] 빈 값이 자리를 차지하면 뒤의 실제 값을 가린다."""
        got = self._collect(_para(_run("문서번호:  | 문서번호: X-1")))
        self.assertEqual(got.doc_id, "X-1")

    def test_body_meta_paragraph_is_parsed(self):
        """[RQ-MT-03 · F02] `문서번호`·`개정`·`작성일` 을 뽑는다."""
        got = self._full()
        self.assertEqual((got.doc_id, got.revision, got.issued),
                         ("DOC-SE100-SPEC-012", "1.2", "2026-03-14"))

    def test_revision_prefix_is_dropped(self):
        """[RQ-MT-06] golden 은 `revision: "1.2"` 다. `Rev.` 는 라벨의 일부다."""
        got = self._collect(_para(_run("개정: Rev. 2.0")))
        self.assertEqual(got.revision, "2.0")

    def test_bare_revision_value_is_kept(self):
        """[RQ-MT-03] 음성 조건 — `Rev.` 가 없으면 그대로 쓴다."""
        self.assertEqual(self._collect(_para(_run("개정: 3.1"))).revision,
                         "3.1")

    def test_body_paragraph_is_not_removed(self):
        """[RQ-MT-03] **문단은 본문에 남긴다.** frontmatter 는 복제다."""
        blocks = (_para(_run(META_LINE)),)
        after = meta.collect(model.Document(blocks=blocks), self.pkg,
                             self.docx)
        self.assertEqual(after.blocks, blocks)

    def test_classification_from_the_header(self):
        """[RQ-MT-04 · F28 · D-06] 괄호 이후를 버리고 앞뒤 공백을 떼어낸다."""
        self.assertEqual(self._full().classification, "사내 기밀")

    def test_classification_without_a_header(self):
        """[RQ-PKG-02] 머리말이 없는 문서에서 터지지 않는다."""
        self._build(header=None)
        self.assertEqual(self._full().classification, "")

    def test_classification_without_a_separator(self):
        """[RQ-MT-04] 구분자가 없으면 머리말 전체를 쓴다."""
        self._build(header="대외비 (Restricted)")
        self.assertEqual(self._full().classification, "대외비")

    def test_no_page_count_field_exists(self):
        """[RQ-MT-05 · D-01] 묶음에서 도출할 수 없으므로 아예 두지 않는다."""
        import dataclasses
        names = [f.name for f in dataclasses.fields(model.Meta)]
        self.assertNotIn("page_count", names)
        self.assertEqual(names, ["source_file", "doc_title", "doc_id",
                                 "revision", "issued", "classification"])

    def test_missing_fields_stay_empty(self):
        """[RQ-MT-03] 음성 조건 — 메타 문단이 없으면 빈 값이다. 추측하지 않는다."""
        got = self._collect(_para(_run("본문입니다.")))
        self.assertEqual((got.doc_id, got.revision, got.issued), ("", "", ""))

    def test_unknown_labels_are_ignored(self):
        """[RQ-MT-03] 아는 라벨만 본다 (features.md F02 가 세 개를 명시한다)."""
        got = self._collect(_para(_run("보안등급: 1급 | 문서번호: X-1")))
        self.assertEqual(got.doc_id, "X-1")

    def test_is_idempotent(self):
        """[RQ-NM-10 와 같은 성질] 두 번 불러도 같다."""
        once = meta.collect(_doc(_para(_run(META_LINE))), self.pkg, self.docx)
        self.assertEqual(meta.collect(once, self.pkg, self.docx), once)



class HeaderChoiceTest(unittest.TestCase):
    """RQ-MT-04 — 머리말이 여러 개일 때 어느 것을 쓰는가.

    `_HEADER_PART` 정규식이 `header\\d*` 로 다중 머리말을 상정하는데 그 경로가
    검증되지 않고 있었다. 파일명 순서는 근거가 아니다 — OOXML 은
    `w:sectPr/w:headerReference w:type` 으로 어느 머리말이 본문에 쓰이는지
    **선언**한다.
    """

    HDR = ('<w:hdr xmlns:w="http://schemas.openxmlformats.org/'
           'wordprocessingml/2006/main"><w:p><w:r>'
           '<w:t xml:space="preserve">%s</w:t></w:r></w:p></w:hdr>')

    PLAIN = ('<w:document xmlns:w="http://schemas.openxmlformats.org/'
             'wordprocessingml/2006/main"><w:body/></w:document>')

    DECLARED = (
        '<w:document xmlns:w="http://schemas.openxmlformats.org/'
        'wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.'
        'org/officeDocument/2006/relationships"><w:body><w:sectPr>'
        '<w:headerReference w:type="first" r:id="rId1"/>'
        '<w:headerReference w:type="default" r:id="rId2"/>'
        '</w:sectPr></w:body></w:document>')

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _pkg(self, document, rel_ids, headers, name="two.docx"):
        # 호출마다 다른 파일에 쓴다. 같은 경로를 덮으면 앞서 만든 `Package` 가
        # 들고 있는 zip 핸들이 깨진다.
        path = os.path.join(self.tmp, name)
        rels = "".join(
            '<Relationship Id="%s" Target="%s" Type="x/header"/>'
            % (rid, target) for rid, target in rel_ids)
        with zipfile.ZipFile(path, "w") as zf:
            zf.writestr("word/document.xml", document)
            zf.writestr(
                "word/_rels/document.xml.rels",
                '<Relationships xmlns="http://schemas.openxmlformats.org/'
                'package/2006/relationships">%s</Relationships>' % rels)
            for name, text in headers:
                zf.writestr("word/" + name, text)
        return package.Package(path)

    def _classification(self, pkg):
        return meta.collect(_doc(), pkg, "two.docx").meta.classification

    def test_declared_default_header_wins(self):
        """[RQ-MT-04] `w:type="default"` 가 본문 머리말이다.

        `header1.xml` 이 표지용(`first`)인 배치는 흔하다. 파일명 순서로 고르면
        표지 머리말에서 분류를 뽑아 틀린 값을 낸다.
        """
        pkg = self._pkg(
            self.DECLARED,
            [("rId2", "header2.xml"), ("rId1", "header1.xml")],
            [("header1.xml", self.HDR % "규격서 | 표지용"),
             ("header2.xml", self.HDR % "규격서 | 사내 기밀 (Confidential)")])
        self.assertEqual(self._classification(pkg), "사내 기밀")

    def test_choice_does_not_depend_on_relationship_order(self):
        """[AGENTS.md 2.3] 관계 등장 순서를 뒤집어도 같아야 한다."""
        headers = [("header1.xml", self.HDR % "규격서 | 표지용"),
                   ("header2.xml", self.HDR % "규격서 | 사내 기밀")]
        forward = self._pkg(self.DECLARED,
                            [("rId1", "header1.xml"), ("rId2", "header2.xml")],
                            headers, name="forward.docx")
        backward = self._pkg(self.DECLARED,
                             [("rId2", "header2.xml"), ("rId1", "header1.xml")],
                             headers, name="backward.docx")
        self.assertEqual(self._classification(forward),
                         self._classification(backward))
        self.assertEqual(self._classification(forward), "사내 기밀")

    def test_falls_back_to_filename_order_without_a_declaration(self):
        """[RQ-MT-04] 선언이 없으면 파일명 순서로 떨어진다.

        근거가 없는 선택이지만 결정적이어야 한다. 선언이 있는 문서에서는 이
        경로를 타지 않는다.
        """
        pkg = self._pkg(
            self.PLAIN,
            [("rId2", "header2.xml"), ("rId1", "header1.xml")],
            [("header1.xml", self.HDR % "규격서 | 첫째"),
             ("header2.xml", self.HDR % "규격서 | 둘째")])
        self.assertEqual(self._classification(pkg), "첫째")

    def test_broken_header_xml_does_not_stop_the_conversion(self):
        """[RQ-PKG-02] 깨진 머리말에 변환 전체를 걸지 않는다.

        `ElementTree.ParseError` 는 `SyntaxError` 의 하위라서 `ValueError`·
        `OSError` 를 잡는 명령행 방어에 걸리지 않고 트레이스백으로 터졌다.
        머리말은 부가 정보이므로 끊어진 관계와 같은 논리로 건너뛴다.
        """
        pkg = self._pkg(self.PLAIN, [("rId1", "header1.xml")],
                        [("header1.xml", "<w:hdr>깨짐")])
        self.assertEqual(self._classification(pkg), "")

    def test_skips_a_broken_header_and_uses_the_next(self):
        """[RQ-PKG-02] 깨진 것은 건너뛰고 다음 머리말을 본다."""
        pkg = self._pkg(
            self.PLAIN,
            [("rId1", "header1.xml"), ("rId2", "header2.xml")],
            [("header1.xml", "<w:hdr>깨짐"),
             ("header2.xml", self.HDR % "규격서 | 사내 기밀")])
        self.assertEqual(self._classification(pkg), "사내 기밀")


class LabelCollisionTest(unittest.TestCase):
    """RQ-MT-03 — 같은 라벨이 두 번 나올 때의 정책."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.docx = os.path.join(self.tmp, "x.docx")
        with zipfile.ZipFile(self.docx, "w") as zf:
            zf.writestr("word/_rels/document.xml.rels", RELS)
        self.pkg = package.Package(self.docx)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_first_value_wins(self):
        """[RQ-MT-03] 먼저 나온 값이 이긴다.

        코드가 `field in found` 로 이 정책을 들고 있는데 테스트가 없었다. 뒤가
        이기게 바뀌면 표(개정 이력 등)에 같은 라벨이 또 나올 때 값이 뒤집힌다.
        """
        got = meta.collect(_doc(_para(_run("문서번호: A | 문서번호: B"))),
                           self.pkg, self.docx).meta
        self.assertEqual(got.doc_id, "A")


class RevisionPrefixTest(unittest.TestCase):
    """RQ-MT-06 — 개정 값의 접두어 제거 (결정 D-14).

    `Rev\\.?` 만 떼면 2호의 `v2.0` 과 3호의 `Ver 3.1`·`개정 1.2` 가 남는다. 접두어
    목록을 늘리는 것은 2호에서 비판받은 과적합 패턴이므로, **첫 숫자가 나오기
    전까지를 지우는** 일반 규칙을 쓴다. 영문자만 지우는 규칙은 한글 접두어를
    처리하지 못한다.

    숫자가 하나도 없으면 원문을 둔다 — `Rev. A` 처럼 문자로 된 개정 표기가 빈
    값으로 바뀌는 것을 막는다.
    """

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.docx = os.path.join(self.tmp, "x.docx")
        with zipfile.ZipFile(self.docx, "w") as zf:
            zf.writestr("word/_rels/document.xml.rels", RELS)
        self.pkg = package.Package(self.docx)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _revision(self, value):
        doc = _doc(_para(_run("개정: %s" % value)))
        return meta.collect(doc, self.pkg, self.docx).meta.revision

    def test_english_dotted_prefix(self):
        """[RQ-MT-06 · D-14] 1호의 `Rev. 1.2`."""
        self.assertEqual(self._revision("Rev. 1.2"), "1.2")

    def test_single_letter_prefix(self):
        """[RQ-MT-06 · D-14] 2호의 `v2.0`. 공백도 점도 없다."""
        self.assertEqual(self._revision("v2.0"), "2.0")

    def test_word_prefix_with_space(self):
        """[RQ-MT-06 · D-14] `Ver 3.1`."""
        self.assertEqual(self._revision("Ver 3.1"), "3.1")

    def test_korean_prefix(self):
        """[RQ-MT-06 · D-14] `개정 1.2`. 영문자만 지우는 규칙은 이것을 놓친다."""
        self.assertEqual(self._revision("개정 1.2"), "1.2")

    def test_letter_only_revision_is_kept(self):
        """[RQ-MT-06 · D-14] 숫자가 없으면 원문을 둔다.

        `Rev. A` 를 빈 값으로 바꾸면 개정 정보가 사라진다.
        """
        self.assertEqual(self._revision("Rev. A"), "Rev. A")

    def test_bare_number_is_untouched(self):
        """[RQ-MT-06 · D-14] 음성 조건 — 접두어가 없으면 그대로다."""
        self.assertEqual(self._revision("2.0"), "2.0")

    def test_trailing_text_is_kept(self):
        """[RQ-MT-06 · D-14] 첫 숫자 **앞**만 지운다. 뒤는 건드리지 않는다."""
        self.assertEqual(self._revision("Rev. 1.2 (초안)"), "1.2 (초안)")

if __name__ == "__main__":
    unittest.main()
