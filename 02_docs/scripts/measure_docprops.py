# -*- coding: utf-8 -*-
"""`docProps` 에 무엇이 들어 있는가. **측정만 한다.**

해석은 `02_docs/spec/emitter.md` §3 Q1. frontmatter 의 `doc_id`·`revision`·
`issued`·`classification` 을 `docProps` 에서 뽑을 수 있는지 보기 위한 측정이고,
답은 **아니다** 였다.

    PYTHONPATH=03_src python3 -I 02_docs/scripts/measure_docprops.py

`core.xml` 만 보지 않는다 — `app.xml` 과 `custom.xml` 에 있을 수 있어서 셋을
다 읽는다. 없다는 말을 하려면 **있을 수 있는 자리를 다 봐야** 한다.
"""

from __future__ import annotations

import glob
import os
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

PARTS = ("core", "app", "custom")


def _values(src: str):
    found = {}
    with zipfile.ZipFile(src) as archive:
        names = set(archive.namelist())
        for part in PARTS:
            where = "docProps/%s.xml" % part
            if where not in names:
                continue
            try:
                root = ET.fromstring(archive.read(where))
            except ET.ParseError:
                continue
            for node in root.iter():
                tag = node.tag.split("}")[-1]
                if part == "custom":
                    if tag == "property":
                        found["custom:%s" % (node.get("name") or "?")] = \
                            "".join(child.text or "" for child in node)
                elif (node.text or "").strip():
                    found["%s:%s" % (part, tag)] = node.text.strip()
    return found


def main() -> int:
    docs = sorted(p for p in glob.glob(
        os.path.join(ROOT, "00_test", "**", "*.docx"), recursive=True)
        if not os.path.basename(p).startswith("~$"))

    # frontmatter 가 요구하는 네 필드와 **닮은** 것들
    watch = ("core:title", "core:creator", "core:created", "core:revision",
             "core:subject", "core:category", "core:keywords")
    print("%-26s %s" % ("문서", "  ".join(x.split(":")[1][:9]
                                         for x in watch)))
    for src in docs:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(src))[:-len(".docx")]
        got = _values(src)
        print("%-26s %s"
              % (case[:26],
                 "  ".join(("있음" if got.get(x) else "—").ljust(9)
                           for x in watch)))

    print()
    print("── 전체 값 ──")
    for src in docs:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(src))[:-len(".docx")]
        got = _values(src)
        print("== %s" % case)
        if not got:
            print("   (비어 있음)")
        for key in sorted(got):
            print("   %-24s %r" % (key, got[key][:52]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
