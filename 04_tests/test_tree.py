"""spec.tree.json 오라클 단위 테스트.

이 오라클의 목적은 파서 정확성의 증명이 아니라 **회귀 잠금 + 계약 명문화**다.
트리는 `mdmodel.py` 로 생성해 사람이 검토하고 동결한다. 그 뒤로 (가) 파서가
정답지를 다르게 파싱하면 잡히고, (나) 정답지 구조가 바뀌었는데 트리를 안 고치면
잡힌다.

**탐지 테스트가 이 파일의 핵심이다.** "현재 맞는다"만 확인하면 비교 함수가 늘 빈
목록을 돌려줘도 통과한다 — 교체 대상인 기존 `--self-test` 이 빠진 함정과 같다.
"""

from __future__ import annotations

import copy
import io
import json
import os
import tempfile
import unittest

from harness import mdmodel, tree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLDEN = os.path.join(ROOT, "00_test", "L1_naive_spec.golden.md")
TREE = os.path.join(ROOT, "00_test", "L1_naive_spec.tree.json")

# 실측 블록 구성 (golden.md 64블록).
EXPECTED_KINDS = {"heading": 15, "para": 32, "table": 6,
                  "image": 6, "list": 4, "quote": 1}


class TreeTestBase(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not os.path.exists(GOLDEN):
            raise unittest.SkipTest("정답지가 없습니다")
        with io.open(GOLDEN, encoding="utf-8") as handle:
            cls.text = handle.read()
        cls.doc = mdmodel.parse(cls.text)
        cls.tree = tree.emit(cls.doc, os.path.basename(GOLDEN))

    def broken(self, mutate):
        """트리 사본을 망가뜨려 돌려준다. 탐지 테스트용."""
        copied = copy.deepcopy(self.tree)
        mutate(copied)
        return copied


class EmitTest(TreeTestBase):

    def test_schema_and_source(self):
        """[RQ-OR-01] 스키마 버전과 출처를 적는다."""
        self.assertEqual(self.tree["schema"], tree.SCHEMA)
        self.assertEqual(self.tree["source"], "L1_naive_spec.golden.md")

    def test_node_count_and_kinds(self):
        """[RQ-OR-01] 정답지의 64블록이 문서 순서 평면 목록으로 들어간다."""
        nodes = self.tree["nodes"]
        self.assertEqual(len(nodes), 64)
        counts = {}
        for node in nodes:
            counts[node["kind"]] = counts.get(node["kind"], 0) + 1
        self.assertEqual(counts, EXPECTED_KINDS)

    def test_frontmatter(self):
        """[RQ-OR-01] frontmatter 6키. 쪽수는 D-01 로 제외됐다."""
        self.assertEqual(list(self.tree["frontmatter"]),
                         ["source_file", "doc_title", "doc_id",
                          "revision", "issued", "classification"])
        self.assertNotIn("page_count", self.tree["frontmatter"])

    def test_every_node_has_a_span(self):
        """[RQ-OR-02] 구간 없는 노드가 있으면 드리프트를 못 잡는다."""
        for index, node in enumerate(self.tree["nodes"]):
            span = node.get("lines")
            self.assertIsInstance(span, list, "노드 %d" % index)
            self.assertEqual(len(span), 2, "노드 %d" % index)
            self.assertLessEqual(span[0], span[1], "노드 %d" % index)

    def test_table_nodes_declare_cells(self):
        """[RQ-OR-01] 표 셀 내용을 선언한다. 안 하면 텍스트 층이 무검증이다."""
        tables = [n for n in self.tree["nodes"] if n["kind"] == "table"]
        self.assertEqual(len(tables), 6)
        shapes = [(t["rows"], t["cols"]) for t in tables]
        self.assertEqual(shapes, [(5, 2), (6, 3), (6, 5), (3, 3), (3, 3), (4, 3)])
        for table in tables:
            self.assertEqual(len(table["cells"]), table["rows"])
            self.assertEqual(len(table["aligns"]), table["cols"])

    def test_json_round_trip(self):
        """[RQ-OR-01] 파일로 쓰고 읽어도 같아야 한다."""
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "t.tree.json")
            with io.open(path, "w", encoding="utf-8") as fh:
                json.dump(self.tree, fh, ensure_ascii=False, indent=2)
            self.assertEqual(tree.load(path), self.tree)


