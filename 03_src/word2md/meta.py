"""frontmatter 메타데이터 추출.

패스가 아니다. 머리말 파트와 입력 파일명이 필요한데 둘 다 IR 에 없다. 패스
**뒤**에 돈다 — 본문 메타 문단의 텍스트가 정규화(패스 9)를 거친 뒤여야 하고,
제목 판정도 패스 0 이 먼저 돌아야 한다.

**본문 문단을 지우지 않는다** (RQ-MT-03). frontmatter 는 복제이고, 원문 문단은
사람이 읽는 문맥이자 청킹 단위다. 머리말·꼬리말은 리더가 아예 읽지 않으므로
여기서 따로 지울 것도 없다 (F28·F29).
"""

from __future__ import annotations

import dataclasses
import os
import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Tuple

from . import model, package

_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

# 본문 메타 문단의 라벨. `features.md` F02 가 세 개를 명시한다 — 여기서 새로
# 정하는 것이 아니다. 아는 라벨만 보고 나머지는 건드리지 않는다.
_LABELS = (
    ("문서번호", "doc_id"),
    ("개정", "revision"),
    ("작성일", "issued"),
)

# 개정 값의 접두어는 콜론 **뒤**, 즉 값 안에 붙어 있다 (`개정: Rev. 1.2`).
# 정답지가 `revision: "1.2"` 를 요구하므로 떼어낸다 (RQ-MT-06).
#
# **첫 숫자가 나오기 전까지**를 지운다 (결정 D-14). `Rev\.?` 만 떼면 `v2.0`·
# `Ver 3.1`·`개정 1.2` 가 남고, 그렇다고 접두어 목록을 늘리면 문서마다 항목을
# 끼워넣는 과적합이 된다. 영문자만 지우는 규칙은 한글 접두어를 놓친다.
_REVISION_PREFIX = re.compile(r"^\D*")

# 숫자가 하나도 없으면 접두어 제거를 건너뛴다 — `Rev. A` 처럼 문자로 된 개정
# 표기가 통째로 빈 값이 되는 것을 막는다.
_HAS_DIGIT = re.compile(r"\d")

# 본문 메타 문단에서 `라벨: 값` 짝을 가르는 구분자.
_FIELD_SPLIT = "|"

# 머리말 안에서 분류를 가르는 구분자와, 버리는 괄호 이후 (결정 D-06).
# 본문 쪽과 값이 같지만 **무관한 정책**이므로 상수를 나눠 둔다.
_HEADER_SPLIT = "|"
_PARENTHETICAL = re.compile(r"\(.*$", re.DOTALL)

# 본문에 적용되는 머리말을 고르는 우선순위. OOXML 은 `w:sectPr` 의
# `w:headerReference w:type` 으로 이것을 **선언**한다 (`default`=본문,
# `first`=표지, `even`=짝수 쪽). 파일명 순서는 근거가 아니다.
_HEADER_PRIORITY = ("default", "first", "even")

# 머리말 파트. 쪽마다 다른 머리말이 있을 수 있어 여러 개다.
_HEADER_PART = re.compile(r"^word/header\d*\.xml$")


def _source_file(src: str) -> str:
    """입력 파일명 (RQ-MT-02).

    풀어놓은 OOXML 디렉터리는 묶음을 푼 형태이므로 묶음 이름을 되돌린다
    (결정 D-11). 이것이 없으면 `RQ-CLI-01`("두 경로에서 동일 출력")이 깨진다 —
    하네스가 변환기를 `{ooxml}` 로 부르므로 실제로 타는 경로다.
    """
    name = os.path.basename(os.path.normpath(src))
    if os.path.isdir(src):
        return name + ".docx"
    return name


def _title(doc: model.Document) -> str:
    """`Title` 스타일 문단의 텍스트 (RQ-MT-01).

    근거는 `level` 이 아니라 스타일 증거다. 수준은 패스의 판정이고, 제목이라는
    선언은 스타일에 있다.
    """
    for block in doc.blocks:
        if not isinstance(block, model.Paragraph):
            continue
        for name in (block.style_name, block.style):
            if "".join(name.lower().split()) == "title":
                return block.text.strip()
    return ""


