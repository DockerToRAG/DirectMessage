"""writer.py 단위 테스트.

작성기는 IR 을 마크다운으로 직렬화만 한다. 구조를 바꾸지 않는다 (AGENTS.md 4).
정규화가 끝난 IR 이 들어온다고 가정하고, 들어온 것을 그대로 쓴다.

RAG 전처리기이므로 출력 형태가 청킹·임베딩에 유리해야 한다 — 그래서 기존 엔진
3종이 틀린 지점(HTML `<img>`, 72열 강제 줄바꿈, 과도한 이스케이프)을 금지 조건으로
명시해 둔다.
"""

from __future__ import annotations

import unittest

from word2md import model, writer

LINK_URL = "https://spec.commonmark.org/0.31.2/"


def _run(text, **kwargs):
    return model.Run(text=text, **kwargs)


def _para(*inlines, **kwargs):
    return model.Paragraph(inlines=tuple(inlines), **kwargs)


def _doc(*blocks, **kwargs):
    return model.Document(blocks=tuple(blocks),
                          meta=kwargs.get("meta") or model.Meta())


def _cell(text, align=""):
    return model.Cell(blocks=(_para(_run(text), align=align),))


def _table(rows, **kwargs):
    return model.Table(rows=tuple(tuple(r) for r in rows), **kwargs)


class HeadingTest(unittest.TestCase):

    def test_atx_only(self):
        """[RQ-WR-01] setext 표기를 쓰면 하네스가 구조를 못 읽는다."""
        out = writer.write(_doc(
            _para(_run("제목"), level=1), _para(_run("1. 개요"), level=2),
            _para(_run("1.1 범위"), level=3), _para(_run("1.1.1 배치"), level=4)))
        self.assertEqual(
            [ln for ln in out.split("\n") if ln.startswith("#")],
            ["# 제목", "## 1. 개요", "### 1.1 범위", "#### 1.1.1 배치"])
        self.assertNotIn("===", out)

    def test_heading_emphasis_is_written_as_given(self):
        """[RQ-WR-09] 작성기는 IR 의 강조를 그대로 쓴다. 지우지 않는다.

        `# **제목**` 이 중복 표기인 것은 맞지만, 그 제거는 패스 10(RQ-NM-11)
        소관이다. 작성기가 같이 판단하면 정책이 두 계층에 나뉘고, 패스를 끈
        상태에서 무엇이 적용됐는지 알 수 없게 된다 (AGENTS.md 4).

        제거 정책 자체는 test_passes.StructuralEmphasisTest 가 본다.
        """
        out = writer.write(_doc(_para(
            _run("SAT-EDGE-100 기술 규격서", bold=True), level=1))).strip()
        self.assertEqual(out, "# **SAT-EDGE-100 기술 규격서**")

    def test_partial_emphasis_in_heading_is_kept(self):
        """[RQ-WR-09] 헤딩 일부만 강조된 것은 저자의 의도다."""
        out = writer.write(_doc(_para(
            _run("1. 개요 "), _run("중요", bold=True), level=2))).strip()
        self.assertEqual(out, "## 1. 개요 **중요**")

    def test_heading_italic_is_written_as_given(self):
        """[RQ-WR-09] 기울임도 같다 — 작성기는 표기만 한다."""
        out = writer.write(_doc(_para(
            _run("제목", italic=True), level=1))).strip()
        self.assertEqual(out, "# *제목*")

    def test_body_paragraph_keeps_uniform_emphasis(self):
        """[RQ-WR-09 · F04] 본문은 다르다. 구조가 강조를 표시하지 않는다.

        4.1절 경고문이 문단 전체가 굵은 형태이고 golden 도 그렇게 적는다.
        """
        out = writer.write(_doc(_para(
            _run("공급 전압이 3.13 V 미만으로 하강한 경우", bold=True)))).strip()
        self.assertEqual(out, "**공급 전압이 3.13 V 미만으로 하강한 경우**")

    def test_body_paragraph_has_no_hashes(self):
        """[RQ-WR-01] level 0 은 본문이다."""
        self.assertEqual(writer.write(_doc(_para(_run("본문")))).strip(), "본문")


