# -*- coding: utf-8 -*-
"""변환 출력의 해시를 뜬다 — **변경 전/후 바이트 대조**용.

우리 코퍼스는 작아서(10문서) 어떤 전사 변경이 출력을 흔드는지 못 본다.
외부 304문서는 `page break cache` 2,522개를 들고 있고 위험한 자리가
거기 있다 — 문단 중간 472 · 표 중간 561.

`determinism.py` 와 같은 규약이다. 출력을 저장하지 않고 **해시만** 적는다.

    python3 05_external/tools/convert_hashes.py <출력.txt> <경로...>

두 번 떠서 `diff` 로 견준다. 같으면 출력이 안 바뀐 것이다.
"""

from __future__ import annotations

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md.__main__ import convert                    # noqa: E402


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: convert_hashes.py <출력.txt> <경로...>")
        return 2
    out, paths = argv[0], sorted(argv[1:])
    lines, bad = [], 0
    for index, path in enumerate(paths, 1):
        name = os.path.basename(path)
        try:
            text, blobs = convert(path)
        except Exception as exc:                         # noqa: BLE001
            bad += 1
            lines.append("%-64s ERROR %s" % (name, type(exc).__name__))
            continue
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        media = hashlib.sha256(
            b"".join(k.encode("utf-8") + v
                     for k, v in sorted(blobs.items()))).hexdigest()
        lines.append("%-64s %s %s %6d" % (name, digest[:32], media[:16],
                                          len(text)))
        if index % 50 == 0:
            print("  … %d/%d" % (index, len(paths)), flush=True)
    with open(out, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    print("문서 %d개 · 변환 %d개 · 실패 %d개 → %s"
          % (len(paths), len(paths) - bad, bad, out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
