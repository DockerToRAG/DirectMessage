"""OMML(Office Math Markup Language) → LaTeX 번역 단위 테스트.

기대값은 **정답지에서 가져온다**. `00_test/L2_complex_spec.golden.md` 의 수식 7줄이
오라클이고, 이 파일에 산문으로 다시 쓰지 않는다 — 제품 코드의 상수에서 유도하지
않는 것과 같은 이유다 (AGENTS.md 6.5).

입력은 실제 문서의 OMML 구조를 그대로 옮긴다. `m:t` 에는 공백이 **하나도 없다**
(실측) — 간격은 번역기가 만든다.

간격 규칙 (7개 수식 전부에서 성립, 실측):

  본문 위치 (`oMath`·`num`·`den`·`e`) : 형제를 공백 하나로 잇는다
  첨자 위치 (`sub`·`sup`·`deg`)        : 붙여 쓴다

`\\sum_{i=1}^{n}` 의 `i=1` 과 `\\frac{P + 0.1013}{…}` 의 `P + 0.1013` 이 그 차이다.
"""

from __future__ import annotations

import os
import re
import unittest
import xml.etree.ElementTree as ET

import os
from word2md import model, normalize, omml

MNS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
GOLDEN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "00_test", "L2_complex_spec.golden.md")


def _golden_formulas():
    """정답지에서 수식 줄을 순서대로 뽑는다. 블록은 `$$`, 인라인은 `$`."""
    with open(GOLDEN, encoding="utf-8") as handle:
        text = handle.read()
    out = []
    for line in text.split("\n"):
        for match in re.finditer(r"\$\$(.+?)\$\$|\$([^$]+)\$", line):
            out.append(match.group(1) or match.group(2))
    return out


FORMULAS = _golden_formulas()


# --- OMML 조각 만들기 ---

def _r(text, sty=None):
    pr = '<m:rPr><m:sty m:val="%s"/></m:rPr>' % sty if sty else ""
    return '<m:r>%s<m:t>%s</m:t></m:r>' % (pr, text)


def _f(num, den):
    return '<m:f><m:num>%s</m:num><m:den>%s</m:den></m:f>' % (num, den)


def _ssub(base, sub):
    return '<m:sSub><m:e>%s</m:e><m:sub>%s</m:sub></m:sSub>' % (base, sub)


def _ssup(base, sup):
    return '<m:sSup><m:e>%s</m:e><m:sup>%s</m:sup></m:sSup>' % (base, sup)


def _nary(chrom, sub, sup, body):
    return ('<m:nary><m:naryPr><m:chr m:val="%s"/></m:naryPr>'
            '<m:sub>%s</m:sub><m:sup>%s</m:sup><m:e>%s</m:e></m:nary>'
            % (chrom, sub, sup, body))


def _rad(body, deg=None):
    pr = '<m:radPr>%s</m:radPr>' % (
        '<m:degHide m:val="1"/>' if deg is None else "")
    return ('<m:rad>%s<m:deg>%s</m:deg><m:e>%s</m:e></m:rad>'
            % (pr, deg or "", body))


def _math(*children):
    return ET.fromstring('<m:oMath xmlns:m="%s">%s</m:oMath>'
                         % (MNS, "".join(children)))


class GoldenFormulaTest(unittest.TestCase):
    """정답지의 수식 7개를 OMML 구조로 재구성해 대조한다 (M-01~M-07)."""

    def test_golden_has_seven_formulas(self):
        """[M-01~M-07] 오라클에서 7개를 뽑았는지 먼저 확인한다.

        수가 어긋나면 아래 테스트들이 엉뚱한 줄과 비교한다.
        """
        self.assertEqual(len(FORMULAS), 7, FORMULAS)

    def test_m01_inline_fraction_with_superscript(self):
        """[M-01] 분수 + 위첨자. 본문 위치는 공백으로 잇는다."""
        node = _math(_r("A"), _r("="),
                     _f(_r("π") + _ssup(_r("D"), _r("2")), _r("4")))
        self.assertEqual(omml.to_latex(node), FORMULAS[0])

    def test_m02_multiplication_dot_and_greek(self):
        """[M-02] 곱셈점과 그리스 문자는 LaTeX 명령으로 바꾼다."""
        node = _math(_r("F"), _r("="), _r("P"), _r("·"), _r("A"), _r("·"),
                     _r("η"))
        self.assertEqual(omml.to_latex(node), FORMULAS[1])

    def test_m03_fraction_with_spaced_numerator(self):
        """[M-03] 분자 안에서도 본문 간격 규칙이 적용된다 (`P + 0.1013`)."""
        node = _math(_r("Q"), _r("="), _r("A"), _r("L"), _r("n"),
                     _f(_r("P") + _r("+") + _r("0.1013"), _r("0.1013")))
        self.assertEqual(omml.to_latex(node), FORMULAS[2])

    def test_m04_nary_sum_with_tight_limits(self):
        """[M-04] n항 연산자. **첨자 위치는 붙여 쓴다** — `i=1`."""
        node = _math(_ssub(_r("Q"), _r("t")), _r("="),
                     _nary("∑", _r("i") + _r("=") + _r("1"), _r("n"),
                           _ssub(_r("Q"), _r("i"))))
        self.assertEqual(omml.to_latex(node), FORMULAS[3])

    def test_m05_nested_scripts_in_denominator(self):
        """[M-05] 첨자 중첩. `sSup(sSub(L,k),2)` → `L_{k}^{2}`."""
        node = _math(
            _ssub(_r("F"), _r("k")), _r("="),
            _f(_ssup(_r("π"), _r("2")) + _r("E") + _r("I"),
               _ssup(_ssub(_r("L"), _r("k")), _r("2"))))
        self.assertEqual(omml.to_latex(node), FORMULAS[4])

    def test_m06_upright_style_becomes_mathrm(self):
        """[M-06] `m:sty val="p"` 는 정체(upright)다 → `\\mathrm{}`.

        기울임이 기본이므로 이것을 놓치면 `F_{max}` 가 되어 변수 세 개로 읽힌다.
        """
        node = _math(_ssub(_r("F"), _r("max", sty="p")))
        self.assertEqual(omml.to_latex(node), FORMULAS[5])

    def test_m07_radical_over_fraction(self):
        """[M-07] 근호 안에 분수. `degHide` 면 차수를 쓰지 않는다."""
        node = _math(_r("d"), _r("≥"),
                     _rad(_f(_r("4") + _r("F"),
                             _r("π") + _ssub(_r("σ"), _r("a")))))
        self.assertEqual(omml.to_latex(node), FORMULAS[6])


