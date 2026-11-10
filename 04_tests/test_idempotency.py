"""멱등성 전수 검사 (RQ-NM-10).

패스 하나하나가 멱등인 것으로는 부족하다. **여러 패스의 조합**이 이것을 세 번
깨뜨렸다 — 두 패스가 함께 비우는 문단, 인접성 의존 패스의 위치, 캡션을 하나씩
보는 판정(RQ-NM-10 ① · 10a · 10b).

그래서 블록 12종을 길이 2~4 로 **전수 조합**해 확인한다. 난수를 쓰지 않으므로 같은
코드에서 같은 수가 나온다 (AGENTS.md 2.3).

이 검사는 세션 밖의 임시 스크립트로만 돌리고 있었다. 결과는 보고서에 숫자로
남았지만 재현 수단이 없었으므로 회귀 방지에 쓰이지 않았다. 정식 테스트로 옮긴다.
"""

from __future__ import annotations

import itertools
import os
import unittest

from word2md import model, normalize, writer

PX = model.Length.from_px
TWIP = model.Length.from_twip


def _run(text, **kwargs):
    return model.Run(text=text, **kwargs)


def _para(*inlines, **kwargs):
    return model.Paragraph(inlines=tuple(inlines), **kwargs)


def _cell(*blocks):
    return model.Cell(blocks=tuple(blocks))


def _table(rows, **kwargs):
    return model.Table(rows=tuple(tuple(r) for r in rows), **kwargs)


IMAGE = model.Image(rid="rId3", width=PX(265), height=PX(204))
ICON = model.Image(rid="rId9", width=PX(20), height=PX(20))

# 번역 전 블록 수식. `text` 가 비어 있어서 빈 문단 제거와 충돌하는 유일한 블록이다
# (RQ-NM-14). 네임스페이스를 직접 선언한다 — 없으면 ParseError 를 패스가 빈
# 문자열로 삼켜서 조용히 통과한다.
MATH_XML = ('<m:oMathPara xmlns:m="http://schemas.openxmlformats.org/'
            'officeDocument/2006/math"><m:oMath><m:f><m:num><m:r><m:t>a'
            '</m:t></m:r></m:num><m:den><m:r><m:t>b</m:t></m:r></m:den>'
            '</m:f></m:oMath></m:oMathPara>')

# 블록 15종. 실제 픽스처에서 멱등성을 깨뜨린 조합(아이콘·캡션·표·스페이서)을 모두
# 포함한다. 키는 조합 이름에 쓰이므로 실패 입력을 바로 재현할 수 있다.
ALPHABET = {
    "B": lambda: _para(_run("−5 °C “특성”  값")),
    "H": lambda: _para(_run("1. 개요", bold=True), style_name="Heading 1"),
    "I": lambda: _para(IMAGE),
    "K": lambda: _para(_run("  "), ICON),
    "M": lambda: _para(model.Run(omml=MATH_XML)),
    # 스타일 없이 본문에 번호만 적힌 절 제목 (RQ-NM-19). 두 번 이상 나오는 조합에서
    # 번호 폴백이 발동하므로, 관문이 자기가 쓴 `level` 을 다시 읽는 자리를 건드린다.
    "N": lambda: _para(_run("1. 개요")),
    "L": lambda: _table([[_cell(_para(IMAGE))],
                         [_cell(_para(_run("그림 3. 배치", italic=True)))]],
                        borderless=True),
    "V": lambda: _table([[_cell(_para(_run("문서번호"))),
                          _cell(_para(_run(":"))),
                          _cell(_para(_run("T-1")))],
                         [_cell(_para(_run("과제번호"))),
                          _cell(_para(_run(":"))),
                          _cell(_para(_run("P-2")))]],
                        borderless=True),
    "Q": lambda: _para(_run("인용문", italic=True), indent=TWIP(504)),
    "S": lambda: _para(_run("")),
    "T": lambda: _table([[_cell(_para(_run("항목", bold=True))),
                          _cell(_para(_run("값", bold=True)))],
                         [_cell(_para(_run("전압"))),
                          _cell(_para(_run("3.3 V")))]]),
    "f": lambda: _para(_run("그림 1. 블록도", italic=True)),
    "p": lambda: _para(_run("", break_page=True)),
    "t": lambda: _para(_run("표 1. 사양", italic=True)),
    "u": lambda: _para(_run("표 2. 특성", italic=True)),
}

# 길이 4 까지 돌리면 54,225 개 입력이 된다. 단위 스위트가 0.2초인데 거기에 수십 초를
# 얹으면 아무도 돌리지 않게 되므로, 기본은 길이 3 까지(3,600개)로 두고 전체는
# `05_run_tests.sh` 가 환경변수로 켠다. 건너뛰는 것이 아니라
# **범위를 줄이는** 것이므로 조용히 통과하는 테스트는 생기지 않는다.
FULL_SWEEP_ENV = "WORD2MD_FULL_SWEEP"
QUICK_LENGTHS = (2, 3)
FULL_LENGTHS = (2, 3, 4)


def _lengths():
    return FULL_LENGTHS if os.environ.get(FULL_SWEEP_ENV) else QUICK_LENGTHS


def _corpus():
    """결정적 전수 조합. `sorted` 로 키 순서를 고정한다."""
    keys = sorted(ALPHABET)
    for length in _lengths():
        for combo in itertools.product(keys, repeat=length):
            yield ("".join(combo),
                   model.Document(blocks=tuple(ALPHABET[k]() for k in combo)))


def _blame(doc, passes):
    """두 번째 적용에서 문서를 바꾸는 패스의 이름. 실패 원인 추적용."""
    guilty = []
    for run_pass in passes:
        after = run_pass(doc)
        if after != doc:
            guilty.append(run_pass.__name__)
        doc = after
    return guilty


class ExhaustiveIdempotencyTest(unittest.TestCase):

    def test_corpus_size_is_fixed(self):
        """[AGENTS.md 2.3] 코퍼스가 결정적이어야 숫자를 비교할 수 있다."""
        expected = sum(len(ALPHABET) ** n for n in _lengths())
        self.assertEqual(sum(1 for _ in _corpus()), expected)
        self.assertEqual({QUICK_LENGTHS: 3600, FULL_LENGTHS: 54225}[_lengths()],
                         expected)

    def test_pipeline_is_idempotent_on_every_combination(self):
        """[RQ-NM-10] `apply(apply(d)) == apply(d)` 가 전 조합에서 성립한다.

        IR 과 **마크다운**을 함께 본다. IR 비교만으로는 작성기가 차이를 흡수하는
        경우를 놓친다 — 실제로 작성기가 빈 블록을 건너뛰어 IR 의 차이를 가린 적이
        있다. 코퍼스를 한 번만 돌기 위해 두 검사를 합쳤다.

        위반이 나오면 조합 이름과 **원인 패스**를 함께 띄운다. 조합 이름만으로는
        어느 패스가 범인인지 알 수 없어 디버깅이 되지 않는다.
        """
        violations = []
        for name, doc in _corpus():
            once = normalize.apply(doc)
            twice = normalize.apply(once)
            if twice == once and writer.write(twice) == writer.write(once):
                continue
            violations.append((name, "출력도 다름" if
                               writer.write(twice) != writer.write(once)
                               else "IR 만 다름",
                               tuple(_blame(once, normalize.PASSES))))
            if len(violations) >= 5:
                break
        self.assertEqual(violations, [], "멱등성 위반: %s" % (violations,))


if __name__ == "__main__":
    unittest.main()