class InlineTest(unittest.TestCase):

    def test_emphasis_markers(self):
        """[RQ-WR-09 · F04 · F05 · F06] 굵게 `**`, 기울임 `*`, 등폭은 백틱."""
        out = writer.write(_doc(_para(
            _run("보통 "), _run("굵게", bold=True), _run(" "),
            _run("기울임", italic=True), _run(" "),
            _run("SE100_FW_MAIN", mono=True))))
        self.assertIn("**굵게**", out)
        self.assertIn("*기울임*", out)
        self.assertIn("`SE100_FW_MAIN`", out)

    def test_mono_is_not_wrapped_in_emphasis_markers(self):
        """[RQ-WR-09] 백틱 안의 `**` 는 강조가 아니라 글자로 나온다.

        등폭이면서 굵은 런은 백틱을 안쪽에 둬야 한다.
        """
        out = writer.write(_doc(_para(_run("CODE", mono=True, bold=True))))
        self.assertIn("**`CODE`**", out)

    def test_link(self):
        """[RQ-WR-09 · F27] `[표시](URL)` 형태."""
        out = writer.write(_doc(_para(_run(LINK_URL, link=LINK_URL))))
        self.assertIn("[%s](%s)" % (LINK_URL, LINK_URL), out)

    def test_adjacent_runs_with_same_format_are_merged(self):
        """[RQ-WR-09] 워드가 쪼갠 런을 합치지 않으면 `**SAT****-EDGE-100**` 이 된다."""
        out = writer.write(_doc(_para(
            _run("SAT", bold=True), _run("-EDGE-100", bold=True))))
        self.assertIn("**SAT-EDGE-100**", out)
        self.assertNotIn("****", out)

    def test_runs_with_different_links_are_not_merged(self):
        """[RQ-WR-09 · F27] 서식이 같아도 링크가 다르면 합치면 링크가 사라진다."""
        out = writer.write(_doc(_para(
            _run("CommonMark 규격, "), _run(LINK_URL, link=LINK_URL),
            _run(" (2024).")))).strip()
        self.assertEqual(out, "CommonMark 규격, [%s](%s) (2024)." % (LINK_URL, LINK_URL))

    def test_empty_run_produces_no_markers(self):
        """[RQ-WR-08] 빈 런에 `****` 를 내보내면 안 된다."""
        out = writer.write(_doc(_para(_run("", bold=True), _run("본문"))))
        self.assertEqual(out.strip(), "본문")


class ImageTest(unittest.TestCase):
    """이미지 표기는 `[img(src="경로")]` 다 (RQ-WR-04).

    표준 마크다운 `![alt](src)` 가 아니다. 하류 RAG 파이프라인의 입력 규격이
    이 꼴이고, 그것이 표기를 정하는 근거다 — 정답지는 우리가 쓴 것이므로 표기
    결정의 심판이 될 수 없다 (사용자 결정 2026-11-09).

    **대체 텍스트를 토큰에 넣지 않는다.** 캡션은 패스 6 이 이미지 **바로 뒤**
    문단으로 남겨 두므로 인접 블록이 그 역할을 한다.
    """

    def test_image_token_syntax(self):
        """[RQ-WR-04 · F19] HTML `<img>` 금지. pandoc 이 여기서 틀렸다."""
        out = writer.write(_doc(_para(model.Image(
            src="media/img001.png", alt="그림 1. 블록도"))))
        self.assertIn('[img(src="media/img001.png")]', out)
        self.assertNotIn("<img", out)

    def test_alt_is_not_in_the_token(self):
        """[RQ-WR-04] 캡션은 인접 문단이 들고 있으므로 토큰에 넣지 않는다."""
        out = writer.write(_doc(_para(model.Image(
            src="media/img001.png", alt="그림 1. 블록도"))))
        self.assertNotIn("그림 1. 블록도", out)
        self.assertNotIn("![", out)

    def test_standalone_image_is_its_own_block(self):
        """[RQ-WR-04 · F25] 이미지만 있는 문단은 한 줄로 선다."""
        out = writer.write(_doc(
            _para(_run("앞 문단")),
            _para(model.Image(src="media/img001.png", alt="그림 1")),
            _para(_run("뒤 문단"))))
        self.assertEqual(out.strip().split("\n\n"),
                         ["앞 문단", '[img(src="media/img001.png")]', "뒤 문단"])

    def test_inline_image_stays_inline(self):
        """[RQ-WR-04] 문단 안의 이미지는 텍스트와 같은 줄에 남는다."""
        out = writer.write(_doc(_para(
            model.Image(src="media/img007.png", alt="아이콘"),
            _run(" 경고문")))).strip()
        self.assertEqual(out, '[img(src="media/img007.png")] 경고문')

    def test_image_without_src(self):
        """[RQ-WR-04] 관계가 끊겨 경로가 없으면 빈 값으로 둔다. 토큰은 남긴다.

        토큰을 지우면 그림이 있었다는 사실이 조용히 사라진다.
        """
        out = writer.write(_doc(_para(model.Image())))
        self.assertIn('[img(src="")]', out)