class SpacingRuleTest(unittest.TestCase):
    """간격 규칙을 따로 못 박는다. 7개 수식만으로는 경계가 드러나지 않는다."""

    def test_body_siblings_are_space_joined(self):
        """[M-01] 본문 위치 — `oMath` 의 형제."""
        self.assertEqual(omml.to_latex(_math(_r("a"), _r("b"), _r("c"))),
                         "a b c")

    def test_script_siblings_are_tight(self):
        """[M-04] 첨자 위치 — 공백을 넣으면 `\\sum_{i = 1}` 이 된다."""
        node = _math(_nary("∑", _r("i") + _r("=") + _r("1"), _r("n"), _r("x")))
        self.assertIn("_{i=1}", omml.to_latex(node))

    def test_fraction_parts_are_bodies(self):
        """[M-03] 분자·분모는 본문 위치다."""
        self.assertEqual(omml.to_latex(_math(_f(_r("a") + _r("b"), _r("c")))),
                         r"\frac{a b}{c}")

    def test_script_base_is_attached_tightly(self):
        """[M-05] 밑과 첨자 사이에는 공백이 없다."""
        self.assertEqual(omml.to_latex(_math(_ssup(_r("x"), _r("2")))),
                         "x^{2}")


class SymbolMapTest(unittest.TestCase):
    """문자 대응. 유니코드 기호를 그대로 두면 LaTeX 가 렌더하지 못한다."""

    def test_greek_letters(self):
        """[M-01 · M-02 · M-07] 원문은 유니코드 문자다."""
        for source, expected in (("π", r"\pi"), ("η", r"\eta"),
                                 ("σ", r"\sigma")):
            self.assertEqual(omml.to_latex(_math(_r(source))), expected,
                             source)

    def test_operators(self):
        """[M-02 · M-07] 곱셈점과 부등호."""
        for source, expected in (("·", r"\cdot"), ("≥", r"\geq")):
            self.assertEqual(omml.to_latex(_math(_r(source))), expected,
                             source)

    def test_nary_character_selects_the_command(self):
        """[M-04] `m:chr` 가 연산자를 정한다. 시그마만 아는 것이 아니다."""
        for source, expected in (("∑", r"\sum"), ("∏", r"\prod"),
                                 ("∫", r"\int")):
            node = _math(_nary(source, _r("i"), _r("n"), _r("x")))
            self.assertTrue(omml.to_latex(node).startswith(expected),
                            omml.to_latex(node))

    def test_plain_ascii_is_untouched(self):
        """[M-03] 음성 조건 — 아는 기호가 아니면 그대로 둔다."""
        self.assertEqual(omml.to_latex(_math(_r("0.1013"))), "0.1013")

    def test_unknown_symbol_is_kept_verbatim(self):
        """[RQ-PKG-02] 대응표에 없는 기호를 버리지 않는다.

        버리면 수식이 조용히 틀린다. 그대로 두면 사람이 보고 고칠 수 있다.
        """
        self.assertEqual(omml.to_latex(_math(_r("⊗"))), "⊗")


