# -*- coding: utf-8 -*-
"""H-1 · 선언의 신뢰도 진단 — **선언이 화면의 모습과 맞는가**를 센다.

**왜 있는가.** 제목 판정은 선언을 먼저 따른다 (D-01 · D-29). 그런데 그
우선순위의 근거인 "실문서 200건에서 충돌 0건"(D-29)은 **선언 경로끼리의**
충돌만 센 값이고, 선언이 **그 문단의 모습과 맞는지**는 재지 않았다. 골든 4
문서는 선언과 서식이 늘 맞아떨어지므로 그 위에서는 이 질문이 보이지 않는다.

이 도구는 문서마다 **선언 수준 k → 그 수준으로 선언된 블록들의 서명 집합
S_k** 를 만들고 네 증상을 센다.

    (가) 한 수준, 여러 모습    |S_k| >= 2
    (나) 한 모습, 여러 수준    같은 서명이 S_k 와 S_k' 에 함께 있다 (k != k')
    (다) 서열 역전            k < k' 인데  어떤 σ∈S_k 가 어떤 σ'∈S_k' 보다 작다
    (라) 보이지 않는 선언      σ(b) 가 흐름의 본문 서명 β 와 같다

## 서명 σ(b) — 세 성분과 **대입 규칙**

    실효 글자 크기   `stats.para_size`.  None 이면 `doc.default_size`
    전체 굵음        `stats.para_bold`.  참 1 · 거짓 0
    앞 간격의 서열    `Stats.space_tier` 를 **뒤집은 값**

`space_tier` 는 큰 간격에 0 을 준다(`_rank` 가 큰 값부터 0). 세 성분의
방향을 맞추려고 `len(space_tiers) - tier` 로 뒤집어 **클수록 두드러짐**이
되게 한다. 간격을 선언하지 않은 문단(`tier is None`)은 **0**(가장 낮음)이다.

대입이 일어난 횟수를 결과에 적는다 — 대입이 판정을 만들지 않았는지 보려면
그 수가 필요하다.

우월 `σ ≻ σ'` 은 **세 성분이 모두 크거나 같고 적어도 하나가 엄격히 큰** 것이다.

## 흐름과 β

흐름은 `container == "body"` 이고 텍스트 상자에서 펼치지 않은(D-53) 문단
가운데 **글자가 있는** 것이다. 표 칸과 상자는 흐름이 아니다.

β 는 그 흐름의 **글자 수 가중 최빈 서명**이다. 제품의 `D0` 은 모집단이
달라(`body` + `cell`) β 가 갈릴 수 있으므로 **둘 다 구해 다른 문서 수를
적는다** — 정의 선택이 결과를 만들었는지 보이게 한다.

## 선언 d(b)

`headings.declared_tier` 를 **그대로 부른다.** 실효값 9 는 ECMA-376 에서
"제목 아님" 이고 D-63 (a) ① 이 아직 구현되지 않았으므로, 여기서는
**선언 없음으로 치고 그 수를 따로 적는다**.

제품이 실제로 내는 것과 어긋나지 않도록 `pipeline.run` 의 결과를 쓴다 —
목차 해제(D-67)와 상자 제외(D-53)를 다시 구현하지 않는다.

    python3 05_external/tools/h1_decl.py <문서...> [--seed N] [--examples N]
"""

from __future__ import annotations

import argparse
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                  # noqa: E402
from word2md.dla import headings as _headings              # noqa: E402
from word2md.dla import pipeline as _pipeline              # noqa: E402
from word2md.dla import stats as _stats                    # noqa: E402
from word2md.dla import walk as _walk                      # noqa: E402

# 골든 — 정답지가 있는 넷. 집단을 가르는 데만 쓴다
GOLDEN = ("L1_naive_spec.docx", "L1_spec02.docx",
          "L2_complex_spec.docx", "L2_math_spec.docx")
WITNESS = "textbox_sample.docx"

# `w:outlineLvl` 의 "제목 아님". ECMA-376 `ST_DecimalNumber` 에서 0~8 이
# 제목 1~9 이고 9 가 제목 아님이다 (D-63 (a) ①)
NOT_A_HEADING = 9


def group_of(path: str) -> str:
    name = os.path.basename(path)
    if name == WITNESS:
        return "증인"
    if name in GOLDEN:
        return "골든"
    return "우리" if path.startswith("00_test") else "외부"


