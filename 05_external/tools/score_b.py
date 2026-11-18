# -*- coding: utf-8 -*-
"""BizDocBench 정답을 **우리 축으로만** 대조한다.

대응시킬 수 없는 축은 억지로 맞추지 않고 `대응 없음` 으로 적는다 (과제 B).

| 우리 축 | BizDocBench 정답 | 대응 |
|---|---|---|
| 절 경로 | `hierarchy/*.headings.json` (중첩 트리) | 대응 |
| 표      | `tables/*.tables.json` (셀 배열) | 대응 |
| 캡션    | `tables[].caption` | 부분 — 대부분 `null` |
| 잎 보존 | 없음 (`content/*.md` 는 docx 문서에 붙어 있지 않다) | 대응 없음 |
| —       | `qa/*.qa.json` (검색 증거) | 대응 없음 — 우리 축이 아니다 |

**제목 번호를 두 번 잰다.** 우리 출력은 `1 Introduction` 을 `Introduction`
으로 낸다. 번호를 지우고 재면 구조를, 지우지 않고 재면 표기까지 본다.
어느 쪽이 옳은지는 이 과제가 정하지 않는다 — 둘 다 적는다.
"""

from __future__ import annotations

import collections
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
REPO = os.path.join(ROOT, "05_external", "data", "bizdocbench", "repo")
FILES = os.path.join(ROOT, "05_external", "data", "bizdocbench", "files")

from word2md.__main__ import convert                       # noqa: E402

_NUM = re.compile(r"^\s*(\d+(\.\d+)*|[A-Z]|[ivxlIVXL]+)[.)]?\s+")
_WS = re.compile(r"\s+")
# `[글자](url)` → `글자`. 정답은 평문이고 우리는 링크를 남긴다. 링크 **표기**
# 때문에 셀이 안 맞는 것으로 세면 채점기가 부당하게 깎는다 — 실측으로
# `finance_019` 표 1 의 F1 이 이 한 가지로 0.87 에 머물렀다
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
# 각주 표시와 셀 안 줄바꿈. `04_check/emitted.py:_flat` 과 **같은 것**을
# 지운다 — 표기이고 글자가 아니다. 실측으로 `policy_001` 의 F1 이 이 둘
# 때문에 0.75 에 머물렀다 (어긋난 칸 4개가 전부 첫 행의 각주 표시였다)
_NOTE = re.compile(r"\[\^[^\]]*\]")


def norm(text: str, strip_number: bool) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = text.replace("<br>", " ")
    text = _LINK.sub(r"\1", text)
    text = _NOTE.sub("", text)
    text = re.sub(r"[*_`~]|\\(?=.)", "", text)
    text = _WS.sub(" ", text).strip()
    if strip_number:
        text = _NUM.sub("", text)
    return text.casefold()


def md_headings(markdown: str):
    """출력의 제목을 `(깊이, 글자)` 로. frontmatter 는 건너뛴다."""
    out, lines = [], markdown.split("\n")
    i = 0
    if lines and lines[0].strip() == "---":
        i = 1
        while i < len(lines) and lines[i].strip() != "---":
            i += 1
        i += 1
    fence = False
    for line in lines[i:]:
        if line.lstrip().startswith("```"):
            fence = not fence
        if fence:
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            out.append((len(m.group(1)), m.group(2).strip()))
    return out


def md_tables(markdown: str):
    """출력의 표를 **행마다 셀 목록**으로. 구분선 행은 버린다."""
    tables, cur = [], []
    for line in markdown.split("\n"):
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [c.strip() for c in stripped[1:-1].split("|")]
            if all(set(c) <= set("-: ") and c for c in cells):
                continue
            cur.append(cells)
            continue
        if cur:
            tables.append(cur)
            cur = []
    if cur:
        tables.append(cur)
    return tables


def flat_gold(nodes, depth=1):
    out = []
    for node in nodes:
        out.append((depth, node["text"]))
        out.extend(flat_gold(node.get("children") or [], depth + 1))
    return out


def score_headings(gold, got, strip_number: bool):
    """재현율과 **상대 깊이 일치율**.

    절대 깊이는 비교하지 않는다 — 정답 트리의 뿌리는 문서 제목이고 우리는
    그것을 frontmatter 로 뺀다. 둘의 절대 수준은 어긋나는 것이 정상이다.
    """
    want = [(d, norm(t, strip_number)) for d, t in gold]
    have = {norm(t, strip_number): d for d, t in got}
    found = [(d, t) for d, t in want if t in have]
    if not want:
        return {"recall": None, "depth_agree": None, "n": 0}
    pairs = [(d, have[t]) for d, t in found]
    agree = 0
    for i in range(1, len(pairs)):
        want_sign = (pairs[i][0] > pairs[i - 1][0]) - (pairs[i][0] <
                                                       pairs[i - 1][0])
        got_sign = (pairs[i][1] > pairs[i - 1][1]) - (pairs[i][1] <
                                                      pairs[i - 1][1])
        agree += want_sign == got_sign
    return {"recall": round(len(found) / len(want), 4),
            "depth_agree": (round(agree / (len(pairs) - 1), 4)
                            if len(pairs) > 1 else None),
            "n": len(want), "found": len(found)}