def _body_fields(doc: model.Document) -> Dict[str, str]:
    """본문 메타 문단에서 `라벨: 값` 짝을 뽑는다 (RQ-MT-03, F02).

    문단을 통째로 찾지 않고 조각마다 라벨을 본다 — 메타가 한 문단에 모여 있다는
    보장이 없기 때문이다. 다만 **구분자는 `|` 하나만 안다**. 쉼표로 가른 문서에서는
    첫 라벨의 값에 뒤가 딸려 들어온다 (알려진 한계, RQ-MT-03 항 참조).

    같은 라벨이 두 번 나오면 **먼저 나온 것이 이긴다.** 개정 이력 표처럼 같은
    라벨이 뒤에 또 나오는 문서에서 값이 뒤집히지 않게 한다.
    """
    found: Dict[str, str] = {}
    for block in doc.blocks:
        if not isinstance(block, model.Paragraph):
            continue
        for chunk in block.text.split(_FIELD_SPLIT):
            label, sep, value = chunk.partition(":")
            if not sep:
                continue
            label = label.strip()
            for known, field in _LABELS:
                if label != known or field in found:
                    continue
                value = value.strip()
                if field == "revision" and _HAS_DIGIT.search(value):
                    value = _REVISION_PREFIX.sub("", value).strip()
                if value:
                    found[field] = value
    return found


def _parse(data: bytes) -> Optional[ET.Element]:
    """깨진 XML 은 `None` 으로 떨군다.

    `ElementTree.ParseError` 는 `SyntaxError` 의 하위여서 명령행의
    `except (ValueError, OSError)` 에 걸리지 않고 트레이스백으로 터진다. 머리말은
    부가 정보이므로 끊어진 관계와 같은 논리로 건너뛴다 (RQ-PKG-02).
    """
    try:
        return ET.fromstring(data)
    except ET.ParseError:
        return None


def _part_text(data: bytes) -> str:
    root = _parse(data)
    if root is None:
        return ""
    return "".join(node.text or "" for node in root.iter(_W + "t"))


def _header_targets(pkg: package.Package) -> List[str]:
    """본문에 적용되는 머리말 파트를 우선순위대로 돌려준다.

    근거는 `w:sectPr` 의 `w:headerReference w:type` 이다 — 문서가 스스로 선언한
    것이므로 파일명 순서보다 앞선다. 실제로 `header1.xml` 이 표지용(`first`)이고
    `header2.xml` 이 본문용(`default`)인 배치가 흔하고, 파일명으로 고르면 표지
    머리말에서 분류를 뽑아 틀린 값을 낸다.

    같은 우선순위 안에서는 **등장 순서**로 고정한다. 선언이 아예 없으면 파일명
    순서로 떨어진다 — 근거는 없지만 결정적이어야 한다 (AGENTS.md 2.3).
    """
    rels = pkg.rels("word/document.xml")
    declared: List[Tuple[int, int, str]] = []
    data = pkg.read("word/document.xml")
    root = _parse(data) if data is not None else None
    if root is not None:
        for order, node in enumerate(root.iter(_W + "headerReference")):
            target = rels.get(node.get(_R + "id", ""), "")
            if not _HEADER_PART.match(target):
                continue
            kind = node.get(_W + "type", "")
            rank = (_HEADER_PRIORITY.index(kind) if kind in _HEADER_PRIORITY
                    else len(_HEADER_PRIORITY))
            declared.append((rank, order, target))
    if declared:
        return [target for _, _, target in sorted(declared)]
    return sorted(target for target in rels.values()
                  if _HEADER_PART.match(target))


def _classification(pkg: package.Package) -> str:
    """머리말에서 분류를 뽑는다 (RQ-MT-04, F28, 결정 D-06).

    괄호 이후(`(Confidential)`)를 버리고 앞뒤 공백을 떼어내는 것은 D-06 이
    확정한 정책이다.

    **어느 조각이 분류인지는 명세에 없다.** 머리말이 `제목 | 분류` 꼴이라고 보고
    마지막 조각을 쓰는데, 이 규칙의 근거는 D-06 에도 RQ-MT-04 에도 없다. 구분자가
    없는 머리말에서는 제목 전체가 분류로 나온다 (알려진 결함, RQ-MT-04 항 참조).

    어느 머리말을 보는지는 `_header_targets` 가 정한다. 깨진 파트는 건너뛰고
    다음 머리말을 본다.
    """
    for target in _header_targets(pkg):
        data = pkg.read(target)
        if data is None:
            continue
        text = _part_text(data)
        chunks = [chunk for chunk in text.split(_HEADER_SPLIT) if chunk.strip()]
        if not chunks:
            continue
        return _PARENTHETICAL.sub("", chunks[-1]).strip()
    return ""


def collect(doc: model.Document, pkg: package.Package,
            src: str) -> model.Document:
    """`Meta` 를 채운 문서를 돌려준다. 블록은 그대로 둔다 (RQ-MT-03)."""
    fields = _body_fields(doc)
    return dataclasses.replace(doc, meta=model.Meta(
        source_file=_source_file(src),
        doc_title=_title(doc),
        doc_id=fields.get("doc_id", ""),
        revision=fields.get("revision", ""),
        issued=fields.get("issued", ""),
        classification=_classification(pkg)))
