# -*- coding: utf-8 -*-
"""Q-76 검증 — 독립 구현. q65_cache / q76_why / 제품을 import 하지 않는다.

구현 방식을 일부러 다르게 둔다:
  * 부모 지도(parent map)를 먼저 만들고 `root.iter()` 의 **전위 순회**를
    쓴다 (q65_cache 는 재귀 walk 로 bucket 을 넘긴다).
  * 문단·하이퍼링크 소속은 **조상 거슬러 올라가기**로 얻는다.
  * 필드 구간은 전위 순회 중 스택으로 얻는다 (fldChar 는 잎이라 전위로 충분).

낸다: 선언마다 ㉠/㉡ 갈림 · 결과 구역의 항목 · 규칙 N 가름 ·
규칙 C 확인 · 오라클 자리마다 "번호가 본문에 글자로 있는가" ·
본문 문단의 **유효 numPr**.
"""

import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def tagname(el):
    t = el.tag
    return t[len(W):] if isinstance(t, str) and t.startswith(W) else t


def nfc_tight(text):
    one = unicodedata.normalize("NFC", text)
    one = one.replace(" ", " ").replace("‑", "-")
    return "".join(one.split())


def is_toc_instr(instr):
    s = (instr or "").lstrip()
    if len(s) < 3 or s[:3].upper() != "TOC":
        return False
    rest = s[3:]
    return rest == "" or not (rest[0].isalnum() or rest[0] == "_")


def has_h_word(instr):
    return "\\h" in (instr or "").split()


# ── styles / numbering ───────────────────────────────────────────────

def load_styles(archive):
    """styleId -> (basedOn, numId, ilvl)."""
    out = {}
    if "word/styles.xml" not in archive.namelist():
        return out
    root = ET.fromstring(archive.read("word/styles.xml"))
    for st in root.iter(W + "style"):
        sid = st.get(W + "styleId") or ""
        based = ""
        numid = None
        ilvl = None
        bo = st.find(W + "basedOn")
        if bo is not None:
            based = bo.get(W + "val") or ""
        ppr = st.find(W + "pPr")
        if ppr is not None:
            npr = ppr.find(W + "numPr")
            if npr is not None:
                n = npr.find(W + "numId")
                if n is not None:
                    numid = n.get(W + "val")
                lv = npr.find(W + "ilvl")
                if lv is not None:
                    ilvl = lv.get(W + "val")
        out[sid] = (based, numid, ilvl)
    return out


def load_numbering(archive):
    """numId -> {ilvl: lvlText}, 그리고 numId -> abstractNumId."""
    lvl_text = {}
    num_to_abs = {}
    if "word/numbering.xml" not in archive.namelist():
        return lvl_text, num_to_abs
    root = ET.fromstring(archive.read("word/numbering.xml"))
    abs_lvl = {}
    for an in root.iter(W + "abstractNum"):
        aid = an.get(W + "abstractNumId") or ""
        seat = {}
        for lv in an.iter(W + "lvl"):
            ilvl = lv.get(W + "ilvl") or ""
            lt = lv.find(W + "lvlText")
            nf = lv.find(W + "numFmt")
            seat[ilvl] = ((lt.get(W + "val") if lt is not None else ""),
                          (nf.get(W + "val") if nf is not None else ""))
        abs_lvl[aid] = seat
    for num in root.iter(W + "num"):
        nid = num.get(W + "numId") or ""
        a = num.find(W + "abstractNumId")
        aid = a.get(W + "val") if a is not None else ""
        num_to_abs[nid] = aid
        lvl_text[nid] = abs_lvl.get(aid, {})
    return lvl_text, num_to_abs


def effective_numpr(para, styles):
    """문단의 유효 numPr — 직접 선언, 없으면 스타일 사슬."""
    ppr = para.find(W + "pPr") if para is not None else None
    if ppr is not None:
        npr = ppr.find(W + "numPr")
        if npr is not None:
            n = npr.find(W + "numId")
            lv = npr.find(W + "ilvl")
            nid = n.get(W + "val") if n is not None else None
            ilvl = lv.get(W + "val") if lv is not None else None
            if nid is not None:
                return ("문단", nid, ilvl or "0")
    sid = ""
    if ppr is not None:
        ps = ppr.find(W + "pStyle")
        if ps is not None:
            sid = ps.get(W + "val") or ""
    seen = set()
    cur = sid
    while cur and cur not in seen and cur in styles:
        seen.add(cur)
        based, nid, ilvl = styles[cur]
        if nid is not None:
            return ("스타일 %s" % cur, nid, ilvl or "0")
        cur = based
    return ("없다", None, None)