def score_tables(gold, got):
    """정답 표마다 **가장 잘 맞는** 출력 표를 찾아 셀 F1 을 낸다.

    **배타적으로 배정하지 않는다.** 전에는 짝지은 출력 표를 `used` 에 담아
    다음 정답 표에서 뺐다. 그러면 앞의 오배정이 뒤의 올바른 짝을 가로채고
    **뒤쪽 표가 F1 0 으로 나온다.** 실측으로 `finance_019` 의 정답 표 17 개
    중 6 개가 그렇게 0 근처로 나왔고, 글자는 **전부 출력에 있었다.**

    묻는 것은 "이 정답 표의 내용이 우리 출력에서 표로 남아 있는가" 다.
    그 질문에 배타성은 필요하지 않다. 한 출력 표가 여러 정답 표에 걸리면
    `shared` 로 따로 센다 — 그쪽이 진짜 신호다 (표가 합쳐졌다는 뜻).
    """
    rows = []
    picked = []
    for table in gold:
        want = [norm(c, False) for row in table["rows"] for c in row["cells"]
                if norm(c, False)]
        best, best_f1 = None, 0.0
        for i, cand in enumerate(got):
            have = [norm(c, False) for row in cand for c in row
                    if norm(c, False)]
            if not want or not have:
                continue
            inter = 0
            pool = list(have)
            for cell in want:
                if cell in pool:
                    pool.remove(cell)
                    inter += 1
            prec, rec = inter / len(have), inter / len(want)
            f1 = 0 if not (prec + rec) else 2 * prec * rec / (prec + rec)
            if f1 > best_f1:
                best, best_f1 = i, f1
        picked.append(best)
        cols = (max((len(r) for r in got[best]), default=0)
                if best is not None else 0)
        rows.append({"table_id": table["table_id"],
                     "cell_f1": round(best_f1, 4),
                     "match": best,
                     "cols_gold": table["n_cols"], "cols_got": cols,
                     "rows_gold": len(table["rows"]),
                     "rows_got": len(got[best]) if best is not None else 0,
                     "caption_gold": table.get("caption")})
    seen = collections.Counter(x for x in picked if x is not None)
    for row in rows:
        row["shared"] = seen.get(row["match"], 0) > 1
    return rows


def main() -> int:
    docs = json.load(open(os.path.join(REPO, "documents.json"),
                          encoding="utf-8"))
    out = []
    for doc in docs:
        if doc["format"] != "docx":
            continue
        src = os.path.join(FILES, doc["id"] + ".docx")
        row = {"id": doc["id"], "domain": doc["domain"],
               "gt": [k for k, v in doc["ground_truth"].items() if v]}
        if not os.path.exists(src):
            row["state"] = "받지 못함"
            out.append(row)
            continue
        try:
            markdown, blobs = convert(src)
        except BaseException as exc:                       # noqa: BLE001
            row["state"] = "변환 실패: %s" % type(exc).__name__
            out.append(row)
            continue
        row["state"] = "ok"
        row["md_chars"] = len(markdown)
        row["media"] = len(blobs)
        heads = md_headings(markdown)
        row["headings_emitted"] = len(heads)
        row["tables_emitted"] = len(md_tables(markdown))

        gold_h = os.path.join(REPO, "annotations", "hierarchy",
                              doc["id"] + ".headings.json")
        if os.path.exists(gold_h):
            gold = flat_gold(json.load(open(gold_h, encoding="utf-8")))
            row["headings"] = {
                "번호 지움": score_headings(gold, heads, True),
                "번호 그대로": score_headings(gold, heads, False)}
        gold_t = os.path.join(REPO, "annotations", "tables",
                              doc["id"] + ".tables.json")
        if os.path.exists(gold_t):
            row["tables"] = score_tables(
                json.load(open(gold_t, encoding="utf-8")),
                md_tables(markdown))
        out.append(row)
    dest = os.path.join(ROOT, "05_external", "results", "B_scores.json")
    json.dump(out, open(dest, "w", encoding="utf-8"), ensure_ascii=False,
              indent=1)
    for row in out:
        print(json.dumps(row, ensure_ascii=False)[:400])
    print("→", os.path.relpath(dest, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
