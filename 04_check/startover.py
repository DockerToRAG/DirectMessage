# -*- coding: utf-8 -*-
"""`w:startOverride` 전사 — IR₀ 가 **선언된 값을 그대로** 드는가 (D-101).

## 왜 필요한가

IR₀ 의 `NumLevel.start_override` 는 `w:startOverride` 선언 **그 자체**다
(D-101). 이 사실을 지키는 상시 검사가 **존재는 1종**(`snapshot` 이
`hashes.txt` 로 — "바뀌었다" 만 말하고 "무엇이" 는 말하지 않는다) ·
**값은 0종**이었다. 그래서 "늘 `1` 로 적는다" 변이에서 상시 검사가 전부
초록을 지나간다.

## 보는 것 — **양쪽으로** 센다 (AGENTS §6.6)

| 갈래 | 뜻 |
|---|---|
| **선언이 있는데 IR₀ 에 없다** | **손실** |
| 값이 같다 | 정상 |
| **IR₀ 에만 있다** | **유령** — 선언하지 않은 자리에 값이 생겼다 |
| 값이 다르다 | **어긋남** |

한 갈래가 0 이어도 칸을 비우지 않는다.

측정 쪽은 `05_external/tools/startover.py` 가 **제품을 import 하지 않고**
`zipfile`+`xml.etree` 로 따로 구현한다. 실효값 합성은 하지 않는다 — 그것은
제품의 규칙이고 베끼면 독립이 사라진다.

## 합성 증인이 필요한 까닭

선언의 값이 `w:start` 와 같으면 코퍼스 대조는 "늘 `1` 로 적는다" 변이를
가르지 못한다 — 선언을 아예 읽지 않아도 답이 같아지기 때문이다. `00_test`
의 선언은 자동번호 시험 문서(Q-148)가 들어오기 전까지 **값이 전부
`w:start` 와 같았고** 그때 코퍼스 대조는 그 변이를 **초록으로 지나갔다**
(D-101 · Q-69). 그 문서에는 값이 `w:start` 와 다른 선언이 있어 지금은
`snapshot` 과 이 검사의 코퍼스 칸도 그 변이에 켜진다 (Q-59c 변이). 그래도
증인을 둔다 — 코퍼스 문서에 기대지 않도록 값을 `w:start` 와 **다르게** 두고
**기댓값을 글자로** 적는다 (`numcount`·`fullrow`·`fields` 와 같은 꼴).

증인은 `start` 와 `start_override` 를 **함께** 적는다 — D-101 이 말하는
것은 둘을 **따로 든다**는 것이고, 한쪽만 적으면 "선언을 `start` 에만
넣는다" 로 되돌리는 변이를 못 잡는다.

    PYTHONPATH=03_src python3 04_check/startover.py
    PYTHONPATH=03_src python3 04_check/startover.py <경로...>   # 외부 코퍼스

끝값: 어긋남이 없으면 0, 있으면 1.
"""

from __future__ import annotations

import atexit
import glob
import os
import shutil
import sys
import tempfile
import unicodedata
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, os.path.join(ROOT, "05_external", "tools"))

