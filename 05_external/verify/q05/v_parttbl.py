"""파트 안 `w:tbl` 수 — 원문 XML 만 센다 (제품 코드 없음)."""
import os
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
TYPES = ("header", "footer", "footnotes", "endnotes", "comments")


def parts_of(zf):
    names = set(zf.namelist())
    if "word/_rels/document.xml.rels" not in names:
        return []
    root = ET.fromstring(zf.read("word/_rels/document.xml.rels"))
    out = []
    for rel in root:
        typ = (rel.get("Type") or "").rsplit("/", 1)[-1]
        if typ not in TYPES or (rel.get("TargetMode") or "") == "External":
            continue
        raw = rel.get("Target") or ""
        path = (os.path.normpath(raw[1:]) if raw.startswith("/")
                else os.path.normpath(os.path.join("word", raw)))
        if path in names:
            out.append((path, typ))
    return sorted(set(out))


def tbls(elem):
    n = 0
    for child in elem:
        if child.tag == MC + "Fallback":
            continue
        if child.tag == W + "tbl":
            n += 1
        n += tbls(child)
    return n


tally = {}
for line in open(sys.argv[1]):
    p = line.strip()
    if not p:
        continue
    try:
        zf = zipfile.ZipFile(p)
    except Exception:                                # noqa: BLE001
        continue
    with zf:
        for name, typ in parts_of(zf):
            try:
                root = ET.fromstring(zf.read(name))
            except Exception:                        # noqa: BLE001
                continue
            n = tbls(root)
            if n:
                tally[typ] = tally.get(typ, 0) + n
print("파트 안 w:tbl:", sorted(tally.items()), "합", sum(tally.values()))
