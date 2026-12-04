# -*- coding: utf-8 -*-
"""재설계안 셋을 잰다 — **R2′ 위상 서명 · 꼬리′ · 머리 판정 하한** (B).

1단계 측정에서 기각된 셋(R2 기하 서명 · 꼬리 서명 차이 · 빈 모서리)의
대안이다. 기준은 `TABLE_STAGE1_CRITERION.md` §재설계 다.

    python3 05_external/tools/table_stage2_probe.py <출력.json> <경로...>

조각 나누기와 `heady` 는 `table_stage1_worker.py` 의 것을 **그대로** 쓴다 —
두 벌로 두면 한쪽만 고쳐져 판정이 갈린다.
"""

from __future__ import annotations

import collections
import json
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import grid, ir0, parse                       # noqa: E402
from word2md.dla import pipeline, stats, walk              # noqa: E402
import table_stage1_worker as W                            # noqa: E402

NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _attr(node, name):
    for key, value in node.attrs:
        if key == name:
            return value
    return ""


def pieces(table):
    """전폭 행으로 자른 조각. 각 조각은 행 색인 열이다."""
    rows, width, _, _ = W.coords(table)
    full = {i for i, r in enumerate(rows)
            if len(r["cells"]) == 1 and r["cells"][0][0] == 0
            and r["cells"][0][1] == width and width > 0}
    out, run = [], []
    for index in range(len(rows)):
        if index in full:
            if run:
                out.append(run)
            run = []
        else:
            run.append(index)
    if run:
        out.append(run)
    return rows, width, out


def probe(table):
    rows, width, groups = pieces(table)
    marks_all = grid.columns(table)
    got = {"pieces": [], "tailp": [], "heady_now": 0}
    for cols in groups:
        live = [i for i in cols if not rows[i]["empty"]]
        if not live:
            got["pieces"].append({"live": 0, "geo": False, "topo": False,
                                  "tau": []})
            continue
        # 기하 서명 (R2) — 논리 열 색인 기준
        marks = sorted({b for i in live for (s, e, _) in rows[i]["cells"]
                        for b in (s, e)})
        index = {b: n for n, b in enumerate(marks)}
        ncol = len(marks) - 1
        geo = [tuple((index[s], index[e]) for (s, e, _) in rows[i]["cells"])
               for i in live]
        # 위상 서명 (R2′) — 행의 셀 수
        tau = [len(rows[i]["cells"]) for i in live]
        entry = {
            "live": len(live), "cols": ncol,
            "geo": any(v >= 2 for v in collections.Counter(geo).values()),
            "topo": any(v >= 2 for v in collections.Counter(tau).values()),
            "tau": tau,
        }
        # 꼬리′ — 본문 마지막 행 뒤의 행만 본다
        best = collections.Counter(tau).most_common(1)[0][0] if tau else None
        last = max((n for n, t in enumerate(tau) if t == best), default=-1)
        for n in range(last + 1, len(live)):
            cells = rows[live[n]]["cells"]
            if len(cells) != 2:
                continue
            (s0, e0, c0), (s1, e1, c1) = cells
            if index[e0] - index[s0] != 1:
                continue
            if index[e1] - index[s1] < 2 or index[e1] != ncol:
                continue
            got["tailp"].append({"row": live[n], "ncol": ncol,
                                 "text": W.cell_text(c0).strip()[:60],
                                 "value": W.cell_text(c1).strip()[:40]})
        got["pieces"].append(entry)
    got["heady_now"] = sum(1 for row in table.rows if W.heady(row))
    got["marks_all"] = len(marks_all)

    # A-2 머리 물려받기 — 머리가 없는 조각이 **앞 조각의 본문 τ** 와 같으면
    # 앞 조각의 머리를 복사한다. 그 발화 수를 센다 (구현하지 않는다).
    def body_tau(entry):
        if not entry["tau"]:
            return None
        return collections.Counter(entry["tau"]).most_common(1)[0][0]

    heads = []
    for cols, entry in zip(groups, got["pieces"]):
        live = [i for i in cols if not rows[i]["empty"]]
        lead = 0
        for i in live:
            if W.heady(rows[i]["row"]):
                lead += 1
            else:
                break
        heads.append(lead)
    got["heads"] = heads
    got["inherit"] = []
    for n in range(1, len(got["pieces"])):
        if heads[n] or not got["pieces"][n]["live"]:
            continue
        same = (body_tau(got["pieces"][n]) is not None
                and body_tau(got["pieces"][n]) == body_tau(got["pieces"][n - 1]))
        got["inherit"].append({"piece": n, "ok": bool(same and heads[n - 1]),
                               "tau": body_tau(got["pieces"][n]),
                               "prev": body_tau(got["pieces"][n - 1]),
                               "prev_head": heads[n - 1]})

    # A-2 전폭 행이 **D3 로 넘어가면** 제목이 되는가 — 지금 라벨을 읽는다
    got["full_rows"] = [i for i in range(len(rows))
                        if len(rows[i]["cells"]) == 1
                        and rows[i]["cells"][0][0] == 0
                        and rows[i]["cells"][0][1] == width and width > 0
                        and not rows[i]["empty"]]
    return got


