# -*- coding: utf-8 -*-
"""정답지 두 쪽을 **개략 기준**으로 견준다 — 외부 문서용.

`04_check/coarse.py` 의 **중립 측정 함수만** 빌려 쓴다 (`_blocks` ·
`_parent` · `_unroot` · `_captions`). 그 파일의 `_sift`/`_report` 는 쓰지
않는다 — 거기 붙은 `EXCLUDE` 는 `sample` 답안 전용이고, 특히
`lambda b: b.math` 가 **외부 문서의 수식 블록을 통째로 빼** 버린다.

**왜 개략 기준인가.** 하네스의 구조 축은 제목의 **절대 수준**을 본다.
pandoc 정답지는 으뜸 제목을 `##` 로 두고(`Heading 2` 스타일) 우리는 `#`
로 정규화한다. 실측으로 이 한 가지 관례 차이가 77 건 중 45 건을 구조
0.000 으로 만들었다. 절대 수준을 빼고 **부모-자식 관계**만 보면 무엇이
남는지가 이 측정이다 (D-20 과 같은 이유).

    python3 05_external/tools/score_coarse.py <픽스처> <결과.json>
"""

from __future__ import annotations

import glob
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md.__main__ import convert                       # noqa: E402


def _coarse():
    path = os.path.join(ROOT, "04_check", "coarse.py")
    spec = importlib.util.spec_from_file_location("check_coarse", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compare(co, want_page: str, got_page: str) -> dict:
    want_blocks, got_blocks = co._blocks(want_page), co._blocks(got_page)
    want, got = co._unroot(co._parent(want_blocks), co._parent(got_blocks))

    shared = [k for k in want if k in got]
    hier_ok = sum(1 for k in shared if want[k] == got[k])
    kinds_w = sorted((co._bare(b.text), b.kind) for b in want_blocks)
    kinds_g = {}
    for block in got_blocks:
        kinds_g.setdefault(co._bare(block.text), block.kind)
    kind_shared = [(t, k) for t, k in kinds_w if t and t in kinds_g]
    kind_ok = sum(1 for t, k in kind_shared if kinds_g[t] == k)

    cap_w, cap_g = co._captions(want_blocks), co._captions(got_blocks)
    cap_shared = [k for k in cap_w if k in cap_g]
    cap_ok = sum(1 for k in cap_shared if cap_w[k] == cap_g[k])

    return {
        "제목_정답": len(want), "제목_우리": len(got),
        "제목_공통": len(shared),
        "상대계층_일치": hier_ok,
        "상대계층_비율": round(hier_ok / len(shared), 4) if shared else None,
        "블록종류_공통": len(kind_shared), "블록종류_일치": kind_ok,
        "블록종류_비율": (round(kind_ok / len(kind_shared), 4)
                     if kind_shared else None),
        "캡션귀속_공통": len(cap_shared), "캡션귀속_일치": cap_ok,
        "캡션귀속_비율": (round(cap_ok / len(cap_shared), 4)
                     if cap_shared else None),
    }


def main(argv) -> int:
    fixtures, dest = argv[0], argv[1]
    co = _coarse()
    out = []
    for docx in sorted(glob.glob(os.path.join(fixtures, "*.docx"))):
        stem = os.path.splitext(os.path.basename(docx))[0]
        gold = os.path.join(fixtures, stem + ".golden.md")
        if not os.path.exists(gold):
            continue
        row = {"case": stem}
        try:
            markdown, _ = convert(docx)
        except BaseException as exc:                       # noqa: BLE001
            row["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:120])
            out.append(row)
            continue
        with open(gold, encoding="utf-8") as handle:
            row.update(compare(co, handle.read(), markdown))
        out.append(row)
    with open(dest, "w", encoding="utf-8") as handle:
        json.dump(out, handle, ensure_ascii=False, indent=1)

    def rate(key):
        vals = [r[key] for r in out if r.get(key) is not None]
        return (sum(vals) / len(vals), len(vals)) if vals else (None, 0)

    print("문서 %d건" % len(out))
    for key in ("상대계층_비율", "블록종류_비율", "캡션귀속_비율"):
        value, n = rate(key)
        print("   %-14s %s   (비교 가능 %d건)"
              % (key, "—" if value is None else "%.4f" % value, n))
    print("→", os.path.relpath(dest, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