class DefensiveTest(unittest.TestCase):
    """깨진 수식에서 터지지 않는다 (RQ-PKG-02)."""

    def test_empty_math_is_empty_string(self):
        """[RQ-PKG-02] 내용 없는 `oMath`."""
        self.assertEqual(omml.to_latex(_math()), "")

    def test_fraction_without_denominator(self):
        """[RQ-PKG-02] 한쪽이 빠진 분수."""
        node = ET.fromstring(
            '<m:oMath xmlns:m="%s"><m:f><m:num>%s</m:num></m:f></m:oMath>'
            % (MNS, _r("a")))
        self.assertEqual(omml.to_latex(node), r"\frac{a}{}")

    def test_script_without_base(self):
        """[RQ-PKG-02] 밑이 빠진 첨자."""
        node = ET.fromstring(
            '<m:oMath xmlns:m="%s"><m:sSub><m:sub>%s</m:sub></m:sSub>'
            '</m:oMath>' % (MNS, _r("i")))
        self.assertEqual(omml.to_latex(node), "_{i}")

    def test_unknown_element_falls_back_to_its_text(self):
        """[RQ-PKG-02] 모르는 원소는 안쪽 텍스트라도 살린다.

        OMML 에는 우리가 다루지 않는 원소가 많다 (행렬·박스·악센트). 버리면
        수식이 사라지고, 텍스트라도 남기면 내용은 지켜진다.
        """
        node = ET.fromstring(
            '<m:oMath xmlns:m="%s"><m:acc><m:e>%s</m:e></m:acc></m:oMath>'
            % (MNS, _r("x")))
        self.assertEqual(omml.to_latex(node), "x")

    def test_deg_hide_wins_over_leftover_degree(self):
        """[M-07] `degHide="1"` 이면 차수 내용이 남아 있어도 쓰지 않는다.

        워드는 보통 숨길 때 `<m:deg/>` 를 비우지만, 내용이 남은 문서도 있을 수
        있다. 그때 **명시적 플래그가 이긴다** — 그러지 않으면 숨기라고 한 차수가
        출력에 나온다.
        """
        node = ET.fromstring(
            '<m:oMath xmlns:m="%s"><m:rad>'
            '<m:radPr><m:degHide m:val="1"/></m:radPr>'
            '<m:deg>%s</m:deg><m:e>%s</m:e></m:rad></m:oMath>'
            % (MNS, _r("3"), _r("x")))
        self.assertEqual(omml.to_latex(node), r"\sqrt{x}")

    def test_degree_is_used_when_not_hidden(self):
        """[M-07 음성] `degHide` 가 없으면 차수를 쓴다."""
        node = ET.fromstring(
            '<m:oMath xmlns:m="%s"><m:rad><m:radPr/><m:deg>%s</m:deg>'
            '<m:e>%s</m:e></m:rad></m:oMath>' % (MNS, _r("3"), _r("x")))
        self.assertEqual(omml.to_latex(node), r"\sqrt[3]{x}")


class ExtractionTest(unittest.TestCase):
    """실제 문서에서 뽑아 정답지와 대조한다 (M-01~M-07 통합)."""

    def test_fixture_formulas_match_the_golden(self):
        """[M-01~M-07] L2 문서의 수식 7개가 정답지와 일치한다.

        단위 테스트는 제가 재구성한 구조를 쓴다. 이 테스트만이 **실제 문서**의
        OMML 을 읽으므로, 제 재구성이 틀렸는지 여기서 드러난다.
        """
        import zipfile
        docx = os.path.join(os.path.dirname(GOLDEN), "L2_complex_spec.docx")
        root = ET.fromstring(
            zipfile.ZipFile(docx).read("word/document.xml"))
        found = [omml.to_latex(n) for n in root.iter("{%s}oMath" % MNS)]
        self.assertEqual(found, FORMULAS)



# --- 배선 테스트: 리더 → IR → 패스 → 작성기 ---

WNS = ("xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\" "
       "xmlns:m=\"%s\"" % MNS)


def _docx(body, tmp, seq=1):
    """`<w:body>` 조각을 최소 docx 로 감싼다."""
    import zipfile
    path = os.path.join(tmp, "m%d.docx" % seq)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr(
            "word/document.xml",
            '<w:document %s><w:body>%s</w:body></w:document>' % (WNS, body))
    return path


def _wp(*children):
    return "<w:p>%s</w:p>" % "".join(children)


def _wr(text):
    return '<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % text


# 단독으로 파싱할 조각이므로 네임스페이스를 **직접 선언한다.** 리더가 담는 증거도
# `ET.tostring` 이 선언을 붙여 주므로 같은 꼴이다 — 선언이 없으면 ParseError 가
# 나고, 패스가 그것을 빈 문자열로 삼켜서 테스트가 거짓으로 통과한다(실측).
def _omath(*children):
    return '<m:oMath xmlns:m="%s">%s</m:oMath>' % (MNS, "".join(children))


def _omathpara(*children):
    return '<m:oMathPara xmlns:m="%s">%s</m:oMathPara>' % (MNS,
                                                           "".join(children))


FRACTION = _f(_r("a"), _r("b"))          # \frac{a}{b}


