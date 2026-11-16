# -*- coding: utf-8 -*-
"""CLI — `.docx` → Markdown.

    PYTHONPATH=03_src python3 -m word2md 00_test/L1_naive_spec.docx \\
        -o out.md --media out_media

출력 인코딩은 UTF-8, 줄바꿈은 `\\n` 으로 고정한다 (AGENTS.md §2-3). 같은 입력
이면 출력이 바이트 단위로 같다.
"""

from __future__ import annotations

import argparse
import os
import sys
import zipfile

from . import emit, materialize, parse
from .dla import pipeline, walk


def convert(src: str):
    """한 문서를 변환한다. `(markdown, {내보낼 이름: 바이트})`."""
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc))
    out = emit.render(doc, labels, result)

    blobs = {}
    if out.media and zipfile.is_zipfile(src):
        with zipfile.ZipFile(src) as archive:
            names = set(archive.namelist())
            for target, name in out.media:
                if target in names:
                    blobs[name] = archive.read(target)
    return out.markdown, blobs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="word2md",
                                 description=".docx → Markdown")
    ap.add_argument("src", help="입력 .docx")
    ap.add_argument("-o", "--out", help="출력 .md (없으면 표준출력)")
    ap.add_argument("--media", help="이미지를 쓸 디렉터리")
    args = ap.parse_args(argv)

    text, blobs = convert(args.src)

    if args.out:
        folder = os.path.dirname(os.path.abspath(args.out))
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)

    if args.media and blobs:
        for name, blob in sorted(blobs.items()):
            where = os.path.join(args.media, os.path.basename(name))
            os.makedirs(os.path.dirname(where) or ".", exist_ok=True)
            with open(where, "wb") as handle:
                handle.write(blob)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
