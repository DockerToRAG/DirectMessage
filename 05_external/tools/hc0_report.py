# -*- coding: utf-8 -*-
"""HC-0 — `hc0_signals.py` 의 jsonl 을 집계해 보고 1~5 의 표를 낸다 (Q-122 · D-155). 측정 전용.

    python3 -B 05_external/tools/hc0_report.py <signals.jsonl> <HC0_report.txt> <검토 폴더>

제품을 import 하지 않는다. 신호는 `hc0_signals.py` 가 **`git archive` 사본**을 겨눠 냈고
그 **묶음 해시**가 jsonl 의 `meta` 행에 있다 — 이 도구는 그것을 모든 출력의 머리에 옮겨
적는다. 결과에는 jsonl 이 든 **상대 경로**만 들어간다(절대 경로 · 사용자 이름 없음).

## 보고

1. 신호마다 문단 수 · 문서 수 · **단독**(그 문단의 `s` 에 다른 신호가 없음) / 함께 ·
   선언 문단에서 세지 않은 B · C 의 수(`m`) · B3 의 갈래(`b3`). A4b · A5 는 지시문의
   **사전 기대와 나란히** — 비교 대상은 문서 행의 `a4` · `a5` 합(items · decl · head ·
   nonhead · nonhead_only).
2. 등급 분포(확정 · 약함 · 아님)와 **현행 판정(선언 · 추론 · 비제목) × 새 등급 교차표** —
   양방향(AGENTS §6.6): 현행 제목이 어디로 가는지와 비제목이 어디로 오는지가 한 표에 있다.
   그 아래 **두 값** — 선언(A1~A3)인데 E · X 로 아님이 된 문단의 갈래별 수(지시문 2-2 를 글자
   그대로 읽은 값 ↔ "선언이면 E 와 무관하게 확정" 으로 읽었을 때 확정에 더해질 수) · `alt`
   칸(E1p · E2g · E3c · E3h) · 스타일 사슬 번호(`numx`).
3. ㉮ 현행 비제목 → 확정 · ㉯ 현행 제목 → 약함 · ㉰ 현행 제목 → 아님 — 전체 수 · 문서 수 ·
   `random.Random(20261214)` 로 뽑은 30개(뽑은 뒤 문서 순서로 정렬해 적는다). 전체 목록은
   검토 폴더의 `_HC0_㉮.md` · `_HC0_㉯.md` · `_HC0_㉰.md`. ㉮ 는 후보 근거 · 자리 · `numx` ·
   `E1p` · `B3e` 의 수를, ㉰ 는 배제 갈래와 **글자 없는 문단**(현행도 절을 열지 않는다 ·
   D-132)의 수를 덧붙인다.
4. 한글 문서(본문 · 칸 글자 가운데 한글 음절 30% 이상)의 수와 목록, `00_test/sample/sample.docx`
   와 그 문서들 · `dgs_annual_2024-25`(A5 사례)의 **전후 제목 목록** → 검토 폴더의
   `_HC0_한글_전후.md`. 행은 현행 제목이거나 새 등급이 확정 · 약함인 문단이다.
5. `r5` 문단(Word 자동 번호 + 굵게 또는 본문보다 큼 + 뒤에 글자 있는 블록)의 내역 — 문서 ·
   글자 · 현행 판정 · A6. 사전 기대와 나란히 네 값 — `r5`(카드 그대로) · `r5n`(글머리 기호
   아님) · `r5c`(r5n 이고 뒤 블록이 또 목록 항목이 아님) · `r5x`(스타일 사슬 번호).

사전 기대값은 지시문(`02_docs/plan/HC_지시문.md` 3절)의 **참고 수치**다 — 판정에 쓰지 않고
나란히 적기만 한다. 신호 · 후보 · 등급의 정의는 `hc0_signals.py` 머리말이 가진다.
"""

from __future__ import annotations

import collections
import io
import json
import os
import random
import sys

SEED = 20261214
SAMPLE = 30
# 지시문 3절의 사전 기대 (참고용 — 판정에 쓰지 않는다)
EXPECTED = {"a4_items": 1783, "a4_decl": 1468, "a4_nonhead": 15,
            "a5_items": 151, "a5_nonhead": 40, "r5": 59, "r5_docs": 10}