class ReaderEvidenceTest(unittest.TestCase):
    """RQ-RD-12 — 리더가 수식 원문을 증거로 담는다. 번역하지 않는다.

    전에는 문단의 자식 중 `w:r` 만 읽어서 **수식이 통째로 유실**됐다. 인라인 2개가
    빈칸이 되고 블록 5개가 블록째로 사라졌다(실측).

    증거는 **감싼 원소까지 포함해** 담는다. `m:oMathPara` 인지 `m:oMath` 인지가
    인라인·블록 구분이므로, 그것을 버리면 패스가 복원할 수 없다.
    """

    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self._seq = 0

    def read(self, body):
        from word2md import reader
        self._seq += 1
        return reader.read(_docx(body, self.tmp.name, self._seq))

    def test_inline_math_becomes_a_run_with_evidence(self):
        """[RQ-RD-12] 인라인 수식이 `Run.omml` 로 들어온다."""
        doc = self.read(_wp(_wr("면적은 "), _omath(*[FRACTION]), _wr(" 이다")))
        runs = doc.blocks[0].inlines
        self.assertEqual([r.text for r in runs], ["면적은 ", "", " 이다"])
        self.assertIn("oMath", runs[1].omml)

    def test_evidence_keeps_the_wrapper_tag(self):
        """[RQ-RD-12] 블록 수식은 `oMathPara` 째로 담는다. 구분의 근거다."""
        doc = self.read(_wp(_omathpara(_omath(*[FRACTION]))))
        self.assertIn("oMathPara", doc.blocks[0].inlines[0].omml)

    def test_reader_does_not_translate(self):
        """[RQ-RD-12 · AGENTS.md 4] 리더는 LaTeX 로 바꾸지 않는다.

        번역은 정책이므로 패스 소관이다.
        """
        doc = self.read(_wp(_omath(*[FRACTION])))
        run = doc.blocks[0].inlines[0]
        self.assertEqual(run.text, "")
        self.assertNotIn("frac", run.omml)

    def test_math_run_carries_no_formatting(self):
        """[RQ-RD-12] 수식 런은 서식을 갖지 않는다. 텍스트가 아니다."""
        run = self.read(_wp(_omath(*[FRACTION]))).blocks[0].inlines[0]
        self.assertEqual((run.bold, run.italic, run.mono, run.link),
                         (False, False, False, ""))

    def test_document_without_math_is_unaffected(self):
        """[RQ-RD-12] 음성 조건 — 수식이 없으면 `omml` 은 빈 문자열이다."""
        doc = self.read(_wp(_wr("본문")))
        self.assertEqual(doc.blocks[0].inlines[0].omml, "")


class TranslateMathPassTest(unittest.TestCase):
    """패스 13 — 수식 증거를 LaTeX 로 바꾼다 (RQ-NM-14).

    증거를 **소비하고 비운다.** `colspan`·`merged` 와 같은 수명이다 — 남겨 두면 같은
    사실이 두 번 표현되고 다시 적용할 때 또 늘어나 멱등성이 깨진다.
    """

    def _para(self, *inlines):
        return model.Paragraph(inlines=tuple(inlines))

    def _doc(self, *blocks):
        return model.Document(blocks=tuple(blocks))

    def _math_run(self, xml):
        return model.Run(omml=xml)

    def test_inline_math_gets_single_dollars(self):
        """[RQ-NM-14] `m:oMath` → `$…$`."""
        after = normalize.translate_math(self._doc(self._para(
            model.Run(text="면적은 "), self._math_run(_omath(*[FRACTION])))))
        self.assertEqual([r.text for r in after.blocks[0].inlines],
                         ["면적은 ", r"$\frac{a}{b}$"])

    def test_block_math_gets_double_dollars(self):
        """[RQ-NM-14] `m:oMathPara` → `$$…$$`."""
        after = normalize.translate_math(self._doc(self._para(
            self._math_run(_omathpara(_omath(*[FRACTION]))))))
        self.assertEqual(after.blocks[0].inlines[0].text,
                         r"$$\frac{a}{b}$$")

    def test_evidence_is_cleared(self):
        """[RQ-NM-14] 소비한 증거를 비운다. 멱등성의 전제다."""
        after = normalize.translate_math(self._doc(self._para(
            self._math_run(_omath(*[FRACTION])))))
        self.assertEqual(after.blocks[0].inlines[0].omml, "")

    def test_is_idempotent(self):
        """[RQ-NM-10] 두 번 적용해도 `$$` 가 겹치지 않는다."""
        doc = self._doc(self._para(self._math_run(_omath(*[FRACTION]))))
        once = normalize.translate_math(doc)
        self.assertEqual(normalize.translate_math(once), once)

    def test_runs_without_evidence_are_untouched(self):
        """[RQ-NM-14] 음성 조건 — 평범한 런은 건드리지 않는다."""
        doc = self._doc(self._para(model.Run(text="본문")))
        self.assertEqual(normalize.translate_math(doc), doc)

    def test_empty_formula_gets_no_fence(self):
        """[RQ-NM-14] 내용 없는 `m:oMath` 에 울타리를 치지 않는다.

        치면 `$$` 만 남아 본문에 울타리 문자가 노출된다. 변이 검사에서 이
        조건을 지우고도 전 테스트가 통과했다(실측) — 그래서 못 박는다.
        """
        after = normalize.translate_math(self._doc(self._para(
            self._math_run(_omath()))))
        self.assertEqual(after.blocks[0].inlines[0].text, "")

    def test_broken_evidence_does_not_crash(self):
        """[RQ-PKG-02] 깨진 XML 이 담겨 있어도 터지지 않는다.

        증거를 버리지는 않는다 — 사람이 보고 고칠 수 있어야 한다.
        """
        after = normalize.translate_math(self._doc(self._para(
            self._math_run("<m:oMath>깨짐"))))
        self.assertEqual(after.blocks[0].inlines[0].text, "")

    def test_math_inside_table_cells_is_translated(self):
        """[RQ-NM-14] 표 셀 안의 수식도 바꾼다. 셀에 수식이 들어간다."""
        cell = model.Cell(blocks=(self._para(
            self._math_run(_omath(*[FRACTION]))),))
        after = normalize.translate_math(self._doc(
            model.Table(rows=((cell,),))))
        got = after.blocks[0].rows[0][0].blocks[0].inlines[0]
        self.assertEqual(got.text, r"$\frac{a}{b}$")


