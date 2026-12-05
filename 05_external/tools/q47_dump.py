# -*- coding: utf-8 -*-
"""목록 파일의 경로를 전부 변환해 `<출력>/NNNN.md` 로 쓴다 (Q-47).

    python3 05_external/tools/q47_dump.py <목록파일> <출력디렉터리>

경로는 **목록 파일에서 읽는다** — 코퍼스에 공백이 든 파일명이 있어 쉘 인자로
넘기면 쪼개진다.

번호는 목록의 **줄 번호**다. 그래서 두 판본에서 같은 번호가 같은 문서를
가리키고, `q47_delta.py` 가 둘을 짝지어 견준다. 저장을 해시가 아니라
**전문**으로 하는 이유는 바뀐 자리를 **줄 단위로** 보여야 하기 때문이다.

쓰는 자리는 저장소 밖(스크래치)으로 둔다 — 산출물을 저장소에 두지 않는다
(D-26).
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md.__main__ import convert                        # noqa: E402


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: q47_dump.py <목록파일> <출력디렉터리>")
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
                  encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    print("경로 %d개 · 변환 실패 %d개" % (len(rel), len(failed)))
    for line in failed:
        print("   " + line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
