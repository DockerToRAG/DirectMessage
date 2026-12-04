"""Q-05 검증 — F-36 독립 재측정.

원문 `w:p`(mc:Fallback 사본 제외) 대 IR₀ 파트 문단 수.
원문 쪽은 **제품 코드를 쓰지 않는다** (zipfile + ElementTree 직접).
"""
import io
import os
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
R = "{http://schemas.openxmlformats.org/package/2006/relationships}"
RA = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

PART_TYPES = ("header", "footer", "footnotes", "endnotes", "comments")


def raw_p(elem):
    """`w:p` 수. `mc:Fallback` 아래는 세지 않는다 (D-53 의 중복)."""
    n = 0
    for child in elem:
        if child.tag == MC + "Fallback":
            continue
        if child.tag == W + "p":
            n += 1
        n += raw_p(child)
    return n


def pkg_parts(zf):
    """패키지의 파트 전부 — `document.xml.rels` 를 직접 푼다 (분모 B).

    절대 경로 `Target` 을 **패키지 뿌리 기준**으로 푼다 (OPC 규약).
    """
    names = set(zf.namelist())
    main = "word/document.xml"
    if main not in names:
        for cand in names:
            if cand.endswith("document.xml") and cand.count("/") == 1:
                main = cand
                break
    relpath = os.path.dirname(main) + "/_rels/" + os.path.basename(main) + ".rels"
    out = []
    if relpath not in names:
        return out
    root = ET.fromstring(zf.read(relpath))
    base = os.path.dirname(main)
    for rel in root:
        typ = (rel.get("Type") or "").rsplit("/", 1)[-1]
        if typ not in PART_TYPES:
            continue
        if (rel.get("TargetMode") or "") == "External":
            continue
        raw = rel.get("Target") or ""
        if raw.startswith("/"):
            path = os.path.normpath(raw[1:])
        else:
            path = os.path.normpath(os.path.join(base, raw))
        if path in names:
            out.append((path, typ))
    return sorted(set(out))


def ir0_paras(blocks, ir0):
    n = 0
    for b in blocks:
        if isinstance(b, ir0.Paragraph):
            n += 1
        elif isinstance(b, ir0.Table):
            for row in b.rows:
                for cell in row.cells:
                    n += ir0_paras(cell.blocks, ir0)
        elif isinstance(b, ir0.Sdt):
            n += ir0_paras(b.blocks, ir0)
    return n


def main():
    sys.path.insert(0, os.path.join(sys.argv[1], "03_src"))
    from word2md import parse, ir0

    paths = [l.strip() for l in open(sys.argv[2]) if l.strip()]
    tot_a_raw = tot_a_ir = tot_b_raw = 0
    docs_a = {}
    docs_b = {}
    fails = []
    by_kind = {}
    for p in paths:
        try:
            doc = parse.parse(p)
        except Exception as exc:                      # noqa: BLE001
            fails.append((p, type(exc).__name__))
            continue
        try:
            zf = zipfile.ZipFile(p)
        except Exception as exc:                      # noqa: BLE001
            fails.append((p, "zip:" + type(exc).__name__))
            continue
        with zf:
            names = set(zf.namelist())
            # 분모 A — 파서가 찾은 파트
            a_raw = a_ir = 0
            for part in doc.parts:
                if part.name not in names:
                    continue
                a_raw += raw_p(ET.fromstring(zf.read(part.name)))
                k = ir0_paras(part.blocks, ir0)
                a_ir += k
                by_kind[part.kind] = by_kind.get(part.kind, 0) + k
            # 분모 B — 패키지의 파트 전부
            b_raw = sum(raw_p(ET.fromstring(zf.read(n)))
                        for n, _ in pkg_parts(zf))
        tot_a_raw += a_raw
        tot_a_ir += a_ir
        tot_b_raw += b_raw
        if a_raw != a_ir:
            docs_a[p] = (a_raw, a_ir)
        if b_raw != a_ir:
            docs_b[p] = (b_raw, a_ir)

    print("읽은 경로 %d / %d  (파싱 실패 %d)"
          % (len(paths) - len(fails), len(paths), len(fails)))
    for p, e in fails:
        print("  실패", e, p)
    print("분모 A (파서가 찾은 파트): 원문 w:p %d · IR0 문단 %d · 차 %d"
          % (tot_a_raw, tot_a_ir, tot_a_raw - tot_a_ir))
    print("  어긋난 문서 %d" % len(docs_a))
    for p, (r, i) in sorted(docs_a.items())[:20]:
        print("    %+5d  %s  (원문 %d · IR0 %d)" % (r - i, os.path.basename(p), r, i))
    print("분모 B (패키지의 파트 전부): 원문 w:p %d · 차 %d"
          % (tot_b_raw, tot_b_raw - tot_a_ir))
    print("  어긋난 문서 %d" % len(docs_b))
    for p, (r, i) in sorted(docs_b.items())[:20]:
        print("    %+5d  %s  (원문 %d · IR0 %d)" % (r - i, os.path.basename(p), r, i))
    print("IR0 파트 문단 — 종류별:", sorted(by_kind.items()))


main()
