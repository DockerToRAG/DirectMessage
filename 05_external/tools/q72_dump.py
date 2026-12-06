# -*- coding: utf-8 -*-
"""Q-72 · 제품 한 벌로 **목록 파일의 모든 문서를 변환**해 지문을 뜬다.

## 어느 제품을 읽는가

`--src <03_src 경로>` 로 **인자로 받는다.** 작업 트리를 읽지 않는다 — 같은
가지에서 남이 `03_src` 를 고치고 있으면 작업 트리를 겨눈 측정이 그 사람의
미커밋 변경을 내 수로 적는다 (Q-64 가 그렇게 오염됐다). `git archive <커밋>
03_src` 로 꺼낸 사본을 겨누고, **적재한 파일 경로를 manifest 머리에 적는다.**

이 파일은 `ROOT` 를 자기 `__file__` 에서 유도하지 않는다 — 그래서
`argparse` 와 `sys.path` 의 차례 문제가 없다.

## 경로는 **목록 파일**에서 읽는다

코퍼스에 **공백 든 파일 이름**이 있다. 쉘 인자로 넘기면 쪼개진다.

색인은 **목록 파일의 줄 번호**(1부터, 4자리)다 — 다른 벌과 색인이 같아야
견줄 수 있다.

## §6.6 — 이 도구는 **글자를 세지 않는다**

여기서는 `.md` 와 미디어의 `sha256` 만 뜬다. 글자의 출력 횟수(0번 손실 ·
1번 · 2번 이상 중복)는 **`q72_cmp.py` 가 세 갈래를 같은 표에** 찍는다.

사용법:

    python3 -I 05_external/tools/q72_dump.py \\
        --src /tmp/sb/s3/03_src \\
        --paths 05_external/results/Q64_paths.txt \\
        --out /tmp/dump/s3

끝값은 변환이 터진 문서가 있으면 1 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import hashlib
import io
import os
import sys
import traceback


def _sha(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def media_sha(blobs) -> str:
    """미디어의 **이름과 바이트**를 함께 넣은 지문. 이름 차례로 고정한다."""
    got = hashlib.sha256()
    for name in sorted(blobs):
        got.update(name.encode("utf-8"))
        got.update(b"\x00")
        got.update(_sha(blobs[name]).encode("ascii"))
        got.update(b"\n")
    return got.hexdigest()


def read_paths(where: str):
    with io.open(where, encoding="utf-8") as fh:
        return [line.rstrip("\n") for line in fh if line.strip()]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="<03_src 경로>")
    ap.add_argument("--paths", required=True, help="문서 목록 파일")
    ap.add_argument("--out", required=True, help="결과 디렉터리")
    ap.add_argument("--root", default=".", help="문서 경로의 기준 디렉터리")
    args = ap.parse_args(argv)

    src = os.path.abspath(args.src)
    sys.path.insert(0, src)
    from word2md.__main__ import convert                    # noqa: PLC0415
    from word2md.dla import numbers                         # noqa: PLC0415

    paths = read_paths(args.paths)
    os.makedirs(os.path.join(args.out, "md"), exist_ok=True)
    lines = ["# 적재한 제품: %s" % numbers.__file__,
             "# 목록 파일: %s (%d줄)" % (args.paths, len(paths))]
    bad = 0
    for index, one in enumerate(paths, start=1):
        where = os.path.join(args.root, one)
        try:
            text, blobs = convert(where)
        except Exception:                                   # noqa: BLE001
            bad += 1
            lines.append("%04d\tTERJIM\tTERJIM\t%s" % (index, one))
            sys.stderr.write("%04d %s\n%s\n" % (index, one,
                                                traceback.format_exc()))
            continue
        blob = text.encode("utf-8")
        with io.open(os.path.join(args.out, "md", "%04d.md" % index), "wb") \
                as fh:
            fh.write(blob)
        lines.append("%04d\t%s\t%s\t%s"
                     % (index, _sha(blob), media_sha(blobs), one))
    with io.open(os.path.join(args.out, "manifest.tsv"), "w",
                 encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    sys.stderr.write("터진 문서 %d개\n" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
