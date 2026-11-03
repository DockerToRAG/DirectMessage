"""정답지 구조 오라클 (`<CASE>.tree.json`).

정답지의 블록 구조를 **선언**으로 고정한다. 그러지 않으면 구조가 마크다운 문법에
암묵적으로 묻혀 있어, 파서가 조용히 달라져도 `--self-test` 이 통과한다.

주는 것은 파서 정확성의 증명이 아니라 **회귀 잠금 + 계약 명문화**다. 트리를
`mdmodel` 로 생성해 사람이 검토하고 동결하면, 그 뒤로 두 방향이 모두 잡힌다 —
파서가 정답지를 다르게 파싱하는 경우, 정답지가 바뀌었는데 트리를 안 고친 경우.

노드는 문서 순서의 **평면 목록**이다. 마크다운의 `##` 는 컨테이너가 아니므로
헤딩 계층은 `level` 수열에서 유도된다. 하네스가 이미 순차 비교를 하므로 구조도
그에 맞춘다.
"""

from __future__ import annotations

import io
import json
import os
from typing import Any, Dict, List, Optional

from . import mdmodel

SCHEMA = 1
_REQUIRED_KEYS = ("source", "frontmatter", "nodes")

# 구간 검증에서 대조할 글자 수. 길면 줄바꿈·이스케이프 차이에 걸리고,
# 짧으면 우연히 맞는다.
_PROBE_LEN = 16


def _probe(node: Dict[str, Any]) -> str:
    """구간에 실제로 있어야 하는 대표 문자열. 없으면 빈 문자열(검사 생략)."""
    kind = node["kind"]
    if kind in ("heading", "para", "quote"):
        return (node.get("text") or "").split("\n")[0]
    if kind == "image":
        return node.get("src") or ""
    if kind == "list":
        items = node.get("items") or []
        return items[0] if items else ""
    if kind == "table":
        cells = node.get("cells") or []
        return cells[0][0] if cells and cells[0] else ""
    return ""


def _node(block: mdmodel.Block, span: List[int]) -> Dict[str, Any]:
    """`mdmodel.Block` 하나를 선언 노드로 바꾼다."""
    base: Dict[str, Any] = {"kind": block.kind, "lines": span}
    if block.kind == "heading":
        base.update(level=block.level, text=block.text)
    elif block.kind in ("para", "quote"):
        base.update(text=block.text)
    elif block.kind == "list":
        base.update(ordered=bool(block.ordered), items=list(block.items))
    elif block.kind == "table":
        rows = [list(row) for row in block.rows]
        base.update(rows=len(rows), cols=len(rows[0]) if rows else 0,
                    header=not block.header_blank, aligns=list(block.aligns),
                    cells=rows)
    elif block.kind == "image":
        base.update(src=block.src, alt=block.alt)
    elif block.kind == "code":
        base.update(lang=block.lang or "", text=block.text)
    else:
        raise ValueError("알 수 없는 블록 종류: %r" % block.kind)
    return base


def _spans(doc: mdmodel.Doc, text: str) -> List[List[int]]:
    """블록마다 1-based 행 구간을 계산한다.

    `mdmodel.Block.line` 은 시작 행만 담으므로, 끝은 다음 블록 시작 직전까지
    훑어 마지막 비어 있지 않은 행으로 잡는다.
    """
    lines = text.split("\n")
    starts = [block.line for block in doc.blocks]
    out: List[List[int]] = []
    for index, start in enumerate(starts):
        limit = starts[index + 1] - 1 if index + 1 < len(starts) else len(lines)
        end = start
        for candidate in range(min(limit, len(lines)), start - 1, -1):
            if lines[candidate - 1].strip():
                end = candidate
                break
        out.append([start, max(end, start)])
    return out


def emit(doc: mdmodel.Doc, source: str) -> Dict[str, Any]:
    """파싱 결과에서 선언 트리를 만든다. 부트스트랩 1회용."""
    spans = _spans(doc, doc.raw)
    return {
        "schema": SCHEMA,
        "source": source,
        "frontmatter": dict(doc.frontmatter),
        "nodes": [_node(block, span) for block, span in zip(doc.blocks, spans)],
    }


