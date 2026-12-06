"""검증자의 독립 코드 — 한 제품 사본으로 코퍼스 전체를 변환해 해시를 남긴다.

제품은 **인자로 받은 `03_src`** 에서 적재한다 (작업 트리를 읽지 않는다).
출력: TSV  경로 \t md해시 \t 미디어해시 \t 상태
`--md-dir` 을 주면 마크다운 본문도 그 아래에 남긴다 (번호 이름).

사용: python3 -I v_dump.py --src <03_src> --paths <목록> --out <tsv>
      [--md-dir <디렉터리>]
"""
import argparse
import hashlib
import os
import sys
import traceback


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--paths", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--md-dir")
    a = ap.parse_args()
    sys.path.insert(0, os.path.abspath(a.src))
    import word2md.__main__ as cli
    print("적재한 제품: %s" % cli.__file__, file=sys.stderr)
    paths = [l.rstrip("\n") for l in open(a.paths, encoding="utf-8")
             if l.strip()]
    if a.md_dir:
        os.makedirs(a.md_dir, exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        for i, rel in enumerate(paths):
            try:
                md, blobs = cli.convert(rel, media="media")
                h = hashlib.sha256(md.encode("utf-8")).hexdigest()
                mh = hashlib.sha256(
                    "".join("%s:%s\n" % (k, hashlib.sha256(v).hexdigest())
                            for k, v in sorted(blobs.items()))
                    .encode("utf-8")).hexdigest()
                state = "ok"
                if a.md_dir:
                    with open(os.path.join(a.md_dir, "%04d.md" % i), "w",
                              encoding="utf-8") as g:
                        g.write(md)
            except Exception:                        # noqa: BLE001
                h = mh = "-"
                state = "터졌다:" + traceback.format_exc(0).strip().replace(
                    "\n", " ")[:80]
            fh.write("%s\t%s\t%s\t%s\n" % (rel, h, mh, state))
    print("끝: %d 문서" % len(paths), file=sys.stderr)


if __name__ == "__main__":
    main()