def style_of(para):
    ppr = para.find(W + "pPr") if para is not None else None
    if ppr is None:
        return ""
    ps = ppr.find(W + "pStyle")
    return ps.get(W + "val") if ps is not None else ""


def para_text(para):
    return "".join(t.text or "" for t in para.iter(W + "t"))


# ── 본체 ─────────────────────────────────────────────────────────────

def analyze(path):
    with zipfile.ZipFile(path) as archive:
        if "word/document.xml" not in archive.namelist():
            raise ValueError("word/document.xml 없다")
        root = ET.fromstring(archive.read("word/document.xml"))
        styles = load_styles(archive)
        lvl_text, num_to_abs = load_numbering(archive)
    body = root.find(W + "body")
    base = body if body is not None else root

    parent = {}
    for el in base.iter():
        for ch in el:
            parent[id(ch)] = el

    def ancestors(el):
        cur = parent.get(id(el))
        while cur is not None:
            yield cur
            cur = parent.get(id(cur))

    def nearest(el, name):
        for a in ancestors(el):
            if tagname(a) == name:
                return a
        return None

    # fldSimple 조상 안인가 (TOC / PAGEREF)
    def simple_flags(el):
        toc = pref = False
        for a in ancestors(el):
            if tagname(a) == "fldSimple":
                instr = a.get(W + "instr") or ""
                if is_toc_instr(instr):
                    toc = True
                if "PAGEREF" in instr.upper():
                    pref = True
        return toc, pref

    stack = []           # [{instr, state, toc, decl_index}]
    decls = []           # 선언마다
    items = {}           # id(para) -> item (결과 구역 안 문단)
    outside = []         # 구역 밖 _Toc 링크 항목
    marks = {}           # name -> [{span, para_text, para_el}]
    live = {}            # bookmark id -> seat
    order_counter = [0]
    para_order = {}

    def open_toc_frames():
        return [f for f in stack if f["toc"] and f["state"] == "result"]

    for el in base.iter():
        name = tagname(el)
        if name == "p":
            order_counter[0] += 1
            para_order[id(el)] = order_counter[0]
            continue
        if name == "fldChar":
            kind = el.get(W + "fldCharType") or ""
            if kind == "begin":
                stack.append({"instr": "", "state": "pre", "toc": False,
                              "decl": None})
            elif kind == "separate" and stack:
                stack[-1]["state"] = "result"
            elif kind == "end" and stack:
                stack.pop()
            continue
        if name == "instrText":
            if stack:
                stack[-1]["instr"] += el.text or ""
                if stack[-1]["toc"] is False and is_toc_instr(stack[-1]["instr"]):
                    stack[-1]["toc"] = True
                    seat = {"seq": len(decls) + 1, "frame": stack[-1],
                            "kind": "fldChar", "links": [], "toc_links": [],
                            "paras": set(), "runs": 0, "result_paras": [],
                            "had_result": False}
                    stack[-1]["decl"] = seat
                    decls.append(seat)
                elif stack[-1]["toc"]:
                    # 지시가 이어져 들어온다
                    pass
            continue
        if name == "fldSimple":
            instr = el.get(W + "instr") or ""
            if is_toc_instr(instr):
                decls.append({"seq": len(decls) + 1,
                              "frame": {"instr": instr, "state": "result",
                                        "toc": True},
                              "kind": "fldSimple", "links": [],
                              "toc_links": [], "paras": set(), "runs": 0,
                              "result_paras": [], "had_result": True})
            continue
        if name == "bookmarkStart":
            bname = el.get(W + "name") or ""
            s_toc, _ = simple_flags(el)
            in_result = bool(open_toc_frames()) or s_toc
            inside_link = nearest(el, "hyperlink") is not None
            if bname and not in_result and not inside_link:
                pel = nearest(el, "p")
                seat = {"span": [], "para_el": pel,
                        "para_text": para_text(pel) if pel is not None else "",
                        "style": style_of(pel) if pel is not None else ""}
                live[el.get(W + "id") or ""] = seat
                marks.setdefault(bname, []).append(seat)
            continue
        if name == "bookmarkEnd":
            live.pop(el.get(W + "id") or "", None)
            continue
        if name == "hyperlink":
            anc = el.get(W + "anchor") or ""
            s_toc, _ = simple_flags(el)
            frames = open_toc_frames()
            in_result = bool(frames) or s_toc
            if in_result and anc:
                pel = nearest(el, "p")
                if pel is not None:
                    it = items.setdefault(id(pel), new_item(pel, para_order))
                    it["link_anchors"].append(anc)
                for f in frames:
                    if f["decl"] is not None:
                        f["decl"]["links"].append(anc)
                        if anc.startswith("_Toc"):
                            f["decl"]["toc_links"].append(anc)
            elif not in_result and anc.startswith("_Toc"):
                outside.append({"anchor": anc, "el": el,
                                "para": nearest(el, "p")})
            continue
        if name in ("t", "tab"):
            text = (el.text or "") if name == "t" else ""
            if name == "t":
                for seat in live.values():
                    seat["span"].append(text)
            s_toc, s_pref = simple_flags(el)
            frames = open_toc_frames()
            in_result = bool(frames) or s_toc
            is_page = s_pref or any(
                f["state"] == "result" and "PAGEREF" in f["instr"].upper()
                for f in stack)
            pref_names = []
            for f in stack:
                words = (f["instr"] or "").split()
                for i, wd in enumerate(words):
                    if wd.upper() == "PAGEREF" and i + 1 < len(words):
                        pref_names.append(words[i + 1])
            if s_pref:
                for a in ancestors(el):
                    if tagname(a) == "fldSimple":
                        words = (a.get(W + "instr") or "").split()
                        for i, wd in enumerate(words):
                            if wd.upper() == "PAGEREF" and i + 1 < len(words):
                                pref_names.append(words[i + 1])
            link_el = nearest(el, "hyperlink")
            out_link = None
            if not in_result and link_el is not None:
                anc = link_el.get(W + "anchor") or ""
                if anc.startswith("_Toc"):
                    out_link = link_el
            if in_result:
                pel = nearest(el, "p")
                if pel is not None:
                    it = items.setdefault(id(pel), new_item(pel, para_order))
                    it["tokens"].append((name, text, is_page))
                    it["pageref_names"].extend(pref_names)
                    for f in frames:
                        if f["decl"] is not None:
                            f["decl"]["paras"].add(id(pel))
                            if link_el is None:
                                f["decl"]["runs"] += 1
                            f["decl"]["had_result"] = True
            elif out_link is not None:
                key = id(out_link)
                seat = None
                for cand in outside:
                    if id(cand["el"]) == key:
                        seat = cand
                        break
                if seat is not None:
                    seat.setdefault("tokens", []).append((name, text, is_page))
                    seat.setdefault("pageref_names", []).extend(pref_names)
            continue

    for seats in marks.values():
        for seat in seats:
            seat["span"] = "".join(seat["span"])

    rows = []
    for key, it in items.items():
        if not it["tokens"]:
            continue
        rows.append(finish(it, marks, styles, lvl_text, "결과 구역"))
    for seat in outside:
        if not seat.get("tokens"):
            continue
        it = {"para_order": para_order.get(id(seat["para"]), 0),
              "tokens": seat["tokens"], "link_anchors": [seat["anchor"]],
              "pageref_names": seat.get("pageref_names", []),
              "para_el": seat["para"]}
        rows.append(finish(it, marks, styles, lvl_text, "구역 밖 링크"))
    rows.sort(key=lambda r: (r["para_order"], r["kind"] != "결과 구역"))
    for i, r in enumerate(rows, 1):
        r["order"] = i

    decl_rows = []
    for d in decls:
        instr = (d["frame"]["instr"] or "").strip()
        if d["toc_links"]:
            cls = "옛 눈이 본다"
        elif d["links"]:
            cls = "㉡ 앵커가 _Toc 아니다"
        elif not d["had_result"]:
            cls = "결과 없음"
        elif not has_h_word(instr):
            cls = "㉠ \\h 없다"
        else:
            cls = "\\h 있는데 링크 0"
        decl_rows.append({"seq": d["seq"], "instr": instr,
                          "has_h": has_h_word(instr), "kind": d["kind"],
                          "links": len(d["links"]),
                          "toc_links": len(d["toc_links"]),
                          "paras": len(d["paras"]), "runs": d["runs"],
                          "had_result": d["had_result"], "class": cls})
    return rows, decl_rows, marks, len(decls)