class MathSurvivesBlankRemovalTest(unittest.TestCase):
    """RQ-NM-02 — 수식뿐인 문단을 빈 문단으로 보면 안 된다.

    빈 문단 제거는 "텍스트가 공백뿐이고 **이미지가 없으면** 제거" 였다. 번역 전
    수식 런은 `text=""` 이므로 그 조건에 걸려 **블록 수식 전체가 사라진다.**
    """

    def test_math_only_paragraph_survives(self):
        """[RQ-NM-02 · RQ-NM-14] 번역 전에도 살아남아야 한다."""
        doc = model.Document(blocks=(model.Paragraph(
            inlines=(model.Run(omml=_omathpara(_omath(*[FRACTION]))),)),))
        self.assertEqual(len(normalize.remove_blank_paragraphs(doc).blocks), 1)

    def test_truly_blank_paragraph_is_still_removed(self):
        """[RQ-NM-02] 음성 조건 — 진짜 빈 문단은 그대로 제거한다."""
        doc = model.Document(blocks=(model.Paragraph(
            inlines=(model.Run(text="  "),)),))
        self.assertEqual(normalize.remove_blank_paragraphs(doc).blocks, ())


class MathPipelineTest(unittest.TestCase):
    """실제 문서가 수식을 출력에 내보내는지 (M-01~M-07 통합)."""

    def _convert(self, case):
        from word2md import reader, writer
        docx = os.path.join(os.path.dirname(GOLDEN), case + ".docx")
        return writer.write(normalize.apply(reader.read(docx)))

    def test_l2_formulas_appear_in_the_output(self):
        """[RQ-NM-14 · M-01~M-07] 정답지의 수식 7개가 출력에 그대로 나온다."""
        out = self._convert("L2_complex_spec")
        for formula in FORMULAS:
            self.assertIn(formula, out, formula)

    def test_no_evidence_leaks_into_the_output(self):
        """[RQ-NM-14] OMML 원문이 출력에 새지 않는다."""
        out = self._convert("L2_complex_spec")
        self.assertNotIn("oMath", out)
        self.assertNotIn("m:t", out)

    def test_block_formulas_are_their_own_blocks(self):
        """[RQ-NM-14] 블록 수식이 독립 블록으로 나온다.

        실측: `m:oMathPara` 문단 35개 전부가 수식 전용이라 문단이 그대로 블록이
        된다. IR 에 블록/인라인 구분을 들 필요가 없는 이유다.
        """
        out = self._convert("L2_complex_spec")
        display = [ln for ln in out.split("\n") if ln.startswith("$$")]
        self.assertEqual(len(display), 5)
        for line in display:
            self.assertTrue(line.endswith("$$"), line)

    def test_evidence_is_empty_everywhere_after_apply(self):
        """[RQ-NM-14] 불변식 — 파이프라인 뒤에 `omml` 이 전부 비어 있다."""
        from word2md import reader
        docx = os.path.join(os.path.dirname(GOLDEN), "L2_math_spec.docx")
        doc = normalize.apply(reader.read(docx))

        def runs(blocks):
            for block in blocks:
                if isinstance(block, model.Table):
                    for row in block.rows:
                        for cell in row:
                            for run in runs(cell.blocks):
                                yield run
                    continue
                for item in block.inlines:
                    if isinstance(item, model.Run):
                        yield item

        leftover = [r.omml for r in runs(doc.blocks) if r.omml]
        self.assertEqual(leftover, [])

if __name__ == "__main__":
    unittest.main()


# --- 추가 원소 조각 (실제 문서 구조를 그대로 옮긴다) ---

def _acc(base, chrv):
    return ('<m:acc><m:accPr><m:chr m:val="%s"/></m:accPr>'
            '<m:e>%s</m:e></m:acc>' % (chrv, base))


def _bar(base, pos):
    return ('<m:bar><m:barPr><m:pos m:val="%s"/></m:barPr>'
            '<m:e>%s</m:e></m:bar>' % (pos, base))


def _box(body):
    return '<m:borderBox><m:e>%s</m:e></m:borderBox>' % body


def _group(base, chrv, pos):
    return ('<m:groupChr><m:groupChrPr><m:chr m:val="%s"/>'
            '<m:pos m:val="%s"/></m:groupChrPr>'
            '<m:e>%s</m:e></m:groupChr>' % (chrv, pos, base))


def _spre(base, sub, sup):
    return ('<m:sPre><m:sub>%s</m:sub><m:sup>%s</m:sup>'
            '<m:e>%s</m:e></m:sPre>' % (sub, sup, base))


def _limlow(base, lim):
    return '<m:limLow><m:e>%s</m:e><m:lim>%s</m:lim></m:limLow>' % (base, lim)


