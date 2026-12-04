"""Q-27 검증 — 325경로의 마크다운·미디어 전수. 접두사를 `media` 로 고정한다.

    python3 v_outcensus.py <worktree> <paths.txt> <out.txt>

`<worktree>/03_src` 를 `sys.path` 에 넣고 그 트리의 변환기를 쓴다 (SUT).
경로는 저장소 기준 상대이므로 `<worktree>` 로 `chdir` 한다.
"""
import hashlib
import os
import sys


def main():
    tree, list_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    paths = [l.strip() for l in open(list_path, encoding="utf-8") if l.strip()]
    sys.path.insert(0, os.path.join(tree, "03_src"))
    os.chdir(tree)
    from word2md.__main__ import convert     # noqa: PLC0415

    lines = []
    for p in paths:
        try:
            text, blobs = convert(p, media="media")
        except Exception as exc:             # noqa: BLE001
            lines.append("%s | FAIL %s: %s"
                         % (p, type(exc).__name__, exc))
            continue
        md = hashlib.sha256(text.encode("utf-8")).hexdigest()
        bits = ["%s=%d/%s" % (n, len(b),
                              hashlib.sha256(b).hexdigest()[:16])
                for n, b in sorted(blobs.items())]
        lines.append("%s | md=%s len=%d | media %d %s"
                     % (p, md, len(text.encode("utf-8")), len(blobs),
                        " ".join(bits)))
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("wrote %s (%d줄)" % (out_path, len(lines)))


if __name__ == "__main__":
    main()
