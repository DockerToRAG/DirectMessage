# -*- coding: utf-8 -*-
"""전폭 행 — **측정 쪽과 제품의 답이 같은가** (Q-45 · D-97).

## 왜 필요했는가

전폭 행의 정의가 두 벌로 갈려 있었다.

```text
canon.is_full                 `·` 가 아닌 칸 전부를 원점 하나가 덮는다
측정 도구 여덟 자리            선언이 0 에서 격자 폭까지 / gridSpan == 폭
```

`gridBefore`·`gridAfter` 로 양 끝이 행 밖인 행은 살아 있는 칸을 **전부** 덮어도
폭에 모자라므로 뒤쪽 정의에서 전폭이 아닌 쪽으로 떨어진다. 그 갈래 이름이
결론을 만들었다 — `F21_split.txt` 의 표에서 그 행들이 `부분 병합` 줄로 들어가
F-21 종결의 근거가 된 `0` 밖에 놓였다 (D-97).

두 벌을 한 정의로 모은 뒤, **다시 갈리는 것을 막는 것**이 이 검사다.

## 보는 것

전수 문서의 **모든 표의 모든 행**에서 두 답을 견준다.

```text
05_external/tools/fullrow.full_rows      측정 쪽 (제품을 import 하지 않는다)
word2md.canon.is_full                    제품
```

어긋난 행은 수만 찍지 않고 **문서 · 표 · 행**으로 찍는다.

두 벌은 **독립**이다 — 측정 쪽은 `ir0` 의 선언만 읽어 격자를 다시 세운다.
그래서 이 검사는 한쪽을 폭 비교로 되돌리는 변이에서 빨간불이 된다.

## 합성 증인이 필요한 까닭

`00_test` 에는 양 끝이 행 밖인 전폭 행이 **없다.** 두 정의가 갈리는 자리가
우리 픽스처에 없으므로 코퍼스 대조만으로는 폭 비교로 되돌리는 변이가 **초록을
지나간다** (실측: 00_test 는 초록 · 외부 코퍼스는 빨간불). 그래서 `w:gridBefore`
와 `w:gridAfter` 로 양 끝을 비운 전폭 행을 **합성 증인**으로 두고 기댓값을
글자로 적는다 — `once`·`segs`·`fields` 가 같은 꼴이다.

## 범위를 출력으로 말한다 (Q-55)

인자가 없으면 **`00_test` 와 합성 증인만** 본다 — `00_test` 에는 두 정의가 갈리는
행이 없으므로 상시에서 빨간불을 만드는 것은 증인뿐이다. 전수 대조는 인자로 받은
경로를 본다(AGENTS §7 의 전수 목록 — 상시 묶음이 아니다). 첫 줄이 그 범위를
글자로 찍는다.

**건너뜀은 초록이 아니다.** `--paths <목록>` 의 목록 파일이 없거나 목록의 `.docx`
가 없으면 그만큼 대조하지 않은 것이므로 **끝값 2** 로 낸다 — 초록(0)으로 내면
외부 데이터가 없는 곳에서 전수 대조가 거짓 초록이 된다. 없는 파일은 **읽지
못한 것**(파일은 있는데 파싱이 터졌다 · F-11)과 따로 센다. `$(cat <목록>)` 꼴은
목록 파일이 없으면 인자가 비어 **상시를 돌린다** — 그래서 `--paths` 를 둔다.

    PYTHONPATH=03_src python3 04_check/fullrow.py
    PYTHONPATH=03_src python3 04_check/fullrow.py --paths <목록 파일>  # 전수
    PYTHONPATH=03_src python3 04_check/fullrow.py <경로...>

끝값: 어긋남이 있으면 1 · 어긋남 없이 건너뛴 것이 있으면 2 · 그 밖 0.
"""

from __future__ import annotations

import glob
import importlib.util
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import canon, ir0, parse                       # noqa: E402
from word2md.dla import walk                                # noqa: E402


