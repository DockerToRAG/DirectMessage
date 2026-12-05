# -*- coding: utf-8 -*-
"""Q-47 검증 — 목록의 경로를 전부 변환해 `<출력>/NNNN.md` 로 쓴다.

    python3 05_external/verify/q47/v_dump.py <목록파일> <출력디렉터리>

번호는 목록의 **줄 번호**다. 변환 자체는 제품이 하는 일이므로 제품을
부른다 — 견주는 쪽(`v_delta.py`)이 제품을 import 하지 않는다.
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md.__main__ import convert                        # noqa: E402


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: v_dump.py <목록파일> <출력디렉터리>")
        return 2
    listing, out = argv[0], argv[1]
    os.makedirs(out, exist_ok=True)
    with open(listing, encoding="utf-8") as handle:
        rel = [line.strip() for line in handle if line.strip()]
    failed = []
    for index, one in enumerate(rel):
        try:
            text, _blobs = convert(os.path.join(ROOT, one), media="media")
        except BaseException as exc:                        # noqa: BLE001
            failed.append("%04d %s — %s" % (index, one, type(exc).__name__))
            continue
        with open(os.path.join(out, "%04d.md" % index), "w",
                  encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    print("경로 %d개 · 변환 실패 %d개" % (len(rel), len(failed)))
    for line in failed:
        print("   " + line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
