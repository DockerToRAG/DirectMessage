# -*- coding: utf-8 -*-
"""CLI — `.docx` → Markdown.

    PYTHONPATH=03_src python3 -m word2md 00_test/L1_naive_spec.docx \\
        -o out.md --media out_media

이미지 링크 접두사는 **`--media` 를 따라간다** (D-38) — 위 예제는
`![](out_media/img001.png)` 를 낸다. 전에는 `media/` 로 못박혀 있어서 이
예제 그대로 쓰면 **링크가 깨졌다.**

출력 인코딩은 UTF-8, 줄바꿈은 `\\n` 으로 고정한다 (AGENTS.md §2-3). 같은 입력
**과 옵션**이면 출력이 바이트 단위로 같다.
"""

from __future__ import annotations

import argparse
import os
import sys

from . import emit, materialize, parse
from .dla import pipeline, walk


def convert(src: str, media: str = "media"):
    """한 문서를 변환한다. `(markdown, {내보낼 이름: 바이트})`."""
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc),
                               pages=labels.pages1)
    # 그림 이름의 확장자를 바이트 머리로 정한다 (F-43) — 바이트는 아래와
    # **같은 길**(`parse.part`)로 읽는다
    out = emit.render(doc, labels, result, prefix=media,
                      read=lambda target: parse.part(src, target))

    # **`parse.part` 로 꺼낸다.** `zipfile` 만 쓰면 풀어놓은 OOXML 트리에서
    # 미디어가 하나도 안 나온다 — 하네스가 그 모양으로 넘긴다.
    blobs = {}
    for target, name in out.media:
        blob = parse.part(src, target)
        if blob is not None:
            blobs[name] = blob
    return out.markdown, blobs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="word2md",
                                 description=".docx → Markdown")
    ap.add_argument("src", help="입력 .docx")
    ap.add_argument("-o", "--out", help="출력 .md (없으면 표준출력)")
    ap.add_argument("--media", help="이미지를 쓸 디렉터리. 링크 접두사가 "
                                     "이 자리를 가리킨다 (D-38)")
    args = ap.parse_args(argv)

    # **링크 접두사를 `--media` 에서 유도한다** (D-38). 못박아 두면
    # `--media out_media` 를 줬을 때 링크가 `media/…` 로 나가 깨진다.
    #
    # 기준은 **출력 `.md` 가 있는 자리**다 — 링크는 그 파일에서 상대로
    # 읽힌다. 표준출력이면 현재 디렉터리를 기준으로 둔다.
    prefix = "media"
    if args.media:
        base = (os.path.dirname(os.path.abspath(args.out)) if args.out
                else os.getcwd())
        prefix = os.path.relpath(os.path.abspath(args.media),
                                 base).replace(os.sep, "/")

    text, blobs = convert(args.src, media=prefix)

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
