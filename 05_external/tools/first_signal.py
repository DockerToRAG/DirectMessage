# -*- coding: utf-8 -*-
"""제목 인정 신호 중 **`첫 문단` 하나에만** 기댄 제목을 센다.

**이 도구는 은퇴했다 (D-30).** 재는 대상인 `site.path == first` 신호를
2026-11-19 에 없앴다. 아래 수치는 **신호가 있던 때**(변환기 `2c3bf24`
까지)의 것이고, 지금 돌리면 어디서도 0 이 나온다. 남겨 두는 이유는
D-30 의 근거가 이 도구의 출력이기 때문이다.

`dla/headings.py:is_candidate` 는 인정을 OR 로 묶는다. 다른 다섯이 전부
거짓인데 `site.path == first` 때문에 제목이 된 자리를 센다 — 그 자리가
**반증 없이** 만들어진 제목이다.

제품 코드를 **고치지 않는다** (과제 규칙 1). 같은 조건식을 여기서 다시
평가할 뿐이다.
"""

from __future__ import annotations

import collections
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                   # noqa: E402
from word2md.dla import headings, stats as _stats, walk     # noqa: E402


def _stat(doc, sites):
    """`dla/pipeline.py:105` 와 **같은 방법**으로 기준값을 세운다 —
    표 셀 밖의 문단만, `default_size` 를 마지막 수단으로."""
    body = tuple(s for s in sites if not s.in_table)
    return _stats.measure(body, doc.default_size)


def main(argv) -> int:
    rows = []
    for src in argv:
        try:
            doc = parse.parse(src)
            sites = walk.paragraphs(doc)
            stat = _stat(doc, sites)
            # `headings.label` 과 **같은 식**으로 고른다
            first = next((s.path for s in sites
                          if not s.in_table and s.text.strip()), "")
        except BaseException as exc:                        # noqa: BLE001
            rows.append({"src": os.path.basename(src),
                         "error": "%s" % type(exc).__name__})
            continue
        only_first = []
        for site in sites:
            if site.path != first:
                continue
            if headings.declared_tier(site) is not None:
                break               # 스타일이 제목이라고 선언했다 — 정상
            if not headings.is_candidate(site, stat):
                break
            # 신호가 사라진 뒤로는 이 둘이 같은 값이다 (D-30)
            if not headings.is_candidate(site, stat):
                only_first.append(site.text.strip()[:60])
        rows.append({"src": os.path.basename(src),
                     "only_first": only_first})
    bad = [r for r in rows if r.get("only_first")]
    done = [r for r in rows if "only_first" in r]
    # **분모를 분리한다.** 받기가 깨진 파일과 변환이 죽은 문서는 이 신호를
    # 잴 수 없다. 그것을 분모에 넣으면 비율이 낮아 보인다
    print("파일 %d개 · 잰 것 %d개 · 재지 못한 것 %d개"
          % (len(rows), len(done), len(rows) - len(done)))
    print("`첫 문단` 신호 하나로만 생긴 제목이 있는 문서 **%d / %d**"
          % (len(bad), len(done)))
    for row in bad[:20]:
        print("   %-40s %r" % (row["src"][:40], row["only_first"][0]))
    if len(bad) > 20:
        print("   … 외 %d개" % (len(bad) - 20))
    dest = os.path.join(ROOT, "05_external", "results", "first_signal.json")
    json.dump(rows, open(dest, "w", encoding="utf-8"), ensure_ascii=False,
              indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
