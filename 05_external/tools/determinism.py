# -*- coding: utf-8 -*-
"""같은 입력 2회 변환, 출력 바이트 비교 (AGENTS.md §2-3).

**다른 프로세스에서** 두 번 돌린다. 같은 프로세스 안에서 두 번 부르면
모듈 전역 캐시(`parse._RELS`·`_CHARTS`)가 둘째 호출을 도와서 비결정성을
숨길 수 있다. 해시 씨앗도 프로세스마다 달라야 `set` 순회 의존을 잡는다.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ONE = """
import sys, hashlib
sys.path.insert(0, %r)
from word2md.__main__ import convert
text, blobs = convert(sys.argv[1])
h = hashlib.sha256(text.encode('utf-8'))
for name in sorted(blobs):
    h.update(name.encode('utf-8')); h.update(blobs[name])
print(h.hexdigest())
""" % os.path.join(ROOT, "03_src")


def once(src: str, seed: str) -> str:
    env = dict(os.environ, PYTHONHASHSEED=seed, PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run([sys.executable, "-c", ONE, src],
                          capture_output=True, timeout=120, env=env, cwd=ROOT)
    if proc.returncode != 0:
        return "ERR:" + proc.stderr.decode("utf-8", "replace")[-80:].strip()
    return proc.stdout.decode().strip()


def main(argv) -> int:
    bad = 0
    done = 0
    for src in argv:
        a, b = once(src, "0"), once(src, "12345")
        if a.startswith("ERR:") or b.startswith("ERR:"):
            continue                    # 변환 실패는 탐침이 따로 센다
        done += 1
        if a != b:
            bad += 1
            print("**어긋남** %s\n   %s\n   %s"
                  % (os.path.basename(src), a, b))
    print("비교 %d문서 · 바이트 불일치 %d건" % (done, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