def load(path: str) -> Optional[Dict[str, Any]]:
    """트리 파일을 읽는다. 파일이 없으면 None — 케이스마다 있을 필요는 없다."""
    if not os.path.exists(path):
        return None
    with io.open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("%s: 최상위가 객체가 아닙니다" % path)
    if data.get("schema") != SCHEMA:
        raise ValueError("%s: 스키마 %r 를 모릅니다 (기대 %d)"
                         % (path, data.get("schema"), SCHEMA))
    missing = [key for key in _REQUIRED_KEYS if key not in data]
    if missing:
        raise ValueError("%s: 필수 키 없음 — %s" % (path, ", ".join(missing)))
    return data


def dump(tree: Dict[str, Any], path: str) -> None:
    with io.open(path, "w", encoding="utf-8") as fh:
        json.dump(tree, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def verify_spans(tree: Dict[str, Any], text: str) -> List[str]:
    """선언된 구간이 정답지의 실제 내용을 가리키는지 확인한다.

    드리프트 방어의 핵심이다. 어긋나면 조용히 틀린 채 넘어가는 대신 여기서
    터진다 — `--check-fixtures` 가 docx 와 OOXML 트리에 하는 것과 같은 규율이다.
    """
    lines = text.split("\n")
    errors: List[str] = []
    for index, node in enumerate(tree["nodes"]):
        span = node.get("lines") or []
        if len(span) != 2:
            errors.append("노드 %d (%s): 구간이 [시작, 끝] 형태가 아닙니다 — %r"
                          % (index, node.get("kind"), span))
            continue
        start, end = span
        if not (1 <= start <= end <= len(lines)):
            errors.append("노드 %d (%s): 구간 %d~%d 가 파일 범위(1~%d) 밖입니다"
                          % (index, node.get("kind"), start, end, len(lines)))
            continue
        probe = _probe(node)[:_PROBE_LEN]
        if probe and probe not in "\n".join(lines[start - 1:end]):
            errors.append("노드 %d (%s, 행 %d~%d): 선언된 내용이 그 구간에 "
                          "없습니다 — %r"
                          % (index, node.get("kind"), start, end, probe))
    return errors


def _compare_node(index: int, node: Dict[str, Any],
                  block: mdmodel.Block) -> List[str]:
    where = "노드 %d (행 %d)" % (index, (node.get("lines") or [0])[0])
    if node["kind"] != block.kind:
        return ["%s: 종류 %r != %r" % (where, node["kind"], block.kind)]

    errors: List[str] = []

    def check(label, declared, parsed):
        if declared != parsed:
            errors.append("%s %s: %r != %r" % (where, label, declared, parsed))

    kind = node["kind"]
    if kind == "heading":
        check("헤딩 수준", node["level"], block.level)
        check("헤딩 텍스트", node["text"], block.text)
    elif kind in ("para", "quote"):
        check("텍스트", node["text"], block.text)
    elif kind == "list":
        check("순서 있는 목록 여부", node["ordered"], bool(block.ordered))
        check("목록 항목", list(node["items"]), list(block.items))
    elif kind == "table":
        rows = [list(row) for row in block.rows]
        check("표 행 수", node["rows"], len(rows))
        check("표 열 수", node["cols"], len(rows[0]) if rows else 0)
        check("표 헤더 여부", node["header"], not block.header_blank)
        check("표 정렬", list(node["aligns"]), list(block.aligns))
        check("표 셀", [list(r) for r in node["cells"]], rows)
    elif kind == "image":
        check("이미지 경로", node["src"], block.src)
        check("이미지 대체 텍스트", node["alt"], block.alt)
    elif kind == "code":
        check("코드 언어", node["lang"], block.lang or "")
        check("코드 내용", node["text"], block.text)
    return errors


def compare(tree: Dict[str, Any], doc: mdmodel.Doc) -> List[str]:
    """선언 트리와 파싱 결과를 대조한다. 어긋난 곳을 노드 번호와 행으로 짚는다."""
    errors: List[str] = []

    declared_meta = dict(tree.get("frontmatter") or {})
    if declared_meta != dict(doc.frontmatter):
        for key in sorted(set(declared_meta) | set(doc.frontmatter)):
            if declared_meta.get(key) != doc.frontmatter.get(key):
                errors.append("frontmatter %s: %r != %r"
                              % (key, declared_meta.get(key),
                                 doc.frontmatter.get(key)))

    nodes = tree["nodes"]
    if len(nodes) != len(doc.blocks):
        errors.append("노드 수: 선언 %d != 파싱 %d"
                      % (len(nodes), len(doc.blocks)))
    for index, (node, block) in enumerate(zip(nodes, doc.blocks)):
        errors.extend(_compare_node(index, node, block))
    return errors