class ListTest(unittest.TestCase):

    def _items(self, *paragraphs):
        return writer.write(_doc(*paragraphs)).strip().split("\n")

    def test_unordered_tight_list(self):
        """[RQ-WR-07 · F07] 항목 사이에 빈 줄을 넣지 않는다."""
        self.assertEqual(
            self._items(_para(_run("가"), list_id=2),
                        _para(_run("나"), list_id=2),
                        _para(_run("다"), list_id=2)),
            ["- 가", "- 나", "- 다"])

    def test_ordered_list_is_renumbered(self):
        """[RQ-WR-07 · F09 · F10] 번호를 새로 생성한다. 원문 번호는 없다."""
        self.assertEqual(
            self._items(_para(_run("가"), list_id=4, ordered=True),
                        _para(_run("나"), list_id=4, ordered=True),
                        _para(_run("다"), list_id=4, ordered=True)),
            ["1. 가", "2. 나", "3. 다"])

    def test_different_list_id_starts_a_new_list(self):
        """[RQ-WR-06 · RQ-NUM-05] numId 가 바뀌면 별개 목록이다."""
        out = writer.write(_doc(
            _para(_run("가"), list_id=2), _para(_run("나"), list_id=3)))
        self.assertEqual(out.strip(), "- 가\n\n- 나")

    def test_numbering_restarts_per_list(self):
        """[RQ-WR-07] 목록마다 1 부터 다시 센다."""
        out = writer.write(_doc(
            _para(_run("가"), list_id=4, ordered=True),
            _para(_run("나"), list_id=5, ordered=True)))
        self.assertEqual(out.strip(), "1. 가\n\n1. 나")

    def test_paragraph_between_lists(self):
        """[RQ-WR-06] 본문이 끼면 목록이 끊긴다."""
        out = writer.write(_doc(
            _para(_run("가"), list_id=2), _para(_run("본문")),
            _para(_run("나"), list_id=2)))
        self.assertEqual(out.strip(), "- 가\n\n본문\n\n- 나")


class TableTest(unittest.TestCase):

    def test_pipe_table_with_separator(self):
        """[RQ-WR-02 · F11] GFM 파이프 표 + 구분행."""
        out = writer.write(_doc(_table([
            [_cell("약어"), _cell("정의")],
            [_cell("SoC"), _cell("System on Chip")]]))).strip()
        self.assertEqual(out.split("\n"),
                         ["| 약어 | 정의 |", "| --- | --- |",
                          "| SoC | System on Chip |"])

    def test_center_alignment(self):
        """[RQ-WR-03 · F13] 셀 정렬이 `:---:` 로 나온다."""
        out = writer.write(_doc(_table([
            [_cell("항목"), _cell("최소", align="center")],
            [_cell("공급 전압"), _cell("3.13", align="center")]]))).strip()
        self.assertEqual(out.split("\n")[1], "| --- | :---: |")

    def test_mixed_column_alignment_falls_back(self):
        """[RQ-WR-03] 열 안에서 정렬이 엇갈리면 기본값을 쓴다.

        Layer 1 픽스처는 전 열이 균일하다. 엇갈리는 경우는 명세에 없어
        기본값으로 떨구고 보고 대상으로 남긴다.
        """
        out = writer.write(_doc(_table([
            [_cell("머리", align="center")],
            [_cell("본문", align="")]]))).strip()
        self.assertEqual(out.split("\n")[1], "| --- |")

    def test_pipe_in_cell_is_escaped(self):
        """[RQ-WR-08] 셀 안의 `|` 만 이스케이프한다. 표가 깨지기 때문이다."""
        out = writer.write(_doc(_table([[_cell("가|나"), _cell("다")]])))
        self.assertIn(r"가\|나", out)

    def test_header_row_emphasis_is_written_as_given(self):
        """[RQ-WR-02 · RQ-WR-09] 헤더 행도 같다 — 제거는 패스 10 소관이다.

        `| **약어** |` 이 중복 표기인 것은 맞다. 그 판단은 RQ-NM-11 이 하고
        작성기는 들어온 서식을 표기한다.
        """
        header = [model.Cell(blocks=(_para(_run("약어", bold=True)),)),
                  model.Cell(blocks=(_para(_run("정의", bold=True)),))]
        out = writer.write(_doc(_table([header, [_cell("SoC"), _cell("칩")]])))
        self.assertIn("| **약어** | **정의** |", out)

    def test_partial_header_emphasis_is_kept(self):
        """[RQ-WR-09] 헤더 행에서 일부만 강조된 경우는 남긴다."""
        header = [model.Cell(blocks=(_para(_run("약어", bold=True)),)),
                  model.Cell(blocks=(_para(_run("정의")),))]
        out = writer.write(_doc(_table([header, [_cell("SoC"), _cell("칩")]])))
        self.assertIn("| **약어** | 정의 |", out)

    def test_data_row_emphasis_is_kept(self):
        """[RQ-WR-09 · F18] 데이터 행의 강조는 내용이다."""
        rows = [[_cell("항목"), _cell("값")],
                [model.Cell(blocks=(_para(_run("중요", bold=True)),)),
                 _cell("3.3 V")]]
        self.assertIn("| **중요** | 3.3 V |", writer.write(_doc(_table(rows))))

    def test_table_with_inline_formatting(self):
        """[RQ-WR-02 · F18] 셀 안의 서식과 특수문자가 살아야 한다."""
        rows = [[model.Cell(blocks=(_para(_run("3.3 V LVTTL"),),))],
                [model.Cell(blocks=(_para(_run("SPI ×2"),),))]]
        out = writer.write(_doc(_table(rows)))
        self.assertIn("3.3 V LVTTL", out)
        self.assertIn("SPI ×2", out)


