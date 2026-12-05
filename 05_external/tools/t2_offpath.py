# -*- coding: utf-8 -*-
"""③ 좁힌 측정 — **본문 `w:tbl` 이 아닌 "표처럼 보이는 내용"** 이 출력에 닿는가.

본문 `w:tbl` 경로는 손실 0 으로 확인됐다 (`T1_lost.txt`). 남은 길 넷을
전수로 센다.

    (가) OLE 개체          `w:object` · `o:OLEObject` — ProgID 분포
    (나) VML 글상자 안      `w:pict//v:textbox` 안의 `w:tbl` 과 문단
    (다) 파트 안            머리말·꼬리말·각주의 `w:tbl` (정책상 미출력 · 기록만)
    (라) 포장 원소 안       `w:ins`·`w:moveTo`·`w:customXml`·`w:smartTag`·
                          `mc:Fallback` 안의 `w:tbl`

## 세 단계로 본다

    ① XML 에 있는가     `zipfile` 로 직접 읽는다
    ② IR₀ 에 왔는가     원문 글자가 IR₀ 문단 글자에 있는가
    ③ Emit 이 봤는가    `_cell_text`·`_paragraph` 를 감싸 경로를 적는다

②를 **IR₀ 에서** 보는 이유는 거기에 표기가 섞이지 않기 때문이다. 출력과
견주면 `<br>`·링크·각주 표식이 끼어들어 거짓 양성이 난다 — ③ 측정에서
네 번 겪었다.

    python3 05_external/tools/t2_offpath.py <문서...>

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

0번(손실)은 센다. 1번과 **2번 이상(중복)은 세지 않는다** — 같은 자리에서
글자가 두 번 나가도 이 도구의 어느 칸에도 나타나지 않는다. 이 도구의 수로
말할 수 있는 것은 손실뿐이다.
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import emit, materialize, parse                # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

import h1_decl as H1                                        # noqa: E402
import t1_lost as T1                                        # noqa: E402

W = parse.W
V = "{urn:schemas-microsoft-com:vml}"
O = "{urn:schemas-microsoft-com:office:office}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
_SPACE = re.compile(r"\s+")

WRAPPERS = (W + "ins", W + "moveTo", W + "customXml", W + "smartTag",
            MC + "Fallback")


def text_of(node):
    """그 가지 아래의 `w:t` 글자를 모은다."""
    return "".join(one.text or "" for one in node.iter(W + "t"))


def norm(text):
    return _SPACE.sub(" ", (text or "").replace(" ", " ")).strip()


def paras_of(node):
    """그 가지 아래 `w:p` 의 글자. 빈 것은 뺀다."""
    out = []
    for one in node.iter(W + "p"):
        got = norm(text_of(one))
        if got:
            out.append(got)
    return out


def measure(path):
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               _walk.tables(doc), pages=labels.pages1)
    looked, _ = T1.visited(doc, labels, result)
    # IR₀ 의 문단 글자 — 표기가 섞이지 않는다
    ir0_text = {}
    for site in _walk.paragraphs(doc) + _walk.parts(doc):
        got = norm(site.text)
        if got:
            ir0_text.setdefault(got, site.path)

    out = collections.Counter()
    progid = collections.Counter()
    detail = collections.defaultdict(list)

    try:
        with zipfile.ZipFile(path) as box:
            names = [n for n in box.namelist()
                     if n.startswith("word/") and n.endswith(".xml")]
            parts = {n: ET.fromstring(box.read(n)) for n in names
                     if n in {"word/document.xml"}
                     or os.path.basename(n).startswith(
                         ("header", "footer", "footnotes", "endnotes"))}
    except Exception:                                       # noqa: BLE001
        return None

    def account(tag, texts):
        for one in texts:
            out[tag + "·문단"] += 1
            out[tag + "·글자"] += len(one)
            where = ir0_text.get(one)
            if where is None:
                out[tag + "·IR₀ 없음"] += 1
                out[tag + "·IR₀ 없음 글자"] += len(one)
                if len(detail[tag]) < 4:
                    detail[tag].append(("IR₀ 없음", one[:46]))
            elif where not in looked:
                out[tag + "·Emit 안 봄"] += 1
                out[tag + "·Emit 안 봄 글자"] += len(one)
                if len(detail[tag]) < 4:
                    detail[tag].append(("Emit 안 봄", one[:46]))

    for name, root in parts.items():
        body = name == "word/document.xml"
        # **(가)·(나)·(라)는 본문만 본다.** 머리말·꼬리말·각주 안의 것은
        # 정책상 출력하지 않으므로 (다) 로 보낸다 — 섞으면 정책이 손실로
        # 잡힌다. 실측으로 겪었다: `legal_019` 의 글상자 212문단이
        # 전부 머리말·꼬리말 안이었다
        if body:
            # (가) OLE
            for node in root.iter(W + "object"):
                out["가·object"] += 1
                for ole in node.iter(O + "OLEObject"):
                    progid[ole.get("ProgID") or "(없음)"] += 1
                account("가", paras_of(node))
            # (나) VML 글상자. **`mc:Fallback` 안은 뺀다** (D-53) —
            # 같은 도형을 `Choice`(DrawingML) 와 두 벌로 적은 것이고
            # 제품은 `Choice` 만 읽는다. `roundtrip` 과 같은 규칙이다.
            # 실측으로 겪었다: 빼지 않으면 `963cce32…` 의 26자가
            # 손실로 잡히는데 그 글자는 IR₀ 의 `body[8]` 에 있다
            shadow = set()
            for one in root.iter(MC + "Fallback"):
                for inner in one.iter():
                    shadow.add(id(inner))
            for node in root.iter(W + "pict"):
                if id(node) in shadow:
                    out["나·Fallback 중복"] += 1
                    continue
                for boxed in node.iter(V + "textbox"):
                    out["나·textbox"] += 1
                    out["나·표"] += len(list(boxed.iter(W + "tbl")))
                    account("나", paras_of(boxed))
        # (다) 파트 안 — 표와 글상자 둘 다
        if not body:
            for node in root.iter(W + "tbl"):
                out["다·표"] += 1
                out["다·글자"] += len(norm(text_of(node)))
            for node in root.iter(W + "pict"):
                for boxed in node.iter(V + "textbox"):
                    out["다·글상자"] += 1
                    out["다·글상자 글자"] += sum(
                        len(one) for one in paras_of(boxed))
            for node in root.iter(W + "object"):
                out["다·OLE"] += 1
        # (라) 포장 원소 안의 표
        if body:
            for tag in WRAPPERS:
                for node in root.iter(tag):
                    found = list(node.iter(W + "tbl"))
                    if not found:
                        continue
                    out["라·표"] += len(found)
                    for one in found:
                        account("라", paras_of(one))
    return dict(path=path, group=H1.group_of(path), out=out,
                progid=progid, detail=detail)


NAMES = (("가", "OLE 개체 (`w:object`)"),
         ("나", "VML 글상자 안 (`w:pict//v:textbox`)"),
         ("다", "파트 안의 표 (머리말·꼬리말·각주)"),
         ("라", "포장 원소 안 (`w:ins`·`w:moveTo`·`customXml`·"
                "`smartTag`·`mc:Fallback`)"))


def report(rows, broke, args):
    total = collections.Counter()
    progid = collections.Counter()
    docs = collections.defaultdict(set)
    for got in rows:
        total.update(got["out"])
        progid.update(got["progid"])
        for key, value in got["out"].items():
            if value:
                docs[key].add(got["path"])

    print("# ③ 좁힌 측정 — 본문 `w:tbl` 이 아닌 표")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(rows), len(broke)))
    print()
    print("세 단계로 본다 — ① XML 에 있는가 ② IR₀ 에 왔는가 "
          "③ Emit 이 봤는가.")
    print("②는 **IR₀ 에서** 본다. 출력과 견주면 `<br>`·링크·각주 표식이")
    print("끼어들어 거짓 양성이 난다 (③ 측정에서 네 번 겪었다).")
    print()

    for tag, title in NAMES:
        print("## (%s) %s" % (tag, title))
        print()
        if tag == "다":
            print("   표 **%d개** · 글자 **%d** · 문서 %d개"
                  % (total["다·표"], total["다·글자"],
                     len(docs.get("다·표", ()))))
            print("   VML 글상자 **%d개** · 글자 **%d** · OLE **%d개**"
                  % (total["다·글상자"], total["다·글상자 글자"],
                     total["다·OLE"]))
            print("   **정책상 출력하지 않는다** (머리말·꼬리말 제거 · "
                  "미주는 F-5). 기록만 한다.")
            print()
            continue
        if tag == "가":
            print("   `w:object` **%d개** · 문서 %d개"
                  % (total["가·object"], len(docs.get("가·object", ()))))
            if progid:
                print("   ProgID 분포")
                for key, count in progid.most_common(10):
                    print("      %-34s %d" % (key, count))
            print()
        if tag == "나":
            print("   `v:textbox` **%d개** · 그 안의 표 **%d개** · 문서 %d개"
                  % (total["나·textbox"], total["나·표"],
                     len(docs.get("나·textbox", ()))))
            print("   `mc:Fallback` 중복이라 뺀 `w:pict` **%d개** (D-53)"
                  % total["나·Fallback 중복"])
            print()
        if tag == "라":
            print("   포장 안의 표 **%d개** · 문서 %d개"
                  % (total["라·표"], len(docs.get("라·표", ()))))
            print()
        print("   %-18s %10s %10s" % ("", "문단", "글자"))
        print("   %-18s %10d %10d"
              % ("XML 에 있다", total[tag + "·문단"], total[tag + "·글자"]))
        print("   %-18s %10d %10d"
              % ("**IR₀ 에 없다**", total[tag + "·IR₀ 없음"],
                 total[tag + "·IR₀ 없음 글자"]))
        print("   %-18s %10d %10d"
              % ("**Emit 이 안 봤다**", total[tag + "·Emit 안 봄"],
                 total[tag + "·Emit 안 봄 글자"]))
        shown = 0
        for got in rows:
            for why, text in got["detail"].get(tag, ()):
                if shown >= args.examples:
                    break
                print("      %-12s %-24s %r"
                      % (why, os.path.basename(got["path"])[:24], text))
                shown += 1
        print()

    print("## 한눈에")
    print()
    gone = sum(total[t + "·IR₀ 없음 글자"] + total[t + "·Emit 안 봄 글자"]
               for t in ("가", "나", "라"))
    print("(가)·(나)·(라) 에서 **출력에 닿지 않는 표 글자 %d자**" % gone)
    print()
    for path, why in broke:
        print("실패 %s — %s" % (path, why))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="t2_offpath")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--examples", type=int, default=6)
    args = ap.parse_args(argv)
    rows, broke = [], []
    for path in args.paths:
        try:
            got = measure(path)
        except Exception as exc:                            # noqa: BLE001
            broke.append((path, "%s: %s" % (type(exc).__name__, exc)))
            continue
        if got is not None:
            rows.append(got)
    report(rows, broke, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
