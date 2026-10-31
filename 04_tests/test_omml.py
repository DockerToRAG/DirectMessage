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

from word2md import omml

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


if __name__ == "__main__":
    unittest.main()