EXPECTED_00TEST = {"decl": 96, "inf": 11}
HANGUL_MIN = 0.30
TEXT_SHOW = 60

A_SIGNALS = ("A1", "A2", "A3", "A4a", "A4b", "A5", "A6")
BC_SIGNALS = ("B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "C1", "C3", "C4")
D_SIGNALS = ("D1", "D2", "D3")
E_SIGNALS = ("E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "X1", "X2", "X3")
SIGNALS = A_SIGNALS + BC_SIGNALS + D_SIGNALS + E_SIGNALS
GRADES = ("확정", "약함", "아님")
ALTS = ("E1p", "E2g", "E3c", "E3h")

SAMPLE_PATH = "00_test/sample/sample.docx"
A5_CASE = "dgs_annual_2024-25"


def _load(path):
    meta, docs, skips, paras = None, {}, [], []
    with io.open(path, encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            kind = row["k"]
            if kind == "meta":
                meta = row
            elif kind == "doc":
                docs[row["d"]] = row
            elif kind == "skip":
                skips.append(row)
            else:
                paras.append(row)
    return meta, docs, skips, paras


def _show(text: str) -> str:
    out = text.replace("\t", "⇥").replace("|", "\\|").replace("\n", " ")
    return out[:TEXT_SHOW]


def _cur(row) -> str:
    if row["ct"]:
        return "Title"
    if row["cur"] == "declared":
        return "선언 h%s" % row["cl"]
    if row["cur"] == "inferred":
        return "추론 h%s" % row["cl"]
    return "−"


def _sig(row) -> str:
    out = ",".join(row["s"]) or "−"
    if row["m"]:
        out += " [세지 않음: %s]" % ",".join(row["m"])
    if row["alt"]:
        out += " {%s}" % ",".join(row["alt"])
    return out


def _docs_of(rows):
    return len({r["d"] for r in rows})


def _table(head, rows):
    out = ["| " + " | ".join(head) + " |",
           "|" + "|".join("---" for _ in head) + "|"]
    for row in rows:
        out.append("| " + " | ".join(str(x) for x in row) + " |")
    return out


def report1(paras, docs):
    lines = ["## 보고 1 — 신호마다 문단 수 · 문서 수 · 단독 / 함께", ""]
    body = []
    for name in SIGNALS:
        hit = [r for r in paras if name in r["s"]]
        alone = sum(1 for r in hit if len(r["s"]) == 1)
        masked = ("−" if name not in BC_SIGNALS
                  else sum(1 for r in paras if name in r["m"]))
        body.append((name, len(hit), _docs_of(hit), alone, len(hit) - alone,
                     masked))
    lines += _table(("신호", "문단", "문서", "단독", "함께",
                     "선언 문단 — 세지 않음"), body)
    lines.append("")
    lines.append("단독 = 그 문단의 신호 열(`s` — A · B · C · D · E · X 전부)에 이것만 있다. "
                 "'선언 문단 — 세지 않음' 은 A1~A3 문단에서 참이었으나 세지 않은 B · C 다.")
    b3 = collections.Counter(r["b3"] for r in paras if "B3" in r["s"])
    lines.append("B3 의 갈래(센 것만): 글꼴 짝 + ascii 자리 + 색 %d · 글꼴 짝 + ascii 자리 %d · "
                 "글꼴 짝만(eastAsia 자리에서만 다름 · `B3e`) %d · 글꼴 짝 + 색(ascii 는 같음) %d · "
                 "색만 %d" % (b3["fac"], b3["fa"], b3["f"], b3["fc"], b3["c"]))
    lines.append("")

    def total(key, field):
        return sum(d[key][field] for d in docs.values())

    a4a = [r for r in paras if "A4a" in r["s"]]
    a4b = [r for r in paras if "A4b" in r["s"]]
    a5 = [r for r in paras if "A5" in r["s"]]
    lines += [
        "### A4 · A5 — 사전 기대와 나란히 (항목 = 목차 줄 · 표시 = 그 글자와 같은 본문 문단)",
        "",
        "| 값 | 측정 | 사전 기대(지시문) |",
        "|---|---:|---:|",
        "| A4 (가) `_Toc` 책갈피 문단 | %d (문서 %d) | − |" % (len(a4a), _docs_of(a4a)),
        "| A4 (나) 목차 필드 항목(글자 있음) | %d (문서 %d) | 1,783 |"
        % (total("a4", "items"), sum(1 for d in docs.values() if d["a4"]["items"])),
        "| A4 (나) 항목 가운데 현행 선언 제목과 같은 글자 | %d | 1,468 |" % total("a4", "decl"),
        "| A4 (나) 항목 가운데 현행 제목(선언 · 추론)과 같은 글자 | %d | − |" % total("a4", "head"),
        "| A4 (나) 항목 가운데 현행 비제목 본문 문단과 같은 글자 | %d | 15 |" % total("a4", "nonhead"),
        "| A4 (나) 항목 가운데 비제목과만 같은 글자(제목과는 다름) | %d | − |" % total("a4", "nonhead_only"),
        "| A4b 표시 문단 | %d (문서 %d) | − |" % (len(a4b), _docs_of(a4b)),
        "| A5 손으로 친 목차 묶음(3줄 이상 연속) | %d (문서 %d) | − |"
        % (sum(d["a5_runs"] for d in docs.values()),
           sum(1 for d in docs.values() if d["a5_runs"])),
        "| A5 항목(묶음 안 줄) | %d | 151 |" % total("a5", "items"),
        "| A5 항목 가운데 현행 선언 제목과 같은 글자 | %d | − |" % total("a5", "decl"),
        "| A5 항목 가운데 현행 비제목 본문 문단과 같은 글자 | %d | 40 |" % total("a5", "nonhead"),
        "| A5 항목 가운데 비제목과만 같은 글자 | %d | − |" % total("a5", "nonhead_only"),
        "| A5 표시 문단 | %d (문서 %d) | − |" % (len(a5), _docs_of(a5)),
        "",
        "사전 기대의 정의와 다를 수 있는 자리: 항목은 **글자가 남는 줄**만 센다 · 묶음은 **빈 줄 · "
        "`toc N` 줄 · 목차 꼴 아닌 줄**에서 끊긴다 · '비제목과 같음' 은 그 글자가 현행 제목과도 "
        "같을 수 있다('비제목과만' 이 배타 값).",
        "",
    ]
    return lines


def report2(paras, docs):
    lines = ["## 보고 2 — 등급 분포와 현행 판정별 교차표", ""]
    body = []
    for grade in GRADES:
        hit = [r for r in paras if r["g"] == grade]
        body.append((grade, len(hit), _docs_of(hit)))
    cand = [r for r in paras if r["cand"]]
    body.append(("(후보 = 확정 + 약함)", len(cand), _docs_of(cand)))
    lines += _table(("등급", "문단", "문서"), body)
    lines.append("")
    cover = collections.Counter(
        "+".join(n for n in D_SIGNALS if n in r["s"]) or "D 없음" for r in cand)
    lines.append("후보 %d 가운데 D 의 조합: " % len(cand) + " · ".join(
        "%s %d" % (k, v) for k, v in sorted(cover.items(), key=lambda kv: (-kv[1], kv[0])))
        + " — D2(같은 σ 둘 이상)만으로 확정이 되는 후보 %d"
        % sum(1 for r in cand if "D2" in r["s"] and "D1" not in r["s"]
              and "D3" not in r["s"] and not r["decl"]))
    lines.append("")

    def group(row):
        if row["cur"] == "declared":
            return "현행 선언 제목"
        if row["cur"] == "inferred":
            return "현행 추론 제목"
        return "현행 비제목"

    cross = collections.Counter((group(r), r["g"]) for r in paras)
    rows = []
    for name in ("현행 선언 제목", "현행 추론 제목", "현행 비제목"):
        cells = [cross[(name, g)] for g in GRADES]
        rows.append((name,) + tuple(cells) + (sum(cells),))
    cells = [sum(cross[(n, g)] for n in ("현행 선언 제목", "현행 추론 제목", "현행 비제목"))
             for g in GRADES]
    rows.append(("합",) + tuple(cells) + (sum(cells),))
    lines += _table(("현행 \\ 새 등급", "확정", "약함", "아님", "합"), rows)
    titles = sum(1 for r in paras if r["ct"])
    lines.append("")
    lines.append("현행 선언 제목에는 문서 제목(Title · D-144) %d 이 든다. 현행 제목은 `labels.headings` "
                 "가운데 refined 가 heading · title 로 둔 것이다 — D-153 으로 캡션이 된 라벨 %d 은 "
                 "비제목으로 셌다." % (titles, sum(d["d153"] for d in docs.values())))
    lines.append("")

    lines += ["### 두 값 — 정의가 갈리는 자리 (판정은 위 표 그대로 · 여기는 다른 읽기의 수)", ""]
    decl_no = [r for r in paras if r["decl"] and r["g"] == "아님"]
    lines.append("선언(A1~A3)인데 **아님**: %d 문단 · 문서 %d — 지시문 2-2 를 글자 그대로(E · X 가 "
                 "선언에도 걸린다) 읽은 값이다. \"선언이면 E 와 무관하게 확정\" 으로 읽으면 확정 +%d · "
                 "아님 −%d." % (len(decl_no), _docs_of(decl_no), len(decl_no), len(decl_no)))
    reasons = collections.Counter(n for r in decl_no for n in r["s"] if n in E_SIGNALS)
    lines.append("  갈래별(한 문단에 여럿일 수 있다): "
                 + " · ".join("%s %d" % (n, reasons[n]) for n in E_SIGNALS if reasons[n]))
    only = collections.Counter(
        tuple(n for n in r["s"] if n in E_SIGNALS) for r in decl_no)
    lines.append("  갈래 조합 상위: "
                 + " · ".join("%s %d" % ("+".join(k), v)
                              for k, v in sorted(only.items(),
                                                 key=lambda kv: (-kv[1], kv[0]))[:8]))
    decl_cur = [r for r in decl_no if r["cur"]]
    lines.append("  그 가운데 현행 제목(㉰ 에 든다): %d · 현행 비제목: %d"
                 % (len(decl_cur), len(decl_no) - len(decl_cur)))
    lines.append("")
    for alt, what in (("E1p", "각주 · 미주 · 메모 파트의 문단 — E1 을 파트 전부로 넓히면 걸린다"),
                      ("E2g", "갤러리만 있는 목차 문단 — E2 가 `_d3` 그대로라 걸리지 않는다"),
                      ("E3c", "`labels.captions` 에 없고 refined 에서만 캡션(D-153 의 이김) — E3 에 넣었다"),
                      ("E3h", "`labels.captions` 에 있는데 refined 가 제목으로 둠 — E3 에 넣지 않았다")):
        hit = [r for r in paras if alt in r["alt"]]
        grades = collections.Counter(r["g"] for r in hit)
        lines.append("%s %d 문단 (문서 %d · 확정 %d · 약함 %d · 아님 %d) — %s"
                     % (alt, len(hit), _docs_of(hit), grades["확정"], grades["약함"],
                        grades["아님"], what))
    numx = [r for r in paras if r["numx"]]
    numx_c = [r for r in numx if r["cand"]]
    lines.append("numx(스타일 사슬만이 거는 번호 — `para.numbering` 은 None) %d 문단 (문서 %d) · "
                 "그 가운데 후보 %d (확정 %d · 약함 %d) — 현행 배제 X3 과 A6 은 카드대로 문단 직접 "
                 "번호만 본다" % (len(numx), _docs_of(numx), len(numx_c),
                                sum(1 for r in numx_c if r["g"] == "확정"),
                                sum(1 for r in numx_c if r["g"] == "약함")))
    lines.append("E3 의 두 셈: `labels.captions` 합 %d · refined 캡션 합 %d"
                 % (sum(d["captions"] for d in docs.values()),
                    sum(d["refined_captions"] for d in docs.values())))
    lines.append("")
    return lines


def _bucket_rows(rows, docs, head):
    out = _table(("#", "문서", "경로", "자리", "현행", "새 등급", "신호", "글자"),
                 [(n + 1, docs[r["d"]]["name"], r["p"], r["c"], _cur(r), r["g"],
                   _sig(r), _show(r["t"])) for n, r in enumerate(rows)])
    return [head, ""] + out + [""]


def report3(paras, docs, tree, review):
    lines = ["## 보고 3 — 현행 대비 바뀌는 것 (㉮ ㉯ ㉰) · 무작위 30개 (씨앗 %d)" % SEED, ""]
    rng = random.Random(SEED)
    buckets = (
        ("㉮", "현행 비제목 → 확정", [r for r in paras if not r["cur"] and r["g"] == "확정"]),
        ("㉯", "현행 제목 → 약함", [r for r in paras if r["cur"] and r["g"] == "약함"]),
        ("㉰", "현행 제목 → 아님", [r for r in paras if r["cur"] and r["g"] == "아님"]),
    )
    index = {id(r): n for n, r in enumerate(paras)}
    for mark, what, rows in buckets:
        head = "### %s %s — 문단 %d · 문서 %d" % (mark, what, len(rows), _docs_of(rows))
        picked = sorted(rng.sample(rows, min(SAMPLE, len(rows))),
                        key=lambda r: index[id(r)])
        lines += _bucket_rows(picked, docs, head + " · 표본 %d" % len(picked))
        if mark == "㉮":
            kinds = collections.Counter(
                "선언(A1~A3)" if r["decl"] else
                ("A4~A6" if any(n in r["s"] for n in ("A4a", "A4b", "A5", "A6")) else
                 ("B1" if "B1" in r["s"] else "B2~B8 + C")) for r in rows)
            lines.append("㉮ 의 후보 근거: " + " · ".join(
                "%s %d" % (k, v) for k, v in sorted(kinds.items())))
            where = collections.Counter(r["c"] for r in rows)
            lines.append("㉮ 의 자리: " + " · ".join(
                "%s %d" % (k, v) for k, v in sorted(where.items())))
            lines.append("㉮ 가운데 스타일 사슬이 거는 번호 문단(`numx` — X3 를 실효 번호로 넓히면 "
                         "빠진다): %d · 각주 · 미주 · 메모 파트(`E1p`): %d · B3 가 eastAsia 자리에서만 "
                         "다른 것(`B3e`): %d"
                         % (sum(1 for r in rows if r["numx"]),
                            sum(1 for r in rows if "E1p" in r["alt"]),
                            sum(1 for r in rows if "B3e" in r["alt"])))
            lines.append("")
        if mark == "㉰":
            reasons = collections.Counter(n for r in rows for n in r["s"] if n in E_SIGNALS)
            lines.append("㉰ 의 배제 갈래(겹침 있음): " + " · ".join(
                "%s %d" % (n, reasons[n]) for n in E_SIGNALS if reasons[n]))
            empty = [r for r in rows if not r["t"]]
            symbol = [r for r in rows if r["t"] and "E5" in r["s"]]
            lines.append("㉰ 가운데 **글자 없는** 문단 %d (문서 %d — 현행도 절을 열지 않는다 · D-132) · "
                         "숫자 · 기호만 %d (문서 %d) · 그 밖 %d"
                         % (len(empty), _docs_of(empty), len(symbol), _docs_of(symbol),
                            len(rows) - len(empty) - len(symbol)))
            lines.append("")
        name = os.path.join(review, "_HC0_%s.md" % mark)
        with io.open(name, "w", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(
                ["# %s %s — 문단 %d · 문서 %d · 묶음 해시 %s"
                 % (mark, what, len(rows), _docs_of(rows), tree), ""]
                + _table(("#", "문서", "경로", "자리", "현행", "새 등급", "신호", "글자"),
                         [(n + 1, docs[r["d"]]["name"], r["p"], r["c"], _cur(r), r["g"],
                           _sig(r), _show(r["t"])) for n, r in enumerate(rows)])
                + [""]))
    unchanged = [r for r in paras if r["cur"] and r["g"] == "확정"]
    weak_new = [r for r in paras if not r["cur"] and r["g"] == "약함"]
    lines.append("참고 — 현행 제목 → 확정(그대로) %d 문단 · 현행 비제목 → 약함(새 굵은 문단) %d 문단 · 문서 %d"
                 % (len(unchanged), len(weak_new), _docs_of(weak_new)))
    lines.append("")
    return lines


def _before_after(doc, rows):
    hit = [r for r in rows if r["cur"] or r["g"] in ("확정", "약함")]
    grades = collections.Counter(r["g"] for r in hit)
    head = ("## %s (%s · 한글 %.2f) — 현행 선언 %d · 추론 %d → 확정 %d · 약함 %d"
            % (doc["name"], doc["path"], doc["hangul"], doc["cur_decl"], doc["cur_inf"],
               grades["확정"], grades["약함"]))
    body = _table(("경로", "현행", "새 등급", "새 수준", "신호", "글자"),
                  [(r["p"], _cur(r), r["g"], r["nl"] if r["nl"] is not None else "−",
                    _sig(r), _show(r["t"])) for r in hit])
    return [head, ""] + body + [""]


def report4(paras, docs, tree, review):
    lines = ["## 보고 4 — 한글 문서와 `sample` 의 전후 제목 목록", ""]
    korean = [d for d in sorted(docs.values(), key=lambda d: d["d"]) if d["hangul"] >= HANGUL_MIN]
    lines.append("한글 문서(본문 · 칸 글자 가운데 한글 음절 %.0f%% 이상): %d" % (HANGUL_MIN * 100, len(korean)))
    lines.append("")
    by_doc = collections.defaultdict(list)
    for r in paras:
        by_doc[r["d"]].append(r)
    rows = []
    for d in korean:
        hit = [r for r in by_doc[d["d"]] if r["cur"] or r["g"] in ("확정", "약함")]
        grades = collections.Counter(r["g"] for r in hit)
        rows.append((d["name"], d["path"], "%.2f" % d["hangul"], d["cur_decl"], d["cur_inf"],
                     grades["확정"], grades["약함"]))
    lines += _table(("문서", "경로", "한글", "현행 선언", "현행 추론", "확정", "약함"), rows)
    lines.append("")
    extra = []
    sample = [d for d in docs.values() if d["path"] == SAMPLE_PATH]
    if sample and sample[0] not in korean:
        extra.append(sample[0])
    case = [d for d in docs.values() if A5_CASE in d["path"]]
    lines.append("전후 목록은 검토 폴더 `_HC0_한글_전후.md` 에 — 한글 문서 %d + sample(%s) + A5 사례 %s."
                 % (len(korean), "한글 문서에 포함" if sample and not extra else "따로",
                    case[0]["name"] if case else "(없음)"))
    lines.append("")
    out = ["# 전후 제목 목록 — 한글 문서 %d · sample · A5 사례 · 묶음 해시 %s" % (len(korean), tree),
           "", "행 = 현행 제목이거나 새 등급이 확정 · 약함인 문단. 새 수준은 확정에만(참고 · D-134 ② 흉내).", ""]
    for d in korean + extra:
        out += _before_after(d, by_doc[d["d"]])
    for d in case:
        out.append("# A5 사례 — %s" % d["path"])
        out.append("")
        out += _before_after(d, by_doc[d["d"]])
    with io.open(os.path.join(review, "_HC0_한글_전후.md"), "w", encoding="utf-8",
                 newline="\n") as handle:
        handle.write("\n".join(out))
    return lines


def report5(paras, docs):
    lines = ["## 보고 5 — Word 자동 번호 + (굵게 또는 본문보다 큼) + 뒤에 글자 있는 블록", ""]
    hit = [r for r in paras if r["r5"]]
    lines.append("사전 기대 **59 · 10문서**. 조건(카드): 본문 흐름 문단 · `para.numbering`(문단 직접) · "
                 "B1 ∨ B2 의 원값 · 뒤에(빈 문단 건너뛰고) 글자 있는 문단 또는 표. 정의가 갈릴 수 있는 "
                 "자리를 둘째 · 셋째 값으로 함께 낸다.")
    lines.append("")
    body = []
    for name, key, what in (
            ("r5", "r5", "카드 조건 그대로 (글머리 기호 목록 포함)"),
            ("r5n", "r5n", "그 가운데 글머리 기호(`w:numFmt` bullet)가 아닌 번호"),
            ("r5c", "r5c", "r5n 이고 뒤 블록이 표 또는 실효 번호 없는 문단 (또 목록 항목이 아님)"),
            ("r5x", "r5x", "스타일 사슬만이 거는 번호에 r5 조건 (문단 직접 번호 없음)")):
        rows = [r for r in paras if r[key]]
        cur = collections.Counter(r["cur"] or "비제목" for r in rows)
        body.append((name, len(rows), _docs_of(rows), cur["declared"], cur["inferred"],
                     cur["비제목"], sum(1 for r in rows if r["a6"]),
                     " · ".join("%s %d" % (g, sum(1 for r in rows if r["g"] == g))
                                for g in GRADES), what))
    lines += _table(("값", "문단", "문서", "현행 선언", "현행 추론", "현행 비제목", "A6", "새 등급", "뜻"),
                    body)
    lines.append("")
    lines.append("내역 — r5 전부 (글머리 기호 칸 ● = bullet · 뒤 칸 ✓ = r5c):")
    lines.append("")
    lines += _table(("#", "문서", "경로", "현행", "A6", "●", "뒤", "새 등급", "신호", "글자"),
                    [(n + 1, docs[r["d"]]["name"], r["p"], _cur(r), "A6" if r["a6"] else "−",
                      "●" if r["bul"] else "−", "✓" if r["r5c"] else "−",
                      r["g"], _sig(r), _show(r["t"])) for n, r in enumerate(hit)])
    lines.append("")
    return lines


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit("사용법: hc0_report.py <signals.jsonl> <HC0_report.txt> <검토 폴더>")
    src, out, review = sys.argv[1:4]
    os.makedirs(review, exist_ok=True)
    meta, docs, skips, paras = _load(src)
    tree = meta["tree"] if meta else "(해시 미지정)"
    lines = ["# HC-0 — 제목 후보 신호 측정 (Q-122 · D-155) · 묶음 해시 %s" % tree, ""]
    lines.append("경로 %d · 변환 %d · 건너뜀 %d%s"
                 % (meta["paths"] if meta else 0, len(docs), len(skips),
                    " — " + " · ".join("%s (%s)" % (s["path"], s["why"]) for s in skips)
                    if skips else ""))
    where = collections.Counter(r["c"] for r in paras)
    lines.append("문단 %d — " % len(paras) + " · ".join(
        "%s %d" % (k, v) for k, v in sorted(where.items())))
    lines.append("현행 제목: 선언 %d · 추론 %d (문서 제목 Title %d 포함) · `labels.headings` 합 %d · "
                 "D-153 으로 캡션이 된 라벨 %d"
                 % (sum(d["cur_decl"] for d in docs.values()),
                    sum(d["cur_inf"] for d in docs.values()),
                    sum(d["cur_title"] for d in docs.values()),
                    sum(d["labels_headings"] for d in docs.values()),
                    sum(d["d153"] for d in docs.values())))
    tests = [d for d in docs.values() if d["path"].startswith("00_test/")]
    lines.append("00_test %d문서 현행: 선언 %d · 추론 %d — 사전 기대 %d · %d. `labels.headings` 합 %d "
                 "(D-153 으로 캡션이 된 라벨 %d 포함 — 사전 기대는 그 라벨을 선언 제목으로 센 값이다)"
                 % (len(tests), sum(d["cur_decl"] for d in tests),
                    sum(d["cur_inf"] for d in tests),
                    EXPECTED_00TEST["decl"], EXPECTED_00TEST["inf"],
                    sum(d["labels_headings"] for d in tests),
                    sum(d["d153"] for d in tests)))
    lines.append("")
    lines += report1(paras, docs)
    lines += report2(paras, docs)
    lines += report3(paras, docs, tree, review)
    lines += report4(paras, docs, tree, review)
    lines += report5(paras, docs)
    with io.open(out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