def _func(name, body):
    return '<m:func><m:fName>%s</m:fName><m:e>%s</m:e></m:func>' % (name, body)


def _d(body, beg=None, end=None):
    pr = ""
    if beg is not None or end is not None:
        pr = "<m:dPr>"
        if beg is not None:
            pr += '<m:begChr m:val="%s"/>' % beg
        if end is not None:
            pr += '<m:endChr m:val="%s"/>' % end
        pr += "</m:dPr>"
    return '<m:d>%s<m:e>%s</m:e></m:d>' % (pr, body)


def _mx(rows):
    body = "".join('<m:mr>%s</m:mr>' % "".join('<m:e>%s</m:e>' % c for c in r)
                   for r in rows)
    return '<m:m>%s</m:m>' % body


def _eqarr(rows):
    return '<m:eqArr>%s</m:eqArr>' % "".join(
        '<m:e>%s</m:e>' % r for r in rows)


def _nor(text):
    return '<m:r><m:rPr><m:nor/></m:rPr><m:t>%s</m:t></m:r>' % text


def _latex(fragment):
    return omml.to_latex(_math(fragment))


class ScriptLetterTest(unittest.TestCase):
    r"""수식 모드에 들어온 비라틴 글자 (RQ-OM-05).

    LaTeX 수식 모드는 라틴·그리스 문자만 변수로 조판한다. 한글·한자는 수식
    폰트에 글리프가 없어 렌더되지 않거나 깨진다. **규약이 아니라 문법이다.**

    OMML 이 `m:nor` 로 표시해 주면 이미 `\text{}` 로 나간다. 표시가 없는 문서가
    문제다 — 실측: `sample.docx` 의 `$t=ABC( 계$` 에서 `계` 가 맨몸으로 들어갔다.
    """

    def test_hangul_is_wrapped(self):
        r"""[RQ-OM-05] 표시가 없어도 한글은 `\text{}` 로 감싼다."""
        self.assertEqual(_latex(_r("계산")), r"\text{계산}")

    def test_hangul_mixed_with_latin(self):
        r"""[RQ-OM-05] 라틴과 섞여 있으면 한글 구간만 감싼다.

        통째로 감싸면 `t` 와 `ABC` 가 변수가 아니라 글이 되어 기울임을 잃는다.
        """
        self.assertEqual(_latex(_r("t=ABC(계")), r"t=ABC(\text{계}")

    def test_han_ideograph_is_wrapped(self):
        r"""[RQ-OM-05] 한자도 같다. 유니코드 블록으로 판정하므로 언어에 의존하지 않는다."""
        self.assertEqual(_latex(_r("温度")), r"\text{温度}")

    def test_latin_is_not_wrapped(self):
        """[RQ-OM-05 음성] 라틴 변수는 감싸면 안 된다. 기울임을 잃는다."""
        self.assertEqual(_latex(_r("xy")), "xy")

    def test_greek_is_not_wrapped(self):
        r"""[RQ-OM-05 음성] 그리스 문자는 수식 문자다."""
        self.assertEqual(_latex(_r("α")), r"\alpha")

    def test_unmapped_greek_is_not_wrapped(self):
        r"""[RQ-OM-05 음성] 대응표에 **없는** 그리스 문자도 감싸면 안 된다.

        `α` 는 `SYMBOLS` 가 `\alpha` 로 바꾸므로 `_wrap_script` 에 닿을 때는 이미
        라틴 글자뿐이다. 그 경로만 보면 "그리스를 감싸는" 변이를 놓친다 — 실제로
        변이 검사에서 탈출했다. 대응표가 모르는 글자 38개가 맨몸으로 도착한다.
        """
        self.assertEqual(_latex(_r("Γ")), "Γ")

    def test_digits_and_operators_are_not_wrapped(self):
        """[RQ-OM-05 음성] 숫자·연산자는 이미 정체다."""
        self.assertEqual(_latex(_r("2+3")), "2+3")

    def test_nor_still_wins(self):
        r"""[RQ-OM-05 · RQ-OM-02] `m:nor` 가 있으면 통째로 `\text{}` 다.

        두 규칙이 겹쳐 `\text{\text{…}}` 가 되면 안 된다.
        """
        self.assertEqual(_latex(_nor("운동 에너지")),
                         r"\text{운동 에너지}")

    def test_upright_style_with_hangul(self):
        r"""[RQ-OM-05] `m:sty="p"` + 한글이면 `\mathrm` 이 아니라 `\text` 다.

        `\mathrm` 은 라틴 글자를 세우는 명령이고 한글 글리프를 주지 않는다.
        """
        self.assertEqual(_latex(_r("가", sty="p")), r"\text{가}")