class LayoutTest(unittest.TestCase):

    def test_exactly_one_blank_line_between_blocks(self):
        """[RQ-WR-06 · F24 · F25] 연속 빈 줄이 생기면 블록이 쪼개진다."""
        out = writer.write(_doc(
            _para(_run("6. 개정 이력"), level=2),
            _table([[_cell("개정"), _cell("일자")]]),
            _para(_run("문의는 ...")))).strip()
        self.assertNotIn("\n\n\n", out)
        self.assertTrue(out.startswith("## 6. 개정 이력\n\n|"))

    def test_empty_paragraph_does_not_create_blank_run(self):
        """[RQ-WR-06] 내용 없는 문단이 빈 줄을 두 개로 만들면 안 된다.

        정규화가 치우고 오지만, 직렬화 단계에서도 연속 빈 줄은 금지다.
        """
        out = writer.write(_doc(
            _para(_run("앞")), _para(), _para(_run("뒤"))))
        self.assertEqual(out.strip(), "앞\n\n뒤")

    def test_no_hard_wrapping(self):
        """[RQ-WR-05] pandoc 이 72열에서 줄바꿈해 문단을 쪼갰다."""
        long_text = "본 문서는 위성 탑재용 엣지 추론 모듈의 전기적·기계적 규격과 " * 4
        out = writer.write(_doc(_para(_run(long_text)))).strip()
        self.assertEqual(len(out.split("\n")), 1)
        self.assertGreater(len(out), 72)

    def test_blockquote(self):
        """[RQ-WR-09 · F26] 들여쓴 문단은 `>` 인용으로 나온다."""
        out = writer.write(_doc(_para(_run("인용문입니다."), quote=True))).strip()
        self.assertEqual(out, "> 인용문입니다.")

    def test_quote_emphasis_is_written_as_given(self):
        """[RQ-WR-09 · F26] 인용도 같다 — 제거는 패스 10 소관이다.

        픽스처 4.1절의 인용 문단은 원문이 기울임이고 golden 은 기울임 없이
        적는다. 그 차이를 만드는 것은 RQ-NM-11 이다.
        """
        out = writer.write(_doc(_para(
            _run('"모듈은 전원 인가 후 최소 200 ms"', italic=True),
            quote=True))).strip()
        self.assertEqual(out, '> *"모듈은 전원 인가 후 최소 200 ms"*')

    def test_partial_emphasis_in_quote_is_kept(self):
        """[RQ-WR-09] 인용 안에서 일부만 강조된 것은 저자 의도다."""
        out = writer.write(_doc(_para(
            _run("인용문 "), _run("중요", bold=True), quote=True))).strip()
        self.assertEqual(out, "> 인용문 **중요**")

    def test_no_stray_escapes(self):
        """[RQ-WR-08] AnyDoc 이 `\\[1]` 처럼 불필요한 역슬래시를 넣었다."""
        out = writer.write(_doc(_para(_run("[1] ECSS-Q-ST-60C, 2018."))))
        self.assertNotIn("\\", out)