def new_item(pel, para_order):
    return {"para_order": para_order.get(id(pel), 0), "tokens": [],
            "link_anchors": [], "pageref_names": [], "para_el": pel}


def split_rule_n(tokens):
    frags = [[]]
    page_idx = set()
    for kind, value, is_page in tokens:
        if kind == "tab":
            frags.append([])
            continue
        if is_page:
            page_idx.add(len(frags) - 1)
        frags[-1].append(value)
    parts = ["".join(f) for f in frags]
    pidx = max(page_idx) if page_idx else None
    body = [p for i, p in enumerate(parts) if i != pidx]
    page = parts[pidx].strip() if pidx is not None else ""
    while body and not body[-1].strip():
        body.pop()
    while body and not body[0].strip():
        body.pop(0)
    if len(body) >= 2:
        return body[0].strip(), "".join(body[1:]).strip(), page, len(body)
    if len(body) == 1:
        return "", body[0].strip(), page, 1
    return "", "", page, 0


def finish(it, marks, styles, lvl_text, kind):
    number, title, page, parts = split_rule_n(it["tokens"])
    names = sorted(set(it["link_anchors"]) | set(it["pageref_names"]))
    anchor = names[0] if len(names) == 1 else ""
    got = marks.get(anchor) if anchor else None
    span = got[0]["span"] if got else None
    zero = bool(got) and not (span or "").strip()
    target = (got[0]["para_text"] if zero else span) if got else None
    if target is None:
        check = "확인 불가"
    elif nfc_tight(title) == nfc_tight(target):
        check = "가름 확인"
    elif nfc_tight(number + title) == nfc_tight(target):
        check = "번호가 본문 글자다"
    else:
        check = "어긋남"
    body_para = got[0]["para_el"] if got else None
    src, nid, ilvl = effective_numpr(body_para, styles) if body_para is not None \
        else ("본문 없음", None, None)
    lt = ""
    if nid is not None:
        lt = (lvl_text.get(nid, {}).get(ilvl or "0", ("", ""))or ("", ""))[0]
    body_full = got[0]["para_text"] if got else ""
    return {"para_order": it["para_order"], "kind": kind, "anchor": anchor,
            "anchors": names, "number": number, "title": title, "page": page,
            "parts": parts, "check": check, "span": span,
            "body_para_text": body_full, "zero_span": zero,
            "numpr_src": src, "numId": nid, "ilvl": ilvl, "lvlText": lt,
            "number_in_body": bool(number) and
            nfc_tight(number) in nfc_tight(body_full),
            "raw": "".join(v for k, v, _ in it["tokens"] if k == "t")}


def main(argv):
    mode = argv[1]
    if mode == "--paths":
        with open(argv[2], encoding="utf-8") as fh:
            paths = [l.rstrip("\n") for l in fh if l.strip()]
    else:
        paths = [argv[2]]
    agg = []
    broken = []
    for p in paths:
        try:
            rows, decl_rows, marks, nd = analyze(p)
        except Exception as exc:                        # noqa: BLE001
            broken.append((p, "%s: %s" % (type(exc).__name__, exc)))
            continue
        agg.append({"docx": p, "rows": rows, "decls": decl_rows,
                    "marks": len(marks)})
    out = {"docs": agg, "broken": broken}
    sys.stdout.write(json.dumps(out, ensure_ascii=False, sort_keys=True,
                                indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
