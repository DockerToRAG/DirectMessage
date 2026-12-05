# -*- coding: utf-8 -*-
"""③ 좁힌 측정 (가) — OLE 개체 안의 표를 **열어서** 센다.

`t2_offpath.py` 는 `w:object` 안에 `w:p` 가 0 개임을 보였다. 내용은
`word/embeddings/` 의 통합 문서 안에 있고 우리는 그 파일을 읽지 않는다.
그래서 **얼마를 못 보고 있는지**를 알려면 그 파일을 직접 열어야 한다.

    ① 겉       `w:object` · `o:OLEObject/@ProgID` · `v:imagedata` 미리보기
    ② 출력      변환 결과에 그 자리의 흔적이 있는가 (그림 · 자리 표시 · 없음)
    ③ 안        `embeddings` 의 통합 문서를 열어 칸 수와 글자 수

`.xlsx` 는 zip + XML 이라 `zipfile` 로 센다. `.xls` 는 OLE2 복합 문서
안의 BIFF8 레코드라서 `struct` 로 직접 읽는다 — 둘 다 표준 라이브러리다.

글자 수는 **글자 칸**의 길이 합이다. 숫자 칸은 표시 글자 수가 서식에
달려 있어 길이를 세지 않고 **개수만** 따로 낸다. 수식은 **계산된 값**을
쓴다 (`.xlsx` 의 `<v>`).

    python3 -I 05_external/tools/t4_ole.py <문서...>

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

안의 내용이 출력에 **닿는가**만 센다 — 0번 쪽이다. **2번 이상(중복)은 세지
않는다.**
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
O = "{urn:schemas-microsoft-com:office:office}"
V = "{urn:schemas-microsoft-com:vml}"
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


# ── .xlsx ────────────────────────────────────────────────────────────
def count_xlsx(blob, name):
    """`(시트 수, 칸 수, 글자 수, 글자 칸, 숫자 칸)`."""
    import io
    with zipfile.ZipFile(io.BytesIO(blob)) as box:
        shared = []
        if "xl/sharedStrings.xml" in box.namelist():
            root = ET.fromstring(box.read("xl/sharedStrings.xml"))
            for item in root.findall(S + "si"):
                shared.append("".join(one.text or ""
                                      for one in item.iter(S + "t")))
        sheets = sorted(n for n in box.namelist()
                        if n.startswith("xl/worksheets/sheet")
                        and n.endswith(".xml"))
        cells = chars = filled = nums = 0
        for sheet in sheets:
            root = ET.fromstring(box.read(sheet))
            for cell in root.iter(S + "c"):
                cells += 1
                kind = cell.get("t", "n")
                if kind == "s":
                    node = cell.find(S + "v")
                    idx = int(node.text) if node is not None else -1
                    got = shared[idx] if 0 <= idx < len(shared) else ""
                elif kind == "inlineStr":
                    got = "".join(one.text or ""
                                  for one in cell.iter(S + "t"))
                else:
                    node = cell.find(S + "v")
                    got = node.text or "" if node is not None else ""
                    if got.strip():
                        nums += 1
                    continue
                if got.strip():
                    filled += 1
                    chars += len(got)
        return len(sheets), cells, chars, filled, nums


# ── .xls (OLE2 + BIFF8) ──────────────────────────────────────────────
def ole_streams(blob):
    """OLE2 복합 문서의 `{이름: 바이트}`. 미니스트림까지 따라간다."""
    if blob[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        raise ValueError("OLE2 서명이 아니다")
    shift, = struct.unpack_from("<H", blob, 30)
    size = 1 << shift
    mini_shift, = struct.unpack_from("<H", blob, 32)
    mini = 1 << mini_shift
    fat_count, = struct.unpack_from("<I", blob, 44)
    dir_first, = struct.unpack_from("<I", blob, 48)
    mini_first, = struct.unpack_from("<I", blob, 60)
    difat_first, = struct.unpack_from("<I", blob, 68)
    difat_count, = struct.unpack_from("<I", blob, 72)

    def sector(num):
        start = (num + 1) * size
        return blob[start:start + size]

    # FAT 섹터 목록 — 헤더의 109 개 + DIFAT 사슬
    fat_sectors = list(struct.unpack_from("<109I", blob, 76))[:fat_count]
    nxt, left = difat_first, difat_count
    while nxt != 0xFFFFFFFE and left > 0 and len(fat_sectors) < fat_count:
        page = sector(nxt)
        got = struct.unpack_from("<%dI" % (size // 4), page, 0)
        fat_sectors.extend(one for one in got[:-1] if one != 0xFFFFFFFF)
        nxt, left = got[-1], left - 1
    fat = []
    for one in fat_sectors[:fat_count]:
        fat.extend(struct.unpack_from("<%dI" % (size // 4), sector(one), 0))

    def chain(first):
        out, seen = [], set()
        while first not in (0xFFFFFFFE, 0xFFFFFFFF) and first not in seen:
            seen.add(first)
            out.append(first)
            first = fat[first] if first < len(fat) else 0xFFFFFFFE
        return out

    entries = []
    for num in chain(dir_first):
        page = sector(num)
        for off in range(0, len(page), 128):
            raw = page[off:off + 128]
            if len(raw) < 128:
                break
            length = raw[64]
            name = raw[:length - 2].decode("utf-16-le", "replace") \
                if length >= 2 else ""
            kind = raw[66]
            start, = struct.unpack_from("<I", raw, 116)
            bytes_, = struct.unpack_from("<I", raw, 120)
            entries.append((name, kind, start, bytes_))

    root_start = next((e[2] for e in entries if e[1] == 5), 0xFFFFFFFE)
    root_size = next((e[3] for e in entries if e[1] == 5), 0)
    mini_stream = b"".join(sector(one) for one in chain(root_start))[:root_size]
    mini_fat = []
    for one in chain(mini_first):
        mini_fat.extend(struct.unpack_from("<%dI" % (size // 4),
                                           sector(one), 0))

    def mini_chain(first, want):
        out, seen = [], set()
        while first not in (0xFFFFFFFE, 0xFFFFFFFF) and first not in seen:
            seen.add(first)
            out.append(mini_stream[first * mini:(first + 1) * mini])
            first = mini_fat[first] if first < len(mini_fat) else 0xFFFFFFFE
        return b"".join(out)[:want]

    out = {}
    for name, kind, start, bytes_ in entries:
        if kind != 2:
            continue
        if bytes_ < 4096:
            out[name] = mini_chain(start, bytes_)
        else:
            out[name] = b"".join(sector(one)
                                 for one in chain(start))[:bytes_]
    return out


def biff_records(blob):
    """`(코드, 몸통)` 을 순서대로. `CONTINUE`(0x003C) 는 앞에 붙인다."""
    off = 0
    last = None
    while off + 4 <= len(blob):
        code, length = struct.unpack_from("<HH", blob, off)
        body = blob[off + 4:off + 4 + length]
        off += 4 + length
        if code == 0x003C and last is not None:
            last[1].extend(body)
            continue
        last = (code, bytearray(body))
        yield last


def biff_strings(body):
    """`SST`(0x00FC) 의 문자열 목록. 꼴이 어긋나면 거기서 멈춘다."""
    out = []
    if len(body) < 8:
        return out
    count, = struct.unpack_from("<I", body, 4)
    off = 8
    for _ in range(count):
        if off + 3 > len(body):
            break
        chars, flags = struct.unpack_from("<HB", body, off)
        off += 3
        wide = flags & 0x01
        rich = flags & 0x08
        far = flags & 0x04
        runs = ext = 0
        if rich:
            runs, = struct.unpack_from("<H", body, off)
            off += 2
        if far:
            ext, = struct.unpack_from("<I", body, off)
            off += 4
        span = chars * (2 if wide else 1)
        raw = body[off:off + span]
        off += span + runs * 4 + ext
        out.append(raw.decode("utf-16-le" if wide else "cp1252", "replace"))
    return out


def count_xls(blob, name):
    """`(시트 수, 칸 수, 글자 수, 글자 칸, 숫자 칸)`."""
    streams = ole_streams(blob)
    book = streams.get("Workbook") or streams.get("Book")
    if book is None:
        raise ValueError("Workbook 스트림이 없다: %s"
                         % sorted(streams)[:6])
    shared = []
    sheets = cells = chars = filled = nums = 0
    for code, body in biff_records(bytes(book)):
        body = bytes(body)
        if code == 0x00FC:                                  # SST
            shared = biff_strings(body)
        elif code == 0x0085:                                # BOUNDSHEET
            sheets += 1
        elif code == 0x00FD:                                # LABELSST
            cells += 1
            idx, = struct.unpack_from("<I", body, 6)
            got = shared[idx] if 0 <= idx < len(shared) else ""
            if got.strip():
                filled += 1
                chars += len(got)
        elif code == 0x0204:                                # LABEL (BIFF8)
            cells += 1
            chars_n, = struct.unpack_from("<H", body, 6)
            flags = body[8] if len(body) > 8 else 0
            wide = flags & 0x01
            raw = body[9:9 + chars_n * (2 if wide else 1)]
            got = raw.decode("utf-16-le" if wide else "cp1252", "replace")
            if got.strip():
                filled += 1
                chars += len(got)
        elif code in (0x0203, 0x027E):                      # NUMBER · RK
            cells += 1
            nums += 1
        elif code == 0x00BD:                                # MULRK
            span = (len(body) - 6) // 6
            cells += span
            nums += span
        elif code == 0x0201:                                # BLANK
            cells += 1
        elif code == 0x00BE:                                # MULBLANK
            cells += (len(body) - 6) // 2
    return sheets, cells, chars, filled, nums


# ── 겉 ───────────────────────────────────────────────────────────────
def outside(path):
    """`w:object` 의 ProgID · 미리보기 그림 · embeddings 파일."""
    with zipfile.ZipFile(path) as box:
        root = ET.fromstring(box.read("word/document.xml"))
        rels = {}
        try:
            tree = ET.fromstring(box.read("word/_rels/document.xml.rels"))
            for one in tree:
                rels[one.get("Id")] = one.get("Target", "")
        except KeyError:
            pass
        found = []
        for node in root.iter(W + "object"):
            ole = node.find(O + "OLEObject")
            data = None
            for shape in node.iter(V + "imagedata"):
                data = rels.get(shape.get(R + "id", ""), "")
            found.append((ole.get("ProgID", "") if ole is not None else "",
                          rels.get(ole.get(R + "id", ""), "")
                          if ole is not None else "",
                          data))
        inner = {}
        for name in sorted(box.namelist()):
            if name.startswith("word/embeddings/"):
                inner[os.path.basename(name)] = box.read(name)
    return found, inner


def convert(path):
    """변환 결과와 쓴 그림 수."""
    out = os.path.join("/tmp", "t4_" + os.path.basename(path) + ".md")
    media = os.path.join("/tmp", "t4_" + os.path.basename(path) + ".media")
    subprocess.run([sys.executable, "-m", "word2md", path, "-o", out,
                    "--media", media],
                   env=dict(os.environ,
                            PYTHONPATH=os.path.join(ROOT, "03_src")),
                   check=True, capture_output=True)
    body = open(out, encoding="utf-8").read()
    shots = len(os.listdir(media)) if os.path.isdir(media) else 0
    return body, shots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    args = ap.parse_args()

    print("# T-4 · OLE 개체 안의 표")
    print()
    for path in args.docs:
        found, inner = outside(path)
        body, shots = convert(path)
        print("## %s" % os.path.basename(path))
        print()
        print("   `w:object` %d개 · `embeddings` 파일 %d개"
              % (len(found), len(inner)))
        for progid, target, data in found:
            print("   ProgID %-22s 개체 %-46s 미리보기 %s"
                  % (progid, target, data or "(없음)"))
        print()
        lines = [one for one in body.splitlines()
                 if one.strip() and not one.startswith(("---", "source_file",
                                                        "[Page_"))]
        print("   출력 — 그림 파일 %d개 · 본문 %d줄" % (shots, len(lines)))
        for one in lines:
            print("      | %s" % one)
        mark = re.findall(r"!\[|\[img|\[개체|OLE|Excel", body)
        print("   그림·자리 표시 흔적: %s" % (mark or "없음"))
        print()
        for name, blob in sorted(inner.items()):
            try:
                if name.lower().endswith(("xlsx", "xlsm")):
                    got = count_xlsx(blob, name)
                    how = "zipfile+XML"
                else:
                    got = count_xls(blob, name)
                    how = "OLE2+BIFF8"
                sheets, cells, chars, filled, nums = got
                print("   안 %-46s %s  시트 %d · 칸 %d"
                      " (글자 칸 %d · 숫자 칸 %d · 빈칸 %d) · 글자 %d"
                      % (name, how, sheets, cells, filled, nums,
                         cells - filled - nums, chars))
            except Exception as why:                        # noqa: BLE001
                print("   안 %-46s 읽기 실패 — %s: %s"
                      % (name, type(why).__name__, why))
        print()


if __name__ == "__main__":
    main()