class DocumentTest(unittest.TestCase):

    META = model.Meta(source_file="L1_naive_spec.docx", doc_title="제목",
                      doc_id="DOC-SE100-SPEC-012", revision="1.2",
                      issued="2026-03-14", classification="사내 기밀")

    def test_frontmatter_shape(self):
        """[RQ-WR-11 · RQ-MT-06] `---` 로 감싸고 본문과 빈 줄 1개로 구분한다."""
        out = writer.write(_doc(_para(_run("제목"), level=1), meta=self.META))
        lines = out.split("\n")
        self.assertEqual(lines[0], "---")
        self.assertEqual(lines[1], "source_file: L1_naive_spec.docx")
        self.assertEqual(lines[7], "---")
        self.assertEqual(lines[8], "")
        self.assertEqual(lines[9], "# 제목")

    def test_frontmatter_quotes_revision_only(self):
        """[RQ-MT-06] golden 은 `revision: "1.2"` 와 `issued: 2026-03-14` 다.

        따옴표가 없으면 1.2 가 수로 읽히고, 날짜에 따옴표를 붙이면 golden 과
        어긋난다.
        """
        out = writer.write(_doc(meta=self.META))
        self.assertIn('revision: "1.2"', out)
        self.assertIn("issued: 2026-03-14", out)

    def test_frontmatter_omits_empty_fields(self):
        """[RQ-WR-11] 값이 없는 키를 내보내면 golden 과 어긋난다."""
        out = writer.write(_doc(meta=model.Meta(doc_title="제목")))
        self.assertIn("doc_title: 제목", out)
        self.assertNotIn("doc_id:", out)

    def test_no_frontmatter_when_meta_is_empty(self):
        """[RQ-WR-11] 메타가 전부 비면 frontmatter 를 쓰지 않는다."""
        self.assertFalse(writer.write(_doc(_para(_run("본문")))).startswith("---"))

    def test_byte_level_contract(self):
        """[RQ-WR-10] LF, 파일 끝 개행 1개."""
        out = writer.write(_doc(_para(_run("본문")), meta=self.META))
        self.assertNotIn("\r", out)
        self.assertTrue(out.endswith("\n"))
        self.assertFalse(out.endswith("\n\n"))
        out.encode("utf-8")

    def test_empty_document(self):
        """[RQ-WR-10] 빈 문서도 정상 입력이다."""
        self.assertEqual(writer.write(_doc()), "")

    def test_is_deterministic(self):
        """[RQ-NF-02] 같은 IR 은 항상 같은 바이트.

        같은 프로세스에서 두 번 불러 비교하는 것만으로는 순수 함수면 무조건
        통과하고 해시 시드도 고정이라 `set` 순회 의존성을 못 잡는다. 그래서
        **집합을 쓰는 경로(표 열 정렬)를 지나는 입력으로 기대 문자열과 대조**한다.
        """
        document = _doc(
            _table([[_cell("항목"), _cell("최소", align="center")],
                    [_cell("공급 전압"), _cell("3.13", align="center")]]))
        self.assertEqual(writer.write(document),
                         "| 항목 | 최소 |\n"
                         "| --- | :---: |\n"
                         "| 공급 전압 | 3.13 |\n")