def signature(para, stat, doc_default, miss):
    """σ3(b) = (크기, 굵음, 앞 간격 서열).

    **크기를 알 수 없으면 `None`("미상")으로 둔다.** 전에는
    `doc.default_size or 0` 을 대입했는데, 0 은 "가장 작다" 는 **주장**이
    되어 서열 역전 (다) 를 만들어 낸다. 미상은 ≻ 비교에서 뺀다
    (`dominates` 가 거짓을 돌려준다). 같음 비교((가)·(나)·(라))에서는
    미상끼리 같은 값으로 남는다.

    간격은 `space_tier` 를 뒤집어 **클수록 두드러짐**이 되게 한다. 간격을
    선언하지 않은 문단은 0 이다 — 이쪽은 서열이라 0 이 "가장 낮음" 으로
    뜻이 통한다.
    """
    size = _stats.para_size(para)
    if size is None:
        size = doc_default
    if size is None:
        miss["크기미상"] += 1
    bold = 1 if _stats.para_bold(para) else 0
    tier = stat.space_tier(_stats.space_before(para))
    if tier is None:
        rank = 0
        miss["간격"] += 1
    else:
        rank = len(stat.space_tiers) - tier
    return (size, bold, rank)


def shrink(sig):
    """σ2(b) = (크기, 굵음). 간격 성분을 뺀다."""
    return sig[:2]


def dominates(one, two) -> bool:
    """`one ≻ two` — 모두 크거나 같고 적어도 하나가 엄격히 크다.

    **크기가 미상이면 비교하지 않는다.** 미상은 모르는 값이지 작은 값이
    아니다.
    """
    if one[0] is None or two[0] is None:
        return False
    return (all(a >= b for a, b in zip(one, two))
            and any(a > b for a, b in zip(one, two)))


def dominates_zero(one, two) -> bool:
    """미상을 **0 으로 대입하던 옛 방식**. 차이를 재려고만 남긴다."""
    one = (one[0] if one[0] is not None else 0,) + tuple(one[1:])
    two = (two[0] if two[0] is not None else 0,) + tuple(two[1:])
    return (all(a >= b for a, b in zip(one, two))
            and any(a > b for a, b in zip(one, two)))


def _key(sig):
    """서명 정렬 키. `None`(미상)은 -1 자리에 둔다 — **결정성용**이고
    크기 비교의 뜻을 갖지 않는다 (`dominates` 가 미상을 아예 뺀다)."""
    return tuple(-1 if x is None else x for x in sig)


def symptoms(rows, beta, index, dom):
    """한 서명 변형의 (가)~(라). `index` 는 rows 에서 서명을 꺼낼 자리."""
    buckets = collections.defaultdict(set)
    for row in rows:
        buckets[row[1]].add(row[index])
    many = sorted(k for k, s in buckets.items() if len(s) >= 2)
    shared, inverted = [], []
    levels = sorted(buckets)
    for i, one in enumerate(levels):
        for two in levels[i + 1:]:
            for sig in sorted(buckets[one] & buckets[two], key=_key):
                shared.append((one, two, sig))
            for a in sorted(buckets[one], key=_key):
                for b in sorted(buckets[two], key=_key):
                    if dom(b, a):
                        inverted.append((one, two, a, b))
    unseen = [row for row in rows
              if beta is not None and row[index] == beta]
    return dict(many=many, shared=shared, inverted=inverted,
                unseen=unseen,
                buckets={k: sorted(v, key=_key)
                         for k, v in buckets.items()})


def mode_signature(pairs):
    """글자 수 가중 최빈 서명. 같으면 **작은 서명**을 쓴다 (결정성)."""
    weight = collections.Counter()
    for sig, size in pairs:
        weight[sig] += size
    if not weight:
        return None
    best = max(weight.values())
    return min((sig for sig, value in weight.items() if value == best),
               key=_key)


