# -*- coding: utf-8 -*-
"""마디 수 검사 — Word 규칙으로 따로 정한 수준의 lvlText 자리표시 수 대 우리 번호 라벨 (측정 전용).

수준은 원문 numbering.xml · styles.xml 을 따로 읽어 Word 규칙으로 정한다:
  직접 numPr(numId · ilvl) → 스타일 사슬의 numPr → ilvl 이 없으면 0(w:lvl/w:pStyle 묶임은 쓰지 않는다 —
  Word 16.107 이 시험 문서 N03c · N03d 에 `2.` `3.` 을 찍는다). numStyleLink 는 그 스타일의 numId 로 푼다.
우리 라벨은 제품(사본)의 numbers.label. 라벨을 그 lvlText 꼴(%k → 비지 않은 글자)에 맞춰 본다.
"""
import re, sys, os, zipfile, unicodedata, collections
import xml.etree.ElementTree as ET
SRC = sys.argv[1]; LIST = sys.argv[2]
sys.path.insert(0, SRC)
from word2md import parse
from word2md.dla import numbers as _numbers, walk as _walk
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
def v(n, name="val"):
    return None if n is None else n.get(W + name)

def defs(z):
    names = z.namelist()
    num = ET.fromstring(z.read("word/numbering.xml")) if "word/numbering.xml" in names else None
    sty = ET.fromstring(z.read("word/styles.xml")) if "word/styles.xml" in names else None
    styles = {}
    if sty is not None:
        for s in sty.findall(W + "style"):
            ppr = s.find(W + "pPr"); np_ = None if ppr is None else ppr.find(W + "numPr")
            styles[s.get(W + "styleId")] = (v(s.find(W + "basedOn")),
                None if np_ is None else (v(np_.find(W + "numId")), v(np_.find(W + "ilvl"))))
    absd, nums, links = {}, {}, {}
    if num is not None:
        for a in num.findall(W + "abstractNum"):
            lv = {}
            for l in a.findall(W + "lvl"):
                lv[int(l.get(W + "ilvl"))] = (v(l.find(W + "numFmt")), v(l.find(W + "lvlText")), v(l.find(W + "pStyle")))
            absd[a.get(W + "abstractNumId")] = lv
            link = a.find(W + "numStyleLink")
            if link is not None:
                links[a.get(W + "abstractNumId")] = v(link)
        for n in num.findall(W + "num"):
            aid = v(n.find(W + "abstractNumId"))
            over = {}
            for o in n.findall(W + "lvlOverride"):
                l = o.find(W + "lvl")
                if l is not None:
                    over[int(o.get(W + "ilvl"))] = (v(l.find(W + "numFmt")), v(l.find(W + "lvlText")), v(l.find(W + "pStyle")))
            nums[n.get(W + "numId")] = (aid, over)
    return styles, absd, nums, links

def levels_of(num_id, styles, absd, nums, links, depth=0):
    if num_id not in nums or depth > 4:
        return None
    aid, over = nums[num_id]
    if aid in links:                      # numStyleLink → 그 스타일의 numId
        st = styles.get(links[aid])
        if st and st[1] and st[1][0] and st[1][0] != num_id:
            got = levels_of(st[1][0], styles, absd, nums, links, depth + 1)
            if got:
                merged = dict(got); merged.update(over); return merged
    merged = dict(absd.get(aid, {})); merged.update(over); return merged

def chain(sid, styles):
    out = []; seen = 0
    while sid and sid in styles and seen < 12:
        out.append(sid); sid = styles[sid][0]; seen += 1
    return out

TEMPLATE = re.compile(r"%([1-9])")
def fits(label, text, levels):
    pat = ""; pos = 0
    for m in TEMPLATE.finditer(text):
        pat += re.escape(text[pos:m.start()])
        fmt = (levels.get(int(m.group(1)) - 1) or ("decimal",))[0]
        pat += "(.*?)" if fmt in ("none",) else "(.+?)"
        pos = m.end()
    pat += re.escape(text[pos:])
    return re.fullmatch(pat, label) is not None

paths = [l.rstrip("\n") for l in open(LIST, encoding="utf-8") if l.strip()]
stat = collections.Counter(); bad = []
for path in paths:
    try:
        z = zipfile.ZipFile(path)
        styles, absd, nums, links = defs(z)
        doc = parse.parse(path)
    except Exception as exc:
        stat["읽기 실패"] += 1; continue
    sites = _walk.paragraphs(doc) + _walk.parts(doc)
    bysite = {s.path: s for s in sites}
    for one in _numbers.label(doc, sites):
        if not one.text or one.fmt in ("bullet", "none"):
            continue
        site = bysite.get(one.path)
        stat["라벨"] += 1
        # 따로 정한 수준 — IR₀ 의 직접 numPr 과 스타일 id(전사)를 읽고 규칙은 여기서
        num = site.para.numbering if site is not None else None
        direct_id = getattr(num, "num_id", None) or None if num is not None else None
        direct_il = getattr(num, "level", None) if num is not None else None
        sid = getattr(site.para.style, "ident", None) if site is not None else None
        ch = chain(sid, styles)
        st_id = st_il = None
        for s in ch:
            if styles[s][1]:
                if st_id is None and styles[s][1][0]: st_id = styles[s][1][0]
                if st_il is None and styles[s][1][1] is not None: st_il = styles[s][1][1]
        nid = direct_id if direct_id else st_id
        if nid is None or nid == "0":
            stat["수준 못 정함"] += 1; continue
        levels = levels_of(nid, styles, absd, nums, links) or {}
        il = direct_il if direct_il is not None else st_il
        how = "직접" if direct_il is not None else ("스타일 ilvl" if st_il is not None else "")
        if il is None:
            # Word 는 스타일 numPr 에 ilvl 이 없으면 수준 0 이다 — w:lvl/w:pStyle 묶임으로 고르지 않는다
            # (Word 16.107 · 자동번호 시험 문서 N03c · N03d 가 `2.` `3.`)
            il = 0; how = "기본 0"
        il = int(il)
        lv = levels.get(il)
        if lv is None or lv[1] is None:
            stat["정의 없음"] += 1; continue
        n_ph = len(TEMPLATE.findall(lv[1]))
        ok = fits(one.text, lv[1], levels)
        stat["맞음" if ok else "어긋남"] += 1
        if not ok:
            digits = len(re.findall(r"\d+", one.text))
            bad.append((unicodedata.normalize("NFC", path), one.path, one.text, lv[1], n_ph, digits, how, il, one.ilvl, one.num_id, nid))
print(dict(stat))
print("어긋남", len(bad), "· 문서", len({b[0] for b in bad}))
by = collections.Counter((b[6], b[4] > b[5], b[7] != b[8]) for b in bad)
for k, n in by.most_common(): print("  갈래(수준 근거 · 자리표시>마디 · 우리 ilvl 다름)", k, n)
for b in bad[:40]:
    print("  %s %s 우리=%r lvlText=%r 자리표시 %d 숫자마디 %d 근거 %s 따로ilvl %d 우리ilvl %d numId 우리 %s 따로 %s" % (os.path.basename(b[0])[:22], b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8], b[9], b[10]))