def _measure():
    """측정 쪽(`05_external/tools/fullrow.py`)을 **그 파일에서** 읽는다.

    이름(`import fullrow`)으로 찾으면 그 파일이 없을 때 이 검사기 자신이
    잡힌다 — 스크립트의 자리가 `sys.path` 에 있다. 그 자리에 `full_rows` 라는
    이름이 생기면 **제품을 제품과 견주고 초록**이 된다 (Q-53). 파일에서 읽으면
    없을 때 그 자리에서 멈춘다. 모듈 이름도 이 검사기와 다르게 준다.
    """
    path = os.path.join(ROOT, "05_external", "tools", "fullrow.py")
    spec = importlib.util.spec_from_file_location("fullrow_measure", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


fullrow = _measure()


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def _product(table) -> frozenset:
    """제품의 답. `canon.build` 가 좌표계를 잇는 **한 자리**다."""
    mark, origin, width, _note = canon.build(table)
    return frozenset(index for index in range(len(table.rows))
                     if canon.is_full(mark[index], origin[index], width))


def _prop(value: int) -> ir0.Prop:
    return ir0.Prop(attrs=(("val", str(value)),))


def _cell(text: str, span: int = 1) -> ir0.Cell:
    runs = (ir0.Run(text=text),) if text else ()
    return ir0.Cell(blocks=(ir0.Paragraph(inlines=runs),), grid_span=span)


def _witness() -> ir0.Table:
    """양 끝이 행 밖인 전폭 행을 담은 합성 표. 격자는 **4열**이다.

        r0  gridBefore 1 · gridAfter 1 · 칸 하나가 가운데 2열     → 전폭
        r1  1열씩 네 칸                                           → 본문
        r2  칸 하나가 4열                                         → 전폭
    """
    return ir0.Table(
        rows=(
            ir0.Row(cells=(_cell("가운데만", 2),),
                    props={"trPr/gridBefore": _prop(1),
                           "trPr/gridAfter": _prop(1)}),
            ir0.Row(cells=tuple(_cell("c%d" % n) for n in range(4))),
            ir0.Row(cells=(_cell("맨 아래", 4),)),
        ),
        grid=tuple(ir0.Length() for _ in range(4)))


def witness(bad: list) -> int:
    """합성 증인 — **기댓값을 손으로 적는다** (AGENTS §6.5). 본 표 수를 낸다.

    r0 은 살아 있는 칸(가운데 2열)을 원점 하나가 덮으므로 **전폭이다.**
    격자 폭과 직접 비교하면 2열이 모자라 전폭에서 떨어진다 — 그 차이를
    여기서 고정한다.
    """
    want = (0, 2)
    table = _witness()
    mine = fullrow.full_rows(table)
    if tuple(mine) != want:
        bad.append("증인 — 측정 쪽이 전폭 %s 라 한다 (기대 %s)"
                   % (list(mine), list(want)))
    theirs = tuple(sorted(_product(table)))
    if theirs != want:
        bad.append("증인 — 제품이 전폭 %s 라 한다 (기대 %s)"
                   % (list(theirs), list(want)))
    return 1


def main(argv=()) -> int:
    argv = list(argv)
    listing = ""
    if argv[:1] == ["--paths"]:
        listing = argv[1] if len(argv) > 1 else ""
        if not os.path.isfile(listing):
            print("범위: 전수 — **건너뜀** · 목록 파일이 없다 (%s)" % listing)
            print("전폭 행 대조를 하지 않았다 — 초록이 아니다")
            return 2
        with open(listing, encoding="utf-8") as handle:
            argv = [line.rstrip("\n") for line in handle if line.strip()]
    docs = sorted(argv) if argv else _docs()
    missing = [path for path in docs if not os.path.isfile(path)]
    docs = [path for path in docs if os.path.isfile(path)]
    bad = []
    seen = witness(bad)
    # 증인과 문서의 어긋남을 **한 수로 세지 않는다** — 분모가 다르다 (Q-56)
    synthetic = len(bad)
    if argv:
        print("범위: 겨눈 집합 — 경로 %d%s · 합성 증인 %d표"
              % (len(argv), " (목록 `%s`)" % listing if listing else "", seen))
    else:
        print("범위: 상시 — 00_test %d문서 · 합성 증인 %d표 (전수 대조는 "
              "AGENTS §7 전수 목록)" % (len(docs), seen))
    tables, rows, full = 0, 0, 0
    read, failed = 0, []
    for path in docs:
        case = unicodedata.normalize("NFC", os.path.basename(path))
        try:
            doc = parse.parse(path)
        except BaseException:                               # noqa: BLE001
            failed.append(case)
            continue
        read += 1
        for site in walk.tables(doc):
            table = site.table
            tables += 1
            rows += len(table.rows)
            mine = frozenset(fullrow.full_rows(table))
            theirs = _product(table)
            full += len(theirs)
            for index in sorted(mine ^ theirs):
                bad.append("%s %s r%d — %s 만 전폭이라 한다"
                           % (case, site.path, index,
                              "측정" if index in mine else "제품"))

    print("증인 %d표 · 문서 %d개 (읽지 못한 것 %d개) · 표 %d개 · 행 %d개 ·"
          " 전폭 행 %d개"
          % (seen, read, len(failed), tables, rows, full))
    if failed:
        print("읽지 못한 것: %s" % ", ".join(sorted(failed)))
    if missing:
        print("**건너뜀** — 없는 파일 %d개 (대조하지 않았다): %s"
              % (len(missing), ", ".join(
                  unicodedata.normalize("NFC", os.path.basename(path))
                  for path in sorted(missing)[:5])))
    if not bad:
        print("전폭 행 — 측정과 제품의 답이 어긋난 행 0건")
        return 2 if missing else 0
    print()
    print("── 어긋남 ──")
    for line in bad[:40]:
        print("   %s" % line)
    if len(bad) > 40:
        print("   … %d건 더" % (len(bad) - 40))
    print()
    print("어긋난 행 %d건 — 증인 %d건 · 문서 %d건"
          % (len(bad), synthetic, len(bad) - synthetic))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