class SpanTest(TreeTestBase):

    def test_spans_point_at_declared_content(self):
        """[RQ-OR-02] 선언된 행에 선언된 내용이 실제로 있어야 한다."""
        self.assertEqual(tree.verify_spans(self.tree, self.text), [])

    def test_drift_by_one_line_is_detected(self):
        """[RQ-OR-02] 한 행만 밀려도 잡아야 한다.

        `mdmodel.Block.line` 이 0-based 였던 결함이 이 검사로 드러난다.
        """
        def shift(copied):
            copied["nodes"][0]["lines"] = [
                copied["nodes"][0]["lines"][0] + 1,
                copied["nodes"][0]["lines"][1] + 1]
        errors = tree.verify_spans(self.broken(shift), self.text)
        self.assertTrue(errors, "1행 드리프트를 놓쳤다")
        self.assertIn("0", errors[0], "노드 번호가 메시지에 없다")

    def test_out_of_range_span_is_detected(self):
        """[RQ-OR-02] 파일 밖을 가리키는 구간."""
        errors = tree.verify_spans(
            self.broken(lambda c: c["nodes"][5].update(lines=[9999, 9999])),
            self.text)
        self.assertTrue(errors)

    def test_out_of_range_span_without_probe_is_detected(self):
        """[RQ-OR-02] 대조할 내용이 없는 노드의 구간도 검사해야 한다.

        내용이 있으면 범위 밖 구간은 빈 문자열이 되어 내용 검사가 대신 잡는다.
        그래서 범위 검사가 유일한 방어가 되는 경우는 대조 문자열이 없는
        노드다 — 변이 검사에서 놓쳤던 구멍이다.
        """
        minimal = {"schema": tree.SCHEMA, "source": "x", "frontmatter": {},
                   "nodes": [{"kind": "code", "lang": "", "text": "",
                              "lines": [9999, 9999]}]}
        self.assertTrue(tree.verify_spans(minimal, self.text),
                        "범위 검사가 작동하지 않는다")

    def test_reversed_span_is_detected(self):
        """[RQ-OR-02] 끝이 시작보다 앞인 구간."""
        minimal = {"schema": tree.SCHEMA, "source": "x", "frontmatter": {},
                   "nodes": [{"kind": "code", "lang": "", "text": "",
                              "lines": [20, 10]}]}
        self.assertTrue(tree.verify_spans(minimal, self.text))

    def test_removed_content_is_detected(self):
        """[RQ-OR-02] 선언된 내용이 그 행에서 사라지면 잡아야 한다."""
        edited = self.text.replace("## 1. 개요", "## 다른 제목")
        self.assertTrue(tree.verify_spans(self.tree, edited))

    def test_appended_text_is_left_to_compare(self):
        """[RQ-OR-02 · RQ-OR-03] 책임 분리를 명시한다.

        구간 검증은 "선언된 내용이 그 행에 있는가"를 본다. 글자가 덧붙은
        경우는 부분 문자열이 여전히 맞으므로 통과한다 — 내용 동등성은
        `compare` 가 맡는다. 이렇게 나눠야 구간 검증이 마크다운 문법 제거를
        재구현하지 않는다.
        """
        edited = self.text.replace("## 1. 개요", "## 1. 개요(수정)")
        self.assertEqual(tree.verify_spans(self.tree, edited), [],
                         "구간 검증이 내용 동등성까지 보려 한다")
        self.assertTrue(tree.compare(self.tree, mdmodel.parse(edited)),
                        "대조가 덧붙은 글자를 놓쳤다")