def measure(path):
    """문서 하나. 실패하면 `None`."""
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    sites = {site.path: site for site in _walk.paragraphs(doc)}
    stat = labels.stats
    if stat is None:
        return None
    miss = collections.Counter()

    # **서명은 블록마다 한 번만 구한다.** 세 번 구하면 대입 횟수가 세 배로
    # 세어져 그 수가 뜻을 잃는다 (실측으로 겪었다 — 2문서에서 크기 222)
    sig_of = {}
    for site in sites.values():
        sig_of[site.path] = signature(site.para, stat, doc.default_size,
                                      miss)

    # 흐름 — 표 칸도 상자도 아닌 본문 문단
    flow = [s for s in sites.values()
            if s.container == "body"
            and getattr(s.para, "origin", "") != "textbox"
            and s.text.strip()]
    beta = mode_signature([(sig_of[s.path], len(s.text)) for s in flow])
    # **셀을 넣으면 달라지는가** — 가상 비교다. 제품 `D0` 은 셀을 쓰지
    # 않는다 (`stats.measure:142` 가 `not s.in_table` 로 거른다). 그래서
    # 이 값은 제품의 어느 기준값과도 대응하지 않는다
    wide = [s for s in sites.values()
            if s.container in ("body", "cell")
            and getattr(s.para, "origin", "") != "textbox"
            and s.text.strip()]
    beta_wide = mode_signature([(sig_of[s.path], len(s.text))
                                for s in wide])

    rows = []            # 선언된 제목마다 (경로, k, 출처, σ, 글자)
    nine = []            # 실효값 9 — 선언 없음으로 친다
    heads = []           # **모든** 제목. 회의록 사례처럼 추론만 있는 문서용
    for item in labels.headings:
        site = sites.get(item.path)
        if site is not None:
            got_d = _headings.declared_tier(site)
            heads.append((item.path, item.level, item.source,
                          got_d[1] if got_d else item.evidence,
                          sig_of[item.path], site.text.strip()[:52]))
        if item.source != "declared":
            continue
        if site is None:
            continue
        got = _headings.declared_tier(site)
        if got is None:
            continue
        tier, why = got
        sig = sig_of[item.path]
        if tier == NOT_A_HEADING:
            nine.append((item.path, why, sig, site.text.strip()[:60]))
            continue
        rows.append((item.path, tier, why, sig, site.text.strip()[:60]))

    # rows 의 자리 — 0 경로 · 1 k · 2 출처 · 3 σ3 · 4 글자 · 5 σ2
    rows = [row + (shrink(row[3]),) for row in rows]
    s3 = symptoms(rows, beta, 3, dominates)
    s2 = symptoms(rows, shrink(beta) if beta else None, 5, dominates)
    # 미상을 0 으로 대입하던 옛 방식 — (다) 의 차이만 재려고 함께 구한다
    s3_zero = symptoms(rows, beta, 3, dominates_zero)

    declared_n = sum(1 for h in labels.headings if h.source == "declared")
    inferred_n = sum(1 for h in labels.headings if h.source == "inferred")
    unknown = sum(1 for s in sites.values() if sig_of[s.path][0] is None)
    return dict(path=path, group=group_of(path), rows=rows, nine=nine,
                beta=beta, beta_wide=beta_wide, miss=dict(miss),
                s3=s3, s2=s2, s3_zero=s3_zero, unknown=unknown,
                declared=declared_n, inferred=inferred_n,
                flow=len(flow), heads=heads,
                f18=f18_split(labels, sites, stat))


def f18_split(labels, sites, stat):
    """F-18 의 세 갈래를 **제품 기준**으로 다시 센다.

    F-18 은 `문단이 직접 선언한 outlineLvl` 이다. 선언 경로를 끄고 추론만
    돌려 같은 자리의 수준을 구하고, 제품이 내는 수준과 견준다.

    모집단과 목차 해제는 **제품의 것을 그대로 쓴다** — `_outside_box` 를
    부르고 `blocked` 를 `labels.tocs` 에서 같은 식으로 만든다. 다시
    구현하면 두 벌이 되어 한쪽만 바뀐다.
    """
    blocked = frozenset(item.path for item in labels.tocs
                        if item.field >= 0 or item.style is not None)
    pool = _pipeline._outside_box(tuple(sites.values()))
    guess = {item.path: item.level for item in
             _headings.label(pool, stat, declared=False, inferred=True,
                             blocked=blocked)}
    now = {item.path: item.level for item in labels.headings}
    out = []
    for path, site in sites.items():
        if site.para.outline is None or path not in now:
            continue
        if path not in guess:
            out.append((path, "제목아님"))
        elif guess[path] != now[path]:
            out.append((path, "수준다름"))
        else:
            out.append((path, "일치"))
    return out


# 지시문이 든 **회의록 사례**를 결과에 싣기 위한 선택자다. 판정 분기가
# 아니라 보고 선택자이므로 인자로 받고 기본값만 둔다
CASE = "d70ca03f952b"


