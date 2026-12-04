# -*- coding: utf-8 -*-
"""주어진 `03_src` 로 문서를 변환해 **Markdown 의 sha256** 을 찍는다.

변이가 **어느 문서의 바이트를 바꾸는가**를 세는 데 쓴다. 두 판본의 출력을
`diff` 하면 움직인 문서만 남는다.

경로는 **목록 파일**에서 한 줄씩 읽는다. 쉘 인자로 넘기지 않는 이유:
받은 코퍼스에는 **공백이 든 파일명**이 있어 쪼개진다 (Q-46 에서 겪었다 —
`FileNotFoundError` 둘이 제품이 아니라 이 자리였다).

사용법:

    find 00_test -name '*.docx' -not -name '~$*' | sort > /tmp/list.txt
    python3 05_external/tools/q46_bytes.py "$PWD/03_src" /tmp/list.txt
"""

from __future__ import annotations

import hashlib
import io
import sys


def main(argv) -> int:
    sys.path.insert(0, argv[0])
    from word2md.__main__ import convert                   # noqa: PLC0415
    paths = [line.rstrip("\n")
             for line in io.open(argv[1], encoding="utf-8") if line.strip()]
    for src in paths:
        try:
            markdown, _ = convert(src)
        except Exception as exc:                           # noqa: BLE001
            print("FAIL:%-22s %s" % (type(exc).__name__, src))
            continue
        print("%s %s"
              % (hashlib.sha256(markdown.encode("utf-8")).hexdigest(), src))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