class CompareTest(TreeTestBase):
    """선언 대 파싱 결과. 각 탐지 테스트가 비교 항목 하나씩을 지킨다."""

    def test_current_state_matches(self):
        """[RQ-OR-03] 지금은 선언과 파싱이 일치한다."""
        self.assertEqual(tree.compare(self.tree, self.doc), [])

    def test_node_count_mismatch(self):
        """[RQ-OR-03] 노드가 사라지면 잡아야 한다."""
        self.assertTrue(tree.compare(
            self.broken(lambda c: c["nodes"].pop(3)), self.doc))

    def test_trailing_node_missing_is_detected(self):
        """[RQ-OR-03] **마지막** 노드가 빠진 경우.

        중간 노드를 빼면 뒤쪽이 밀려 내용 불일치가 대량 발생하므로 수 검사가
        없어도 오류가 난다. 마지막을 빼면 `zip` 이 잘려 나머지는 전부 맞으므로
        노드 수 비교만이 잡을 수 있다 — 변이 검사에서 실제로 놓쳤던 구멍이다.
        """
        errors = tree.compare(self.broken(lambda c: c["nodes"].pop()), self.doc)
        self.assertTrue(errors, "노드 수 비교가 작동하지 않는다")
        self.assertTrue(any("노드 수" in e for e in errors), errors[:3])

    def test_kind_mismatch(self):
        """[RQ-OR-03] 블록 종류가 바뀌면 잡아야 한다 (헤딩이 문단이 되는 등)."""
        def swap(copied):
            copied["nodes"][0]["kind"] = "para"
        self.assertTrue(tree.compare(self.broken(swap), self.doc))

    def test_heading_level_mismatch(self):
        """[RQ-OR-03 · F03] 구조 점수의 근거다."""
        def bump(copied):
            node = next(n for n in copied["nodes"] if n["kind"] == "heading")
            node["level"] += 1
        self.assertTrue(tree.compare(self.broken(bump), self.doc))

    def test_heading_text_mismatch(self):
        """[RQ-OR-03 · F03] 헤딩 텍스트는 구조 점수의 비교 키다."""
        def edit(copied):
            node = next(n for n in copied["nodes"] if n["kind"] == "heading")
            node["text"] = node["text"] + " 수정"
        self.assertTrue(tree.compare(self.broken(edit), self.doc))

    def test_table_shape_mismatch(self):
        """[RQ-OR-03 · F11 · F12] 표 행렬 크기가 블록 점수에 들어간다."""
        def shrink(copied):
            node = next(n for n in copied["nodes"] if n["kind"] == "table")
            node["cols"] = node["cols"] + 1
        self.assertTrue(tree.compare(self.broken(shrink), self.doc))

    def test_table_align_mismatch(self):
        """[RQ-OR-03 · F13] 정렬 보존이 블록 점수에 들어간다."""
        def flip(copied):
            node = next(n for n in copied["nodes"]
                        if n["kind"] == "table" and "center" in n["aligns"])
            node["aligns"] = ["none"] * len(node["aligns"])
        self.assertTrue(tree.compare(self.broken(flip), self.doc))

    def test_table_cell_mismatch(self):
        """[RQ-OR-03] 셀 내용까지 봐야 텍스트 층이 검증된다."""
        def edit(copied):
            node = next(n for n in copied["nodes"] if n["kind"] == "table")
            node["cells"][1][0] = "바뀐 값"
        self.assertTrue(tree.compare(self.broken(edit), self.doc))

    def test_list_item_count_mismatch(self):
        """[RQ-OR-03 · F07] 목록 항목 수가 블록 점수에 들어간다."""
        def drop(copied):
            node = next(n for n in copied["nodes"] if n["kind"] == "list")
            node["items"] = node["items"][:-1]
        self.assertTrue(tree.compare(self.broken(drop), self.doc))

    def test_list_item_text_mismatch(self):
        """[RQ-OR-03] 항목 수만 보면 내용 변경을 놓친다."""
        def edit(copied):
            node = next(n for n in copied["nodes"] if n["kind"] == "list")
            node["items"][0] = "바뀐 항목"
        self.assertTrue(tree.compare(self.broken(edit), self.doc))

    def test_list_ordered_mismatch(self):
        """[RQ-OR-03 · F09 · F10] 기호 목록과 번호 목록의 구분."""
        def flip(copied):
            node = next(n for n in copied["nodes"] if n["kind"] == "list")
            node["ordered"] = not node["ordered"]
        self.assertTrue(tree.compare(self.broken(flip), self.doc))

    def test_image_src_mismatch(self):
        """[RQ-OR-03 · D-04] 이미지 파일명 규약을 지킨다."""
        def edit(copied):
            node = next(n for n in copied["nodes"] if n["kind"] == "image")
            node["src"] = "media/other.png"
        self.assertTrue(tree.compare(self.broken(edit), self.doc))

    def test_image_alt_mismatch(self):
        """[RQ-OR-03 · F19] 캡션을 alt 로 복제하는 규약."""
        def edit(copied):
            node = next(n for n in copied["nodes"] if n["kind"] == "image")
            node["alt"] = ""
        self.assertTrue(tree.compare(self.broken(edit), self.doc))

    def test_para_text_mismatch(self):
        """[RQ-OR-03] 문단 본문이 텍스트 층의 비교 대상이다."""
        def edit(copied):
            node = next(n for n in copied["nodes"] if n["kind"] == "para")
            node["text"] = node["text"] + " 꼬리"
        self.assertTrue(tree.compare(self.broken(edit), self.doc))

    def test_frontmatter_mismatch(self):
        """[RQ-OR-03 · RQ-MT-06] frontmatter 도 계약이다."""
        self.assertTrue(tree.compare(
            self.broken(lambda c: c["frontmatter"].update(revision="9.9")),
            self.doc))

    def test_frontmatter_extra_key(self):
        """[RQ-OR-03 · D-01] `page_count` 가 되살아나면 잡아야 한다."""
        self.assertTrue(tree.compare(
            self.broken(lambda c: c["frontmatter"].update(page_count="5")),
            self.doc))

    def test_message_names_node_and_line(self):
        """[RQ-OR-04] 불일치를 노드 번호와 행으로 짚어야 쓸모가 있다."""
        def bump(copied):
            copied["nodes"][2]["level"] = 6
        errors = tree.compare(self.broken(bump), self.doc)
        self.assertTrue(errors)
        joined = " ".join(errors)
        self.assertIn("2", joined, "노드 번호가 없다")
        line = self.tree["nodes"][2]["lines"][0]
        self.assertIn(str(line), joined, "행 번호가 없다")


