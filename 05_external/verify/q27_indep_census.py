"""Q-27 독립 전수 조사. 제품 코드를 import 하지 않는다.

인자: 경로 목록 파일. 출력: 집계 + 틀린 관계 전수.
"""
import posixpath
import sys
import zipfile
import xml.etree.ElementTree as ET

R = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def owner(name):
    head = posixpath.dirname(posixpath.dirname(name))
    leaf = posixpath.basename(name)
    if leaf.endswith(".rels"):
        leaf = leaf[: -len(".rels")]
    return posixpath.join(head, leaf) if head else leaf


def main(list_path):
    paths = [l.strip() for l in open(list_path, encoding="utf-8") if l.strip()]
    total = ext = absn = 0
    wrong = 0
    docs_abs = set()
    docs_wrong = set()
    rows = []
    lucky = 0          # base 가 비어 옛 식이 우연히 맞은 건
    lucky_rows = []
    for p in paths:
        try:
            z = zipfile.ZipFile(p)
        except Exception as exc:                       # noqa: BLE001
            print("ZIP실패 %s %s" % (p, exc))
            continue
        with z:
            names = set(z.namelist())
            for n in sorted(x for x in names
                            if "_rels/" in x and x.endswith(".rels")):
                base = posixpath.dirname(owner(n))
                try:
                    root = ET.fromstring(z.read(n))
                except ET.ParseError:
                    continue
                for node in root.findall(R + "Relationship"):
                    raw = node.get("Target") or ""
                    total += 1
                    if (node.get("TargetMode") or "Internal") == "External":
                        ext += 1
                        continue
                    if not raw.startswith("/"):
                        continue
                    absn += 1
                    docs_abs.add(p)
                    old = posixpath.normpath(posixpath.join(
                        base, raw.lstrip("/")))
                    new = posixpath.normpath(raw).lstrip("/")
                    if old != new:
                        wrong += 1
                        docs_wrong.add(p)
                        rows.append((p, n, node.get("Id"), raw, old, new,
                                     old in names, new in names))
                    else:
                        lucky += 1
                        lucky_rows.append((p, n, base, raw, new))
    print("관계 전체 %d · 외부 %d · 내부 절대 %d · 그 문서 %d"
          % (total, ext, absn, len(docs_abs)))
    print("옛 식이 틀린 것 %d · 그 문서 %d" % (wrong, len(docs_wrong)))
    print("옛 식이 맞은 것(base 가 빈 글자?) %d" % lucky)
    print()
    print("-- 틀린 관계 전수 (문서 · rels · rId · Target · 옛 · 새 · 옛존재"
          " · 새존재) --")
    for row in rows:
        print(" | ".join(str(x) for x in row))
    print()
    print("-- 맞은 관계 전수 (문서 · rels · base · Target · 결과) --")
    for row in lucky_rows:
        print(" | ".join(str(x) for x in row))
    print()
    for d in sorted(docs_abs):
        print("절대경로 보유 문서: %s" % d)
    for d in sorted(docs_wrong):
        print("실제로 틀린 문서: %s" % d)


if __name__ == "__main__":
    main(sys.argv[1])
