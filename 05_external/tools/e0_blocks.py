# -*- coding: utf-8 -*-
"""E-0 · 공유 입력표. **한 번만 계산한다.**

E-DFS 의 모든 구성(C0~C6 × A/B/C × on/off)은 이 표만 읽는다. 같은 값을
구성마다 다시 계산하면 느릴 뿐 아니라 **구성마다 값이 갈릴 수 있다**.

열은 블록 하나당 하나다.

    문서(**파일 내용의 SHA-256**) · 파일이름 · 블록 · 위치
    현행 판정(제목 여부 · 수준)          제품 `labels.headings`
    M1 판정                          H-2 논리합 (가) 선언 존중
    실효 선언 수준과 출처                `headings.declared_tier` (값 9 는 없음)
    실효 numPr                       numId · abstractNumId · ilvl · 직접/스타일
    lvlText · numFmt · 자리표시 개수
    번호 세그먼트 깊이                   글자의 `1.2.3`
    σ2 = (크기, 굵음)
    H-1 문서 분류
    글자수 · 글자                       W·M·N 가중과 사람이 읽을 미리보기

**`글자수` 와 `글자` 는 다른 열이다.** `글자` 는 80자로 자른 미리보기이고
W·M·N 은 **글자 수 가중**이므로(`h2_recur._delta`) 자르지 않은 길이가
따로 있어야 한다. 전에는 `글자` 하나뿐이어서 E-2 가 가중을 못 냈다.

**스타일 사슬의 `numPr` 해석은 제품이 하지 않으므로**(N-0) 이 도구 안에서
한다 — `styles.xml` 을 직접 읽고 `basedOn` 을 따라 올라간다.

## 문서 키는 **파일 내용의 SHA-256** 이다 (사용자 결정 2026-12-03)

전에는 **파일 이름**이었다. 그러면 경로가 다른 동명 문서를 구별하지
못한다 — E-1 에서 실제로 났다: `pandoc/repo/test/docx/golden/` 하위에
같은 이름 다른 문서가 **26개** 있어 357경로로 돌리면 불일치 49건이
나왔고 그 21문서가 모두 중복 이름이었다 (`E1_repro.txt`).

이름은 **열로 따로 둔다** — 해시만으로는 전문을 읽을 수 없다. 조회는
해시로 하고 이름은 보여 주기용이다. 이름 열은 **NFC 로 못박는다**:
맥 파일 이름은 NFD 로 와서 한글 문서가 다른 글자로 잡힌다.

**내용이 같은 문서는 한 번만 쓴다.** 새 키가 바로 한 쌍을 찾아냈다 —
`compact-style-removal.docx` 와 `lists-compact.docx` 가 **바이트
동일**이다 (pandoc 픽스처가 같은 파일을 두 이름으로 쓴다). 두 번 쓰면
한 해시 밑에 블록 열이 두 벌 들어가 **C0 스택이 두 문서를 이어 돌린다.**
내용이 같으면 측정값도 같으므로 분모만 부풀 뿐이다.

표는 **gzip 으로 쓴다** (12.2MB → 1.2MB). `gzip.open(..., "rt")` 로 읽는다.
압축 머리의 시각은 `mtime=0` 으로 못박아 같은 입력이면 바이트가 같다.

    python3 05_external/tools/e0_blocks.py <문서...> [--out …tsv.gz]
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md.dla import headings as _headings               # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402

import h1_decl as H1                                        # noqa: E402
import h2_recur as H2                                       # noqa: E402

_PLACE = re.compile(r"%\d")
_SEGMENT = _headings._SEGMENT

COLUMNS = ("문서", "파일이름", "블록", "위치", "현행제목", "현행수준", "M1제목",
           "M1수준", "선언수준", "선언출처", "numId", "abstractNumId",
           "ilvl", "번호출처", "lvlText", "numFmt", "자리표시",
           "세그먼트깊이", "크기", "굵음", "문서분류", "글자수", "글자")


def digest(path):
    """파일 **내용**의 SHA-256. 조회 키다."""
    got = hashlib.sha256()
    with open(path, "rb") as box:
        for chunk in iter(lambda: box.read(1 << 20), b""):
            got.update(chunk)
    return got.hexdigest()


def rows_of(path):
    """문서 하나의 줄들. 실패하면 예외를 올린다.

    **번호 정보는 `DN` 라벨에서 읽는다** (D-76). 측정 도구가 `numPr` 을
    따로 풀면 제품과 갈릴 수 있다 — 실측으로 겪었다: 도구의 자체 해석이
    `numStyleLink` 를 따라가지 않아 164문단을 놓쳤다.

    `abstractNumId` 와 `lvlText` 는 IR₀ 의 `numbering_defs` 를 **조회**해서
    얻는다. 푸는 것이 아니라 `numId` 로 찾는 것이다.

    **번호 세그먼트 깊이는 IR₀ 의 원문 글자**에서 센다. S-2 가 붙인 번호
    글자는 출력에만 있고 IR₀ 에 없으므로 섞이지 않는다.
    """
    import collections
    from word2md import parse
    from word2md.dla import walk as _walk

    got = H2.measure(path)                    # 현행 · M1 · σ · H-1 분류
    if got is None:
        return [], collections.Counter()
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    num_of = {one.path: one for one in labels.numbers}
    defs = {one.num_id: one for one in doc.numbering_defs}
    key = digest(path)
    name = unicodedata.normalize("NFC", os.path.basename(path))
    now = got["plan"]["now"]
    m1 = got["plan"]["keep_or"]
    miss = collections.Counter()
    tally = collections.Counter()
    out = []
    for site in _walk.paragraphs(doc):
        box = getattr(site.para, "origin", "") == "textbox"
        where = "글상자" if box else ("표 칸" if site.in_table else "본문")
        decl = _headings.declared_tier(site)
        if decl is not None and decl[0] == H1.NOT_A_HEADING:
            decl = None
        one = num_of.get(site.path)
        if one is None:
            num_id = abstract = num_src = lvl_text = fmt = ""
            ilvl = holes = ""
        else:
            num_id, ilvl = one.num_id, one.ilvl
            num_src = "직접" if one.source == "direct" else "스타일"
            fmt = one.fmt
            found = defs.get(num_id)
            lvl = next((x for x in (found.levels if found else ())
                        if x.ilvl == one.ilvl), None)
            lvl_text = lvl.text if lvl is not None else ""
            abstract = found.abstract if found is not None else ""
            holes = len(_PLACE.findall(lvl_text))
            tally["자동 번호"] += 1
        seg = _SEGMENT.match(site.text)       # **IR₀ 의 원문 글자**다
        if seg is not None:
            tally["직접 친 번호"] += 1
            if one is not None:
                tally["둘 다"] += 1
        sig = H1.shrink(H1.signature(site.para, got["stat"],
                                     got["default_size"], miss))
        out.append((
            key, name, site.path, where,
            "1" if site.path in now else "0", str(now.get(site.path, "")),
            "1" if site.path in m1 else "0", str(m1.get(site.path, "")),
            str(decl[0]) if decl else "", decl[1] if decl else "",
            str(num_id), abstract, str(ilvl), num_src, lvl_text, fmt,
            str(holes),
            str(len(seg.group(1).split("."))) if seg else "",
            "" if sig[0] is None else str(sig[0]),
            "" if len(sig) < 2 or sig[1] is None else str(sig[1]),
            got["kind"],
            str(len(site.text.strip())),
            site.text.strip().replace("\t", " ").replace("\n", " ")[:80]))
    return out, tally


def _open(path):
    """`.gz` 면 **결정적으로** 압축해 쓴다.

    12.2MB → 1.2MB 다. `gzip.open` 은 머리에 **시각을 적어** 같은 입력도
    바이트가 달라지므로(AGENTS §2-3) `mtime=0` 으로 못박는다.
    """
    import io
    if not path.endswith(".gz"):
        return open(path, "w", encoding="utf-8", newline="\n")
    raw = open(path, "wb")
    box = gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0)
    return io.TextIOWrapper(box, encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="e0_blocks")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out", default="05_external/results/E0_blocks.tsv.gz")
    args = ap.parse_args(argv)

    import collections
    tally = collections.Counter()
    total, docs, broke = 0, 0, []
    seen = {}
    twins = []
    with _open(args.out) as handle:
        handle.write("\t".join(COLUMNS) + "\n")
        for path in args.paths:
            try:
                here = digest(path)
            except OSError as exc:                          # noqa: BLE001
                broke.append((path, "%s: %s"
                              % (type(exc).__name__, exc)))
                continue
            if here in seen:
                twins.append((path, seen[here]))
                continue
            seen[here] = path
            try:
                rows, got = rows_of(path)
                tally.update(got)
            except Exception as exc:                        # noqa: BLE001
                broke.append((path, "%s: %s"
                              % (type(exc).__name__, exc)))
                continue
            docs += 1
            for row in rows:
                handle.write("\t".join(row) + "\n")
                total += 1
    print("문서 %d개 · 줄 %d · 실패 %d" % (docs, total, len(broke)))
    print("자동 번호가 붙은 문단 %d · 글자에 번호를 **직접 친** 문단 %d · "
          "**둘 다** %d"
          % (tally["자동 번호"], tally["직접 친 번호"], tally["둘 다"]))
    print("표 %s" % args.out)
    if twins:
        print("내용이 같아 **한 번만 쓴 경로** %d개" % len(twins))
        for path, first in twins:
            print("   %s  ==  %s" % (path, first))
    for path, why in broke:
        print("   실패 %s — %s" % (path, why))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
