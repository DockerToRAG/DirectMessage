# -*- coding: utf-8 -*-
"""`rels` 조회를 정답지로 잰다.

## 두 가지를 본다

**① 참조 해결률** — `rid` 가 있는 `Drawing`·`Hyperlink` 가 전부 풀리는가.
`rid` 가 없는 것은 미디어가 아니므로(실측: `sample` 의 앵커 선 도형) 분모에서
뺀다.

**② 정답지의 외부 URL** — 정답지에 적힌 `[글자](http…)` 의 URL 이 실제로
`Hyperlink.url` 로 들어왔는가. **이쪽이 본질이다** — 링크 글자와 URL 이 다르기
때문에 `rels` 없이는 복원 경로가 없다. 실측:

    L1_spec02   글자 `사내 표준 포털` → URL `https://standards.example.co.kr/…`

이미지 경로는 정답지와 직접 대조할 수 없다. 정답지가 `media/img003.jpg` 처럼
**출력용으로 이름을 바꿔 적기** 때문이고(원본은 `fig_b.jpg`), 그 이름 정책은
Emitter 소관이다. 그래서 여기서는 해결률만 본다.

사용법:

    PYTHONPATH=03_src python3 04_check/rels.py
"""

from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                      # noqa: E402
from word2md.dla import walk                        # noqa: E402

_LINK = re.compile(r"\]\((https?://[^)\s]+)\)")


def _refs(doc: ir0.Document):
    """본문의 `Drawing`·`Hyperlink` 를 경로와 함께 낸다."""
    for site in walk.paragraphs(doc):
        for item in site.para.inlines:
            if isinstance(item, (ir0.Drawing, ir0.Hyperlink)):
                yield site.path, item


def _report(case: str, docx: str, golden: str) -> bool:
    doc = parse.parse(docx)
    images = links = resolved = norid = 0
    urls = set()
    for _, item in _refs(doc):
        if isinstance(item, ir0.Drawing):
            if not item.rid:
                norid += 1
                continue
            images += 1
            resolved += bool(item.target)
        else:
            links += 1
            resolved += bool(item.url)
            if item.url:
                urls.add(item.url)

    want = set()
    if golden:
        with open(golden, "r", encoding="utf-8") as handle:
            want = set(_LINK.findall(handle.read()))
    missing = sorted(want - urls)

    print("  %-18s 그림 %2d · 링크 %d · 해결 %2d/%2d · rid없음 %d"
          % (case, images, links, resolved, images + links, norid), end="")
    if golden:
        print(" · 정답지 URL %d/%d" % (len(want) - len(missing), len(want)))
    else:
        print(" · 정답지 없음")
    for url in missing:
        print("     **정답지에 있으나 IR0 에 없음**: %s" % url)
    return resolved == images + links and not missing


def main() -> int:
    good = True
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        docx = os.path.join(ROOT, "00_test", case + ".docx")
        if os.path.exists(docx):
            good &= _report(case, docx, golden)
    extra = os.path.join(ROOT, "00_test", "sample", "sample.docx")
    if os.path.exists(extra):
        _report("sample", extra, "")
    print()
    print("참조 해결과 정답지 URL: %s" % ("전부 일치" if good else "불일치 있음"))
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())