def _sig(sig) -> str:
    """서명을 글자로. **미상은 `?` 로 적는다** — 0 으로 적으면 측정이
    대입한 값과 문서가 선언한 0 을 가를 수 없다. 길이는 보지 않는다
    (σ3 와 σ2 를 같은 함수로 적는다)."""
    if sig is None:
        return "(없음)"
    return "(%s)" % ",".join("?" if x is None else str(x) for x in sig)


def _sk(got, key="s3"):
    """문서 하나의 S_k 표."""
    part = got[key]
    print("#### %s  [%s]" % (os.path.basename(got["path"])[:40],
                             got["group"]))
    print("   β = %s   증상 — 가 %d · 나 %d · 다 %d · 라 %d"
          % (_sig(got["beta"]), len(part["many"]), len(part["shared"]),
             len(part["inverted"]), len(part["unseen"])))
    for tier in sorted(part["buckets"]):
        sigs = part["buckets"][tier]
        print("   k=%-3d |S_k|=%-2d  %s"
              % (tier, len(sigs), " ".join(_sig(s) for s in sigs[:6])))
    for one, two, a, b in part["inverted"][:3]:
        print("   역전 k=%d %s  <  k=%d %s"
              % (one, _sig(a), two, _sig(b)))
    print()


def classify(got, key="s3") -> str:
    """문서 분류 **넷**.

    (가)·(나)는 선언이 서식에 없는 정보를 **더한** 것이므로 충돌로 세지
    않는다. 충돌은 (다) 서열 역전과 (라) 보이지 않는 선언이다.
    """
    if not got["rows"]:
        return "선언없음"
    part = got[key]
    if part["inverted"] or part["unseen"]:
        return "충돌"
    if part["many"] or part["shared"]:
        return "정보추가"
    return "일관"


def _hits(got, key="s3"):
    """증상마다 **걸린 선언 제목의 수**."""
    part = got[key]
    index = 3 if key == "s3" else 5
    many = set(part["many"])
    shared = {sig for _, _, sig in part["shared"]}
    bad = set()
    for one, two, a, b in part["inverted"]:
        bad.add((one, a))
        bad.add((two, b))
    hits = collections.Counter()
    for row in got["rows"]:
        if row[1] in many:
            hits["가"] += 1
        if row[index] in shared:
            hits["나"] += 1
        if (row[1], row[index]) in bad:
            hits["다"] += 1
    hits["라"] = len(part["unseen"])
    return hits


def _f18_ref(path):
    """`F18_list.txt` §② 의 (문서, 경로) 를 읽는다. 없으면 `None`."""
    if not path or not os.path.exists(path):
        return None
    out, on = set(), False
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("## "):
                on = line.startswith("## ② ")
                continue
            if not on:
                continue
            bits = line.split()
            if len(bits) >= 2 and bits[1].startswith("body["):
                out.add((bits[0], bits[1]))
    return out or None