class SymbolSpacingTest(unittest.TestCase):
    """B1a — 치환된 기호 명령 뒤에 글자가 붙으면 명령 이름이 오염된다.

    규약 문제가 아니라 **버그**다. `\\partialu` 는 어떤 규약을 택하든 틀린
    출력이다 (`02_docs/08_math_rules_review.md` §1.4).
    """

    def test_symbol_command_is_separated_from_a_following_letter(self):
        """[RQ-NM-14] `∂u` 는 런 하나다. 붙이면 `\\partialu` 가 된다."""
        self.assertEqual(_latex(_r("∂u")), r"\partial u")

    def test_separation_happens_across_tight_run_boundaries(self):
        """[RQ-NM-14] 첨자는 붙여 쓰지만 명령 경계만은 띄워야 한다.

        실측: `e^{−j2π}` 뒤에 `ft` 런이 와서 `\\pift` 가 됐다.
        """
        self.assertEqual(_latex(_ssup(_r("e"), _r("π") + _r("ft"))),
                         r"e^{\pi ft}")

    def test_no_space_before_a_non_letter(self):
        """[RQ-NM-14] **음성 조건** — 뒤가 글자가 아니면 띄우지 않는다."""
        self.assertEqual(_latex(_r("π") + _r("2")), r"\pi 2")
        self.assertEqual(_latex(_ssup(_r("x"), _r("π") + _r("2"))),
                         r"x^{\pi2}")

    def test_plain_text_is_untouched(self):
        """[RQ-NM-14] **음성 조건** — 치환이 없으면 공백도 없다."""
        self.assertEqual(_latex(_ssup(_r("x"), _r("a") + _r("b"))), "x^{ab}")


class AddedSymbolTest(unittest.TestCase):
    """A군 — 대응표에 빠진 기호."""

    def test_minus_sign_becomes_ascii_hyphen(self):
        """[RQ-NM-14 · F33] U+2212 는 패스 9 가 못 잡는다 — 번역이 뒤에 온다."""
        self.assertEqual(_latex(_r("−b")), "-b")

    def test_missing_greek_letters(self):
        """[RQ-NM-14] 실측으로 `τ` `ζ` `ε` 가 원문 문자로 새어 나갔다."""
        for char, command in (("τ", r"\tau"), ("ζ", r"\zeta"),
                              ("ε", r"\varepsilon")):
            self.assertEqual(_latex(_r(char)), command, char)


class ScriptAndDecorationTest(unittest.TestCase):
    """A군 — 첨자·악센트·테두리 원소."""

    def test_s_pre_puts_scripts_before_the_base(self):
        """[RQ-NM-14] 핵종 표기 `{}_{0}^{1}n`. 안 다루면 `01n` 이 된다."""
        self.assertEqual(_latex(_spre(_r("n", sty="p"), _r("0"), _r("1"))),
                         r"{}_{0}^{1}\mathrm{n}")

    def test_accent_char_selects_the_command(self):
        """[RQ-NM-14] `m:acc` 의 `chr` 가 명령을 고른다 (실측 3종)."""
        for char, command in (("̅", r"\bar"), ("̇", r"\dot"),
                              ("̈", r"\ddot")):
            self.assertEqual(_latex(_acc(_r("x"), char)),
                             "%s{x}" % command, repr(char))

    def test_unknown_accent_keeps_the_body(self):
        """[RQ-NM-14] 모르는 악센트도 내용은 지킨다."""
        self.assertEqual(_latex(_acc(_r("x"), "̰")), "x")

    def test_bar_position_selects_over_or_under(self):
        """[RQ-NM-14] `pos=top` → `\\overline`, `bot` → `\\underline`."""
        self.assertEqual(_latex(_bar(_r("AB"), "top")), r"\overline{AB}")
        self.assertEqual(_latex(_bar(_r("AB"), "bot")), r"\underline{AB}")

    def test_border_box_is_boxed(self):
        """[RQ-NM-14] `m:borderBox` → `\\boxed`."""
        self.assertEqual(_latex(_box(_r("x"))), r"\boxed{x}")

    def test_group_char_is_a_brace(self):
        """[RQ-NM-14] `⏟`+bot → `\\underbrace`, `⏞`+top → `\\overbrace`."""
        self.assertEqual(_latex(_group(_r("x"), "⏟", "bot")),
                         r"\underbrace{x}")
        self.assertEqual(_latex(_group(_r("x"), "⏞", "top")),
                         r"\overbrace{x}")

    def test_lim_low_becomes_a_subscript(self):
        """[RQ-NM-14] `m:limLow` → `밑_{라벨}`. `\\underbrace` 와 합성된다."""
        self.assertEqual(_latex(_limlow(_r("x"), _r("i"))), "x_{i}")
        self.assertEqual(
            _latex(_limlow(_group(_r("mgh"), "⏟", "bot"), _nor("위치"))),
            r"\underbrace{mgh}_{\text{위치}}")

    def test_nor_is_text_not_mathrm(self):
        """[RQ-NM-14] `m:nor` 는 `\\text`, `m:sty="p"` 는 `\\mathrm`.

        구조로 갈린다 — OOXML 이 선언한 값을 쓴다
        (`02_docs/08_math_rules_review.md` §4.3).
        """
        self.assertEqual(_latex(_nor("운동 에너지")), r"\text{운동 에너지}")
        self.assertEqual(_latex(_r("eq", sty="p")), r"\mathrm{eq}")

    def test_bold_style_is_mathbf(self):
        """[RQ-NM-14] `m:sty="b"` → `\\mathbf` (벡터 표기)."""
        self.assertEqual(_latex(_r("F", sty="b")), r"\mathbf{F}")


