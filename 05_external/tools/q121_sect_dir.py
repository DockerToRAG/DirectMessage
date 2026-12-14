"""절 종류(w:type)가 **어느 쪽 경계**를 정하는가 — 캐시로 가른다.

측정 전용. 제품을 import 하지 않는다 (zipfile + ElementTree 만).

절 k 의 끝 블록 뒤 경계에서
  own  = 절 k 자신의 w:type      (지금 P₀ 의 읽기)
  next = 절 k+1 의 w:type        (ECMA-376 §17.6.22 의 읽기 — 그 절이 앞 절에
                                  대해 어떻게 놓이는가)
둘이 **갈리는** 자리에서, 경계 뒤 첫 '런 있는' 블록 머리에 캐시
(lastRenderedPageBreak)가 있는지 센다. 캐시가 있는 문서만 본다.
"""
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
BREAKS = ("nextPage", "oddPage", "evenPage")


def kind(sect):
    t = sect.find(W + "type")
    return t.get(W + "val") if t is not None else "nextPage"


def head_cache(block):
    """블록의 첫 글자 앞에 캐시가 있는가 · 블록에 런이 있는가."""
    has_run = False
    for el in block.iter():
        if el.tag == W + "r":
            has_run = True
        if el.tag == W + "lastRenderedPageBreak":
            return True, True
        if el.tag == W + "t" and (el.text or "").strip():
            return False, True
    return False, has_run


def main(paths):
    tally = {}
    docs = {"cache": 0, "split": 0}
    for path in paths:
        try:
            z = zipfile.ZipFile(path)
            root = ET.fromstring(z.read("word/document.xml"))
        except Exception:
            continue
        body = root.find(W + "body")
        if body is None:
            continue
        blocks = [el for el in body if el.tag in (W + "p", W + "tbl", W + "sdt")]
        if not any(True for _ in body.iter(W + "lastRenderedPageBreak")):
            continue
        docs["cache"] += 1
        sects = []
        for i, el in enumerate(blocks):
            s = el.find(f"{W}pPr/{W}sectPr") if el.tag == W + "p" else None
            if s is not None:
                sects.append((i, kind(s)))
        final = body.find(W + "sectPr")
        final_kind = kind(final) if final is not None else "nextPage"
        kinds = [k for _, k in sects] + [final_kind]
        split_here = False
        for n, (at, own) in enumerate(sects):
            nxt = kinds[n + 1]
            own_b, nxt_b = own in BREAKS, nxt in BREAKS
            if own_b == nxt_b:
                continue
            split_here = True
            # 경계 뒤 첫 런 있는 블록
            cached = None
            for j in range(at + 1, len(blocks)):
                c, has_run = head_cache(blocks[j])
                if has_run:
                    cached = c
                    break
            key = ("own=break,next=cont" if own_b else "own=cont,next=break")
            row = tally.setdefault(key, [0, 0])
            row[0 if cached else 1] += 1
        docs["split"] += split_here
    print("캐시 있는 문서", docs["cache"], "· 그중 own≠next 자리가 있는 문서", docs["split"])
    for key, (yes, no) in sorted(tally.items()):
        print("%-22s 자리 %4d  캐시 있음 %4d  없음 %4d" % (key, yes + no, yes, no))


main(sys.argv[1:])
