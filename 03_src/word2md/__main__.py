"""word2md 명령행 진입점 (최소형).

전체 명령행 요구사항(RQ-CLI-01~05)은 8단계 소관이다. 여기서는 하네스에 붙여
점수를 측정할 수 있을 만큼만 둔다.

파이프라인 배선은 여기 한 곳에 있다:

    read → IR → pass 0..10 → media → meta → write

media 와 meta 는 패스가 아니다 — 묶음 바이트와 입력 파일명이 필요한데 패스는
IR 만 본다 (AGENTS.md 4). 패스 뒤에 두는 이유는 각 모듈 docstring 에 적었다.
"""

from __future__ import annotations

import argparse
import io
import os
import sys
from typing import List, Optional

from . import media, meta, normalize, package, reader, writer


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="word2md", description="DOCX(OOXML) → RAG 전처리용 마크다운")
    parser.add_argument("source", help="docx 파일 또는 풀어놓은 OOXML 디렉터리")
    parser.add_argument("-o", "--out", default="-",
                        help="출력 마크다운 경로. `-` 는 표준 출력")
    parser.add_argument("--media", default="",
                        help="이미지 바이트를 떨굴 디렉터리. 비우면 쓰지 않는다")
    args = parser.parse_args(argv)

    try:
        package.validate(args.source)
        pkg = package.Package(args.source)
        document = normalize.apply(reader.read(args.source))
        document, plan = media.assign(document, pkg.rels("word/document.xml"))
        document = meta.collect(document, pkg, args.source)
        if args.media:
            media.extract(pkg, plan, args.media)
    except (ValueError, OSError) as error:
        print("변환 실패: %s" % error, file=sys.stderr)
        return 1

    text = writer.write(document)
    if args.out == "-":
        sys.stdout.write(text)
        return 0
    parent = os.path.dirname(os.path.abspath(args.out))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with io.open(args.out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