class LoadTest(unittest.TestCase):

    def test_missing_file_returns_none(self):
        """[RQ-OR-05] 트리가 없는 케이스는 기존 자가검증으로 되돌아간다."""
        self.assertIsNone(tree.load("/nonexistent/x.tree.json"))

    def test_unknown_schema_is_rejected(self):
        """[RQ-OR-01] 스키마가 바뀌면 조용히 넘어가면 안 된다."""
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "t.tree.json")
            with io.open(path, "w", encoding="utf-8") as fh:
                # 필수 키를 전부 채운다. 그래야 스키마 검증만이 거부할 수 있다
                # — 빠뜨리면 필수 키 검사가 대신 걸려 엉뚱한 이유로 통과한다.
                json.dump({"schema": 99, "source": "x",
                           "frontmatter": {}, "nodes": []}, fh)
            with self.assertRaises(ValueError):
                tree.load(path)

    def test_malformed_is_rejected(self):
        """[RQ-OR-01] 필수 키가 없으면 거부한다."""
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "t.tree.json")
            with io.open(path, "w", encoding="utf-8") as fh:
                json.dump({"schema": tree.SCHEMA}, fh)
            with self.assertRaises(ValueError):
                tree.load(path)


class CommittedTreeTest(unittest.TestCase):
    """저장소에 동결된 트리 파일 자체를 검사한다."""

    def test_committed_tree_matches_golden(self):
        """[RQ-OR-02 · RQ-OR-03] 동결된 트리가 현재 정답지와 맞아야 한다."""
        if not os.path.exists(TREE):
            self.skipTest("트리 파일이 아직 없습니다 (--emit-tree 로 생성)")
        with io.open(GOLDEN, encoding="utf-8") as handle:
            text = handle.read()
        frozen = tree.load(TREE)
        self.assertEqual(tree.verify_spans(frozen, text), [])
        self.assertEqual(tree.compare(frozen, mdmodel.parse(text)), [])


if __name__ == "__main__":
    unittest.main()