class NestedTableTest(unittest.TestCase):
    """RQ-WR-12 — 셀 안의 표를 한 줄로 평탄화한다.

    리더는 중첩 표를 IR 에 담는데 작성기가 문단만 읽고 나머지를 버리고 있었다.
    **조용한 데이터 손실**이고, "작성기는 구조를 바꾸지 않는다"(AGENTS.md 4)는
    원칙에도 어긋난다 — 버리는 것은 구조 변경 중에서도 가장 거친 쪽이다.

    GFM 파이프 표에는 중첩 문법이 없으므로 복원이 아니라 보존이 목표다. 바깥으로
    들어내 표로 되살리는 것은 블록 순서를 바꾸므로 패스 소관이다.
    """

    def _nested(self):
        inner = _table([[_cell("내부항목"), _cell("내부값")]])
        return _table([[model.Cell(blocks=(_para(_run("바깥")), inner))]])

    def test_inner_content_is_not_lost(self):
        """[RQ-WR-12] 유실 재현 — 안쪽 표의 텍스트가 출력에 남아야 한다."""
        out = writer.write(_doc(self._nested()))
        self.assertIn("내부항목", out)
        self.assertIn("내부값", out)

    def test_outer_paragraph_is_kept_too(self):
        """[RQ-WR-12] 셀 안에 문단과 표가 같이 있으면 둘 다 남는다."""
        self.assertIn("바깥", writer.write(_doc(self._nested())))

    def test_row_and_cell_boundaries_survive(self):
        """[RQ-WR-12] 구분자로 행·열 경계를 남긴다.

        한 줄로 합치면서 구분을 지우면 `보어 120` 과 `외경 210` 이 섞여 키와 값의
        짝이 깨진다 — RAG 에서 표를 버리는 것과 다를 바 없다.
        """
        inner = _table([[_cell("보어"), _cell("120")],
                        [_cell("외경"), _cell("210")]])
        out = writer.write(_doc(_table([[model.Cell(blocks=(inner,))]])))
        body = [ln for ln in out.split("\n") if "보어" in ln][0]
        # 상수를 읽어 기댓값을 만들면 상수 변경을 잡지 못한다. 형식을 못 박는다.
        self.assertIn("보어 / 120 ; 외경 / 210", body)

    def test_row_and_cell_separators_are_distinguishable(self):
        """[RQ-WR-12] 행 구분과 칸 구분이 구별되어야 경계가 남는다.

        둘이 같거나 행 구분자가 공백뿐이면 `120 외경` 이 되어 값과 다음 키가
        붙는다. 형식 테스트만으로는 상수 변경을 못 잡으므로 조건을 따로 둔다.
        """
        self.assertNotEqual(writer.NESTED_CELL_JOIN.strip(),
                            writer.NESTED_ROW_JOIN.strip())
        self.assertTrue(writer.NESTED_ROW_JOIN.strip(),
                        "행 구분자가 공백뿐이면 경계가 사라진다")
        self.assertTrue(writer.NESTED_CELL_JOIN.strip(),
                        "칸 구분자가 공백뿐이면 경계가 사라진다")

    def test_no_new_pipes_are_introduced(self):
        """[RQ-WR-02 · RQ-WR-12] 구분자가 파이프면 바깥 표의 칸이 깨진다."""
        out = writer.write(_doc(self._nested()))
        row = [ln for ln in out.split("\n") if "내부항목" in ln][0]
        self.assertEqual(row.count("|"), 2)

    def test_pipe_in_inner_text_is_escaped_once(self):
        """[RQ-WR-08 · RQ-WR-12] 이스케이프는 마지막에 한 번만 한다.

        평탄화가 재귀하므로, 안쪽에서도 이스케이프하면 `\\\\|` 가 된다.
        """
        inner = _table([[_cell("a|b")]])
        out = writer.write(_doc(_table([[model.Cell(blocks=(inner,))]])))
        self.assertIn(r"a\|b", out)
        self.assertNotIn(r"a\\|b", out)

    def test_double_nesting_survives(self):
        """[RQ-WR-12] 표 안의 표 안의 표도 버리지 않는다."""
        deepest = _table([[_cell("가장안쪽")]])
        middle = _table([[model.Cell(blocks=(deepest,))]])
        out = writer.write(_doc(_table([[model.Cell(blocks=(middle,))]])))
        self.assertIn("가장안쪽", out)

    def test_empty_inner_table_does_not_break_the_row(self):
        """[RQ-PKG-02] 행이 없는 중첩 표에서 터지지 않는다."""
        out = writer.write(_doc(_table([
            [model.Cell(blocks=(_para(_run("내용")), _table([])))]])))
        self.assertIn("| 내용 |", out)

    def test_nested_table_is_not_emitted_as_a_block(self):
        """[RQ-WR-02] 평탄화일 뿐이다. 바깥에 표를 하나 더 만들지 않는다.

        들어내는 것은 순서를 바꾸므로 패스 소관이다 (RQ-NM-13 제안).
        """
        out = writer.write(_doc(self._nested()))
        self.assertEqual(len([ln for ln in out.split("\n")
                              if ln.startswith("| --- ")]), 1)

if __name__ == "__main__":
    unittest.main()
