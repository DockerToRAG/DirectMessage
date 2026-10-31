"""미디어 추출 단위 테스트 (RQ-MD-01~05, F19).

`assign` 은 순수 함수라 IR 과 관계 매핑만으로 검증한다. `extract` 만 디스크를
건드리므로 최소 묶음을 `zipfile` 로 만들어 쓴다 (AGENTS.md 6.2).
"""

from __future__ import annotations

import hashlib
import os
import shutil
import tempfile
import unittest
import zipfile

from word2md import media, model, normalize, package

PX = model.Length.from_px

# 관계 매핑은 `package.rels` 의 결과 꼴이다 — 묶음 기준 경로로 풀려 있다.
RELS = {
    "rId9": "word/media/aaa.png",
    "rId10": "word/media/bbb.png",
    "rId11": "word/media/ccc.jpeg",
}


def _img(rid, px=265, **kwargs):
    return model.Image(rid=rid, width=PX(px), height=PX(px), **kwargs)


def _para(*inlines, **kwargs):
    return model.Paragraph(inlines=tuple(inlines), **kwargs)


def _doc(*blocks):
    return model.Document(blocks=tuple(blocks))


def _cell(*blocks):
    return model.Cell(blocks=tuple(blocks))


def _table(rows):
    return model.Table(rows=tuple(tuple(r) for r in rows))


def _sources(doc):
    out = []
    for block in doc.blocks:
        if isinstance(block, model.Table):
            for row in block.rows:
                for cell in row:
                    out.extend(_sources(model.Document(blocks=cell.blocks)))
            continue
        out.extend(item.src for item in block.inlines
                   if isinstance(item, model.Image))
    return out


class AssignTest(unittest.TestCase):
    """RQ-MD-03·04 — 이름 부여와 경로. 디스크를 건드리지 않는다."""

    def test_names_follow_document_order(self):
        """[RQ-MD-03 · D-04] 등장 순서대로 `img001` 부터 3자리 순번.

        관계 식별자 순서가 아니다 — `rId10` 이 먼저 나오면 그것이 `img001` 이다.
        """
        doc, plan = media.assign(
            _doc(_para(_img("rId10")), _para(_img("rId9"))), RELS)
        self.assertEqual([name for name, _ in plan],
                         ["img001.png", "img002.png"])
        self.assertEqual([target for _, target in plan],
                         ["word/media/bbb.png", "word/media/aaa.png"])

    def test_markdown_path_is_relative_only(self):
        """[RQ-MD-04] 절대 경로·`file://`·`media/media` 가 없어야 한다.

        pandoc 은 절대 경로를, kordoc 은 `media/media/` 를 냈다.
        """
        doc, _ = media.assign(_doc(_para(_img("rId9"))), RELS)
        self.assertEqual(_sources(doc), ["media/img001.png"])

    def test_extension_comes_from_the_package(self):
        """[RQ-MD-01] 무변환이므로 확장자를 바꾸지 않는다."""
        doc, plan = media.assign(_doc(_para(_img("rId11"))), RELS)
        self.assertEqual([name for name, _ in plan], ["img001.jpeg"])
        self.assertEqual(_sources(doc), ["media/img001.jpeg"])

    def test_table_cell_images_are_included(self):
        """[RQ-MD-03] 표 셀 안의 이미지도 본문 등장 순서에 들어간다.

        평탄화되지 않은 데이터 표가 이미지를 담을 수 있다.
        """
        doc, plan = media.assign(_doc(
            _para(_img("rId9")),
            _table([[_cell(_para(_img("rId10")))]]),
            _para(_img("rId11"))), RELS)
        self.assertEqual([name for name, _ in plan],
                         ["img001.png", "img002.png", "img003.jpeg"])
        self.assertEqual(_sources(doc), ["media/img001.png",
                                         "media/img002.png",
                                         "media/img003.jpeg"])

    def test_repeated_rid_shares_one_file(self):
        """[RQ-MD-01] 같은 그림을 두 번 쓰면 파일은 하나다.

        같은 바이트를 두 번 떨구면 추출 결과가 원본 개수와 어긋난다.
        """
        doc, plan = media.assign(
            _doc(_para(_img("rId9")), _para(_img("rId9"))), RELS)
        self.assertEqual(plan, (("img001.png", "word/media/aaa.png"),))
        self.assertEqual(_sources(doc), ["media/img001.png",
                                         "media/img001.png"])

    def test_unknown_rid_is_skipped(self):
        """[RQ-PKG-02] 관계가 없는 그림은 건너뛴다. 터지지 않는다.

        끊어진 관계는 실제 문서에서 나온다. 번호도 소모하지 않는다.
        """
        doc, plan = media.assign(
            _doc(_para(_img("rId99")), _para(_img("rId9"))), RELS)
        self.assertEqual([name for name, _ in plan], ["img001.png"])
        self.assertEqual(_sources(doc), ["", "media/img001.png"])

    def test_document_without_images_is_untouched(self):
        """[RQ-MD-03] 음성 조건 — 그림이 없으면 아무것도 하지 않는다."""
        doc = _doc(_para(model.Run(text="본문")))
        self.assertEqual(media.assign(doc, RELS), (doc, ()))

    def test_is_idempotent(self):
        """[RQ-NM-10 와 같은 성질] 두 번 불러도 같은 결과여야 한다."""
        doc = _doc(_para(_img("rId9")), _para(_img("rId10")))
        once, plan = media.assign(doc, RELS)
        self.assertEqual(media.assign(once, RELS), (once, plan))