class FunctionTest(unittest.TestCase):
    """A군 — `m:func`."""

    def test_function_name_then_argument(self):
        """[RQ-NM-14] `\\sin^{2} \\theta`. 안 다루면 `sin2\\theta` 가 된다."""
        self.assertEqual(
            _latex(_func(_ssup(_r("sin", sty="p"), _r("2")), _r("θ"))),
            r"\sin^{2} \theta")

    def test_known_names_become_commands(self):
        """[RQ-NM-14] 아는 함수명은 `\\mathrm{sin}` 이 아니라 `\\sin` 이다."""
        for name, command in (("sin", r"\sin"), ("cos", r"\cos"),
                              ("log", r"\log"), ("det", r"\det"),
                              ("lim", r"\lim")):
            self.assertEqual(_latex(_func(_r(name, sty="p"), _r("x"))),
                             "%s x" % command, name)

    def test_unknown_name_stays_upright(self):
        """[RQ-NM-14] 모르는 이름은 정체로 둔다 — 명령을 만들어내지 않는다."""
        self.assertEqual(_latex(_func(_r("erf", sty="p"), _r("x"))),
                         r"\mathrm{erf} x")

    def test_lim_with_a_lower_limit(self):
        """[RQ-NM-14] `\\lim_{h \\to 0}` — fName 안에 `limLow` 가 든다."""
        self.assertEqual(
            _latex(_func(_limlow(_r("lim", sty="p"), _r("h→0")), _r("x"))),
            r"\lim_{h\rightarrow0} x")


class DelimiterTest(unittest.TestCase):
    """A군 — `m:d` 의 선언된 괄호."""

    def test_default_delimiter_is_parentheses(self):
        """[RQ-NM-14] 선언이 없으면 괄호다 (OOXML 기본값)."""
        self.assertEqual(_latex(_d(_r("x"))), r"\left( x \right)")

    def test_declared_chars_are_used(self):
        """[RQ-NM-14] 실측 구분자 4종."""
        for beg, end, left, right in (
                ("[", "]", r"\left[", r"\right]"),
                ("|", "|", r"\left|", r"\right|"),
                ("‖", "‖", r"\left\|", r"\right\|"),
                ("⌈", "⌉", r"\left\lceil", r"\right\rceil")):
            self.assertEqual(_latex(_d(_r("x"), beg, end)),
                             "%s x %s" % (left, right), beg)


class MatrixEnvironmentTest(unittest.TestCase):
    """B2 — 구분자가 환경을 고르고, 그 구분자는 출력되지 않는다.

    OMML 의 행렬에는 괄호가 없고 바깥 `m:d` 가 들고 있다. LaTeX 는 반대로 괄호가
    환경 이름에 붙어 있다 (`02_docs/08_math_rules_review.md` §2).
    """

    def _cell(self, text):
        return _r(text)

    def test_delimiter_selects_the_environment(self):
        """[RQ-NM-14] 실측 5개 행렬이 정확히 이 대응이다."""
        rows = [[self._cell("a"), self._cell("b")]]
        for beg, end, env in (("[", "]", "bmatrix"), (None, None, "pmatrix"),
                              ("|", "|", "vmatrix")):
            self.assertEqual(
                _latex(_d(_mx(rows), beg, end)),
                r"\begin{%s} a & b \end{%s}" % (env, env), env)

    def test_the_delimiter_is_consumed(self):
        """[RQ-NM-14] 환경이 괄호를 품으므로 `\\left` 를 내지 않는다.

        증거: 정답지에 `\\left\\{` 가 **없다** — `{` 로 감싼 `eqArr` 이
        `\\begin{cases}` 가 되면서 구분자가 사라졌다.
        """
        out = _latex(_d(_mx([[self._cell("a")]]), "[", "]"))
        self.assertNotIn(r"\left", out)

    def test_brace_wrapped_eq_arr_is_cases(self):
        """[RQ-NM-14] `{` + 끝 문자 없음 → `cases`."""
        self.assertEqual(
            _latex(_d(_eqarr([_r("a"), _r("b")]), "{", "")),
            r"\begin{cases} a \\ b \end{cases}")

    def test_bare_eq_arr_is_aligned(self):
        """[RQ-NM-14] 감싸지 않은 `m:eqArr` → `aligned`."""
        self.assertEqual(_latex(_eqarr([_r("a"), _r("b")])),
                         r"\begin{aligned} a \\ b \end{aligned}")

    def test_matrix_rows_and_cells(self):
        """[RQ-NM-14] 칸은 `&`, 행은 `\\\\`."""
        self.assertEqual(
            _latex(_mx([[self._cell("a"), self._cell("b")],
                        [self._cell("c"), self._cell("d")]])),
            r"\begin{matrix} a & b \\ c & d \end{matrix}")

    def test_unknown_delimiter_keeps_both(self):
        """[RQ-NM-14] 표에 없는 구분자는 `matrix` + `\\left` 로 쪼갠다.

        괄호를 잘못 바꾸는 것보다 환경과 괄호를 따로 내는 쪽이 의미를 덜
        왜곡한다 (§2.4).
        """
        out = _latex(_d(_mx([[self._cell("a")]]), "⟨", "⟩"))
        self.assertIn(r"\begin{matrix}", out)
        self.assertIn(r"\left", out)
