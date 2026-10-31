"""OOXML 묶음 읽기.

`.docx`(zip 파일)와 풀어놓은 디렉터리를 같은 인터페이스로 읽는다. 분석은
보통 펼쳐놓은 트리를 쓰고 채점은 docx 를 쓰므로, 두 입력이 같게 읽히는 것이
전제다.

입력 문서는 신뢰할 수 없는 데이터로 취급한다. 묶음 밖을 가리키는 경로는
읽지 않는다 — 디렉터리 입력에서는 곧바로 외부 파일 유출이 된다.
"""

from __future__ import annotations

import os
import posixpath
import xml.etree.ElementTree as ET
import zipfile
from typing import Dict, Optional


def _safe(part: str) -> str:
    """묶음 기준 경로로 정규화한다. 묶음 밖으로 나가면 거부한다."""
    if part.startswith("/") or os.path.isabs(part):
        raise ValueError("절대 경로는 묶음 파트가 아닙니다: %s" % part)
    norm = posixpath.normpath(part)
    if norm == ".." or norm.startswith("../"):
        raise ValueError("묶음 밖을 가리키는 경로입니다: %s" % part)
    return norm


# WordprocessingML 묶음임을 판정하는 유일한 근거. 확장자가 아니다.
MAIN_PART = "word/document.xml"

# 비대상 입력 형식 (AGENTS.md 5). **메시지를 위한 단서일 뿐**이고 대상 여부를
# 정하지 않는다 — 모양이 맞으면 이름이 `.doc` 여도 받아들인다. 비대상인 것은
# `.doc` 라는 형식이고 파일 이름이 아니다.
UNSUPPORTED_SUFFIXES = {
    ".doc": "워드 97-2003 이진 형식",
    ".dot": "워드 97-2003 서식 파일",
    ".hwp": "한글 이진 형식",
    ".hwpx": "한글 묶음 형식",
    ".rtf": "서식 있는 텍스트",
    ".odt": "오픈도큐먼트 텍스트",
    ".pages": "애플 페이지스",
    ".pdf": "PDF",
    ".xlsx": "엑셀 묶음",
    ".pptx": "파워포인트 묶음",
    ".txt": "일반 텍스트",
    ".md": "마크다운",
}

# OLE2 복합 문서 서명. 구형 `.doc` 와 **암호로 보호된 `.docx`** 가 같은 서명을
# 쓴다. 둘 다 zip 이 아니라서 "zip 이 아닙니다" 만 내면 다음에 무엇을 할지
# 알려 주지 못한다.
_OLE2_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"


def _has_main_part(src: str) -> bool:
    """`word/document.xml` 이 있는지만 본다. 읽지는 않는다."""
    if os.path.isdir(src):
        return os.path.isfile(os.path.join(src, *MAIN_PART.split("/")))
    if not zipfile.is_zipfile(src):
        return False
    try:
        with zipfile.ZipFile(src) as bundle:
            return MAIN_PART in bundle.namelist()
    except (zipfile.BadZipFile, OSError):
        return False


def _magic(src: str) -> bytes:
    try:
        with open(src, "rb") as handle:
            return handle.read(len(_OLE2_MAGIC))
    except OSError:
        return b""


def validate(src: str) -> None:
    """입력이 변환 대상인지 본다. 아니면 `ValueError` 를 올린다 (RQ-PKG-06).

    판정 근거는 **묶음의 모양**(`word/document.xml` 의 존재)이다. 확장자는 거부
    메시지를 구체적으로 쓰기 위한 단서로만 본다. 받아들이는 확장자 목록을 두지
    않는 이유는 `.docm`·`.dotx` 처럼 같은 형식인 것을 이유 없이 거부하기
    때문이다.

    실패 메시지는 서로 구별되어야 한다. 오타 난 경로와 비대상 형식이 같은
    메시지를 내면 검증이 있는 것과 없는 것의 차이가 없다.

    내용을 파싱하지 않는다 — 신뢰할 수 없는 입력이므로(RQ-NF-05) 여기서는
    파트 목록만 본다.
    """
    if not os.path.exists(src):
        raise ValueError("입력을 찾을 수 없습니다: %s" % src)
    if _has_main_part(src):
        return
    if os.path.isdir(src):
        raise ValueError(
            "WordprocessingML 묶음이 아닙니다 — %s 가 없습니다: %s"
            % (MAIN_PART, src))
    if not os.path.isfile(src):
        raise ValueError("파일도 디렉터리도 아닙니다: %s" % src)

    suffix = os.path.splitext(src)[1].lower()
    if suffix in UNSUPPORTED_SUFFIXES:
        raise ValueError(
            "%s 는 비대상 형식입니다 (%s). `.docx` 로 다시 저장한 뒤 "
            "시도하십시오: %s" % (suffix, UNSUPPORTED_SUFFIXES[suffix], src))
    if _magic(src) == _OLE2_MAGIC:
        raise ValueError(
            "구형 워드 이진 형식이거나 암호로 보호된 문서입니다. 암호를 해제하고 "
            "`.docx` 로 저장한 뒤 다시 시도하십시오: %s" % src)
    if not zipfile.is_zipfile(src):
        raise ValueError("zip 묶음이 아닙니다: %s" % src)
    raise ValueError(
        "WordprocessingML 묶음이 아닙니다 — %s 가 없습니다: %s"
        % (MAIN_PART, src))


class Package:
    """OOXML 묶음. 생성자에 zip 파일 경로 또는 디렉터리 경로를 준다."""

    def __init__(self, src: str):
        self.src = src
        if os.path.isdir(src):
            self._zip = None
        elif os.path.isfile(src) and zipfile.is_zipfile(src):
            self._zip = zipfile.ZipFile(src)
        else:
            raise ValueError("docx 파일도 OOXML 디렉터리도 아닙니다: %s" % src)

    def read(self, part: str) -> Optional[bytes]:
        """파트의 바이트를 변형 없이 돌려준다. 파트가 없으면 None.

        파트 부재는 정상이다 — 목록이 없는 문서에는 numbering.xml 이 없다.
        """
        norm = _safe(part)
        if self._zip is not None:
            try:
                return self._zip.read(norm)
            except KeyError:
                return None
        path = os.path.join(self.src, *norm.split("/"))
        if not os.path.isfile(path):
            return None
        with open(path, "rb") as fh:
            return fh.read()

    def rels(self, part: str) -> Dict[str, str]:
        """파트의 관계를 `관계 식별자 -> 대상` 으로 돌려준다.

        내부 관계의 Target 은 파트가 있는 디렉터리 기준 상대 경로이므로 묶음
        기준 경로로 풀어 준다. 외부 관계(`TargetMode="External"`)는 URL 이므로
        그대로 둔다. 관계 파일이 없으면 빈 매핑이다.
        """
        norm = _safe(part)
        base, name = posixpath.split(norm)
        data = self.read(posixpath.join(base, "_rels", name + ".rels"))
        if data is None:
            return {}
        out: Dict[str, str] = {}
        for rel in ET.fromstring(data):
            rid = rel.get("Id")
            target = rel.get("Target", "")
            if rel.get("TargetMode") == "External":
                out[rid] = target
            else:
                out[rid] = _safe(posixpath.join(base, target))
        return out
