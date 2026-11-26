# -*- coding: utf-8 -*-
"""L-1 §4 — 퇴화로 바꿨을 때의 **전후 출력**. 측정 전용.

    python3 05_external/tools/border_diff_worker.py <문서> <표경로...>

## 어디를 건드려 흉내내는가

격자의 `퇴화` 는 지금 **둘째 의견**이다 (`TableLabel.canon`) — 출력을 정하는
것은 D1 의 `kind` 다. `kind` 가 `data` 가 아니면 `emit._group` 이 표를 풀어
칸을 블록으로 낸다 (`emit.py:744`).

그래서 전후를 보려면 D1 의 `kind` 를 바꿔야 한다. `tables.classify` 를 감싸
대상 표의 `kind` 만 `degenerate_row` 로 바꾼 뒤 **파이프라인 전체를 다시**
돈다 — 라벨만 바꿔 끼우면 `D3`(제목 후보)이 바뀐 라벨을 못 보기 때문이다
(`pipeline._d3` 가 `_PROMOTE` 를 읽는다).

**파이프라인 코드를 고치지 않는다.** 이 파일 안에서만 감싼다.
"""
from __future__ import annotations

import dataclasses
import difflib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

import word2md.__main__ as _cli                            # noqa: E402
from word2md.dla import tables as _tables                  # noqa: E402


def patched(targets):
    plain = _tables.classify

    def wrapped(tsites):
        out = []
        for label in plain(tsites):
            if label.path in targets:
                label = dataclasses.replace(label, kind="degenerate_row",
                                            source="inferred",
                                            evidence="L-1 흉내")
            out.append(label)
        return tuple(out)
    return plain, wrapped


def main():
    src, targets = sys.argv[1], set(sys.argv[2:])
    before, _ = _cli.convert(src)
    plain, wrapped = patched(targets)
    _tables.classify = wrapped
    try:
        after, _ = _cli.convert(src)
    finally:
        _tables.classify = plain
    diff = list(difflib.unified_diff(before.splitlines(),
                                     after.splitlines(),
                                     "전", "후", n=2, lineterm=""))
    print(json.dumps({"src": os.path.basename(src),
                      "targets": sorted(targets),
                      "same": before == after,
                      "diff": diff}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                        # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
