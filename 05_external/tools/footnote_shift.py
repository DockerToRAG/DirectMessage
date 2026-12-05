# -*- coding: utf-8 -*-
"""각주 짝짓기가 밀렸는지 센다.

`03_src/word2md/emit.py:758-767` 은 각주 **id N** 을 `footnotes.xml` 의
**N 번째 비어 있지 않은 문단**에 짝짓는다. 두 전제가 깨지면 밀린다.

    전제 1  각주 하나가 문단 하나다          → 여러 문단 각주가 깨뜨린다
    전제 2  분리선 각주(-1·0)는 글자가 없다   → 글자 있는 계속 표시가 깨뜨린다

밀리면 **각주 본문이 다른 각주의 글자로 바뀐다.** 누락이 아니라 오염이다.

제품 코드를 고치지 않는다 (과제 규칙 1). 같은 짝짓기를 여기서 다시 만들어
원문과 견줄 뿐이다.

## 세는 갈래 — **누락과 오염만** (AGENTS.md §6.6)

0번(누락)과 오염을 센다. **2번 이상(중복)은 세지 않는다** — 이 도구의 수로
말할 수 있는 것은 그 둘뿐이다.
"""

from __future__ import annotations

import json
import os
import sys
import zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def look(src: str) -> dict:
    try:
        with zipfile.ZipFile(src) as z:
            if "word/footnotes.xml" not in z.namelist():
                return {"footnotes": 0}
            notes = ET.fromstring(z.read("word/footnotes.xml"))
            doc = ET.fromstring(z.read("word/document.xml"))
    except (zipfile.BadZipFile, KeyError, ET.ParseError, OSError) as exc:
        return {"error": type(exc).__name__}

    truth = {}
    flat = []
    multi = 0
    for note in notes.iter(W + "footnote"):
        ident = note.get(W + "id")
        paras = []
        for para in note.iter(W + "p"):
            text = "".join(t.text or "" for t in para.iter(W + "t")).strip()
            if text:
                paras.append(text)
        if not paras:
            continue
        if len(paras) > 1:
            multi += 1
        truth[ident] = paras[0]
        flat.extend(paras)

    # emit.py 와 **같은 짝짓기**
    mapped = {str(i): body for i, body in enumerate(flat, 1)}
    refs = [r.get(W + "id") for r in doc.iter(W + "footnoteReference")]

    wrong, gone = [], []
    for ident in refs:
        want = truth.get(ident)
        if want is None:
            continue
        got = mapped.get(ident)
        if got is None:
            gone.append(ident)
        elif got[:40] != want[:40]:
            wrong.append(ident)
    return {"footnotes": len(truth), "multi_para": multi,
            "referenced": len(refs), "wrong_text": len(wrong),
            "dropped": len(gone),
            "wrong_ids": wrong[:6], "dropped_ids": gone[:6]}


def main(argv) -> int:
    rows = []
    hit = 0
    for src in argv:
        row = look(src)
        row["src"] = os.path.basename(src)
        rows.append(row)
        if row.get("wrong_text") or row.get("dropped"):
            hit += 1
            print("%-42s 각주 %-4d 여러문단 %-3d 참조 %-4d  **오염 %d · 누락 %d**"
                  % (row["src"][:42], row["footnotes"], row["multi_para"],
                     row["referenced"], row["wrong_text"], row["dropped"]))
    with_notes = [r for r in rows if r.get("footnotes")]
    print()
    print("문서 %d개 · 각주 있는 문서 %d개 · 짝짓기가 밀린 문서 %d개"
          % (len(rows), len(with_notes), hit))
    dest = os.path.join(ROOT, "05_external", "results",
                        "footnote_shift.json")
    json.dump(rows, open(dest, "w", encoding="utf-8"), ensure_ascii=False,
              indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
