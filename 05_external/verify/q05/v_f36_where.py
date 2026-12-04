"""F-36 — 돌아온 문단이 **어디에 앉았나**. 원문 XML 만 본다 (제품 코드 없음)."""
import os
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
PART_TYPES = ("header", "footer", "footnotes", "endnotes", "comments")
WRAP = (W + "footnote", W + "endnote", W + "comment")


def parts_of(zf):
    names = set(zf.namelist())
    main = "word/document.xml"
    relpath = "word/_rels/document.xml.rels"
    if relpath not in names:
        return []
    root = ET.fromstring(zf.read(relpath))
    out = []
    for rel in root:
        typ = (rel.get("Type") or "").rsplit("/", 1)[-1]
        if typ not in PART_TYPES or (rel.get("TargetMode") or "") == "External":
            continue
        raw = rel.get("Target") or ""
        path = (os.path.normpath(raw[1:]) if raw.startswith("/")
                else os.path.normpath(os.path.join("word", raw)))
        if path in names:
            out.append((path, typ))
    return sorted(set(out))


def count_p(elem):
    n = 0
    for child in elem:
        if child.tag == MC + "Fallback":
            continue
        if child.tag == W + "p":
            n += 1
        n += count_p(child)
    return n


def main():
    paths = [l.strip() for l in open(sys.argv[1]) if l.strip()]
    tally = {"직속": 0, "표 칸": 0, "sdt": 0, "래퍼": 0}
    docs = set()
    kinds = {}
    for p in paths:
        try:
            zf = zipfile.ZipFile(p)
        except Exception:                            # noqa: BLE001
            continue
        with zf:
            for name, typ in parts_of(zf):
                try:
                    root = ET.fromstring(zf.read(name))
                except Exception:                    # noqa: BLE001
                    continue
                up = {k: n for n in root.iter() for k in n}
                for box in root.iter(W + "txbxContent"):
                    # 바깥 상자인가 · Fallback 아래인가
                    cur = up.get(box)
                    bad = False
                    chain = []
                    while cur is not None:
                        if cur.tag == MC + "Fallback":
                            bad = True
                            break
                        if cur.tag == W + "txbxContent":
                            bad = True     # 안쪽 상자 — 바깥이 품는다
                            break
                        chain.append(cur.tag)
                        cur = up.get(cur)
                    if bad:
                        continue
                    n = count_p(box)
                    if not n:
                        continue
                    if any(t in WRAP for t in chain):
                        key = "래퍼"
                    elif W + "tbl" in chain:
                        key = "표 칸"
                    elif W + "sdt" in chain:
                        key = "sdt"
                    else:
                        key = "직속"
                    tally[key] += n
                    kinds[typ] = kinds.get(typ, 0) + n
                    docs.add(p)
    print("상자 안 문단 자리별:", tally, "합", sum(tally.values()))
    print("파트 종류별:", sorted(kinds.items()))
    print("문서 수:", len(docs))


main()
