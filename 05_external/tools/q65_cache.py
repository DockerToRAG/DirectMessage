# -*- coding: utf-8 -*-
"""Q-65 · `TOC` **결과 캐시**를 읽는다 — 둘째 오라클.

`TOC` 필드의 결과 구역은 Word 가 **자기가 그린 목차 줄을 글자로 적어 둔
것**이다. 번호 매기기가 붙은 제목이면 **그 번호도 거기 글자로** 있다. 그래서
캐시는 "Word 가 그 제목을 어떻게 냈는가" 에 대한 **문서 자신의 증언**이다.

**제품을 import 하지 않는다** — `zipfile` + `xml.etree` 뿐이다. 베끼면
자명하게 같아진다.

## 규칙 N — 번호와 제목과 쪽을 가르는 규칙

캐시 항목을 평문으로 이어 붙이면 `'2.1Introduction59'` 처럼 **구분자가
없다.** 평문을 정규식으로 자르지 않고 **구조로** 가른다.

1. 항목은 `w:hyperlink` 하나다 (`@w:anchor` 가 `_Toc` 으로 시작한다).
2. 그 안을 문서 순서로 훑으며 **토큰 열**을 만든다 — `w:t` 글자 · `w:tab` ·
   필드 경계(`w:fldChar`)·필드 지시(`w:instrText`).
3. 토큰 열을 `w:tab` 으로 **조각**으로 가른다.
4. **쪽은 `PAGEREF` 필드의 결과 구역이 든 조각 전체**다. 필드 결과만 떼지
   않는다 — 쪽 번호에 구역 번호가 붙어 `3-5` 처럼 `3-` 이 필드 **밖**에
   있는 문서가 있다. 그 조각을 통째로 쪽으로 보고 나머지 조각만 남긴다.
   `PAGEREF` 가 없으면 쪽은 **없다**.
5. 남은 조각에서 뒤쪽 빈 조각은 버린다.
   - 조각이 **둘 이상**이면 첫 조각이 **번호**, 나머지를 이어 붙인 것이
     **제목**이다.
   - 조각이 **하나**면 **번호가 없다** (제목만 있는 항목이다).

## 규칙 C — 가름이 맞는지 **본문으로 확인한다**

번호꼴 정규식이나 낱말 목록으로 판정하지 않는다. 자동 번호는 본문 문단의
`w:t` 에 **없으므로**, 앵커가 가리키는 본문 문단의 글자는 **제목뿐**이다.

견주는 상대는 **책갈피 구간의 글자**(`span`)다. 문단 글자가 아니다 — 목차
항목이 베껴 적는 것이 그 구간이기 때문이다. 견줄 때는 **공백을 전부 없앤
꼴**로 본다 — 캐시는 번호와 제목 사이에 탭을 두고 본문은 그 자리에 빈칸
하나를 두거나 아무것도 두지 않는다.

| 확인 | 뜻 |
|---|---|
| 제목 후보 == 책갈피 구간 글자 | **가름 확인** |
| 번호+제목 == 책갈피 구간 글자 | **번호가 본문 글자다** — 자동 번호가 아니라 사람이 적은 글자다. 이 항목으로는 번호의 값을 물을 수 없다 |
| 둘 다 아니다 | **어긋남** — 캐시가 낡았거나 셈법이 틀렸다 |
| 앵커가 본문에 없다 | **확인 불가** — 유령 항목이다 |

**가름 확인이 아닌 항목을 분모에서 빼지 않는다** (F-47 이 그 실패다).
"가를 수 없음" 은 뒤 셋의 합이다.

## 신뢰 신호 — 캐시가 낡았는가

캐시는 **마지막 목차 갱신 시점**의 값이다. 문서마다 다섯을 센다.

1. 캐시 항목 수와 **본문의 `_Toc` 책갈피 수**
2. 캐시 앵커 가운데 본문 책갈피에 **없는** 수 — **유령 항목**이다
3. 본문 책갈피 가운데 캐시에 **없는** 수 (목차가 고른 수준 밖일 수 있다)
4. 규칙 C 의 **어긋남** 수 — 제목 후보가 본문 글자와 다른 항목
5. 앵커 번호가 문서 순서로 **잇따르는가** — 단조 증가인가 · 구멍이 몇 개인가

**낡음 판정은 (2)·(4) 로만 한다.** (5)의 구멍은 제목을 지우기만 해도 생기고
캐시가 낡았다는 뜻이 아니므로 **수만 적고 판정에 쓰지 않는다.** (3)도
목차 수준 선택(`\o`)으로 생기므로 판정에 쓰지 않는다.

**낡았다고 판정되는 문서를 분모에서 빼지 않는다.** 따로 센다.

## §6.6 — 이 도구는 **출력 횟수를 세지 않는다**

이 도구가 묻는 것은 **값의 옳음**(Word 가 그린 번호와 같은가)이고 글자가
**몇 번 나갔는가**(0번 손실 · 1번 · 2번 이상 중복)를 세지 않는다. 그러므로
**이 수를 손실·중복의 근거로 쓸 수 없다.**

사용법:

    python3 -I 05_external/tools/q65_cache.py --docx <문서>
    python3 -I 05_external/tools/q65_cache.py --paths <목록 파일>

경로는 **목록 파일**에서 읽는다 — 코퍼스에 공백 든 파일명이 있다.
끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TOC_PREFIX = "_Toc"


def norm(text: str) -> str:
    """견주기용 정규화. 공백 종류와 유니코드 합성만 없앤다."""
    one = unicodedata.normalize("NFC", text)
    one = one.replace(" ", " ").replace("‑", "-")
    return " ".join(one.split())


def tight(text: str) -> str:
    """공백을 **전부** 없앤 꼴. 규칙 C 는 이 꼴로 견준다.

    캐시 항목은 번호와 제목 사이에 `w:tab` 을 두는데 본문은 그 자리에 **빈칸
    하나**를 두거나 아무것도 두지 않는다 — 실측으로 겪었다:
    `dgs_annual_2024-25` 의 번호 붙은 항목 10개가 본문 `1. About this report`
    와 캐시 `1.` + `About this report` 의 **빈칸 하나** 때문에 "어긋남" 으로
    찍혔다. 묻는 것은 **번호가 자동인가 글자인가**이고 빈칸의 자리가 아니다.
    """
    return "".join(norm(text).split())


# ── 규칙 N ───────────────────────────────────────────────────────────

def _tokens(link: ET.Element):
    """`w:hyperlink` 안을 문서 순서로 훑어 `(종류, 값)` 열을 낸다."""
    out = []
    for node in link.iter():
        tag = node.tag
        if tag == W + "t":
            out.append(("t", node.text or ""))
        elif tag == W + "tab":
            out.append(("tab", ""))
        elif tag == W + "instrText":
            out.append(("instr", node.text or ""))
        elif tag == W + "fldChar":
            out.append(("fld", node.get(W + "fldCharType", "")))
    return out


def _split(link: ET.Element):
    """규칙 N. `(번호, 제목, 쪽, 조각 수)`."""
    page = []          # `PAGEREF` 결과 글자가 `rest` 의 몇 번째인가
    rest = []
    # 필드 둥지. 각 칸은 `[지시 글자, 결과 구역인가]`
    stack = []
    for kind, value in _tokens(link):
        if kind == "fld":
            if value == "begin":
                stack.append(["", False])
            elif value == "separate" and stack:
                stack[-1][1] = True
            elif value == "end" and stack:
                stack.pop()
            continue
        if kind == "instr":
            if stack:
                stack[-1][0] += value
            continue
        in_pageref = any(one[1] and "PAGEREF" in one[0].upper()
                         for one in stack)
        if kind == "tab":
            rest.append("\t")
            continue
        if in_pageref:
            page.append(len(rest))
        rest.append(value)
    # 탭으로 조각을 가른다. **`PAGEREF` 결과가 든 조각이 쪽 조각**이다 —
    # 쪽 번호에 구역 번호가 붙어 `3-5` 처럼 글자 일부가 필드 밖에 있는
    # 문서가 있다. 그 `3-` 을 제목에 남기면 규칙 C 가 통째로 어긋난다
    # (실측으로 겪었다 — 처음 판이 그 문서 81항목을 전부 "어긋남" 으로
    # 찍었고 원인은 문서가 아니라 이 셈법이었다)
    frag = [[]]
    mark = set()
    for index, value in enumerate(rest):
        if value == "\t":
            frag.append([])
            continue
        if index in set(page):
            mark.add(len(frag) - 1)
        frag[-1].append(value)
    parts = ["".join(one) for one in frag]
    page_index = max(mark) if mark else None
    body = [one for index, one in enumerate(parts) if index != page_index]
    page_text = parts[page_index].strip() if page_index is not None else ""
    while body and not body[-1].strip():
        body.pop()
    if len(body) >= 2:
        return body[0].strip(), "".join(body[1:]).strip(), \
            page_text, len(body)
    if len(body) == 1:
        return "", body[0].strip(), page_text, 1
    return "", "", page_text, 0


# ── 본문 쪽 ──────────────────────────────────────────────────────────

def _is_in_toc_result(path_stack):
    return any(one[1] and " TOC" in (" " + one[0].upper())
               for one in path_stack)


def body_marks(root: ET.Element):
    """본문 `_Toc` 책갈피 → `{span, para, style}`.

    `span` 은 **책갈피 구간 안의 글자**이고 `para` 는 그 책갈피가 열린 문단의
    글자 전부다. **목차 항목이 베껴 적는 것은 `span` 이다** — 실측으로 겪었다:
    `A.1.General. – This code applies to:` 라는 문단에서 책갈피가
    `A.1.General.` 까지만 덮고 목차 항목도 거기까지만 적는다. 문단 글자로
    견주면 그 문서 50항목이 전부 "어긋남" 이 된다.

    캐시 항목 안의 책갈피는 담지 않는다 — 목차 줄에도 `_Toc` 책갈피가 달릴
    수 있고 그것은 본문 제목이 아니다. 가리는 방법은 **`w:hyperlink` 안인가**
    다 (캐시 항목은 하이퍼링크다).
    """
    out = {}
    body = root.find(W + "body")
    if body is None:
        return out
    inside_link = set()
    for link in root.iter(W + "hyperlink"):
        for node in link.iter(W + "bookmarkStart"):
            inside_link.add(id(node))
    para_text = {}
    for para in root.iter(W + "p"):
        para_text[id(para)] = "".join(node.text or ""
                                      for node in para.iter(W + "t"))
    live = {}                     # 책갈피 id → 쌓는 글자 칸
    here = None
    for node in root.iter():
        tag = node.tag
        if tag == W + "p":
            here = node
        elif tag == W + "bookmarkStart":
            name = node.get(W + "name", "")
            if id(node) in inside_link or not name.startswith(TOC_PREFIX):
                continue
            seat = {"span": [], "para": para_text.get(id(here), ""),
                    "style": _style_of(here) if here is not None else ""}
            live[node.get(W + "id", "")] = (name, seat)
            out.setdefault(name, []).append(seat)
        elif tag == W + "bookmarkEnd":
            live.pop(node.get(W + "id", ""), None)
        elif tag == W + "t":
            for _name, seat in live.values():
                seat["span"].append(node.text or "")
    for seats in out.values():
        for seat in seats:
            seat["span"] = "".join(seat["span"])
    return out


TOC_INSTR = re.compile(r"^\s*TOC\b", re.IGNORECASE)


def toc_fields(root: ET.Element) -> int:
    """`TOC` 필드 **선언** 수. 결과 캐시가 없어도 선언은 셀 수 있다.

    선언이 있는데 캐시 항목이 0 이면 **한 번도 갱신하지 않은 목차**다.
    """
    count = 0
    for node in root.iter(W + "instrText"):
        if TOC_INSTR.match(node.text or ""):
            count += 1
    for node in root.iter(W + "fldSimple"):
        if TOC_INSTR.match(node.get(W + "instr") or ""):
            count += 1
    return count


def _style_of(para: ET.Element) -> str:
    props = para.find(W + "pPr")
    if props is None:
        return ""
    node = props.find(W + "pStyle")
    return "" if node is None else (node.get(W + "val") or "")


# ── 문서 하나 ────────────────────────────────────────────────────────

def read(docx: str):
    """문서 하나. `(항목 목록, 본문 책갈피 사전, 필드 선언 수)`."""
    with zipfile.ZipFile(docx) as archive:
        if "word/document.xml" not in archive.namelist():
            raise ValueError("word/document.xml 이 없다")
        root = ET.fromstring(archive.read("word/document.xml"))
    marks = body_marks(root)
    fields = toc_fields(root)
    rows = []
    order = 0
    for link in root.iter(W + "hyperlink"):
        anchor = link.get(W + "anchor") or ""
        if not anchor.startswith(TOC_PREFIX):
            continue
        number, title, page, parts = _split(link)
        raw = "".join(node.text or "" for node in link.iter(W + "t"))
        order += 1
        got = marks.get(anchor)
        span = got[0]["span"] if got else None
        if span is None:
            check = "확인 불가"
        elif tight(title) == tight(span):
            check = "가름 확인"
        elif tight(number + title) == tight(span):
            check = "번호가 본문 글자다"
        else:
            check = "어긋남"
        rows.append({
            "order": order, "anchor": anchor, "raw": raw,
            "number": number, "title": title, "page": page,
            "parts": parts, "check": check,
            "body": span,
            "para": got[0]["para"] if got else None,
            "body_style": got[0]["style"] if got else "",
        })
    return rows, marks, fields


def _anchor_run(rows):
    """앵커 번호가 문서 순서로 단조 증가하는가 · 구멍 수."""
    nums = []
    for one in rows:
        tail = one["anchor"][len(TOC_PREFIX):]
        nums.append(int(tail) if tail.isdigit() else None)
    seen = [one for one in nums if one is not None]
    rising = all(seen[i] < seen[i + 1] for i in range(len(seen) - 1))
    holes = sum(1 for i in range(len(seen) - 1)
                if seen[i + 1] != seen[i] + 1)
    return rising, holes, len(nums) - len(seen)


def summarize(docx: str, rows, marks, fields):
    """문서 하나의 요약. 신뢰 신호를 함께 낸다."""
    numbered = [one for one in rows if one["number"]]
    cand = [one for one in rows
            if one["number"] and one["check"] == "가름 확인"]
    typed = [one for one in rows if one["check"] == "번호가 본문 글자다"]
    skew = [one for one in rows if one["check"] == "어긋남"]
    skew_num = [one for one in skew if one["number"]]
    unknown = [one for one in rows if one["check"] == "확인 불가"]
    anchors = {one["anchor"] for one in rows}
    ghost = sorted(one for one in anchors if one not in marks)
    missing = sorted(one for one in marks if one not in anchors)
    rising, holes, odd = _anchor_run(rows)
    return {
        "docx": docx,
        "toc_fields": fields,
        "entries": len(rows),
        "numbered": len(numbered),
        "cand": len(cand),
        "unnumbered": len(rows) - len(numbered),
        "confirmed": len(rows) - len(typed) - len(skew) - len(unknown),
        "typed": len(typed),
        "skew": len(skew),
        "skew_num": len(skew_num),
        "unconfirmed": len(unknown),
        "unsplit": len(typed) + len(skew) + len(unknown),
        "body_marks": len(marks),
        "ghost": len(ghost),
        "body_only": len(missing),
        "rising": rising,
        "holes": holes,
        "odd_anchor": odd,
        "stale": bool(ghost) or bool(skew),
    }


# ── 출력 ─────────────────────────────────────────────────────────────

def one_doc(docx: str) -> str:
    rows, marks, fields = read(docx)
    got = summarize(docx, rows, marks, fields)
    out = []
    out.append("# Q-65 · `TOC` 결과 캐시 — `%s`" % docx)
    out.append("")
    out.append("출력 횟수(0번·1번·2번 이상)를 세지 않는다 — **값의 옳음**만 본다.")
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---:|")
    for key in ("toc_fields", "entries", "numbered", "cand",
                "unnumbered", "confirmed",
                "typed", "skew", "skew_num", "unconfirmed", "unsplit",
                "body_marks", "ghost", "body_only", "holes", "odd_anchor"):
        out.append("| %s | %d |" % (key, got[key]))
    out.append("| rising | %s |" % got["rising"])
    out.append("| stale | %s |" % got["stale"])
    out.append("")
    out.append("| # | 앵커 | 번호 | 제목 | 쪽 | 조각 | 확인 | 본문 스타일 |")
    out.append("|---:|---|---|---|---|---:|---|---|")
    for one in rows:
        out.append("| %d | `%s` | %s | %s | %s | %d | %s | `%s` |"
                   % (one["order"], one["anchor"],
                      "`%s`" % one["number"] if one["number"] else "**(없다)**",
                      one["title"][:52].replace("|", "\\|"),
                      one["page"] or "-", one["parts"], one["check"],
                      one["body_style"]))
    return "\n".join(out) + "\n"


def census(paths) -> str:
    out = []
    out.append("# Q-65 · `TOC` 결과 캐시 전수 — 몇 문서에 있는가")
    out.append("")
    out.append("출력 횟수(0번·1번·2번 이상)를 세지 않는다 — **값의 옳음**만 본다.")
    out.append("")
    rows = []
    broken = []
    for docx in paths:
        try:
            got, marks, fields = read(docx)
        except Exception as exc:                      # noqa: BLE001
            broken.append((docx, "%s: %s" % (type(exc).__name__, exc)))
            continue
        rows.append(summarize(docx, got, marks, fields))
    have = [one for one in rows if one["entries"]]
    out.append("| | 값 |")
    out.append("|---|---:|")
    field = [one for one in rows if one["toc_fields"]]
    empty = [one for one in field if not one["entries"]]
    out.append("| 분모 — 목록의 경로 | %d |" % len(paths))
    out.append("| 읽은 문서 | %d |" % len(rows))
    out.append("| **읽기 실패** | %d |" % len(broken))
    out.append("| `TOC` 필드 **선언**이 있는 문서 | %d |" % len(field))
    out.append("| **`TOC` 캐시가 있는 문서** | %d |" % len(have))
    out.append("| 선언은 있는데 캐시가 **비었다** | %d |" % len(empty))
    out.append("| 캐시가 없는 문서 | %d |" % (len(rows) - len(have)))
    out.append("| 캐시 항목 합 | %d |" % sum(one["entries"] for one in have))
    out.append("| **번호를 가진 항목 합** | %d |"
               % sum(one["numbered"] for one in have))
    out.append("| **번호 있음 ∧ 가름 확인** = 오라클로 쓸 수 있는 항목 합 | %d |"
               % sum(one["cand"] for one in have))
    out.append("| 번호가 없는 항목 합 | %d |"
               % sum(one["unnumbered"] for one in have))
    out.append("| **가름 확인 항목 합** | %d |"
               % sum(one["confirmed"] for one in have))
    out.append("| **가를 수 없는 항목 합** (아래 셋의 합) | %d |"
               % sum(one["unsplit"] for one in have))
    out.append("| — 번호가 본문 글자다 | %d |"
               % sum(one["typed"] for one in have))
    out.append("| — 어긋남 | %d |" % sum(one["skew"] for one in have))
    out.append("|   — 그 가운데 **번호를 가진** 항목 | %d |"
               % sum(one["skew_num"] for one in have))
    out.append("| — 확인 불가(본문에 앵커 없음) | %d |"
               % sum(one["unconfirmed"] for one in have))
    out.append("| **낡았다고 판정되는 문서** (유령 또는 어긋남) | %d |"
               % len([one for one in have if one["stale"]]))
    out.append("| 번호를 가진 항목이 **하나 이상**인 문서 | %d |"
               % len([one for one in have if one["numbered"]]))
    out.append("| **오라클로 쓸 수 있는 항목이 하나 이상인 문서** | %d |"
               % len([one for one in have if one["cand"]]))
    out.append("| 앵커 번호가 단조 증가하지 **않는** 문서 | %d |"
               % len([one for one in have if not one["rising"]]))
    out.append("")
    out.append("## 캐시를 가진 문서 — 문서마다")
    out.append("")
    out.append("| 문서 | 필드 | 항목 | **번호 있음** | **번호∧확인** "
               "| 번호 없음 | 가름 확인 "
               "| 본문 글자 | 어긋남 | 확인 불가 | 본문 책갈피 | 유령 "
               "| 본문만 | 단조 | 구멍 | 낡음 |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|")
    for one in sorted(have, key=lambda x: (-x["cand"], x["docx"])):
        out.append("| `%s` | %d | %d | %d | %d | %d | %d | %d | %d | %d "
                   "| %d | %d | %d | %s | %d | %s |"
                   % (one["docx"], one["toc_fields"], one["entries"],
                      one["numbered"], one["cand"],
                      one["unnumbered"], one["confirmed"], one["typed"],
                      one["skew"], one["unconfirmed"], one["body_marks"],
                      one["ghost"], one["body_only"],
                      "예" if one["rising"] else "**아니다**",
                      one["holes"], "낡음" if one["stale"] else "-"))
    if broken:
        out.append("")
        out.append("## 읽기 실패")
        out.append("")
        for docx, why in broken:
            out.append("- `%s` — %s" % (docx, why))
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", default="")
    ap.add_argument("--paths", default="")
    args = ap.parse_args(argv)
    if args.docx:
        sys.stdout.write(one_doc(args.docx))
        return 0
    if not args.paths:
        ap.error("--docx 나 --paths 가 필요하다")
    with open(args.paths, encoding="utf-8") as handle:
        paths = [one.rstrip("\n") for one in handle if one.strip()]
    sys.stdout.write(census(paths))
    return 0


if __name__ == "__main__":
    sys.exit(main())