def style_headers(src):
    """`w:tblStylePr type="firstRow"` 가 **실제 서식**을 만드는 스타일."""
    out = {"styles": [], "used": 0}
    try:
        with zipfile.ZipFile(src) as zf:
            if "word/styles.xml" not in zf.namelist():
                return out
            root = ET.fromstring(zf.read("word/styles.xml"))
    except (zipfile.BadZipFile, ET.ParseError, KeyError):
        return out
    for style in root.findall(NS + "style"):
        ident = style.get(NS + "styleId", "")
        for block in style.findall(NS + "tblStylePr"):
            if block.get(NS + "type") != "firstRow":
                continue
            bold = block.find(NS + "rPr/" + NS + "b") is not None
            shd = (block.find(NS + "tcPr/" + NS + "shd") is not None
                   or block.find(NS + "rPr/" + NS + "shd") is not None)
            if bold or shd:
                out["styles"].append({"id": ident, "bold": bold, "shd": shd})
    return out


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: table_stage2_probe.py <출력.json> <경로...>")
        return 2
    dest, paths = argv[0], sorted(argv[1:])
    rows = []
    for index, src in enumerate(paths, 1):
        got = {"src": os.path.basename(src)}
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
            by = {s.path: s.table for s in walk.tables(doc)}
            got["style"] = style_headers(src)
            ids = {s["id"] for s in got["style"]["styles"]}
            bytag = {}
            for node in labels.refined:
                bytag[node.path] = (node.tag, node.detail)
            got["tables"] = []
            for label in labels.tables:
                if label.kind != "data":
                    continue
                table = by.get(label.path)
                if table is None:
                    continue
                one = probe(table)
                one["path"] = label.path
                one["style_head"] = table.style.ident in ids
                one["header_row"] = bool(stats.header_row(table))
                one["full_tags"] = []
                for r in one.pop("full_rows", []):
                    for c in range(len(table.rows[r].cells)):
                        for b in range(len(table.rows[r].cells[c].blocks)):
                            key = "%s.r%dc%d[%d]" % (label.path, r, c, b)
                            if key in bytag:
                                one["full_tags"].append(bytag[key])
                got["tables"].append(one)
        except BaseException as exc:                      # noqa: BLE001
            got["error"] = "%s: %s" % (type(exc).__name__, exc)
        rows.append(got)
        if index % 50 == 0:
            print("  … %d/%d" % (index, len(paths)))
    with open(dest, "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)

    ok = [r for r in rows if "error" not in r]
    tables = [(r["src"], t) for r in ok for t in r["tables"]]
    ps = [(s, t, p) for s, t in tables for p in t["pieces"]]
    live2 = [x for x in ps if x[2]["live"] >= 2]
    print()
    print("문서 %d (실패 %d) · `data` 표 %d · 조각 %d"
          % (len(ok), len(rows) - len(ok), len(tables), len(ps)))
    print()
    print("## R2′ 위상 서명 (τ = 행의 셀 수)")
    print("   살아 있는 행 ≥ 2 인 조각 %d개" % len(live2))
    print("   기하 서명으로 열 의미 없음 (R2 발화)   %d조각"
          % sum(1 for x in live2 if not x[2]["geo"]))
    print("   위상 서명으로 열 의미 없음 (R2′ 발화)  **%d조각**"
          % sum(1 for x in live2 if not x[2]["topo"]))
    print("   R2 는 발화하는데 R2′ 는 안 하는 조각   **%d조각** (표로 남는다)"
          % sum(1 for x in live2 if not x[2]["geo"] and x[2]["topo"]))
    print("   R2′ 가 발화하는데 R2 는 안 하는 조각   %d조각 (있으면 부분집합이 깨진다)"
          % sum(1 for x in live2 if x[2]["geo"] and not x[2]["topo"]))
    print("   R2′ 발화 전수 (살아 있는 행 ≥ 2)")
    for s, t, p in sorted(live2, key=lambda x: -x[2]["live"]):
        if not p["topo"]:
            print("      %-34s %-11s %dr/%dc  τ=%s"
                  % (s[:34], t["path"], p["live"], p["cols"], p["tau"][:8]))
    print()
    print("## 꼬리′ (셀 둘 · 첫 칸 ℓ=1 · 둘째 칸이 남은 열 전부 ≥2)")
    tails = [(s, t, x) for s, t in tables for x in t["tailp"]]
    print("   발화 행 **%d행** · %d표 · %d문서"
          % (len(tails), len({(s, t["path"]) for s, t, _ in tails}),
             len({s for s, _, _ in tails})))
    for s, t, x in sorted(tails, key=lambda v: (v[0], v[1]["path"], v[2]["row"])):
        print("      %-30s %-11s r%-3d %d열  %-34s | %s"
              % (s[:30], t["path"], x["row"], x["ncol"], x["text"][:34],
                 x["value"][:28]))
    print()
    print("## A-2 머리 물려받기 (구현하지 않았다 — 발화 수만 센다)")
    inh = [(s, t, x) for s, t in tables for x in t["inherit"]]
    print("   머리가 없는 뒤쪽 조각 **%d개**" % len(inh))
    print("   그중 앞 조각의 본문 τ 와 같고 앞 조각에 머리가 있다 → **물려받는다 %d개**"
          % sum(1 for _, _, x in inh if x["ok"]))
    print("   물려받지 못한다 **%d개**" % sum(1 for _, _, x in inh if not x["ok"]))
    for s, t, x in [v for v in inh if not v[2]["ok"]][:8]:
        print("      %-32s %-11s 조각%d  τ %s vs 앞 %s · 앞 머리 %d행"
              % (s[:32], t["path"], x["piece"], x["tau"], x["prev"],
                 x["prev_head"]))
    print()
    print("## A-2 전폭 행을 D3 로 넘기면 (지금 라벨을 읽는다)")
    tags = [v for s, t in tables for v in t["full_tags"]]
    print("   전폭 행의 문단 **%d개**" % len(tags))
    for (tag, level), n in sorted(collections.Counter(tags).items(),
                                  key=lambda kv: (-kv[1], str(kv[0]))):
        print("      %-10s detail %-10s ×%d" % (tag, level or "-", n))
    print()
    print("## 머리 판정 하한 — `tblStylePr type=\"firstRow\"`")
    withstyle = [r for r in ok if r["style"]["styles"]]
    print("   실제 서식(굵게·음영)을 만드는 firstRow 스타일을 **가진 문서** %d개"
          % len(withstyle))
    hit = [(s, t) for s, t in tables if t["style_head"]]
    print("   그 스타일을 **쓰는** `data` 표 **%d개**" % len(hit))
    print("   그중 현행 `header_row` 가 거짓인 표 **%d개** ← 늘어날 수 있는 상한"
          % sum(1 for _, t in hit if not t["header_row"]))
    seen = collections.Counter(
        (x["id"], x["bold"], x["shd"]) for r in withstyle
        for x in r["style"]["styles"])
    for (ident, bold, shd), n in sorted(seen.items(),
                                        key=lambda kv: (-kv[1], kv[0]))[:10]:
        print("      ×%-3d %-28s 굵게 %s · 음영 %s" % (n, ident[:28], bold, shd))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
