# -*- coding: utf-8 -*-
"""Q-65 검증 · 탐침 NBSH 가 출력을 바꾸는 문서를 **독립으로** 센다.

제품은 `git archive` 사본을 인자로 받는다. 작업 트리를 읽지 않는다.
한 제품을 한 번만 적재하고 경로 목록 전체를 변환해 sha256 을 찍는다.

    python3 -I 05_external/verify/q65/v_probe.py <03_src> <목록파일>
"""

import hashlib
import sys


def main():
    src, listfile = sys.argv[1], sys.argv[2]
    sys.path.insert(0, src)
    from word2md import __main__ as M
    from word2md.dla import numbers
    print("# 적재 %s" % numbers.__file__, file=sys.stderr)
    paths = [l.rstrip("\n") for l in open(listfile, encoding="utf-8")
             if l.strip()]
    for p in paths:
        try:
            md, _blobs = M.convert(p, media="media")
            digest = hashlib.sha256(md.encode("utf-8")).hexdigest()
        except Exception as exc:                       # noqa: BLE001
            digest = "FAIL:%s" % type(exc).__name__
        print("%s\t%s" % (digest, p))


if __name__ == "__main__":
    main()
