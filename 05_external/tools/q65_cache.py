# -*- coding: utf-8 -*-
"""Q-65 · `TOC` **결과 캐시**를 읽는다 — 둘째 오라클.

`TOC` 필드의 결과 구역은 Word 가 **자기가 그린 목차 줄을 글자로 적어 둔
것**이다. 번호 매기기가 붙은 제목이면 **그 번호도 거기 글자로** 있다. 그래서
캐시는 "Word 가 그 제목을 어떻게 냈는가" 에 대한 **문서 자신의 증언**이다.

**제품을 import 하지 않는다** — `zipfile` + `xml.etree` 뿐이다. 베끼면
자명하게 같아진다.

## 규칙 P — 항목이 **어디 있는가**로 찾는다 (2026-12-06 · Q-76 · F-59)

처음 판은 항목을 **`w:hyperlink` 이고 `@w:anchor` 가 `_Toc` 으로 시작하는
것**으로 찾았다. 그 눈은 **두 가지를 못 본다.**

| | 무엇 | 왜 |
|---|---|---|
| ㉠ | `TOC` 지시에 **`\\h` 가 없다** | Word 가 항목을 하이퍼링크로 싸지 않고 **평범한 런**으로 적는다 |
| ㉡ | 앵커가 **`_Toc` 으로 시작하지 않는다** | `_Toc` 은 Word 의 **관례**일 뿐 규격이 아니다 — 구글 문서는 `_yoe6vf8d9e6t` 꼴을 쓴다 |

그래서 앞머리를 버리고 **자리로** 가른다. `TOC` 필드의 `w:fldChar` 구간을
문서 순서로 따라가 **결과 구역**이 어디인가를 알고, 그 구역에 든 것만
항목으로 센다.

1. **항목의 단위는 결과 구역에 든 `w:p` 하나**다. 하이퍼링크 하나가 아니다
   — 한 목차 줄을 **하이퍼링크 여러 개로 쪼개 적는** 문서가 있고(런마다
   따로 싼다), 쪽 번호를 하이퍼링크 **밖**에 두는 문서가 있다. 줄이
   단위여야 번호·제목·쪽이 한 항목에 모인다.
2. **앵커도 자리로 얻는다** — 그 문단 안 `w:hyperlink/@w:anchor` 와
   `PAGEREF` 지시의 **둘째 낱말**(가리키는 책갈피 이름)을 모은다. 값이
   하나면 그것이 앵커이고, **여럿이면 앵커를 정하지 않는다**(따로 센다).
3. **결과 구역 밖의 `_Toc` 하이퍼링크도 그대로 센다** — 처음 판이 보던
   것을 잃지 않기 위해서다. 자리가 겹치지 않으므로 **같은 항목을 두 번
   세지 않는다** (출력의 `겹친 문단` 칸이 그것을 찍는다).
4. `TOC` 는 `w:fldChar` 구간으로도 `w:fldSimple` 로도 적을 수 있다. 둘 다
   따라간다.

`TOC_PREFIX` 는 **세 자리**에 남는다. **본문 책갈피를 고르는 자리와 결과
구역 안의 항목을 고르는 자리에서는 빠졌다** (각각 "결과 구역 안인가" 로
바뀌었다).

| 자리 | 하는 일 |
|---|---|
| `_scan` 의 `walk` — 위 3 | **항목 집합을 정한다** — 결과 구역 **밖**의 하이퍼링크를 `_Toc` 앞머리로 가른다. F-59 가 틀렸다고 한 기준과 **같은 꼴**이다 — 앞머리가 다른 앵커의 구역 밖 링크는 항목이 되지 않는다 |
| `_anchor_run` — 신뢰 신호 5 | 앵커 번호의 잇따름을 볼 때 앞머리를 **잘라낸다** |
| `summarize` 의 `non_toc_anchor` | 앞머리가 `_Toc` 이 아닌 앵커의 **수만** 센다 |

## 규칙 N — 번호와 제목과 쪽을 가르는 규칙

캐시 항목을 평문으로 이어 붙이면 `'2.1Introduction59'` 처럼 **구분자가
없다.** 평문을 정규식으로 자르지 않고 **구조로** 가른다.

1. 항목은 규칙 P 가 고른 것이다.
2. 그 안을 문서 순서로 훑으며 **토큰 열**을 만든다 — `w:t` 글자 · `w:tab` ·
   필드 경계(`w:fldChar`)·필드 지시(`w:instrText`).
3. 토큰 열을 `w:tab` 으로 **조각**으로 가른다.
4. **쪽은 `PAGEREF` 필드의 결과 구역이 든 조각 전체**다. 필드 결과만 떼지
   않는다 — 쪽 번호에 구역 번호가 붙어 `3-5` 처럼 `3-` 이 필드 **밖**에
   있는 문서가 있다. 그 조각을 통째로 쪽으로 보고 나머지 조각만 남긴다.
   `PAGEREF` 가 없으면 쪽은 **없다**.
5. 남은 조각에서 **앞뒤**의 빈 조각을 버린다. 목차 줄은 수준만큼
   **들여쓰기 탭**으로 시작하므로 앞에도 빈 조각이 생긴다 — 그것을 남기면
   빈 조각이 번호 자리를 차지해 "번호가 없다" 로 읽힌다.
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
| 앵커가 본문에 없다 · 앵커를 정하지 못했다 | **확인 불가** — 견줄 상대가 없다 |

**견줄 상대가 비면 문단 글자로 내린다.** 책갈피가 **길이 0**(열자마자
닫힌다)이면 구간에 글자가 없다 — 구글 문서가 그렇게 적는다. 아무것도 덮지
않는 구간으로 "어긋남" 을 내는 것은 문서가 아니라 **셈법의 말**이므로, 그
때는 그 책갈피가 열린 **문단의 글자**를 상대로 삼는다. 문서마다 그렇게
내려 잰 항목 수를 `zero_span` 으로 **따로 찍는다**.

**규칙 C 는 규칙 P 가 고른 모든 항목에 똑같이 걸린다** — 하이퍼링크 꼴이든
런 꼴이든 한 자리에서 판정한다. 규칙 C 를 걸지 않으면 "번호가 본문 글자다"
가 오라클 자리에 섞여 **분모가 쓰레기가 된다**.

**가름 확인이 아닌 항목을 분모에서 빼지 않는다** (F-47 이 그 실패다).
"가를 수 없음" 은 뒤 셋의 합이다.

## 신뢰 신호 — 캐시가 낡았는가

캐시는 **마지막 목차 갱신 시점**의 값이다. 문서마다 다섯을 센다.

1. 캐시 항목 수와 **본문 책갈피 수**
2. 캐시 앵커 가운데 본문 책갈피에 **없는** 수 — **유령 항목**이다
3. 본문 책갈피 가운데 캐시에 **없는** 수 (목차가 고른 수준 밖일 수 있다)
4. 규칙 C 의 **어긋남** 수 — 제목 후보가 본문 글자와 다른 항목
5. 앵커 번호가 문서 순서로 **잇따르는가** — 단조 증가인가 · 구멍이 몇 개인가

**낡음 판정은 (2)·(4) 로만 한다.** (5)의 구멍은 제목을 지우기만 해도 생기고
캐시가 낡았다는 뜻이 아니므로 **수만 적고 판정에 쓰지 않는다.** (3)도
목차 수준 선택(`\\o`)으로 생기므로 판정에 쓰지 않는다. (5)는 앵커가
`_Toc<숫자>` 꼴일 때만 셀 수 있다 — 그 꼴이 아닌 앵커는 `odd_anchor` 로
센다.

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
    one = one.replace(" ", " ").replace("‑", "-")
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


TOC_INSTR = re.compile(r"^\s*TOC\b", re.IGNORECASE)


# ── 규칙 P — 자리를 가른다 ───────────────────────────────────────────

def _is_toc(instr: str) -> bool:
    return bool(TOC_INSTR.match(instr or ""))



def _has_h(instr: str) -> bool:
    """`TOC` 지시에 `\\h` 스위치가 있는가 — **낱말로** 본다.

    글자로 찾으면 `\\h` 가 다른 스위치의 값(`\\t "… \\h …"`) 안에 있을 때
    주워 온다. 지시를 낱말로 쪼개 `\\h` 와 똑같은 낱말만 센다.
    """
    return any(word == "\\h" for word in (instr or "").split())


def _in_toc_result(fields) -> bool:
    return any(one["toc"] and one["state"] == "result" for one in fields)


def _in_pageref(fields) -> bool:
    return any(one["state"] == "result"
               and "PAGEREF" in one["instr"].upper() for one in fields)


def _pageref_names(fields):
    """열려 있는 `PAGEREF` 가 가리키는 책갈피 이름.

    지시는 `PAGEREF <이름> \\h` 꼴이므로 **`PAGEREF` 다음 낱말**이 이름이다.
    앞머리로 고르지 않는다 — `_Toc` 아닌 앵커를 쓰는 문서가 있다.
    """
    out = []
    for one in fields:
        words = (one["instr"] or "").split()
        for index, word in enumerate(words):
            if word.upper() == "PAGEREF" and index + 1 < len(words):
                out.append(words[index + 1])
    return out


def _para_text(para: ET.Element) -> str:
    return "".join(node.text or "" for node in para.iter(W + "t"))


def _style_of(para: ET.Element) -> str:
    props = para.find(W + "pPr")
    if props is None:
        return ""
    node = props.find(W + "pStyle")
    return "" if node is None else (node.get(W + "val") or "")


def _scan(root: ET.Element):
    """문서 순서로 **한 번** 훑어 자리를 가른다.

    낸다: `(항목 묶음, 선언 목록, 본문 책갈피, 겹친 문단 수)`.
    """
    decls = []
    buckets = []
    marks = {}
    live = {}
    seq = [0]
    text_cache = {}

    def new_bucket(kind, para, anchor=""):
        seq[0] += 1
        one = {"seq": seq[0], "kind": kind, "tokens": [], "anchors": [],
               "para": para, "link_anchors": [], "pin": anchor}
        buckets.append(one)
        return one

    def walk(node, fields, bucket, in_link_bucket):
        tag = node.tag
        own = bucket
        own_link = in_link_bucket
        children = True
        if tag == W + "p":
            own = new_bucket("문단", node)
            own_link = False
        elif tag == W + "fldChar":
            kind = node.get(W + "fldCharType", "")
            if kind == "begin":
                fields.append({"instr": "", "state": "pre", "toc": False})
            elif kind == "separate" and fields:
                fields[-1]["state"] = "result"
            elif kind == "end" and fields:
                fields.pop()
            return
        elif tag == W + "instrText":
            if fields:
                fields[-1]["instr"] += node.text or ""
                if _is_toc(fields[-1]["instr"]) and not fields[-1]["toc"]:
                    fields[-1]["toc"] = True
                    fields[-1]["decl"] = {"seq": len(decls) + 1,
                                          "field": fields[-1]}
                    decls.append(fields[-1]["decl"])
            return
        elif tag == W + "fldSimple":
            instr = node.get(W + "instr") or ""
            seat = {"instr": instr, "state": "result", "toc": _is_toc(instr)}
            if seat["toc"]:
                seat["decl"] = {"seq": len(decls) + 1, "field": seat}
                decls.append(seat["decl"])
            fields.append(seat)
            for child in node:
                walk(child, fields, own, own_link)
            fields.pop()
            return
        elif tag == W + "hyperlink":
            anchor = node.get(W + "anchor") or ""
            if _in_toc_result(fields):
                if anchor and bucket is not None:
                    bucket["link_anchors"].append(anchor)
                    bucket["anchors"].append(anchor)
            elif anchor.startswith(TOC_PREFIX):
                # 결과 구역 **밖**의 `_Toc` 하이퍼링크 — 처음 판이 보던 것
                own = new_bucket("구역 밖 링크",
                                 bucket["para"] if bucket else None, anchor)
                own["link_anchors"].append(anchor)
                own["anchors"].append(anchor)
                own_link = True
        elif tag == W + "bookmarkStart":
            name = node.get(W + "name", "")
            if name and not _in_toc_result(fields) \
                    and not in_link_bucket:
                here = bucket["para"] if bucket else None
                if here is not None and id(here) not in text_cache:
                    text_cache[id(here)] = _para_text(here)
                seat = {"span": [],
                        "para": text_cache.get(id(here), "")
                        if here is not None else "",
                        "style": _style_of(here) if here is not None else ""}
                live[node.get(W + "id", "")] = seat
                marks.setdefault(name, []).append(seat)
            return
        elif tag == W + "bookmarkEnd":
            live.pop(node.get(W + "id", ""), None)
            return
        elif tag == W + "t":
            for seat in live.values():
                seat["span"].append(node.text or "")
            if bucket is not None and (in_link_bucket
                                       or _in_toc_result(fields)):
                bucket["tokens"].append(("t", node.text or "",
                                         _in_pageref(fields)))
                bucket["anchors"].extend(_pageref_names(fields))
            return
        elif tag == W + "tab":
            if bucket is not None and (in_link_bucket
                                       or _in_toc_result(fields)):
                bucket["tokens"].append(("tab", "", _in_pageref(fields)))
            return
        if children:
            for child in node:
                walk(child, fields, own, own_link)

    body = root.find(W + "body")
    walk(body if body is not None else root, [], None, False)
    for seats in marks.values():
        for seat in seats:
            seat["span"] = "".join(seat["span"])
    live_items = [one for one in buckets if one["tokens"]]
    # 자리가 겹치는가 — 한 문단이 **구역 안 항목과 구역 밖 링크**를 함께
    # 내면 같은 글자가 두 항목에 들어갈 수 있다. 수를 찍어 보여 준다
    inside = {id(one["para"]) for one in live_items
              if one["kind"] == "문단" and one["para"] is not None}
    clash = len([one for one in live_items
                 if one["kind"] == "구역 밖 링크"
                 and one["para"] is not None and id(one["para"]) in inside])
    return live_items, decls, marks, clash


# ── 규칙 N ───────────────────────────────────────────────────────────

def _split(tokens):
    """규칙 N. `(번호, 제목, 쪽, 조각 수)`."""
    frag = [[]]
    mark = set()
    for kind, value, is_page in tokens:
        if kind == "tab":
            frag.append([])
            continue
        if is_page:
            mark.add(len(frag) - 1)
        frag[-1].append(value)
    parts = ["".join(one) for one in frag]
    page_index = max(mark) if mark else None
    body = [one for index, one in enumerate(parts) if index != page_index]
    page_text = parts[page_index].strip() if page_index is not None else ""
    # 규칙 5 — **앞뒤**의 빈 조각을 버린다
    while body and not body[-1].strip():
        body.pop()
    while body and not body[0].strip():
        body.pop(0)
    if len(body) >= 2:
        return body[0].strip(), "".join(body[1:]).strip(), \
            page_text, len(body)
    if len(body) == 1:
        return "", body[0].strip(), page_text, 1
    return "", "", page_text, 0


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


# ── 문서 하나 ────────────────────────────────────────────────────────

def read(docx: str):
    """문서 하나. `(항목 목록, 본문 책갈피 사전, 필드 선언 수)`.

    `q65_judge.py` 가 이 꼴로 받는다. 선언 목록과 겹침 수까지 필요하면
    `read_full` 을 쓴다.
    """
    rows, marks, fields, _extra = read_full(docx)
    return rows, marks, fields


def read_full(docx: str):
    """문서 하나 — 선언 목록과 겹침 수까지. `(항목, 책갈피, 선언 수, 덧)`."""
    with zipfile.ZipFile(docx) as archive:
        if "word/document.xml" not in archive.namelist():
            raise ValueError("word/document.xml 이 없다")
        root = ET.fromstring(archive.read("word/document.xml"))
    items, decls, marks, clash = _scan(root)
    rows = []
    order = 0
    for one in sorted(items, key=lambda x: x["seq"]):
        number, title, page, parts = _split(one["tokens"])
        raw = "".join(value for kind, value, _p in one["tokens"]
                      if kind == "t")
        order += 1
        names = sorted(set(one["anchors"]))
        anchor = names[0] if len(names) == 1 else ""
        got = marks.get(anchor) if anchor else None
        span = got[0]["span"] if got else None
        # **길이 0 책갈피**는 구간에 글자가 없다 — 견줄 상대를 그 책갈피가
        # 열린 **문단의 글자**로 삼는다. 구간이 아무것도 덮지 않으면 구간은
        # 아무것도 증언하지 못하므로, 거기서 "어긋남" 을 내는 것은 문서가
        # 아니라 이 셈법의 말이다 (F-38 의 눈)
        zero = bool(got) and not (span or "").strip()
        target = (got[0]["para"] if zero else span) if got else None
        if target is None:
            check = "확인 불가"
        elif tight(title) == tight(target):
            check = "가름 확인"
        elif tight(number + title) == tight(target):
            check = "번호가 본문 글자다"
        else:
            check = "어긋남"
        rows.append({
            "order": order, "anchor": anchor, "raw": raw,
            "number": number, "title": title, "page": page,
            "parts": parts, "check": check,
            "body": target, "span": span, "zero_span": zero,
            "para": got[0]["para"] if got else None,
            "body_style": got[0]["style"] if got else "",
            "shape": _shape(one),
            "anchor_count": len(names),
            "anchors": names,
        })
    fields = len(decls)
    return rows, marks, fields, {"decls": decls, "clash": clash,
                                 "old_fields": toc_fields(root)}


def _shape(item):
    """항목이 **어느 꼴**인가. 규칙 P 의 세 자리와 하나씩 짝이다."""
    if item["kind"] == "구역 밖 링크":
        return "구역 밖 링크"
    return "문단·링크" if item["link_anchors"] else "문단"


def _anchor_run(rows):
    """앵커 번호가 문서 순서로 단조 증가하는가 · 구멍 수.

    `_Toc<숫자>` 꼴이 아닌 앵커는 번호를 읽을 수 없다 — `odd` 로 센다.
    """
    nums = []
    for one in rows:
        anchor = one["anchor"]
        tail = anchor[len(TOC_PREFIX):] if anchor.startswith(TOC_PREFIX) \
            else ""
        nums.append(int(tail) if tail.isdigit() else None)
    seen = [one for one in nums if one is not None]
    rising = all(seen[i] < seen[i + 1] for i in range(len(seen) - 1))
    holes = sum(1 for i in range(len(seen) - 1)
                if seen[i + 1] != seen[i] + 1)
    return rising, holes, len(nums) - len(seen)


def summarize(docx: str, rows, marks, fields, extra=None):
    """문서 하나의 요약. 신뢰 신호를 함께 낸다."""
    extra = extra or {}
    numbered = [one for one in rows if one["number"]]
    cand = [one for one in rows
            if one["number"] and one["check"] == "가름 확인"]
    typed = [one for one in rows if one["check"] == "번호가 본문 글자다"]
    skew = [one for one in rows if one["check"] == "어긋남"]
    skew_num = [one for one in skew if one["number"]]
    unknown = [one for one in rows if one["check"] == "확인 불가"]
    anchors = {one["anchor"] for one in rows if one["anchor"]}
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
        "link_rows": len([one for one in rows if "링크" in one["shape"]]),
        "run_rows": len([one for one in rows if one["shape"] == "문단"]),
        "outside_rows": len([one for one in rows
                             if one["shape"] == "구역 밖 링크"]),
        "non_toc_anchor": len([one for one in rows if one["anchor"]
                               and not one["anchor"].startswith(TOC_PREFIX)]),
        "no_anchor": len([one for one in rows if not one["anchor"]]),
        "many_anchor": len([one for one in rows if one["anchor_count"] > 1]),
        "zero_span": len([one for one in rows if one["zero_span"]]),
        "clash": extra.get("clash", 0),
        "old_fields": extra.get("old_fields", fields),
    }


# ── 출력 ─────────────────────────────────────────────────────────────

def one_doc(docx: str) -> str:
    rows, marks, fields, extra = read_full(docx)
    got = summarize(docx, rows, marks, fields, extra)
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
                "body_marks", "ghost", "body_only", "holes", "odd_anchor",
                "link_rows", "run_rows", "outside_rows",
                "non_toc_anchor", "no_anchor", "many_anchor", "zero_span",
                "clash"):
        out.append("| %s | %d |" % (key, got[key]))
    out.append("| rising | %s |" % got["rising"])
    out.append("| stale | %s |" % got["stale"])
    out.append("")
    out.append("## 선언마다 — `TOC` 지시와 결과 구역")
    out.append("")
    out.append("| # | 지시 | `\\h` |")
    out.append("|---:|---|---|")
    for one in extra["decls"]:
        instr = (one["field"]["instr"] or "").strip()
        out.append("| %d | `%s` | %s |"
                   % (one["seq"], instr[:88].replace("|", "\\|"),
                      "예" if _has_h(instr) else "**없다**"))
    out.append("")
    out.append("| # | 앵커 | 번호 | 제목 | 쪽 | 조각 | 확인 | 꼴 "
               "| 본문 스타일 |")
    out.append("|---:|---|---|---|---|---:|---|---|---|")
    for one in rows:
        out.append("| %d | `%s` | %s | %s | %s | %d | %s | %s | `%s` |"
                   % (one["order"], one["anchor"] or "**(없다)**",
                      "`%s`" % one["number"] if one["number"] else "**(없다)**",
                      one["title"][:52].replace("|", "\\|"),
                      one["page"] or "-", one["parts"], one["check"],
                      one["shape"], one["body_style"]))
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
            got, marks, fields, extra = read_full(docx)
        except Exception as exc:                      # noqa: BLE001
            broken.append((docx, "%s: %s" % (type(exc).__name__, exc)))
            continue
        rows.append(summarize(docx, got, marks, fields, extra))
    have = [one for one in rows if one["entries"]]
    out.append("| | 값 |")
    out.append("|---|---:|")
    field = [one for one in rows if one["toc_fields"]]
    empty = [one for one in field if not one["entries"]]
    out.append("| 분모 — 목록의 경로 | %d |" % len(paths))
    out.append("| 읽은 문서 | %d |" % len(rows))
    out.append("| **읽기 실패** | %d |" % len(broken))
    out.append("| `TOC` 필드 **선언**이 있는 문서 | %d |" % len(field))
    out.append("| `TOC` 필드 **선언** 수 | %d |"
               % sum(one["toc_fields"] for one in rows))
    out.append("| **`TOC` 캐시가 있는 문서** | %d |" % len(have))
    out.append("| 선언은 있는데 캐시가 **비었다** | %d |" % len(empty))
    out.append("| 캐시가 없는 문서 | %d |" % (len(rows) - len(have)))
    out.append("| 캐시 항목 합 | %d |" % sum(one["entries"] for one in have))
    out.append("| — 하이퍼링크를 가진 항목 | %d |"
               % sum(one["link_rows"] for one in have))
    out.append("| — 런 꼴 항목 | %d |" % sum(one["run_rows"] for one in have))
    out.append("| — 결과 구역 **밖**의 `_Toc` 링크 | %d |"
               % sum(one["outside_rows"] for one in have))
    out.append("| — 앵커가 `_Toc` 으로 **시작하지 않는** 항목 | %d |"
               % sum(one["non_toc_anchor"] for one in have))
    out.append("| — 앵커를 **정하지 못한** 항목 | %d |"
               % sum(one["no_anchor"] for one in have))
    out.append("| — 그 가운데 앵커 후보가 **여럿**인 항목 | %d |"
               % sum(one["many_anchor"] for one in have))
    out.append("| **자리가 겹친 문단** (두 번 셀 수 있는 자리) | %d |"
               % sum(one["clash"] for one in rows))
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
    out.append("| — 확인 불가(앵커가 본문에 없다 · 앵커를 못 정했다) | %d |"
               % sum(one["unconfirmed"] for one in have))
    out.append("| **문단 글자로 내려 견준 항목** (길이 0 책갈피) | %d |"
               % sum(one["zero_span"] for one in have))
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
               "| 본문만 | 단조 | 구멍 | 낡음 | 링크 | 런 | 구역 밖 "
               "| `_Toc` 아닌 앵커 | 길이 0 책갈피 |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"
               "---:|---|---:|---|---:|---:|---:|---:|---:|")
    for one in sorted(have, key=lambda x: (-x["cand"], x["docx"])):
        out.append("| `%s` | %d | %d | %d | %d | %d | %d | %d | %d | %d "
                   "| %d | %d | %d | %s | %d | %s | %d | %d | %d | %d "
                   "| %d |"
                   % (one["docx"], one["toc_fields"], one["entries"],
                      one["numbered"], one["cand"],
                      one["unnumbered"], one["confirmed"], one["typed"],
                      one["skew"], one["unconfirmed"], one["body_marks"],
                      one["ghost"], one["body_only"],
                      "예" if one["rising"] else "**아니다**",
                      one["holes"], "낡음" if one["stale"] else "-",
                      one["link_rows"], one["run_rows"],
                      one["outside_rows"], one["non_toc_anchor"],
                      one["zero_span"]))
    if empty:
        out.append("")
        out.append("## 선언은 있는데 캐시가 비었다")
        out.append("")
        for one in sorted(empty, key=lambda x: x["docx"]):
            out.append("- `%s` — 선언 %d" % (one["docx"], one["toc_fields"]))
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