def report(rows, args, broke):
    order = ("골든", "우리", "외부", "증인")
    kinds = ("선언없음", "일관", "정보추가", "충돌")
    print("# H-1 · 선언의 신뢰도 진단 (재집계)")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(rows), len(broke)))
    print("씨앗 %d · 예시 문서 %d · 예시 블록 %d"
          % (args.seed, args.docs, args.examples))
    print()
    print("σ3 = (크기, 굵음, 앞 간격 서열) · σ2 = (크기, 굵음)")
    print("간격은 `space_tier` 를 뒤집어 **클수록 두드러짐**이다.")
    print("**크기 미상은 `None` 으로 두고 ≻ 비교에서 뺀다** — 0 으로")
    print("대입하면 '가장 작다' 는 주장이 되어 (다) 를 만들어 낸다.")
    print("분류 넷 — 선언없음 / 일관 / 정보추가((가)·(나)만) / 충돌((다)∨(라))")
    miss = collections.Counter()
    for got in rows:
        miss.update(got["miss"])
    print("간격 미선언 대입 %d회 · 크기 미상 블록 %d개"
          % (miss.get("간격", 0), miss.get("크기미상", 0)))
    print()

    for key, title in (("s3", "σ3"), ("s2", "σ2")):
        print("## 1-%s. 집단별 문서 분류 — %s" % (title, title))
        print()
        print("%-6s %6s %10s %8s %10s %8s"
              % ("집단", "문서", "선언없음", "일관", "정보추가", "충돌"))
        for name in order:
            part = [g for g in rows if g["group"] == name]
            if not part:
                continue
            count = collections.Counter(classify(g, key) for g in part)
            print("%-6s %6d %10d %8d %10d %8d"
                  % (name, len(part), count["선언없음"], count["일관"],
                     count["정보추가"], count["충돌"]))
        print()

    print("## 2. 증상별 건수 · 문서 수 · 걸린 선언 제목 수")
    print()
    print("%-26s %18s %18s" % ("증상", "σ3  건수/문서/제목",
                               "σ2  건수/문서/제목"))
    per = (("(가) 한 수준, 여러 모습", "many", "가"),
           ("(나) 한 모습, 여러 수준", "shared", "나"),
           ("(다) 서열 역전", "inverted", "다"),
           ("(라) 보이지 않는 선언", "unseen", "라"))
    for title, field, tag in per:
        cells = []
        for key in ("s3", "s2"):
            count = sum(len(g[key][field]) for g in rows)
            docs = sum(1 for g in rows if g[key][field])
            hit = sum(_hits(g, key).get(tag, 0) for g in rows)
            cells.append("%d / %d / %d" % (count, docs, hit))
        print("%-26s %18s %18s" % (title, cells[0], cells[1]))
    print()
    # (다) 가 σ2 에서도 남는가 — 같은 (k, k') 쌍이 양쪽에 있는 것을 센다
    stay, stay_docs = 0, 0
    for got in rows:
        pairs3 = {(one, two) for one, two, _, _ in got["s3"]["inverted"]}
        pairs2 = {(one, two) for one, two, _, _ in got["s2"]["inverted"]}
        here = sum(1 for one, two, _, _ in got["s3"]["inverted"]
                   if (one, two) in pairs2)
        stay += here
        if here:
            stay_docs += 1
    total3 = sum(len(g["s3"]["inverted"]) for g in rows)
    print("(다) σ3 **%d건** 가운데 **같은 수준 쌍이 σ2 에서도 역전**인 것 "
          "**%d건 · %d문서**" % (total3, stay, stay_docs))
    print()

    pick = [g for g in rows if classify(g) in ("정보추가", "충돌")]
    pick.sort(key=lambda g: g["path"])
    chosen = _sample(pick, args.docs, args.seed)
    print("## 3. S_k 표 (σ3)")
    print()
    print("### 골든 4문서 — 전부 낸다")
    print()
    for got in sorted((g for g in rows if g["group"] == "골든"),
                      key=lambda g: g["path"]):
        _sk(got)
    print("### 증상이 있는 문서 %d개 — 씨앗 %d" % (len(chosen), args.seed))
    print()
    for got in chosen:
        _sk(got)

    print("## 4. (라) 보이지 않는 선언 — 예시 %d개 (σ3)" % args.examples)
    print()
    pool = [(g, row) for g in rows for row in g["s3"]["unseen"]]
    for got, row in _sample(pool, args.examples, args.seed):
        print("   %-30s %-18s k=%-3d %-16s σ3=%s β=%s"
              % (os.path.basename(got["path"])[:30], row[0], row[1],
                 row[2], _sig(row[3]), _sig(got["beta"])))
        print("      %r" % row[4])
    print()

    print("## 5. F-18 의 갈래가 (가)~(라) 에 드는 수 (σ3)")
    print()
    print("%-10s %6s %8s %8s %8s %8s"
          % ("갈래", "전수", "(가)", "(나)", "(다)", "(라)"))
    counts = collections.Counter()
    cross = collections.defaultdict(collections.Counter)
    mine = collections.defaultdict(set)
    for got in rows:
        part = got["s3"]
        many = set(part["many"])
        shared = {sig for _, _, sig in part["shared"]}
        bad = set()
        for one, two, a, b in part["inverted"]:
            bad.add((one, a))
            bad.add((two, b))
        unseen = {row[0] for row in part["unseen"]}
        where = {row[0]: (row[1], row[3]) for row in got["rows"]}
        tag = os.path.basename(got["path"])[:22]
        for path, kind in got["f18"]:
            counts[kind] += 1
            mine[kind].add((tag, path))
            if path not in where:
                continue
            tier, sig = where[path]
            if tier in many:
                cross[kind]["가"] += 1
            if sig in shared:
                cross[kind]["나"] += 1
            if (tier, sig) in bad:
                cross[kind]["다"] += 1
            if path in unseen:
                cross[kind]["라"] += 1
    for kind in ("제목아님", "수준다름", "일치"):
        print("%-10s %6d %8d %8d %8d %8d"
              % (kind, counts[kind], cross[kind]["가"], cross[kind]["나"],
                 cross[kind]["다"], cross[kind]["라"]))
    print("%-10s %6d" % ("합계", sum(counts.values())))
    print()
    ref = _f18_ref(args.f18ref)
    if ref is None:
        print("   (`--f18ref` 가 없어 기록과 대조하지 않았다)")
    else:
        print("   `F18_list.txt` §② 와 대조 — 기록 %d개" % len(ref))
        for one in sorted(mine["제목아님"] - ref):
            print("   기록에 없는 제목아님  %-24s %s" % one)
        for one in sorted(ref - mine["제목아님"]):
            print("   기록에만 있는 제목아님 %-24s %s" % one)
    print()

    print("## 6. 선언 의존도")
    print()
    print("%-6s %8s %10s %10s %8s" % ("집단", "문서", "선언만", "추론만",
                                      "섞임"))
    for name in order:
        part = [g for g in rows if g["group"] == name
                and (g["declared"] or g["inferred"])]
        if not part:
            continue
        only_d = sum(1 for g in part if g["declared"] and not g["inferred"])
        only_i = sum(1 for g in part if g["inferred"] and not g["declared"])
        print("%-6s %8d %10d %10d %8d"
              % (name, len(part), only_d, only_i,
                 len(part) - only_d - only_i))
    print()

    print("## 7. 회의록 사례 (`%s`)" % args.case)
    print()
    case = [g for g in rows if args.case in g["path"]]
    if not case:
        print("   (코퍼스에 없다)")
    for got in case:
        print("   %s" % got["path"])
        print("   β = %s · 흐름 문단 %d · 선언 %d · 추론 %d"
              % (_sig(got["beta"]), got["flow"], got["declared"],
                 got["inferred"]))
        print()
        print("   %-16s %-4s %-10s %-16s %-14s %-10s %s"
              % ("경로", "수준", "근거", "출처", "σ3", "σ2", "글자"))
        for row in got["heads"][:12]:
            print("   %-16s h%-3d %-10s %-16s %-14s %-10s %r"
                  % (row[0], row[1], row[2], row[3], _sig(row[4]),
                     _sig(shrink(row[4])), row[5]))
    print()

    print("## 부록")
    print()
    docs_u = sum(1 for g in rows if g["unknown"])
    blocks_u = sum(g["unknown"] for g in rows)
    zero3 = sum(len(g["s3_zero"]["inverted"]) for g in rows)
    zero_docs = sum(1 for g in rows if g["s3_zero"]["inverted"])
    now3 = sum(len(g["s3"]["inverted"]) for g in rows)
    now_docs = sum(1 for g in rows if g["s3"]["inverted"])
    print("크기 미상 — **%d문서 · %d블록**" % (docs_u, blocks_u))
    print("미상을 0 으로 대입하던 옛 방식의 (다) : **%d건 · %d문서**"
          % (zero3, zero_docs))
    print("미상을 비교에서 뺀 지금의 (다)        : **%d건 · %d문서**"
          % (now3, now_docs))
    print("→ 이 처리로 줄어든 (다) **%d건**" % (zero3 - now3))
    diff = [g for g in rows if g["beta"] != g["beta_wide"]]
    print("β 모집단 — **제품 `D0` 은 표 셀을 쓰지 않는다** "
          "(`stats.measure:142` 의 `not s.in_table`). 그래서 여기 흐름"
          "(body·상자 제외)이 `D0` 의 모집단과 같다.")
    print("셀을 **넣었다면** β 가 달라질 문서 **%d개** — 가상 비교이고 "
          "제품의 어느 기준값과도 대응하지 않는다." % len(diff))
    nine = sum(len(g["nine"]) for g in rows)
    print("실효값 9 를 선언 없음으로 친 블록 **%d개 · %d문서**"
          % (nine, sum(1 for g in rows if g["nine"])))
    for path, why in broke:
        print("실패 %s — %s" % (path, why))


def _sample(pool, count, seed):
    """씨앗 고정 무작위 추출. 모집단보다 많이 요구하면 전부 낸다."""
    import random
    if len(pool) <= count:
        return list(pool)
    return random.Random(seed).sample(list(pool), count)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="h1_decl")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--docs", type=int, default=5)
    ap.add_argument("--examples", type=int, default=10)
    ap.add_argument("--case", default=CASE)
    ap.add_argument("--f18ref",
                    default="05_external/results/F18_list.txt")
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
    report(rows, args, broke)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
