"""package.py 단위 테스트.

픽스처에 의존하지 않는다 (AGENTS.md 6.2). 최소 묶음을 테스트 코드에서
zipfile 로 만들고, 같은 내용을 디렉터리로도 펼쳐 두 입력이 동일하게
읽히는지 본다.
"""

from __future__ import annotations

import os
import tempfile
import unittest
import zipfile

from word2md import package

RELS_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
IMAGE_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"
LINK_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"
LINK_URL = "https://spec.commonmark.org/0.31.2/"

# 최소 묶음. 실제 픽스처의 구조만 흉내낸다.
PARTS = {
    "[Content_Types].xml": b"<Types/>",
    "word/document.xml": "<w:document><w:body/></w:document>".encode("utf-8"),
    "word/_rels/document.xml.rels": (
        '<Relationships xmlns="%s">'
        '<Relationship Id="rId9" Type="%s" Target="media/pic.png"/>'
        '<Relationship Id="rId20" Type="%s" Target="%s" TargetMode="External"/>'
        "</Relationships>" % (RELS_NS, IMAGE_TYPE, LINK_TYPE, LINK_URL)
    ).encode("utf-8"),
    "word/media/pic.png": b"\x89PNG\r\n\x1a\n",
}


def _write_zip(path, parts):
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in parts.items():
            zf.writestr(name, data)


def _write_dir(root, parts):
    for name, data in parts.items():
        dest = os.path.join(root, *name.split("/"))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as fh:
            fh.write(data)


class PackageTestBase(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name
        self.addCleanup(self._tmp.cleanup)
        self.docx = os.path.join(self.tmp, "sample.docx")
        self.tree = os.path.join(self.tmp, "sample")
        _write_zip(self.docx, PARTS)
        _write_dir(self.tree, PARTS)


class ReadTest(PackageTestBase):

    def test_zip_and_directory_are_equivalent(self):
        """[RQ-PKG-01] 두 입력 형태가 같은 바이트를 돌려줘야 한다.

        분석은 펼쳐놓은 트리를, 채점은 docx 를 쓰므로 둘이 어긋나면
        서로 다른 문서를 보게 된다.
        """
        for part in PARTS:
            self.assertEqual(package.Package(self.docx).read(part),
                             package.Package(self.tree).read(part),
                             "%s 의 내용이 두 입력에서 다르다" % part)

    def test_read_returns_exact_bytes(self):
        """[RQ-PKG-01] 이미지 바이트가 변형되면 안 된다 (RQ-MD-01 의 토대)."""
        self.assertEqual(package.Package(self.docx).read("word/media/pic.png"),
                         PARTS["word/media/pic.png"])

    def test_missing_part_returns_none(self):
        """[RQ-PKG-02] 없는 파트는 예외가 아니라 None 이다.

        numbering.xml 이 없는 문서도 정상 입력이다.
        """
        for src in (self.docx, self.tree):
            self.assertIsNone(package.Package(src).read("word/numbering.xml"))


class RelsTest(PackageTestBase):

    def test_rid_maps_to_part_path(self):
        """[RQ-PKG-03] 관계 식별자를 묶음 기준 경로로 풀어야 한다.

        Target 은 파트가 있는 디렉터리 기준 상대 경로다.
        """
        for src in (self.docx, self.tree):
            rels = package.Package(src).rels("word/document.xml")
            self.assertEqual(rels["rId9"], "word/media/pic.png")

    def test_external_target_keeps_url(self):
        """[RQ-PKG-04] TargetMode=External 은 URL 을 그대로 둔다 (F27)."""
        for src in (self.docx, self.tree):
            rels = package.Package(src).rels("word/document.xml")
            self.assertEqual(rels["rId20"], LINK_URL)

    def test_missing_rels_returns_empty(self):
        """[RQ-PKG-02] 관계 파일이 없으면 빈 매핑이다."""
        self.assertEqual(package.Package(self.docx).rels("word/styles.xml"), {})


class EscapeTest(PackageTestBase):
    """[RQ-PKG-05] 입력 문서는 신뢰할 수 없는 데이터다 (RQ-NF-05)."""

    def test_parent_traversal_is_rejected(self):
        """[RQ-PKG-05 · RQ-NF-05] 디렉터리 입력에서 묶음 밖 파일을 읽어낼 수 있으면 안 된다."""
        secret = os.path.join(self.tmp, "secret.txt")
        with open(secret, "wb") as fh:
            fh.write(b"CONFIDENTIAL")
        with self.assertRaises(ValueError):
            package.Package(self.tree).read("../secret.txt")

    def test_absolute_path_is_rejected(self):
        """[RQ-PKG-05 · RQ-NF-05] 절대 경로는 묶음 파트가 아니다."""
        for src in (self.docx, self.tree):
            with self.assertRaises(ValueError):
                package.Package(src).read("/etc/hosts")

    def test_escaping_zip_entry_is_rejected(self):
        """[RQ-PKG-05 · RQ-NF-05] `../` 를 담은 엔트리를 가진 조작된 docx."""
        rigged = os.path.join(self.tmp, "rigged.docx")
        _write_zip(rigged, dict(PARTS, **{"../evil.xml": b"<evil/>"}))
        with self.assertRaises(ValueError):
            package.Package(rigged).read("../evil.xml")

    def test_escaping_rel_target_is_rejected(self):
        """[RQ-PKG-05 · RQ-NF-05] 관계의 Target 이 묶음 밖을 가리키는 경우."""
        parts = dict(PARTS)
        parts["word/_rels/document.xml.rels"] = (
            '<Relationships xmlns="%s">'
            '<Relationship Id="rId9" Type="%s" Target="../../../etc/hosts"/>'
            "</Relationships>" % (RELS_NS, IMAGE_TYPE)
        ).encode("utf-8")
        rigged = os.path.join(self.tmp, "rigged2.docx")
        _write_zip(rigged, parts)
        with self.assertRaises(ValueError):
            package.Package(rigged).rels("word/document.xml")


if __name__ == "__main__":
    unittest.main()