class ExtractTest(unittest.TestCase):
    """RQ-MD-01·05 — 바이트 추출. 여기만 디스크를 건드린다."""

    PAYLOAD = {
        "word/media/aaa.png": b"\x89PNG\r\n\x1a\n first",
        "word/media/bbb.png": b"\x89PNG\r\n\x1a\n second",
    }

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.docx = os.path.join(self.tmp, "min.docx")
        with zipfile.ZipFile(self.docx, "w") as zf:
            for part, data in sorted(self.PAYLOAD.items()):
                zf.writestr(part, data)
        self.pkg = package.Package(self.docx)
        self.out = os.path.join(self.tmp, "media")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_bytes_are_copied_verbatim(self):
        """[RQ-MD-01] 추출 파일의 SHA-256 이 묶음 내 원본과 같아야 한다."""
        plan = (("img001.png", "word/media/aaa.png"),
                ("img002.png", "word/media/bbb.png"))
        media.extract(self.pkg, plan, self.out)
        for name, part in plan:
            with open(os.path.join(self.out, name), "rb") as handle:
                written = hashlib.sha256(handle.read()).hexdigest()
            self.assertEqual(
                written, hashlib.sha256(self.PAYLOAD[part]).hexdigest())

    def test_creates_the_output_directory(self):
        """[RQ-MD-01] 없는 디렉터리를 만든다."""
        media.extract(self.pkg, (("img001.png", "word/media/aaa.png"),),
                      os.path.join(self.out, "nested"))
        self.assertTrue(os.path.isfile(
            os.path.join(self.out, "nested", "img001.png")))

    def test_missing_part_is_skipped(self):
        """[RQ-PKG-02] 관계는 있으나 파트가 없는 경우에 터지지 않는다."""
        media.extract(self.pkg, (("img001.png", "word/media/gone.png"),),
                      self.out)
        self.assertFalse(os.path.exists(os.path.join(self.out, "img001.png")))

    def test_empty_plan_writes_nothing(self):
        """[RQ-MD-03] 음성 조건 — 떨굴 것이 없으면 디렉터리도 만들지 않는다."""
        media.extract(self.pkg, (), self.out)
        self.assertFalse(os.path.exists(self.out))

    def test_decorative_images_never_reach_the_plan(self):
        """[RQ-MD-05] 장식 이미지는 파일로 추출하지 않는다.

        media 가 걸러내는 것이 아니라 패스 7 이 이미 뗀 뒤에 돌기 때문이다.
        순서가 보장이므로 여기서 확인한다.
        """
        doc = _doc(_para(model.Run(text="경고"), _img("rId9", px=20)),
                   _para(_img("rId10")))
        _, plan = media.assign(normalize.apply(doc), RELS)
        self.assertEqual([target for _, target in plan],
                         ["word/media/bbb.png"])


if __name__ == "__main__":
    unittest.main()
