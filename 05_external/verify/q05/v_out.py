"""`00_test` 문서 전부를 변환해 `.md` 와 미디어 바이트를 적는다."""
import glob
import hashlib
import os
import sys
import unicodedata

ROOT = sys.argv[1]
OUT = sys.argv[2]
sys.path.insert(0, os.path.join(ROOT, "03_src"))
import word2md.__main__ as mm                       # noqa: E402

docs = sorted(glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                        recursive=True),
              key=lambda p: unicodedata.normalize(
                  "NFC", os.path.relpath(p, ROOT)))
os.makedirs(OUT, exist_ok=True)
for p in docs:
    case = unicodedata.normalize("NFC", os.path.basename(p))[:-5]
    md, blobs = mm.convert(p, "media")
    with open(os.path.join(OUT, case + ".md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    lines = ["%s %s" % (hashlib.sha256(v).hexdigest()[:16], k)
             for k, v in sorted(blobs.items())]
    with open(os.path.join(OUT, case + ".media.txt"), "w",
              encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
print("문서 %d개" % len(docs))
