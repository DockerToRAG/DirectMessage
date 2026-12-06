# -*- coding: utf-8 -*-
"""감독 독립 측정 — 스타일 **자신의** outlineLvl 이 9 인데 basedOn 조상이 0..8 을
선언하는 자리. 그 자리에서 선언(제품)과 pandoc 의 읽기가 갈린다.
출력 횟수를 세지 않는다 — 선언의 갈림만 센다. 제품을 import 하지 않는다."""
import io, sys, zipfile
import xml.etree.ElementTree as ET
W="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
paths=[l.strip() for l in io.open(sys.argv[1],encoding="utf-8") if l.strip()]
tot_docs=0; hit_docs=0; tot_para=0; styles_hit=set(); per=[]
for p in paths:
    try:
        z=zipfile.ZipFile(p); st=ET.fromstring(z.read("word/styles.xml"))
        doc=ET.fromstring(z.read("word/document.xml"))
    except Exception:
        continue
    tot_docs+=1
    own={}; based={}
    for s in st.iter(W+"style"):
        sid=s.get(W+"styleId"); o=s.find(W+"pPr/"+W+"outlineLvl")
        own[sid]=int(o.get(W+"val")) if o is not None else None
        b=s.find(W+"basedOn"); based[sid]=b.get(W+"val") if b is not None else None
    def conflict(sid):
        if own.get(sid)!=9: return None
        cur=based.get(sid); seen={sid}
        while cur and cur not in seen:
            seen.add(cur)
            if own.get(cur) is not None and own[cur]!=9: return own[cur]
            cur=based.get(cur)
        return None
    n=0
    for para in doc.iter(W+"p"):
        ppr=para.find(W+"pPr"); ps=ppr.find(W+"pStyle") if ppr is not None else None
        sid=ps.get(W+"val") if ps is not None else None
        if sid is None: continue
        d=ppr.find(W+"outlineLvl")
        if d is not None: continue          # 문단이 직접 덮으면 사슬 다툼이 아니다
        anc=conflict(sid)
        if anc is None: continue
        n+=1; styles_hit.add(sid)
    if n:
        hit_docs+=1; tot_para+=n; per.append((n,p))
print("견준 문서 =",tot_docs)
print("갈리는 문단이 있는 문서 =",hit_docs)
print("갈리는 문단 합 =",tot_para)
print("걸린 스타일 =",sorted(styles_hit))
for n,p in sorted(per,reverse=True)[:10]:
    print("   %4d  %s" % (n,p.split("/")[-1][:56]))