from word2md import parse                                   # noqa: E402
import startover                                            # noqa: E402


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리(`w2m_*`)에 쓰면 검사 모음 두 벌을 함께 돌릴 때
    서로의 파일을 덮어 거짓 빨간불이 난다 (Q-59a C1)."""
    where = tempfile.mkdtemp(prefix="w2m_startover_")
    atexit.register(shutil.rmtree, where, True)
    return where


# ── 증인의 기댓값. **글자로 적는다** — 제품 상수에서 유도하지 않는다 ────
#
# `(numId, ilvl)` → `(start, start_override)`
#
# `numId` 1 은 선언이 없으므로 둘 다 `w:start` 와 `None` 이다.
# `numId` 2 는 얕은 수준에 **7**, `numId` 3 은 깊은 수준에 **3** 을
# 선언한다. **둘 다 `w:start`(= 1) 와 달라야 한다** — 같으면 선언을 읽지
# 않아도 답이 같아져서 묻는 것이 사라진다.
WANT = {
    ("1", 0): (1, None),
    ("1", 1): (1, None),
    ("2", 0): (7, 7),
    ("2", 1): (1, None),
    ("3", 0): (1, None),
    ("3", 1): (3, 3),
}

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
HEAD = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document %s><w:body>' % W)
TAIL = "</w:body></w:document>"
TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
         '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
         'content-types"><Default Extension="xml" ContentType='
         '"application/xml"/><Override PartName="/word/document.xml" '
         'ContentType="application/vnd.openxmlformats-officedocument.'
         'wordprocessingml.document.main+xml"/></Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
        '2006/relationships"><Relationship Id="rId1" Type="http://schemas.'
        'openxmlformats.org/officeDocument/2006/relationships/'
        'officeDocument" Target="word/document.xml"/></Relationships>')

LEVELS = ('<w:lvl w:ilvl="0"><w:start w:val="1"/>'
          '<w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/></w:lvl>'
          '<w:lvl w:ilvl="1"><w:start w:val="1"/>'
          '<w:numFmt w:val="decimal"/><w:lvlText w:val="%1.%2"/></w:lvl>')
NUMBERING = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<w:numbering %s>'
             '<w:abstractNum w:abstractNumId="0">%s</w:abstractNum>'
             '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
             '<w:num w:numId="2"><w:abstractNumId w:val="0"/>'
             '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="7"/>'
             '</w:lvlOverride></w:num>'
             '<w:num w:numId="3"><w:abstractNumId w:val="0"/>'
             '<w:lvlOverride w:ilvl="1"><w:startOverride w:val="3"/>'
             '</w:lvlOverride></w:num>'
             '</w:numbering>' % (W, LEVELS))
BODY = "".join('<w:p><w:pPr><w:numPr><w:ilvl w:val="0"/>'
               '<w:numId w:val="%s"/></w:numPr></w:pPr>'
               '<w:r><w:t>A</w:t></w:r></w:p>' % n for n in ("1", "2", "3"))


def made() -> str:
    """최소 `.docx` 를 임시 자리에 쓴다. 저장소에 파일을 넣지 않는다."""
    where = _scratch()
    path = os.path.join(where, "witness.docx")
    with zipfile.ZipFile(path, "w") as handle:
        handle.writestr("[Content_Types].xml", TYPES)
        handle.writestr("_rels/.rels", RELS)
        handle.writestr("word/document.xml", HEAD + BODY + TAIL)
        handle.writestr("word/numbering.xml", NUMBERING)
    return path


def _ir0(path: str):
    """IR₀ 의 답 — `(numId, ilvl)` → `(start, start_override)`."""
    doc = parse.parse(path)
    out = {}
    for one in doc.numbering_defs:
        for lvl in one.levels:
            out[(one.num_id, lvl.ilvl)] = (lvl.start, lvl.start_override)
    return out


def witness(bad: list) -> None:
    """합성 증인 — 선언 값이 `w:start` 와 다른 자리를 고정한다."""
    got = _ir0(made())
    print("%-30s %s" % ("증인 — 자리 3 수준 6",
                        " · ".join("%s/%d=%s" % (k[0], k[1], got.get(k))
                                   for k in sorted(WANT))))
    for key in sorted(WANT):
        if got.get(key) != WANT[key]:
            bad.append("증인 numId=%s ilvl=%d — IR₀ 가 (start, "
                       "start_override) = %s 라 한다 (기대 %s)"
                       % (key[0], key[1], got.get(key), WANT[key]))


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def main(argv=()) -> int:
    docs = sorted(argv) if argv else _docs()
    bad: list = []
    witness(bad)
    seen = len(bad)

    read, failed = 0, []
    same = lost = ghost = differ = 0
    decls = 0
    for path in docs:
        case = unicodedata.normalize("NFC", os.path.basename(path))
        want = startover.declared(path)
        try:
            got = _ir0(path)
        except BaseException:                               # noqa: BLE001
            failed.append(case)
            continue
        read += 1
        for key in sorted(want):
            decls += 1
            mine = got.get(key)
            if mine is None or mine[1] is None:
                lost += 1
                bad.append("%s numId=%s ilvl=%d — 선언 %s 인데 IR₀ 는 %s"
                           % (case, key[0], key[1], want[key],
                              "그 자리가 없다" if mine is None
                              else "None 이다"))
            elif mine[1] != want[key]:
                differ += 1
                bad.append("%s numId=%s ilvl=%d — 선언 %s · IR₀ %s"
                           % (case, key[0], key[1], want[key], mine[1]))
            else:
                same += 1
        for key in sorted(got):
            if got[key][1] is not None and key not in want:
                ghost += 1
                bad.append("%s numId=%s ilvl=%d — 선언이 없는데 IR₀ 가 %s"
                           % (case, key[0], key[1], got[key][1]))

    print("증인 1문서 (수준 6) · 코퍼스 문서 %d개 (읽지 못한 것 %d개) ·"
          " 코퍼스 선언 %d개" % (read, len(failed), decls))
    if failed:
        print("읽지 못한 것: %s" % ", ".join(sorted(failed)))
    print()
    print("%-34s %s" % ("코퍼스 — 갈래", "수"))
    print("%-34s %d" % ("선언이 있는데 IR₀ 에 없다 (손실)", lost))
    print("%-34s %d" % ("값이 같다", same))
    print("%-34s %d" % ("IR₀ 에만 있다 (유령)", ghost))
    print("%-34s %d" % ("값이 다르다", differ))
    print()
    if not bad:
        print("어긋남 0건 (증인 0 · 코퍼스 0)")
        return 0
    print("── 어긋남 ──")
    for line in bad[:40]:
        print("   %s" % line)
    if len(bad) > 40:
        print("   … %d건 더" % (len(bad) - 40))
    print()
    print("어긋남 %d건 — 증인 %d · 코퍼스 %d"
          % (len(bad), seen, len(bad) - seen))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
