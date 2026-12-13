# -*- coding: utf-8 -*-
"""외부 테스트셋을 **문서마다 한 폴더**로 변환해 둔다. 검토용이다 (D-23).

`regen_external.sh` 가 부른다. 직접 불러도 된다.

폴더 이름을 데이터셋마다 다르게 짓는다.

    A  pandoc         케이스 이름 그대로            `tabs`
    B  BizDocBench    문서 id 그대로               `finance_019`
    C  docx-corpus    `<유형>_<언어>_<해시 앞12>`   `forms_ko_0b3859a721fa`
    D  00_test        케이스 이름 그대로            `L1_spec02`
    E  au_gov         파일 이름 그대로              `dgs_annual_2024-25`

`D` 는 우리 코퍼스다. `08_output/md/` 에도 같은 변환 결과가 있지만 거기에는
**원본 `.docx` 가 없다** — `04_check/output.py` 가 그 디렉터리의 파일을
하나하나 대조하고 남는 파일을 낡음으로 보기 때문에 원본을 끼워 넣을 수 없다.
그래서 여기에 따로 둔다. 두 곳의 `.md` 는 같은 함수가 낸 같은 글자다.

C 의 파일 이름은 64 자 sha256 이라 그대로 두면 눈으로 못 찾는다. 유형과
언어를 앞에 붙여 **정렬만 해도 층이 보이게** 한다.

변환이 죽는 문서는 `_FAILED.txt` 에 사유를 적고 넘어간다 — 받은 것은 믿을
수 없는 입력이므로(과제 규칙 5) 하나가 죽어도 나머지를 만든다.
"""

from __future__ import annotations

import glob
import os
import shutil
import sys
import traceback
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md.__main__ import convert                       # noqa: E402

DATA = os.path.join(ROOT, "05_external", "data")
OUT = os.path.join(ROOT, "08_output", "external")


def _meta():
    """docx-corpus 표본의 `id → (유형, 언어)`."""
    out = {}
    path = os.path.join(DATA, "docx-corpus", "sample.txt")
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("#") or not line.strip():
                continue
            ident, kind, lang = line.split("\t")[:3]
            out[ident] = (kind, lang)
    return out


def _sets():
    book = _meta()

    def c_name(path):
        ident = os.path.basename(path)[: -len(".docx")]
        kind, lang = book.get(ident, ("unknown", "xx"))
        return "%s_%s_%s" % (kind, lang, ident[:12])

    return [
        ("A_pandoc",
         sorted(glob.glob(os.path.join(DATA, "pandoc", "repo", "test",
                                       "docx", "*.docx"))),
         lambda p: unicodedata.normalize(
             "NFC", os.path.basename(p))[: -len(".docx")]),
        ("B_bizdocbench",
         sorted(glob.glob(os.path.join(DATA, "bizdocbench", "files",
                                       "*.docx"))),
         lambda p: os.path.basename(p)[: -len(".docx")]),
        ("C_docx-corpus",
         sorted(glob.glob(os.path.join(DATA, "docx-corpus", "files",
                                       "*.docx"))),
         c_name),
        ("D_00test",
         sorted(p for p in glob.glob(os.path.join(ROOT, "00_test", "**",
                                                  "*.docx"), recursive=True)
                if not os.path.basename(p).startswith("~$")),
         lambda p: unicodedata.normalize(
             "NFC", os.path.basename(p))[: -len(".docx")]),
        # 관문 경로(`05_external/data` 전부)에 들고 눈대중 폴더에는 없던
        # 묶음이다 (D-153 보충)
        ("E_au_gov",
         sorted(glob.glob(os.path.join(DATA, "au_gov", "*.docx"))),
         lambda p: unicodedata.normalize(
             "NFC", os.path.basename(p))[: -len(".docx")]),
    ]


def main(argv=()) -> int:
    only = {a for a in argv if not a.startswith("-")}
    total = done = failed = 0
    for name, paths, namer in _sets():
        if only and name not in only:
            continue
        if not paths:
            print("%-16s 원본이 없다 — REPORT.md §8 의 명령으로 받는다"
                  % name)
            continue
        base = os.path.join(OUT, name)
        bad = []
        for src in paths:
            total += 1
            folder = os.path.join(base, namer(src))
            os.makedirs(folder, exist_ok=True)
            stem = os.path.basename(folder)
            try:
                text, blobs = convert(src)
            except BaseException as exc:                   # noqa: BLE001
                failed += 1
                bad.append("%s\t%s: %s" % (os.path.basename(src),
                                           type(exc).__name__,
                                           str(exc)[:120]))
                shutil.copy2(src, os.path.join(folder, stem + ".docx"))
                continue
            shutil.copy2(src, os.path.join(folder, stem + ".docx"))
            with open(os.path.join(folder, stem + ".md"), "w",
                      encoding="utf-8") as out:
                out.write(text)
            for key, blob in sorted(blobs.items()):
                dest = os.path.join(folder, *key.split("/"))
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "wb") as out:
                    out.write(blob)
            done += 1
        if bad:
            with open(os.path.join(base, "_FAILED.txt"), "w",
                      encoding="utf-8") as out:
                out.write("\n".join(bad) + "\n")
        print("%-16s 문서 %4d · 변환 %4d · 실패 %d"
              % (name, len(paths), len(paths) - len(bad), len(bad)))
    print()
    print("합계 — 문서 %d · 변환 %d · 실패 %d" % (total, done, failed))
    print("→ %s" % os.path.relpath(OUT, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
