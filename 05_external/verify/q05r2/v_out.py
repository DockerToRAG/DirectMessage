# -*- coding: utf-8 -*-
"""00_test 의 docx 전부를 변환해 md·media 해시를 낸다. 미디어 접두사를 **같은 값**으로 고정한다."""
import glob
import hashlib
import os
import subprocess
import sys
import unicodedata

root, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
docs = sorted(glob.glob(os.path.join(root, "00_test", "**", "*.docx"),
                        recursive=True))
docs = [d for d in docs if "/_out/" not in d]
env = dict(os.environ, PYTHONPATH=os.path.join(root, "03_src"))
for src in docs:
    case = unicodedata.normalize("NFC", os.path.basename(src))[:-5]
    md = os.path.join(out, case + ".md")
    media = os.path.join(out, case + "_media")
    subprocess.run([sys.executable, "-m", "word2md", src, "-o", md,
                    "--media", media], cwd=root, env=env,
                   check=True, stdout=subprocess.DEVNULL)
    h = hashlib.sha256(open(md, "rb").read()).hexdigest()[:16]
    mh = []
    for f in sorted(glob.glob(os.path.join(media, "*"))):
        mh.append(os.path.basename(f) + ":" +
                  hashlib.sha256(open(f, "rb").read()).hexdigest()[:12])
    print("%-40s %s  media[%d] %s" % (case, h, len(mh), " ".join(mh)))
