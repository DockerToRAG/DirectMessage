"""Q-80 검증 — 독립 변환 덮개. 작업자의 `pgspan.py` 를 쓰지 않는다.

주어진 제품 트리(`--root`/03_src)로 목록의 문서를 전부 변환해
`--out/<순번>.md` 로 쓴다. 순번은 목록 순서이므로 두 트리의 산출물이
파일 이름으로 1:1 맞는다 (경로에 공백·한글이 있어도 안전하다).
"""
import argparse
import os
import sys
import traceback


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--list", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    sys.path.insert(0, os.path.join(args.root, "03_src"))
    from word2md.__main__ import convert   # noqa: E402

    with open(args.list, encoding="utf-8") as fh:
        paths = [l.rstrip("\n") for l in fh if l.strip()]
    os.makedirs(args.out, exist_ok=True)
    fails = []
    for index, path in enumerate(paths):
        try:
            text, _ = convert(path)
        except Exception as exc:                       # noqa: BLE001
            fails.append((index, path, repr(exc)))
            continue
        with open(os.path.join(args.out, "%04d.md" % index),
                  "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    with open(os.path.join(args.out, "_manifest.txt"),
              "w", encoding="utf-8", newline="\n") as fh:
        for index, path in enumerate(paths):
            fh.write("%04d\t%s\n" % (index, path))
    with open(os.path.join(args.out, "_fails.txt"),
              "w", encoding="utf-8", newline="\n") as fh:
        for index, path, err in fails:
            fh.write("%04d\t%s\t%s\n" % (index, path, err))
    print("변환 %d / 실패 %d (제품 %s)"
          % (len(paths) - len(fails), len(fails),
             os.path.join(args.root, "03_src")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
