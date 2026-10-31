"""입력 형식 검증 단위 테스트 (RQ-PKG-06, AGENTS.md 5 비대상).

`.doc`·`.hwp` 는 AGENTS.md 5 가 비대상으로 선언한 형식이다. 거부 자체가 아니라
**무엇이 틀렸는지 구별되게** 알려 주는 것이 요구사항이다 — 오타 난 경로와 잘못된
형식이 같은 메시지를 내면 사용자가 원인을 못 찾는다.
"""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest
import zipfile

from word2md import package

MAIN = "word/document.xml"
BODY = ('<w:document xmlns:w="http://schemas.openxmlformats.org/'
        'wordprocessingml/2006/main"><w:body/></w:document>')


class ValidateTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _path(self, name):
        return os.path.join(self.tmp, name)

    def _zip(self, name, parts):
        path = self._path(name)
        with zipfile.ZipFile(path, "w") as zf:
            for part, data in sorted(parts.items()):
                zf.writestr(part, data)
        return path

    def _raw(self, name, data):
        path = self._path(name)
        with open(path, "wb") as handle:
            handle.write(data)
        return path

    def _tree(self, name, parts):
        root = self._path(name)
        for part, data in sorted(parts.items()):
            full = os.path.join(root, *part.split("/"))
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w") as handle:
                handle.write(data)
        os.makedirs(root, exist_ok=True)
        return root

    def _message(self, src):
        with self.assertRaises(ValueError) as caught:
            package.validate(src)
        return str(caught.exception)

    # --- 받아들이는 쪽 ---

    def test_accepts_a_docx_package(self):
        """[RQ-PKG-06 · RQ-PKG-01] 정상 묶음은 통과한다."""
        self.assertIsNone(package.validate(
            self._zip("ok.docx", {MAIN: BODY})))

    def test_accepts_an_unpacked_tree(self):
        """[RQ-PKG-06 · RQ-PKG-01] 풀어놓은 디렉터리도 같다."""
        self.assertIsNone(package.validate(self._tree("tree", {MAIN: BODY})))

    def test_accepts_uppercase_extension(self):
        """[RQ-PKG-06] 확장자 대소문자로 거르지 않는다. `.DOCX` 도 워드 문서다."""
        self.assertIsNone(package.validate(
            self._zip("OK.DOCX", {MAIN: BODY})))

    def test_accepts_a_macro_enabled_package(self):
        """[RQ-PKG-06] `.docm` 도 WordprocessingML 이다.

        받아들이는 확장자 목록을 두지 않는 이유다 — 목록을 두면 `.docm`·`.dotx`
        처럼 같은 형식인 것을 이유 없이 거부한다.
        """
        self.assertIsNone(package.validate(
            self._zip("macro.docm", {MAIN: BODY})))

    def test_shape_outranks_the_extension(self):
        """[RQ-PKG-06] 확장자는 **메시지를 위한 단서**일 뿐이다.

        이름이 `.doc` 여도 내용이 WordprocessingML 묶음이면 받아들인다. 비대상인
        것은 `.doc` 라는 **형식**이고 파일 이름이 아니다.
        """
        self.assertIsNone(package.validate(
            self._zip("mislabeled.doc", {MAIN: BODY})))

    # --- 거부하는 쪽. 메시지가 서로 구별되어야 한다 ---

    def test_missing_path_says_so(self):
        """[RQ-PKG-06] 없는 경로와 잘못된 형식이 구별되어야 한다.

        오타 난 파일명이 "형식이 틀렸다"로 보이면 원인을 못 찾는다.
        """
        message = self._message(self._path("nope.docx"))
        self.assertIn("찾을 수 없습니다", message)

    def test_unsupported_format_is_named(self):
        """[RQ-PKG-06 · AGENTS.md 5] 비대상 형식은 이름을 불러 준다."""
        message = self._message(self._raw("a.hwp", b"HWP Document File"))
        self.assertIn(".hwp", message)
        self.assertIn("비대상", message)

    def test_encrypted_package_is_named(self):
        """[RQ-PKG-06] 암호로 보호된 `.docx` 는 zip 이 아니라 OLE2 묶음이다.

        확장자는 `.docx` 라서 단서가 되지 못한다. 서명으로 알아내지 않으면
        "zip 이 아닙니다" 만 내고, 사용자는 다음에 무엇을 할지 모른다.
        """
        message = self._message(self._raw(
            "locked.docx",
            b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 64))
        self.assertIn("암호", message)

    def test_unsupported_extension_is_matched_case_insensitively(self):
        """[RQ-PKG-06] 윈도에서 온 파일은 확장자가 대문자인 경우가 흔하다.

        받아들이는 쪽만 대소문자를 무시하고 거부 메시지 쪽이 빠지면, `.HWP` 가
        이름 없이 "zip 묶음이 아닙니다" 로 떨어진다.
        """
        message = self._message(self._raw("A.HWP", b"HWP Document File"))
        self.assertIn("비대상", message)

    def test_legacy_binary_word_is_named_by_its_extension(self):
        """[RQ-PKG-06 · AGENTS.md 5] `.doc` 은 확장자 쪽이 더 구체적이다.

        OLE2 서명도 걸리지만, 형식 이름을 불러 주는 메시지를 앞세운다.
        """
        message = self._message(self._raw(
            "old.doc",
            b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 64))
        self.assertIn(".doc", message)
        self.assertIn("비대상", message)

    def test_non_zip_file_says_so(self):
        """[RQ-PKG-06] 모르는 확장자이고 zip 도 아닌 경우."""
        message = self._message(self._raw("a.bin", b"not a zip at all"))
        self.assertIn("zip", message)

    def test_zip_without_the_main_part_is_rejected(self):
        """[RQ-PKG-06] 이름만 `.docx` 인 엑셀 묶음은 워드 문서가 아니다.

        모양이 유일한 근거다 — 확장자만 보면 이것을 통과시킨다.
        """
        message = self._message(self._zip(
            "sheet.docx", {"[Content_Types].xml": "<Types/>",
                           "xl/workbook.xml": "<workbook/>"}))
        self.assertIn(MAIN, message)

    def test_empty_directory_is_rejected(self):
        """[RQ-PKG-06] 빈 디렉터리도 같은 이유로 거부한다."""
        self.assertIn(MAIN, self._message(self._tree("empty", {})))

    def test_messages_are_distinct(self):
        """[RQ-PKG-06] 네 가지 실패가 서로 다른 메시지여야 한다.

        같은 메시지를 내면 검증이 있는 것과 없는 것의 차이가 없다.
        """
        messages = {
            self._message(self._path("nope.docx")),
            self._message(self._raw("a.hwp", b"HWP")),
            self._message(self._raw("a.bin", b"junk")),
            self._message(self._zip("sheet.docx", {"xl/workbook.xml": "<x/>"})),
        }
        self.assertEqual(len(messages), 4)

    def test_is_deterministic(self):
        """[AGENTS.md 2.3] 같은 입력이면 같은 메시지여야 한다.

        여러 조건이 걸리는 입력에서 어느 메시지가 나올지 흔들리면 안 된다.
        """
        src = self._raw("both.hwp", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1")
        self.assertEqual(self._message(src), self._message(src))


if __name__ == "__main__":
    unittest.main()
