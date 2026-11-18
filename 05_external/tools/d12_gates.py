# -*- coding: utf-8 -*-
"""D-12 반증 관문 후보를 **미리 적은 기준**으로 시험한다.

채택 기준과 관문 목록은 `05_external/D12_CRITERION.md` 에 **측정 전에**
적었다. 여기서는 그 기준을 그대로 적용하기만 한다 — 관문을 더하거나
기준을 고치지 않는다.

제품 코드를 고치지 않는다. 관문은 `is_candidate` 의 **뒤에** 붙는
가정으로 바깥에서 평가한다.
"""

from __future__ import annotations

import collections
import json
import os
import statistics
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# `D12_CRITERION.md` §1 의 라벨. 글자 앞부분으로 맞춘다
TITLE = (
    "Fort Braden PTO Meeting Minutes", "제1회 계약심의위원회 회의록",
    "Приложение", "Приложение № 1", "Приложение №5",
    "Приложение к Приказу", "Приложение к письму", "Chapter Twenty",
    "Муниципальное общеобразовательное учреждение",
    "Over Hall Computing Knowledge and Skills Progression Overview",
    "‘할 수 있다 믿는다 괜찮다’ 를 읽고", "Евгений Замятин. МЫ (1921/1922)",
    "EDUCATION CODE", "Western Australia",
    "АДМИНИСТРАЦИЯ  СЕЛЬСКОГО  ПОСЕЛЕНИЯ  МУСОРКА", "별표3",
    "별첨 > 소아응급실 이용 안내문", "Партнерские ссылки:",
)
NOT_TITLE = (
    "서기 : 공과대학 운영차장 양도균", "Dear GPFM members,",
    "귀 교의 무궁한 발전을 기원합니다.", "2015/4/30",
    "Количество жилых помещений в общежитии – 80 комнат.",
    "(не более 2500 символов)", "Утвержден Приказом председателя",
    "COPA-DATA의 zenon®", "COPA-DATA는 산업 및 에너지",
    "You may view a consultation", "Перед установкой обновления",
)
CAPTION = ("S3 Table. General gait training program",
           "Fig. S2 Effect of treatment success")

ENDS = ".。!?…"

WORKER = '''
import json, os, sys
sys.path.insert(0, os.path.join(__ROOT__, "03_src"))
from word2md import parse
from word2md.dla import walk
src = sys.argv[1]
out = {"src": os.path.basename(src)}
try:
    doc = parse.parse(src)
    sites = walk.paragraphs(doc)
    body = [s for s in sites if not s.in_table and s.text.strip()]
    first = body[0] if body else None
    if first is None:
        out["error"] = "본문 문단이 없다"
    else:
        out["text"] = first.text.strip()
        out["style"] = first.para.style.key or ""
        out["lengths"] = [len(s.text.strip()) for s in body]
        out["styles"] = [(s.para.style.key or "") for s in body]
except BaseException as exc:
    out["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:100])
print(json.dumps(out, ensure_ascii=False))
'''.replace("__ROOT__", repr(ROOT))


def label(text: str) -> str:
    flat = unicodedata.normalize("NFC", text)
    for group, name in ((TITLE, "제목"), (NOT_TITLE, "아님"),
                        (CAPTION, "캡션")):
        for key in group:
            if flat.startswith(unicodedata.normalize("NFC", key)):
                return name
    return "?"


def gates(row) -> dict:
    text = row["text"]
    finals = sum(1 for ch in text if ch in ENDS)
    g1 = not text.rstrip().endswith(tuple(ENDS))
    g2 = finals <= 1
    g3 = collections.Counter(row["styles"])[row["style"]] == 1
    lengths = sorted(row["lengths"])
    cut = lengths[max(0, len(lengths) // 4 - 1)] if lengths else 0
    g4 = len(text) <= cut
    return {"G1": g1, "G2": g2, "G3": g3, "G4": g4,
            "G5": g1 and g3, "G6": g1 and g4, "G7": g1 and g2 and g3}


def main(argv) -> int:
    """평가 집합을 **`decide.py` 의 d12 목록으로 묶는다.**

    전에는 전체 200문서를 훑어 글자가 맞는 것을 라벨했다. 그러면 `첫 문단`
    신호가 **단독으로 발화하지 않은** 문서까지 들어와 평가 집합이 31 건이
    아니라 34 건이 됐다 (제목 21). 조건을 다시 유도하지 않고 이미 측정한
    목록을 쓴다.
    """
    with open(os.path.join(ROOT, "05_external", "results",
                           "ALL_decide.json"), encoding="utf-8") as handle:
        decided = json.load(handle)
    want = {r["src"] for r in decided if r.get("d12")}
    paths = [l.strip() for l in open(argv[0], encoding="utf-8")
             if l.strip() and os.path.basename(l.strip()) in want]
    rows = []
    for src in paths:
        proc = subprocess.run([sys.executable, "-I", "-c", WORKER, src],
                              capture_output=True, timeout=90, cwd=ROOT)
        text = proc.stdout.decode("utf-8", "replace").strip()
        if not text:
            continue
        row = json.loads(text.splitlines()[-1])
        if "error" in row:
            continue
        row["label"] = label(row["text"])
        if row["label"] == "?":
            continue
        row["gates"] = gates(row)
        rows.append(row)

    seen = collections.Counter(r["label"] for r in rows)
    print("평가 집합 — 제목 %d · 아님 %d · 캡션 %d  (기준 18 · 11 · 2)"
          % (seen["제목"], seen["아님"], seen["캡션"]))
    print()
    print("%-5s %-14s %-16s %-10s %s"
          % ("관문", "제목 통과/18", "아님 차단/11", "캡션 차단", "C2·C3"))
    for name in ("G1", "G2", "G3", "G4", "G5", "G6", "G7"):
        keep = sum(1 for r in rows
                   if r["label"] == "제목" and r["gates"][name])
        block = sum(1 for r in rows
                    if r["label"] == "아님" and not r["gates"][name])
        cap = sum(1 for r in rows
                  if r["label"] == "캡션" and not r["gates"][name])
        ok = "**충족**" if (keep >= 17 and block >= 8) else "미달"
        print("%-5s %-14s %-16s %-10s %s"
              % (name, "%d" % keep, "%d" % block, "%d/2" % cap, ok))
    print()
    for name in ("G1", "G2", "G3", "G4", "G5", "G6", "G7"):
        lost = [r["text"][:46] for r in rows
                if r["label"] == "제목" and not r["gates"][name]]
        through = [r["text"][:46] for r in rows
                   if r["label"] == "아님" and r["gates"][name]]
        print("── %s ──" % name)
        print("   막힌 제목 %d: %s" % (len(lost), lost[:3]))
        print("   통과한 비제목 %d: %s" % (len(through), through[:3]))
    with open(os.path.join(ROOT, "05_external", "results",
                           "D12_gates.json"), "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
