# -*- coding: utf-8 -*-
"""Q-165 — 제목: 추론 제목끼리 크기 순위로 수준을 줄 때의 영향 (측정 전용).

F-156 · F-116 (나). **측정 전용**이다 — 제품 · 검사기 · 정답지 · 기록 문서를
바꾸지 않는다. 갈래의 수정은 `git archive` 로 꺼낸 사본의 `dla/headings.py`
를 **메모리에서만** 고친다 — 사본의 파일도 그대로다.

    # 갈래 하나로 목록을 변환하며 판정 · 출력을 적는다
    python3 -I -B 05_external/tools/q165_levels.py dump \\
        --src <사본의 03_src> --tree <묶음 해시> --variant <갈래> \\
        <경로 목록> <적을 디렉터리>

    # 적은 것을 견주어 결과를 쓴다 — 제품을 import 하지 않는다
    python3 -I -B 05_external/tools/q165_levels.py report <작업 디렉터리> \\
        <결과 .txt> <결과 .tsv> [--review <사람 확인 목록 .md>] \\
        [--wt <convert_hashes.py 출력>] [--q164 <Q-164 사람 확인 목록 .md>]

끝값은 사용법이 틀렸거나 관문(㉠~㉥)에 걸렸을 때만 0 이 아니다. 판정은 결과
파일에 쓰고 종료 코드로 내지 않는다.

## 갈래 — `dla/headings.py` 의 메모리 수정

    plain  수정 없음 — 모듈을 다시 싣지도 않는다
    V0     수정 없음 — 아래 수정과 **같은 길**로 원문 그대로를 다시 싣는다.
           V0 = plain 이 그 길의 관문이다
    V1     D1 이 눈금 대신 **수준 키**(`_level_keys` 의 값)로 "같거나 위" 를
           가른다 — 선언 없는 문서는 크기 순위 키, 선언이 있는 문서는 눈금이라
           선언이 있는 문서는 V1 만으로 바뀌지 않는다
    V2     **선언이 있는 문서**(`grade` 의 `held` 가 비지 않음)에서 추론 후보의
           눈금을 **추론 후보끼리의 크기 순위**로 준다 — 후보 집합(`tier`
           사전)에서 선언이 아닌 것끼리 `(크기 없음, −크기, 번호 깊이 눈금)` 의
           촘촘한 순위다(가장 큰 키가 0). 크기는 B1 이 견주는 `para_size`,
           없으면 본문 크기다(`_by_size` 와 같다). 그 값이 `grade` 의 눈금(묶기 ·
           빈 절 · D1)과 `label` 의 수준을 대신한다. 선언 눈금은 그대로다
    V3     V1 + V2

같은 길: 사본의 `headings.py` 원문을 읽어 `PATCHES` 의 글을 바꾸고(바꿀 글이
원문에 **정확히 한 번** 있어야 한다 — ㉣), 원문 파일 이름으로 컴파일해
(`dont_inherit=True`) `word2md.dla.headings` 의 이름공간에 실행한다.
`pipeline._d3` 가 `_headings.grade` · `_headings.label` 을 모듈 속성으로
부르므로 다음 변환부터 새 함수가 쓰인다. 바꾼 글의 git blob 해시를
`meta.json` 과 결과 머리에 적는다. 자리와 글자(`-` 원문 · `+` 바꾼 글):

    ① V1 — `grade` 의 D1 고리
                 if after.path in tier:
        -            if tier[after.path] <= tier[item.path]:
        +            if level[after.path] <= level[item.path]:

    ② V2 — `grade` 의 후보 집합 바로 뒤 (`extra` 앞에 끼운다)
        +    if held:
        +        ranked = {}
        +        for site, _unit, _found, _key in rows:
        +            if site.path in tier and site.path not in held:
        +                size = _stats.para_size(site.para)
        +                if size is None:
        +                    size = stat.body_size
        +                ranked[site.path] = (size is None, -(size or 0),
        +                                     tier[site.path])
        +        dense = {key: index for index, key in
        +                 enumerate(sorted(set(ranked.values())))}
        +        tier.update({path: dense[key] for path, key in ranked.items()})
             extra: Dict[str, set] = {path: set() for path in tier}

    ③ V2 — `label` 이 등급의 눈금(`Grade.tier`)을 추론 제목의 눈금으로 쓴다
             inside = {item.path for item in graded if item.joined or item.why}
        +    ranked = {item.path: item.tier for item in graded
        +              if not item.declared}
        ...
                 tier, source = inferred_tier(site), "inferred"
        +        if ranked.get(site.path) is not None:
        +            tier = (ranked[site.path], tier[1])

③ 만으로는 같은 값이다 — 수정 없는 `grade` 에서 선언 아닌 후보의
`Grade.tier` 는 `inferred_tier(site)[0]` 이다. ② 의 순위를 라벨로 나르는
자리다. 근거 이름(`tier[1]` — 번호세그먼트 · 번호없음)은 그대로 둔다. 후보
집합 밖인데 확정인 문단(`Grade.tier` 없음)은 ③ 에서 지금 눈금을 받는다 —
그 수를 관문 절에 적는다.

## 사본 확인 (`q152_order.py` · `q134_pairs.py` 와 같은 규칙)

`--src` · `--tree` 는 제품을 import 하기 전에 `sys.argv` 에서 꺼낸다.

    ㉠ `--src` 가 이 저장소 안이다 — 작업 트리를 겨눴다
    ㉡ `--src` 를 git tree 객체 규칙으로 다시 센 해시가 `--tree` 와 다르다
    ㉢ import 된 `word2md` 가 `--src` 밖에서 왔다 · 끝에 적재된 `word2md.*` 가
       `--src` 밖이다
    ㉣ 바꿀 글이 원문에 한 번이 아니다
    ㉤ (report) 작업 디렉터리의 덤프끼리 문서 집합이 다르거나 `base.txt` 의
       묶음 해시 · blob 해시와 다르다
    ㉥ (report) 선언 갈래(`held` 의 수)가 갈래마다 다르다

적는 것에는 사본의 자리를 넣지 않고 다시 센 묶음 해시를 넣는다. 자리는
표준오류로만 찍는다. 목록의 상대 경로는 저장소 뿌리에서 연다.

빈 절은 검사기의 정의를 그대로 부른다 — 사본 옆에 `04_check/invariants.py`
가 있으면(`git archive <커밋> 03_src 04_check`) 그 모듈의 `_empty_sections`
· `_media` · `_done` 이다. 그 모듈은 자기 자리에서 `ROOT/03_src` 를 경로에
넣으므로 같은 사본을 가리킨다(㉢ 가 끝에 다시 본다). 없으면 세지 않는다.

## dump 가 문서마다 적는 것 (`docs.jsonl` · `md/NNNN.md` · `meta.json`)

변환은 `__main__.convert` 그대로다. `pipeline.run` · `headings.grade` ·
`lower.lower` 를 감싸 받은 값을 적기만 한다.

    sha · media    출력 글의 sha256 · 미디어(이름 + 바이트를 이름 차례로)의
                   sha256 앞 16 — `convert_hashes.py` 와 같은 값
    held           `grade` 가 받은 선언 라벨(문서 제목 포함)의 수 — 0 이면
                   "선언 없는 문서", 아니면 "선언 있는 문서"
    rows           `Labels.grades` 의 문단마다 — 경로 · 등급 · 선언 · 사유 ·
                   묶음(앞 · 뒤) · 눈금 · 라벨 수준 · 라벨 출처 · 문서 제목 ·
                   정제 태그 · 그 갈래 · 크기(`para_size`, 없으면 본문 크기) ·
                   D1 · 꼴 · 문단 머리 40자
    other          판정 행 밖 정제 노드(경로 · 태그 · 갈래 · 속성)의 해시
    rel            제목 바로 뒤(사이에 내용 없음)의 다음 제목 — (앞 출처, 뒤 출처,
                   높낮이)별 수. 아래 "관계" 를 본다
    empty          검사기의 빈 절 셈 — (빈 절, D-161 이 지킨 절, 칸 안 제목의
                   빈 절)의 머리 경로
    pages          출력의 쪽 표지 줄(`[Page_n]` · `[Page_a-b]`) 차례
    map            IR₂ 블록(맨 위와 그 안의 블록)의 `src` → 맨 위 블록의 줄 번호 ·
                   줄 수. 맨 위 블록을 E 의 규칙(`emit._BLOCK`)으로 하나씩 찍어
                   센다 — 그렇게 이은 글이 출력과 같은지(`rebuilt`)도 적는다

## 판정 — 문단 하나의 글자 (`_Q164_제목전후.md` 의 꼴)

    <정제 태그>[ h<라벨 수준>] · <등급>[·묶음앞|·묶음뒤]

등급은 **선언**(선언 문단 · 확정) · **확정**(추론) · **약함** · **약함·빈 절**
(`Grade.why = empty`) · **아님**(빈 값)이다. `h` 는 태그가 `heading` 일 때
정제 노드의 갈래(= 라벨 수준)다. **판정이 바뀐 문단** = 이 글자가 V0 와 다른
문단이다. 한 문단이 여러 갈래에 들 수 있다.

    등급 전이     다섯 등급 사이의 바뀜 — 20 칸 모두 적는다
    수준만        등급 · 묶음 · 태그가 같고 라벨 수준만 다르다
    묶음          생김(없음 → 있음) · 풀림(있음 → 없음) · 바뀜(짝 · 자리)
    빈 절 내림    생김(→ 약함·빈 절) · 풀림(약함·빈 절 →) — 등급 전이의 일부다
    태그만        등급 · 묶음 · 수준이 같고 정제 태그만 다르다

**양방향** (AGENTS §6.6) — `Labels.headings` 의 라벨로 제목이 되는 것(V0 에
없고 갈래에 있다) · 제목에서 빠지는 것 · 수준만(둘 다 있고 수준이 다르다)을
같은 표에 적는다.

## 관계 — "선언 제목 바로 뒤의 위 수준 추론 제목" (F-116 (나))

본문 흐름(`grade` 와 같다 — 본문 문단과 중첩 아닌 표를 경로의 숫자 열
차례로)에서 **최종 제목**(`Labels.headings` · 문서 제목 · 글자 없는 제목 뺌)을
머리로, 묶음이면 뒤 문단까지를 한 제목으로 둔다. 이웃한 두 제목 사이에 내용(표 ·
글자나 글자 밖 내용이 있는 비제목 문단 · 앞 제목 안의 글자 밖 내용 —
`headings._beyond_text`)이 없으면 (앞 출처, 뒤 출처, 높낮이)를 센다. 높낮이는
라벨 수준으로 — 뒤가 작으면 **위**, 같으면 **같음**, 크면 **아래**다. "선언 >
추론 위" 가 카드의 "선언 제목 바로 뒤에 그보다 위 수준의 추론 제목" 이다.

## report 가 읽는 작업 디렉터리

    base.txt           `base <커밋> <03_src 묶음> <headings.py blob>` 와
                       `old <커밋> <03_src 묶음>` 두 줄 — 셸이 `git rev-parse`
                       로 쓴다
    dump/<이름>/        plain · V0 · V1 · V2 · V3 (기준 사본) · old (Q-164 앞
                       제품 사본 · plain)

`--wt` 는 작업 트리의 제품으로 돈 `convert_hashes.py` 의 출력이다 — 목록
차례로 출력 해시 · 미디어 해시를 견준다. `--q164` 는 Q-164 의 사람 확인
목록이다 — 그 ② 표의 (문서, 블록) 집합과 앞 · 뒤 판정을 이 도구가 다시 센
것과 맞대 본다. 둘 다 없으면 그 줄을 "재지 않았다" 로 적는다.

결과 파일에는 원문 글자를 찍지 않는다 — 경로 · 블록 · 수 · 해시 · 판정
글자만이다. 원문 글자(문단 머리 · 출력 줄)는 `--review` 목록(저장소 밖)에만
쓴다. 문서 이름은 NFC 경로에서 `05_external/data/` · `/files` · `.docx` 를
떼고, 받은 코퍼스의 해시 이름은 앞 12 글자 + `…` 다 (`_Q164` 목록과 같은 꼴).
"""

from __future__ import annotations

import collections
import difflib
import hashlib
import importlib.util
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))
USAGE = ("사용법: q165_levels.py dump --src <사본의 03_src> --tree <묶음 해시> "
         "--variant <plain|V0|V1|V2|V3> <경로 목록> <적을 디렉터리>\n"
         "       q165_levels.py report <작업 디렉터리> <결과 .txt> <결과 .tsv> "
         "[--review <목록 .md>] [--wt <해시 파일>] [--q164 <목록 .md>]")
VARIANTS = ("plain", "V0", "V1", "V2", "V3")
COMPARED = ("V1", "V2", "V3")
# 하네스 · 골든 네 문서 (`00_test/*.golden.md`)
CASES = ("00_test/L1_naive_spec.docx", "00_test/L1_spec02.docx",
         "00_test/L2_complex_spec.docx", "00_test/L2_math_spec.docx")
# F-156 의 세 문서와 카드가 적은 문단 — `이웃` 은 판정을 읽는 데 쓰는 곁 문단
F156 = (("0b68e761", (("body[1]", ""), ("body[2]", "이웃"))),
        ("387919cf", (("body[7]", ""), ("body[9]", ""),
                      ("body[12]", "이웃"))),
        ("433f3bc3", (("body[8]", ""), ("body[10]", ""))))
# F-116 (나) 의 두 문서
F116 = ("b5de15e4", "df3968f8")
# 등급의 차례 — 전이 표의 행 · 열 차례다
GRADES = ("선언", "확정", "약함", "약함·빈 절", "아님")
CLASSES = ("선언 없음", "선언 있음")
SOURCES = {"declared": "선언", "inferred": "추론"}
RELATIONS = ("위", "같음", "아래")
# 쪽 표지 줄 — 인용 안의 것도 본다
PAGE_LINE = re.compile(r"^\s*(?:>\s*)*\[Page_\d+(?:-\d+)?\]\s*$")
# 사람 확인 목록 ③ 에 싣는 문서 수 — 갈래마다
REVIEW_DOCS = 30
HEAD = 40

# ── 메모리 수정 — 위 머리말의 ① ② ③ 과 같은 글이다 ──────────────────────
_D1_OLD = ("            if after.path in tier:\n"
           "                if tier[after.path] <= tier[item.path]:\n")
_D1_NEW = ("            if after.path in tier:\n"
           "                if level[after.path] <= level[item.path]:\n")
_RANK_OLD = "    extra: Dict[str, set] = {path: set() for path in tier}\n"
_RANK_NEW = (
    "    if held:\n"
    "        ranked = {}\n"
    "        for site, _unit, _found, _key in rows:\n"
    "            if site.path in tier and site.path not in held:\n"
    "                size = _stats.para_size(site.para)\n"
    "                if size is None:\n"
    "                    size = stat.body_size\n"
    "                ranked[site.path] = (size is None, -(size or 0),\n"
    "                                     tier[site.path])\n"
    "        dense = {key: index for index, key in\n"
    "                 enumerate(sorted(set(ranked.values())))}\n"
    "        tier.update({path: dense[key] for path, key in ranked.items()})\n"
    + _RANK_OLD)
_INSIDE_OLD = ("    inside = {item.path for item in graded "
               "if item.joined or item.why}\n")
_INSIDE_NEW = (_INSIDE_OLD
               + "    ranked = {item.path: item.tier for item in graded\n"
                 "              if not item.declared}\n")
_LABEL_OLD = '            tier, source = inferred_tier(site), "inferred"\n'
_LABEL_NEW = (_LABEL_OLD
              + "            if ranked.get(site.path) is not None:\n"
                "                tier = (ranked[site.path], tier[1])\n")
PATCHES = {
    "V0": (),
    "V1": ((_D1_OLD, _D1_NEW),),
    "V2": ((_RANK_OLD, _RANK_NEW), (_INSIDE_OLD, _INSIDE_NEW),
           (_LABEL_OLD, _LABEL_NEW)),
}
PATCHES["V3"] = PATCHES["V1"] + PATCHES["V2"]

# `rows` 의 열 — dump 가 쓰고 report 가 읽는다
ROW = ("path", "grade", "declared", "why", "joins", "joined", "tier", "level",
       "source", "title", "tag", "detail", "size", "d1", "cls", "text")


# ── 공통 ─────────────────────────────────────────────────────────────────


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q152_order.py` 의 것과 같다. `__pycache__` 는 import 가 만드는 것이라
    뺀다.
    """
    entries = []
    for name in os.listdir(path):
        if name == "__pycache__":
            continue
        full = os.path.join(path, name)
        if os.path.isdir(full):
            entries.append((name + "/", b"40000", name,
                            bytes.fromhex(tree_hash(full))))
            continue
        with open(full, "rb") as handle:
            data = handle.read()
        mode = b"100755" if os.stat(full).st_mode & 0o100 else b"100644"
        entries.append((name, mode, name,
                        hashlib.sha1(b"blob %d\0" % len(data) + data).digest()))
    entries.sort(key=lambda entry: entry[0].encode("utf-8"))
    body = b"".join(mode + b" " + name.encode("utf-8") + b"\0" + digest
                    for _, mode, name, digest in entries)
    return hashlib.sha1(b"tree %d\0" % len(body) + body).hexdigest()


def blob_hash(text: str) -> str:
    """글의 git blob 해시 — `git rev-parse <커밋>:<파일>` 과 같은 규칙."""
    data = text.encode("utf-8")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _short(path: str) -> str:
    """결과에 적는 문서 이름 — `_Q164_제목전후.md` 와 같은 꼴."""
    path = _nfc(path)
    if path.startswith("05_external/data/"):
        path = path[len("05_external/data/"):]
    path = path.replace("/files/", "/")
    if path.endswith(".docx"):
        path = path[:-len(".docx")]
    head, name = os.path.split(path)
    if re.fullmatch(r"[0-9a-f]{64}", name):
        name = name[:12] + "…"
    return head + "/" + name if head else name


def _print_of(paths) -> str:
    """목록의 지문 — NFC 경로를 차례로 이은 글의 sha256 앞 16 글자.

    `q152_order._print_of` 와 같다 — 목록 파일의 자리 · 차례 · NFC/NFD 에
    기대지 않는다.
    """
    joined = "\n".join(sorted(_nfc(p) for p in paths))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:16]


def _paths(listfile: str):
    with open(listfile, encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle if line.strip()]


def _take(argv, names):
    """`names` 의 값을 꺼낸다 — (이름 → 값, 나머지 인자)."""
    found, rest, index = {}, [], 0
    while index < len(argv):
        if argv[index] in names and index + 1 < len(argv):
            found[argv[index]] = argv[index + 1]
            index += 2
            continue
        rest.append(argv[index])
        index += 1
    return found, rest


def _copy(src, tree):
    """사본인지 확인한다 (㉠ ㉡) — (실제 자리, 다시 센 묶음 해시)."""
    if not src or not tree or not os.path.isdir(os.path.join(src, "word2md")):
        raise SystemExit(USAGE)
    src = os.path.realpath(src)
    if src == ROOT or src.startswith(ROOT + os.sep):
        raise SystemExit("㉠ 사본이 저장소 안이다 — git archive 사본을 겨눈다: "
                         + src)
    got = tree_hash(src)
    if len(tree) < 7 or not got.startswith(tree.lower()):
        raise SystemExit("㉡ 묶음 해시 %s 가 %s 와 다르다" % (got, tree))
    return src, got


def _modules_inside(src: str) -> None:
    """㉢ — 적재된 `word2md.*` 가 모두 사본 안인가."""
    for name, module in sorted(sys.modules.items()):
        if name == "word2md" or name.startswith("word2md."):
            where = getattr(module, "__file__", None)
            if where and not os.path.realpath(where).startswith(src + os.sep):
                raise SystemExit("㉢ 사본 밖의 모듈: %s %s" % (name, where))


def patched(text: str, variant: str) -> str:
    """원문에 갈래의 수정을 넣은 글. 바꿀 글이 한 번이 아니면 멈춘다 (㉣)."""
    for old, new in PATCHES[variant]:
        count = text.count(old)
        if count != 1:
            raise SystemExit("㉣ %s — 바꿀 글이 %d 번 있다 (한 번이어야 한다)"
                             % (variant, count))
        text = text.replace(old, new)
    return text


def _head(text: str) -> str:
    return text.strip()[:HEAD]


# ── dump ─────────────────────────────────────────────────────────────────


def _checker(src: str):
    """사본 옆의 `04_check/invariants.py` — 없으면 `None`."""
    path = os.path.join(os.path.dirname(src), "04_check", "invariants.py")
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location("q165_invariants", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _nested(block):
    """IR₂ 블록과 그 안의 블록 — 인용 · 목록 · 항목 · 이은 블록 안으로."""
    yield block
    for name in ("blocks", "items"):
        for child in getattr(block, name, ()) or ():
            yield from _nested(child)
    inner = getattr(block, "inner", None)
    if inner is not None:
        yield from _nested(inner)


def _relations(sites, tsites, labels, headings, site_type) -> dict:
    """제목 바로 뒤(사이에 내용 없음)의 다음 제목 — (앞 출처, 뒤 출처,
    높낮이)별 수. 머리말 "관계" 의 정의다."""
    flow = sorted([(headings._order(one.path), one) for one in sites
                   if one.container == "body"]
                  + [(headings._order(one.path), one) for one in tsites
                     if not one.nested], key=lambda entry: entry[0])
    items = [item for _, item in flow]
    at = {item.path: index for index, item in enumerate(items)}
    mark = {item.path: item for item in labels.headings if not item.title}
    joins = {item.path: item.joins for item in labels.grades if item.joins}
    heads = []
    for index, item in enumerate(items):
        if (not isinstance(item, site_type) or item.path not in mark
                or not item.text.strip()):
            continue
        heads.append((index, at.get(joins.get(item.path, ""), index),
                      mark[item.path]))
    covered = set()
    for start, end, _ in heads:
        covered.update(range(start, end + 1))
    full = [not isinstance(item, site_type)
            or (index not in covered
                and (bool(item.text.strip())
                     or headings._beyond_text(item.para.inlines)))
            for index, item in enumerate(items)]
    prefix = [0]
    for flag in full:
        prefix.append(prefix[-1] + flag)
    out = collections.Counter()
    for pos in range(len(heads) - 1):
        _, end, one = heads[pos]
        start, _, two = heads[pos + 1]
        if (headings._beyond_text(items[end].para.inlines)
                or prefix[start] - prefix[end + 1] > 0):
            continue
        if two.level < one.level:
            rel = "위"
        elif two.level == one.level:
            rel = "같음"
        else:
            rel = "아래"
        out["%s>%s %s" % (SOURCES[one.source], SOURCES[two.source], rel)] += 1
    return dict(sorted(out.items()))


def dump(argv) -> int:
    """갈래 하나로 목록을 변환하며 판정과 출력을 적는다."""
    opts, rest = _take(argv[2:], ("--src", "--tree", "--variant"))
    variant = opts.get("--variant")
    if variant not in VARIANTS or len(rest) != 2:
        raise SystemExit(USAGE)
    src, tree = _copy(opts.get("--src"), opts.get("--tree"))
    listfile, target = rest
    sys.path.insert(0, src)
    import word2md                                       # noqa: E402
    where = os.path.realpath(list(word2md.__path__)[0])
    if not where.startswith(src + os.sep):
        raise SystemExit("㉢ word2md 가 사본이 아닌 곳에서 왔다: %s" % where)
    sys.stderr.write("word2md <- %s (__file__ %s — 이름공간 패키지)\n"
                     "03_src 묶음 %s · 갈래 %s\n"
                     % (where, word2md.__file__, tree, variant))
    from word2md import emit, lower                      # noqa: E402
    from word2md.__main__ import convert                 # noqa: E402
    from word2md.dla import headings, pipeline           # noqa: E402
    from word2md.dla import stats as dla_stats           # noqa: E402
    from word2md.dla.walk import Site                    # noqa: E402

    with open(headings.__file__, encoding="utf-8") as handle:
        original = handle.read()
    text = original
    if variant != "plain":
        text = patched(original, variant)
        exec(compile(text, headings.__file__, "exec", dont_inherit=True),
             headings.__dict__)
    checker = _checker(src)
    _modules_inside(src)
    sys.stderr.write("headings.__file__ %s · blob %s → %s · 빈 절 셈 %s\n"
                     % (os.path.realpath(headings.__file__),
                        blob_hash(original), blob_hash(text),
                        "있음" if checker is not None else "없음"))

    seen = {}
    inner = {"run": pipeline.run, "grade": headings.grade,
             "lower": lower.lower}

    def run_spy(doc, *args, **kwargs):
        labels = inner["run"](doc, *args, **kwargs)
        seen["doc"], seen["labels"] = doc, labels
        return labels

    def grade_spy(doc, scope, sites, tsites, stat, labels, **kwargs):
        seen["scope"], seen["sites"], seen["tsites"] = scope, sites, tsites
        seen["held"] = sum(1 for item in labels if item.source == "declared")
        return inner["grade"](doc, scope, sites, tsites, stat, labels,
                              **kwargs)

    def lower_spy(doc, result, pen):
        seen["ir2"] = inner["lower"](doc, result, pen)
        return seen["ir2"]

    pipeline.run = run_spy
    headings.grade = grade_spy
    lower.lower = lower_spy

    names = _paths(listfile)
    os.makedirs(os.path.join(target, "md"), exist_ok=True)
    failed = unbuilt = 0
    with open(os.path.join(target, "docs.jsonl"), "w", encoding="utf-8",
              newline="\n") as out:
        for index, name in enumerate(names):
            full = name if os.path.isabs(name) else os.path.join(ROOT, name)
            seen.clear()
            row = {"i": index, "path": _nfc(name)}
            with open(full, "rb") as handle:
                row["bytes"] = hashlib.sha256(handle.read()).hexdigest()[:16]
            try:
                markdown, blobs = convert(full)
            except Exception as exc:                     # noqa: BLE001
                failed += 1
                row["error"] = type(exc).__name__
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
                continue
            doc, labels = seen["doc"], seen["labels"]
            row["sha"] = hashlib.sha256(markdown.encode("utf-8")).hexdigest()
            row["media"] = hashlib.sha256(
                b"".join(k.encode("utf-8") + v
                         for k, v in sorted(blobs.items()))).hexdigest()[:16]
            row["held"] = seen["held"]
            body = labels.stats.body_size
            row["body"] = body
            scope = {site.path: site for site in seen["scope"]}
            marks = {item.path: item for item in labels.headings}
            nodes = {node.path: node for node in labels.refined}
            rows = []
            for item in labels.grades:
                site = scope[item.path]
                size = dla_stats.para_size(site.para)
                if size is None:
                    size = body
                mark = marks.get(item.path)
                node = nodes.get(item.path)
                rows.append([
                    item.path, item.grade, int(item.declared), item.why,
                    item.joins, item.joined, item.tier,
                    None if mark is None else mark.level,
                    "" if mark is None else mark.source,
                    int(mark is not None and mark.title),
                    "" if node is None else node.tag,
                    "" if node is None else node.detail,
                    size, int("D1" in item.signals), item.cls,
                    _head(site.text)])
            row["rows"] = rows
            graded = {item.path for item in labels.grades}
            row["unlisted"] = sorted(path for path in marks
                                     if path not in graded)
            rest_nodes = sorted("%s\t%s\t%s\t%r" % (node.path, node.tag,
                                                    node.detail, node.attrs)
                                for node in labels.refined
                                if node.path not in graded)
            row["other"] = hashlib.sha256(
                "\n".join(rest_nodes).encode("utf-8")).hexdigest()[:16]
            row["rel"] = _relations(seen["sites"], seen["tsites"], labels,
                                    headings, Site)
            if checker is not None:
                empty, kept, cells = checker._empty_sections(
                    checker._done(doc, labels).tree, checker._media(doc))
                row["empty"] = [list(empty), list(kept), list(cells)]
            row["pages"] = [line for line in markdown.split("\n")
                            if PAGE_LINE.match(line)]
            table, rebuilt, line = [], [], 1
            for block in seen["ir2"].blocks:
                shown = emit._BLOCK[type(block)](block)
                if not shown.strip():
                    continue
                count = shown.count("\n") + 1
                for one in _nested(block):
                    if getattr(one, "src", ""):
                        table.append([one.src, line, count])
                rebuilt.extend((shown, ""))
                line += count + 1
            while rebuilt and not rebuilt[-1].strip():
                rebuilt.pop()
            row["rebuilt"] = int("\n".join(rebuilt) + "\n" == markdown)
            unbuilt += 1 - row["rebuilt"]
            row["map"] = table
            with open(os.path.join(target, "md", "%04d.md" % index), "w",
                      encoding="utf-8", newline="\n") as handle:
                handle.write(markdown)
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            if (index + 1) % 50 == 0:
                sys.stderr.write("  … %d/%d\n" % (index + 1, len(names)))
    _modules_inside(src)
    diff = list(difflib.unified_diff(
        original.splitlines(), text.splitlines(),
        "a/03_src/word2md/dla/headings.py",
        "b/03_src/word2md/dla/headings.py", n=2, lineterm=""))
    meta = {"variant": variant, "tree": tree,
            "headings_blob": blob_hash(original),
            "patched_blob": blob_hash(text), "diff": diff,
            "docs": len(names), "print": _print_of(names),
            "failed": failed, "unbuilt": unbuilt,
            "empty": checker is not None}
    with open(os.path.join(target, "meta.json"), "w", encoding="utf-8",
              newline="\n") as handle:
        handle.write(json.dumps(meta, ensure_ascii=False, sort_keys=True)
                     + "\n")
    sys.stderr.write("문서 %d · 실패 %d · 이은 글이 출력과 다름 %d → %s\n"
                     % (len(names), failed, unbuilt, target))
    return 0


# ── report ───────────────────────────────────────────────────────────────


def _load(work: str, name: str):
    """덤프 하나 — (meta, NFC 경로 → 문서 행). 행마다 판정 행을 사전으로."""
    folder = os.path.join(work, "dump", name)
    with open(os.path.join(folder, "meta.json"), encoding="utf-8") as handle:
        meta = json.load(handle)
    docs = {}
    with open(os.path.join(folder, "docs.jsonl"), encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            row["by"] = {one[0]: dict(zip(ROW, one))
                         for one in row.get("rows", ())}
            docs[row["path"]] = row
    meta["folder"] = folder
    return meta, docs


def _word(row) -> str:
    """등급 글자 — 선언 · 확정 · 약함 · 약함·빈 절 · 아님."""
    if row["grade"] == "confirmed":
        return "선언" if row["declared"] else "확정"
    if row["grade"] == "weak":
        return "약함·빈 절" if row["why"] == "empty" else "약함"
    return "아님"


def judge(row) -> str:
    """판정 글자 — 머리말 "판정" 의 꼴."""
    if row is None:
        return "(없음)"
    head = row["tag"] or "-"
    if row["tag"] == "heading":
        head += " h%s" % row["detail"]
    word = _word(row)
    if row["joins"]:
        word += "·묶음앞"
    elif row["joined"]:
        word += "·묶음뒤"
    return "%s · %s" % (head, word)


def _join_key(row):
    if row["joins"]:
        return ("앞", row["joins"])
    if row["joined"]:
        return ("뒤", row["joined"])
    return ("", "")


def _order_key(path: str):
    """문서 차례 — 경로의 숫자 열, 같으면 경로 글자."""
    return (tuple(int(x) for x in re.findall(r"\d+", path)), path)


def _markdown(meta, row) -> str:
    with open(os.path.join(meta["folder"], "md", "%04d.md" % row["i"]),
              encoding="utf-8") as handle:
        return handle.read()


def _hunks(old: str, new: str):
    """쪽 표지 줄을 뺀 두 출력의 바뀐 자리 — (지운 줄, 더한 줄) 열.

    같은 머리 · 꼬리 줄을 먼저 떼고 가운데만 `difflib` 로 견준다 — 긴 문서에서
    줄 맞춤이 느려지지 않게 한다. 결과는 결정적이다.
    """
    one = [line for line in old.split("\n") if not PAGE_LINE.match(line)]
    two = [line for line in new.split("\n") if not PAGE_LINE.match(line)]
    head = 0
    while head < min(len(one), len(two)) and one[head] == two[head]:
        head += 1
    tail = 0
    while (tail < min(len(one), len(two)) - head
           and one[-1 - tail] == two[-1 - tail]):
        tail += 1
    one, two = one[head:len(one) - tail], two[head:len(two) - tail]
    matcher = difflib.SequenceMatcher(None, one, two, autojunk=False)
    return [(one[i1:i2], two[j1:j2])
            for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal"]


def _reason(zero, other) -> str:
    """판정이 바뀐 문단의 까닭 — 문단 자신의 값에서 기계적으로."""
    parts = []
    if zero["d1"] != other["d1"]:
        parts.append("D1 켜짐" if other["d1"] else "D1 꺼짐")
    if zero["tier"] != other["tier"]:
        parts.append("눈금 %s → %s" % (zero["tier"], other["tier"]))
    if _join_key(zero) != _join_key(other):
        if not _join_key(zero)[0]:
            parts.append("묶음 생김")
        elif not _join_key(other)[0]:
            parts.append("묶음 풀림")
        else:
            parts.append("묶음 바뀜")
    if (zero["why"] == "empty") != (other["why"] == "empty"):
        parts.append("빈 절 내림 생김" if other["why"] == "empty"
                     else "빈 절 내림 풀림")
    if not parts:
        parts.append("이웃 판정의 연쇄")
    return " · ".join(parts)


def _shape(line: str) -> str:
    """출력 줄의 꼴 — 원문 글자 없이."""
    found = re.match(r"^(#+) ", line)
    if found:
        return "`%s …`" % found.group(1)
    text = line.strip()
    if text.startswith("**") and text.endswith("**") and len(text) > 4:
        return "`**…**`"
    if not text:
        return "빈 줄"
    return "본문 줄"


def _line_of(meta, doc, path: str):
    """경로가 낸 출력의 첫 줄 — 없으면 `None`."""
    for src, line, _count in doc.get("map", ()):
        if src == path:
            return _markdown(meta, doc).split("\n")[line - 1]
    return None


def _cell(text: str) -> str:
    """사람 확인 목록 표 칸의 글자 — 탭 · 줄바꿈 · `|` · 백틱을 바꾼다."""
    return (text.replace("\t", "⇥").replace("\n", "↵").replace("|", "\\|")
            .replace("`", "ˋ"))


def _parse_q164(path: str):
    """Q-164 사람 확인 목록의 ② 표 — (문서, 블록) → (앞, 뒤)."""
    out = {}
    inside = False
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("## ② "):
                inside = True
                continue
            if inside and line.startswith("## "):
                break
            cells = [cell.strip() for cell in line.strip().split(" | ")]
            if inside and len(cells) >= 6 and cells[0].lstrip("| ").isdigit():
                out[(cells[1], cells[2])] = (cells[3], cells[4])
    return out


class _Tally:
    """갈래 × 선언 갈래의 셈. 칸을 비우지 않는다."""

    def __init__(self):
        self.count = collections.Counter()

    def add(self, name: str, variant: str, klass: str, value: int = 1):
        self.count[(name, variant, klass)] += value

    def row(self, name: str, variants=COMPARED) -> str:
        cells = []
        for variant in variants:
            for klass in CLASSES:
                cells.append(str(self.count[(name, variant, klass)]))
        return "| %s | %s |" % (name, " | ".join(cells))


def report(argv) -> int:
    """덤프를 견주어 결과 파일 · 사람 확인 목록을 쓴다."""
    opts, rest = _take(argv[2:], ("--review", "--wt", "--q164"))
    if len(rest) != 3:
        raise SystemExit(USAGE)
    work, out_txt, out_tsv = rest
    base = {}
    with open(os.path.join(work, "base.txt"), encoding="utf-8") as handle:
        for line in handle:
            parts = line.split()
            if parts:
                base[parts[0]] = parts[1:]
    dumps = {name: _load(work, name) for name in VARIANTS + ("old",)}

    # ── 관문 ㉤ ㉥ ──
    paths = sorted(dumps["V0"][1])
    for name, (meta, docs) in dumps.items():
        if sorted(docs) != paths:
            raise SystemExit("㉤ %s 의 문서 집합이 V0 와 다르다" % name)
        want = base["old" if name == "old" else "base"][1]
        if meta["tree"] != want:
            raise SystemExit("㉤ %s 의 묶음 해시 %s ≠ base.txt %s"
                             % (name, meta["tree"], want))
    if dumps["V0"][0]["patched_blob"] != base["base"][2]:
        raise SystemExit("㉤ V0 의 headings.py blob 이 base.txt 와 다르다")
    names = {path: _short(path) for path in paths}
    if len(set(names.values())) != len(paths):
        raise SystemExit("문서 이름이 겹친다")
    zero_meta, zero = dumps["V0"]
    klass = {}
    for path in paths:
        held = {dumps[name][1][path].get("held") for name in VARIANTS}
        if len(held) != 1:
            raise SystemExit("㉥ %s 의 선언 갈래가 갈래마다 다르다" % path)
        klass[path] = CLASSES[1] if zero[path].get("held") else CLASSES[0]

    lines = []
    tsv = ["\t".join(("갈래", "문서", "블록", "선언 갈래", "V0 판정",
                      "갈래 판정", "크기", "눈금 V0", "눈금 갈래", "까닭"))]
    emit_line = lines.append

    total = len(paths)
    in_test = sum(1 for path in paths if path.startswith("00_test/"))
    counts = collections.Counter(klass.values())
    emit_line("# Q-165 — 제목: 추론 제목끼리 크기 순위로 수준을 줄 때의 영향 "
              "(측정 전용 · F-156 · F-116 (나))")
    emit_line("")
    emit_line("기준 커밋 %s · 03_src 묶음 %s (도구가 사본을 git tree 규칙으로 "
              "다시 세어 같음을 확인했다)" % (base["base"][0], base["base"][1]))
    emit_line("Q-164 앞 제품 — 커밋 %s · 03_src 묶음 %s (④ 의 \"Q-164 앞 "
              "판정\")" % (base["old"][0], base["old"][1]))
    emit_line("`dla/headings.py` — 원문 blob %s · 메모리 수정 뒤 blob: %s"
              % (base["base"][2], " · ".join(
                  "%s %s" % (name, dumps[name][0]["patched_blob"])
                  for name in ("V0",) + COMPARED)))
    emit_line("목록 — 경로 %d (00_test %d · 05_external %d) · 지문 %s · "
              "선언 없는 문서 %d · 선언 있는 문서 %d"
              % (total, in_test, total - in_test, zero_meta["print"],
                 counts[CLASSES[0]], counts[CLASSES[1]]))
    emit_line("변환 실패 — " + " · ".join(
        "%s %d" % ("Q-164 앞" if name == "old" else name,
                   dumps[name][0]["failed"])
        for name in VARIANTS + ("old",)))
    emit_line("블록을 하나씩 찍어 이은 글이 출력과 다른 문서 — " + " · ".join(
        "%s %d" % ("Q-164 앞" if name == "old" else name,
                   dumps[name][0]["unbuilt"])
        for name in VARIANTS + ("old",)))
    emit_line("도구 05_external/tools/q165_levels.py — 갈래의 수정 · 셈의 "
              "정의는 그 머리말. 수는 모두 **경로** 기준이다. 선언 갈래 = "
              "`grade` 가 받은 선언 라벨(문서 제목 포함)이 0 이면 선언 없음")
    emit_line("")

    # ── 0. 관문 ──
    emit_line("## 0. 관문")
    emit_line("")
    plain = dumps["plain"][1]
    same_out = sum(1 for path in paths
                   if plain[path].get("sha") == zero[path].get("sha")
                   and plain[path].get("media") == zero[path].get("media"))
    same_rows = sum(1 for path in paths
                    if plain[path].get("rows") == zero[path].get("rows"))
    emit_line("- V0 = 수정 없는 사본(plain) — 출력 · 미디어 해시가 같은 문서 "
              "%d/%d · 판정 행이 같은 문서 %d/%d" % (same_out, total,
                                                   same_rows, total))
    if opts.get("--wt"):
        with open(opts["--wt"], encoding="utf-8") as handle:
            wt = [line.rstrip("\n") for line in handle if line.strip()]
        raw = sorted(dumps["plain"][1].values(), key=lambda row: row["i"])
        same = 0
        for line, row in zip(wt, raw):
            fields = line.split()
            if (len(fields) >= 4 and fields[-3] == row.get("sha", "")[:32]
                    and fields[-2] == row.get("media")):
                same += 1
        emit_line("- 작업 트리 제품(`convert_hashes.py` — `ROOT/03_src`) = 사본 "
                  "— 출력 · 미디어 해시가 같은 문서 %d/%d (줄 %d)"
                  % (same, total, len(wt)))
    else:
        emit_line("- 작업 트리 제품과의 대조 — 재지 않았다")
    v1_held = sum(1 for path in paths if klass[path] == CLASSES[1]
                  and dumps["V1"][1][path].get("sha") != zero[path].get("sha"))
    v2_none = sum(1 for path in paths if klass[path] == CLASSES[0]
                  and dumps["V2"][1][path].get("sha") != zero[path].get("sha"))
    emit_line("- V1 이 선언 있는 문서의 출력을 바꾼 문서 %d · V2 가 선언 없는 "
              "문서의 출력을 바꾼 문서 %d (둘 다 0 이어야 한다 — 수정의 갈래)"
              % (v1_held, v2_none))
    v3_ok = sum(1 for path in paths
                if dumps["V3"][1][path].get("rows")
                == dumps["V1" if klass[path] == CLASSES[0] else "V2"][1][
                    path].get("rows")
                and dumps["V3"][1][path].get("sha")
                == dumps["V1" if klass[path] == CLASSES[0] else "V2"][1][
                    path].get("sha"))
    emit_line("- V3 = V1(선언 없는 문서) · V2(선언 있는 문서) — 출력 해시와 판정 "
              "행이 같은 문서 %d/%d" % (v3_ok, total))
    for name in ("V0",) + COMPARED:
        outside = sum(1 for path in paths for row in
                      dumps[name][1][path]["by"].values()
                      if row["grade"] == "confirmed" and not row["declared"]
                      and row["tier"] is None)
        moved = sum(1 for path in paths
                    if dumps[name][1][path].get("other")
                    != zero[path].get("other"))
        unlisted = sum(len(dumps[name][1][path].get("unlisted", ()))
                       for path in paths)
        emit_line("- %s — 확정인데 후보 집합 밖(눈금 없음)인 추론 문단 %d · "
                  "판정 행 밖 정제 노드가 V0 와 다른 문서 %d · 판정 행에 없는 "
                  "제목 라벨 %d" % (name, outside, moved, unlisted))
    emit_line("")

    # ── 0′. 메모리 수정 ──
    emit_line("## 0′. 메모리 수정 — `dla/headings.py` 의 diff")
    emit_line("")
    emit_line("도구 머리말 ① ② ③ 과 같은 글이다. 원문은 기준 사본의 파일이고 "
              "줄 번호는 그 파일의 것이다 (dump 가 `meta.json` 에 적은 diff).")
    emit_line("")
    for name in COMPARED:
        meta = dumps[name][0]
        removed = sum(1 for one in meta["diff"][2:]
                      if one.startswith("-"))
        added = sum(1 for one in meta["diff"][2:] if one.startswith("+"))
        emit_line("### %s — 지운 줄 %d · 더한 줄 %d" % (name, removed, added))
        emit_line("")
        for one in meta["diff"]:
            emit_line(("    " + one).rstrip())
        emit_line("")

    # ── 1. 목록 전체 ──
    tally = _Tally()
    totals = collections.Counter()
    changed_docs = {name: [] for name in COMPARED}
    for name in COMPARED:
        docs = dumps[name][1]
        for path in paths:
            row, other, kind = zero[path], docs[path], klass[path]
            out_changed = (row.get("sha") != other.get("sha")
                           or row.get("media") != other.get("media"))
            page_changed = row.get("pages") != other.get("pages")
            paras = []
            for path_p in sorted(row["by"], key=_order_key):
                one, two = row["by"][path_p], other["by"].get(path_p)
                if two is None or judge(one) != judge(two):
                    paras.append((path_p, one, two))
            hunks = []
            if out_changed:
                tally.add("출력이 바뀐 문서", name, kind)
                hunks = _hunks(_markdown(zero_meta, row),
                               _markdown(dumps[name][0], other))
                if not hunks:
                    tally.add("쪽 표지 줄만 바뀐 문서", name, kind)
            if page_changed:
                tally.add("쪽 표지 줄이 바뀐 문서", name, kind)
            if paras:
                tally.add("판정이 바뀐 문단이 있는 문서", name, kind)
            tally.add("판정이 바뀐 문단", name, kind, len(paras))
            for path_p, one, two in paras:
                if two is None:
                    continue
                if _word(one) != _word(two):
                    tally.add("등급 %s → %s" % (_word(one), _word(two)),
                              name, kind)
                if (_word(one) == _word(two)
                        and _join_key(one) == _join_key(two)
                        and one["tag"] == two["tag"]
                        and one["level"] != two["level"]):
                    tally.add("수준만", name, kind)
                if _join_key(one) != _join_key(two):
                    if not _join_key(one)[0]:
                        tally.add("묶음 생김", name, kind)
                    elif not _join_key(two)[0]:
                        tally.add("묶음 풀림", name, kind)
                    else:
                        tally.add("묶음 바뀜", name, kind)
                if (one["why"] == "empty") != (two["why"] == "empty"):
                    tally.add("빈 절 내림 생김" if two["why"] == "empty"
                              else "빈 절 내림 풀림", name, kind)
                if (_word(one) == _word(two)
                        and _join_key(one) == _join_key(two)
                        and one["level"] == two["level"]
                        and one["tag"] != two["tag"]):
                    tally.add("태그만", name, kind)
                tsv.append("\t".join((
                    name, names[path], path_p, kind, judge(one), judge(two),
                    str(one["size"]), str(one["tier"]), str(two["tier"]),
                    _reason(one, two))))
            for path_p, one in row["by"].items():
                two = other["by"].get(path_p)
                if two is None:
                    continue
                had = one["level"] is not None
                has = two["level"] is not None
                if has and not had:
                    tally.add("제목이 되는 것", name, kind)
                elif had and not has:
                    tally.add("제목에서 빠지는 것", name, kind)
                elif had and has and one["level"] != two["level"]:
                    tally.add("수준만 (제목 라벨)", name, kind)
                if one["tier"] != two["tier"] and judge(one) == judge(two):
                    tally.add("눈금만 바뀐 후보 (판정 그대로)", name, kind)
            if out_changed or paras:
                changed_docs[name].append((path, paras, hunks, page_changed,
                                           out_changed))

    for name in ("V0",) + COMPARED:
        for path in paths:
            kind = klass[path]
            for one in dumps[name][1][path]["by"].values():
                if one["level"] is not None and not one["title"]:
                    totals[(name, kind,
                            SOURCES[one["source"]] + " 제목")] += 1
                if _word(one) in ("약함", "약함·빈 절"):
                    totals[(name, kind, _word(one))] += 1
                if one["joins"]:
                    totals[(name, kind, "묶음")] += 1

    emit_line("## 1. %d경로 — 갈래마다 V0 와 견준다 (선언 없는 문서 %d · "
              "선언 있는 문서 %d)" % (total, counts[CLASSES[0]],
                                      counts[CLASSES[1]]))
    emit_line("")
    emit_line("한 문단이 여러 줄에 들 수 있다. \"판정이 바뀐 문단\" 은 판정 "
              "글자가 V0 와 다른 문단의 수다. \"쪽 표지 줄만 바뀐 문서\" 는 "
              "출력은 바뀌었는데 쪽 표지 줄을 빼면 같은 문서다.")
    emit_line("")
    header = ["셈"] + ["%s %s" % (name, kind.split()[1])
                      for name in COMPARED for kind in CLASSES]
    emit_line("| %s |" % " | ".join(header))
    emit_line("|%s" % ("---|" * len(header)))
    rows_names = ["출력이 바뀐 문서", "쪽 표지 줄이 바뀐 문서",
                  "쪽 표지 줄만 바뀐 문서", "판정이 바뀐 문단이 있는 문서",
                  "판정이 바뀐 문단", "제목이 되는 것", "제목에서 빠지는 것",
                  "수준만 (제목 라벨)"]
    rows_names += ["등급 %s → %s" % (one, two) for one in GRADES
                   for two in GRADES if one != two]
    rows_names += ["수준만", "묶음 생김", "묶음 풀림", "묶음 바뀜",
                   "빈 절 내림 생김", "빈 절 내림 풀림", "태그만",
                   "눈금만 바뀐 후보 (판정 그대로)"]
    for one in rows_names:
        emit_line(tally.row(one))
    emit_line("")
    emit_line("총수 — 판정 행에서 센 것 (V0 → 갈래). 제목은 문서 제목을 뺀 "
              "`Labels.headings`")
    emit_line("")
    emit_line("| 총수 | 선언 갈래 | V0 | V1 | V2 | V3 |")
    emit_line("|---|---|---|---|---|---|")
    for what in ("추론 제목", "선언 제목", "약함", "약함·빈 절", "묶음"):
        for kind in CLASSES:
            emit_line("| %s | %s | %d | %d | %d | %d |" % (
                what, kind, totals[("V0", kind, what)],
                totals[("V1", kind, what)], totals[("V2", kind, what)],
                totals[("V3", kind, what)]))
    emit_line("")

    # ── 2. F-156 ──
    emit_line("## 2. F-156 세 문서 — 갈래마다 판정 · 출력 줄의 꼴")
    emit_line("")
    emit_line("판정 글자는 머리말의 꼴. 출력 줄의 꼴은 그 문단이 낸 IR₂ 블록의 첫 "
              "줄(`#` 수 · 굵은 줄 `**…**` · 본문 줄)이다 — 묶음의 뒤 문단은 "
              "앞 문단의 줄에 든다(\"앞 줄에 이음\"). 원문 글자는 사람 확인 "
              "목록에만 있다.")
    emit_line("")
    emit_line("| 문서 | 블록 | 크기 | 본문 크기 | 선언 갈래 | 갈래 | 판정 | 눈금 "
              "| 출력 줄 |")
    emit_line("|---|---|---|---|---|---|---|---|---|")
    f156_review = []
    for key, items in F156:
        found = [path for path in paths
                 if os.path.basename(path).startswith(key)]
        if len(found) != 1:
            emit_line("| %s | (목록에 %d 개) | | | | | | | |" % (key,
                                                            len(found)))
            continue
        path = found[0]
        for block, note in items:
            for name in ("V0",) + COMPARED:
                meta, docs = dumps[name]
                row = docs[path]["by"].get(block)
                line = _line_of(meta, docs[path], block)
                if line is None and row is not None and row["joined"]:
                    shape = "앞 줄에 이음"
                elif line is None:
                    shape = "(없음)"
                else:
                    shape = _shape(line)
                emit_line("| %s | %s%s | %s | %s | %s | %s | %s | %s | %s |" % (
                    names[path], block, " (%s)" % note if note else "",
                    "-" if row is None else row["size"],
                    docs[path].get("body"), klass[path], name, judge(row),
                    "-" if row is None else row["tier"], shape))
                f156_review.append((names[path], block, note, name,
                                    judge(row), line, row))
    emit_line("")

    # ── 3. F-116 (나) ──
    emit_line("## 3. F-116 (나) — 선언 제목 바로 뒤의 위 수준 추론 제목 · 빈 절")
    emit_line("")
    emit_line("관계는 머리말 \"관계\" — 이웃한 두 최종 제목 사이에 내용이 없을 때 "
              "(앞 출처 > 뒤 출처 높낮이). 빈 절은 검사기 `invariants."
              "_empty_sections` 의 셈(IR₁ 트리) — 빈 절 · D-161 이 지킨 절 · "
              "칸 안 제목의 빈 절.")
    emit_line("")
    emit_line("| 문서 | 갈래 | 선언 제목 | 추론 제목 | 선언>추론 위 | 선언>추론 "
              "같음 | 선언>추론 아래 | 빈 절 | D-161 이 지킨 절 | 칸 안 빈 절 | "
              "출력 |")
    emit_line("|---|---|---|---|---|---|---|---|---|---|---|")

    def facts(row):
        rel = row.get("rel", {})
        empty = row.get("empty") or [[], [], []]
        marks = [one for one in row["by"].values()
                 if one["level"] is not None and not one["title"]]
        return (sum(1 for one in marks if one["source"] == "declared"),
                sum(1 for one in marks if one["source"] == "inferred"),
                rel.get("선언>추론 위", 0), rel.get("선언>추론 같음", 0),
                rel.get("선언>추론 아래", 0), len(empty[0]), len(empty[1]),
                len(empty[2]))

    for key in F116:
        found = [path for path in paths
                 if os.path.basename(path).startswith(key)]
        for path in found:
            for name in ("V0",) + COMPARED:
                row = dumps[name][1][path]
                same = ("같음" if row.get("sha") == zero[path].get("sha")
                        else "바뀜")
                emit_line("| %s | %s | %s | %s |" % (
                    names[path], name,
                    " | ".join(str(x) for x in facts(row)), same))
    emit_line("")
    emit_line("코퍼스 합 — 선언 갈래마다")
    emit_line("")
    emit_line("| 선언 갈래 | 갈래 | 선언 제목 | 추론 제목 | 선언>추론 위 | "
              "선언>추론 같음 | 선언>추론 아래 | 빈 절 | D-161 이 지킨 절 | "
              "칸 안 빈 절 | 선언>추론 위가 있는 문서 |")
    emit_line("|---|---|---|---|---|---|---|---|---|---|---|")
    for kind in CLASSES:
        for name in ("V0",) + COMPARED:
            sums = [0] * 8
            having = 0
            for path in paths:
                if klass[path] != kind:
                    continue
                got = facts(dumps[name][1][path])
                sums = [a + b for a, b in zip(sums, got)]
                having += got[2] > 0
            emit_line("| %s | %s | %s | %d |" % (
                kind, name, " | ".join(str(x) for x in sums), having))
    emit_line("")

    # ── 4. Q-164 의 판정이 바뀐 문단 ──
    old = dumps["old"][1]
    mine = {}
    for path in paths:
        for path_p, one in zero[path]["by"].items():
            before = old[path]["by"].get(path_p)
            if judge(before) != judge(one):
                mine[(names[path], path_p)] = (path, judge(before), judge(one))
    emit_line("## 4. Q-164 의 판정이 바뀐 문단 — 갈래마다 Q-164 앞 판정으로 "
              "돌아가는가")
    emit_line("")
    emit_line("이 도구가 다시 센 \"Q-164 앞(커밋 %s) ↔ V0 판정이 다른 문단\" "
              "%d" % (base["old"][0][:7], len(mine)))
    if opts.get("--q164"):
        listed = _parse_q164(opts["--q164"])
        agree_set = set(listed) == set(mine)
        agree_before = sum(1 for key, (a, _b) in listed.items()
                           if key in mine and mine[key][1] == a)
        agree_after = sum(1 for key, (_a, b) in listed.items()
                          if key in mine and mine[key][2] == b)
        emit_line("Q-164 사람 확인 목록 ② 표 %d 행 — (문서, 블록) 집합이 같은가 "
                  "%s · 앞 판정 글자 같음 %d · 뒤 판정 글자 같음 %d"
                  % (len(listed), "같다" if agree_set else "다르다",
                     agree_before, agree_after))
        if not agree_set:
            for key in sorted(set(listed) ^ set(mine)):
                emit_line("    한쪽에만: %s %s (%s)" % (
                    key[0], key[1], "목록" if key in listed else "도구"))
    else:
        emit_line("Q-164 사람 확인 목록과의 대조 — 재지 않았다")
    emit_line("")
    emit_line("| 갈래 | Q-164 앞으로 돌아감 | 그대로 (V0) | 다른 판정 | 합 |")
    emit_line("|---|---|---|---|---|")
    q164_rows = []
    for name in COMPARED:
        back = keep = other = 0
        for key in sorted(mine, key=lambda k: (k[0], _order_key(k[1]))):
            path, before, after = mine[key]
            now = judge(dumps[name][1][path]["by"].get(key[1]))
            if now == before:
                back += 1
            elif now == after:
                keep += 1
            else:
                other += 1
        emit_line("| %s | %d | %d | %d | %d |" % (name, back, keep, other,
                                                  back + keep + other))
    emit_line("")
    emit_line("| 문서 | 블록 | Q-164 앞 | V0 | V1 | V2 | V3 |")
    emit_line("|---|---|---|---|---|---|---|")
    for key in sorted(mine, key=lambda k: (k[0], _order_key(k[1]))):
        path, before, after = mine[key]
        cells = [judge(dumps[name][1][path]["by"].get(key[1]))
                 for name in COMPARED]
        marks = []
        for cell in cells:
            if cell == before:
                marks.append(cell + " ◀앞")
            elif cell == after:
                marks.append(cell + " =")
            else:
                marks.append(cell + " ✱")
        emit_line("| %s | %s | %s | %s | %s |" % (
            key[0], key[1], before, after, " | ".join(marks)))
        q164_rows.append((key, before, after, cells))
    emit_line("")
    emit_line("표지: `◀앞` Q-164 앞 판정으로 돌아감 · `=` V0 그대로 · `✱` 다른 "
              "판정")
    emit_line("")

    # ── 5. 하네스 · 골든 ──
    emit_line("## 5. 하네스 · 골든 네 문서 — 갈래마다 출력이 바뀌는가")
    emit_line("")
    emit_line("| 문서 | 선언 갈래 | V1 | V2 | V3 |")
    emit_line("|---|---|---|---|---|")
    case_review = []
    for case in CASES:
        path = _nfc(case)
        if path not in zero:
            emit_line("| %s | (목록에 없다) | | | |" % case)
            continue
        cells = []
        for name in COMPARED:
            other = dumps[name][1][path]
            if (other.get("sha") == zero[path].get("sha")
                    and other.get("media") == zero[path].get("media")):
                cells.append("같음")
                continue
            hunks = _hunks(_markdown(zero_meta, zero[path]),
                           _markdown(dumps[name][0], other))
            cells.append("바뀜 — 자리 %d · 지운 줄 %d · 더한 줄 %d" % (
                len(hunks), sum(len(a) for a, _ in hunks),
                sum(len(b) for _, b in hunks)))
            case_review.append((names[path], name, hunks))
        emit_line("| %s | %s | %s |" % (names[path], klass[path],
                                        " | ".join(cells)))
    emit_line("")
    emit_line("`00_test` 의 문서(%d) 가운데 출력이 V0 와 다른 것 — 동결 "
              "스냅샷(`labels` · `ir1`)과 `08_output` 이 보는 문서다" % sum(
                  1 for path in paths if path.startswith("00_test/")))
    emit_line("")
    for name in COMPARED:
        moved = [names[path] for path in paths
                 if path.startswith("00_test/")
                 and dumps[name][1][path].get("sha") != zero[path].get("sha")]
        emit_line("- %s — %d%s" % (name, len(moved),
                                    (" · " + " · ".join(moved)) if moved
                                    else ""))
    emit_line("")

    # ── 6. 바뀐 문서 ──
    emit_line("## 6. 판정이나 출력이 바뀐 문서 — 갈래마다")
    emit_line("")
    emit_line("| 갈래 | 문서 | 선언 갈래 | 판정이 바뀐 문단 | 출력 | 출력이 바뀐 "
              "자리 | 쪽 표지 줄 |")
    emit_line("|---|---|---|---|---|---|---|")
    for name in COMPARED:
        for path, paras, hunks, page_changed, out_changed in sorted(
                changed_docs[name], key=lambda item: names[item[0]]):
            emit_line("| %s | %s | %s | %d | %s | %d | %s |" % (
                name, names[path], klass[path], len(paras),
                "바뀜" if out_changed else "같음", len(hunks),
                "바뀜" if page_changed else "같음"))
    emit_line("")

    # ── 7. 다시 내는 명령 ──
    emit_line("## 7. 다시 내는 명령")
    emit_line("")
    emit_line("    S=<모래상자>   # 저장소 밖")
    emit_line("    git archive %s 03_src 04_check | tar -x -C $S/base"
              % base["base"][0][:7])
    emit_line("    git archive %s 03_src | tar -x -C $S/old"
              % base["old"][0][:7])
    emit_line("    find 05_external/data 00_test -name '*.docx' ! -name '~$*' "
              "| LC_ALL=C sort > $S/paths.txt")
    emit_line("    for v in plain V0 V1 V2 V3; do python3 -I -B "
              "05_external/tools/q165_levels.py dump --src $S/base/03_src "
              "--tree %s --variant $v $S/paths.txt $S/work/dump/$v; done"
              % base["base"][1][:8])
    emit_line("    python3 -I -B 05_external/tools/q165_levels.py dump --src "
              "$S/old/03_src --tree %s --variant plain $S/paths.txt "
              "$S/work/dump/old" % base["old"][1][:8])
    emit_line("    printf 'base %%s %%s %%s\\nold %%s %%s\\n' "
              "$(git rev-parse %s %s:03_src "
              "%s:03_src/word2md/dla/headings.py %s %s:03_src) > "
              "$S/work/base.txt" % ((base["base"][0][:7],) * 3
                                    + (base["old"][0][:7],) * 2))
    emit_line("    # wt.txt — 작업 트리의 제품으로 convert_hashes.py (경로는 목록 "
              "파일에서 읽는다 — 공백이 든 이름)")
    emit_line("    python3 -I -B -c 'import runpy, sys; p = [l.rstrip(\"\\n\") "
              "for l in open(sys.argv[2], encoding=\"utf-8\") if l.strip()]; "
              "sys.argv = [\"convert_hashes.py\", sys.argv[1]] + p; "
              "runpy.run_path(\"05_external/tools/convert_hashes.py\", "
              "run_name=\"__main__\")' $S/wt.txt $S/paths.txt")
    emit_line("    python3 -I -B 05_external/tools/q165_levels.py report "
              "$S/work 05_external/results/Q165_report.txt "
              "05_external/results/Q165_report.tsv --review "
              "08_output/external/_Q165_제목전후.md --wt $S/wt.txt --q164 "
              "08_output/external/_Q164_제목전후.md")

    with open(out_txt, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    with open(out_tsv, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(tsv) + "\n")
    if opts.get("--review"):
        _write_review(opts["--review"], dumps, paths, names, klass,
                      changed_docs, tally, f156_review, q164_rows,
                      case_review, base)
    sys.stderr.write("결과 → %s · %s%s\n" % (
        out_txt, out_tsv,
        " · " + opts["--review"] if opts.get("--review") else ""))
    return 0


def _write_review(target, dumps, paths, names, klass, changed_docs, tally,
                  f156_review, q164_rows, case_review, base) -> None:
    """사람 확인 목록 — 저장소 밖. 원문 글자를 싣는다."""
    zero_meta, zero = dumps["V0"]
    out = []
    put = out.append
    put("# Q-165 제목 전후 목록 — 추론 제목끼리 크기 순위로 수준을 줄 때 "
        "(F-156 · F-116 (나)) — 측정이다 · 제품은 바뀌지 않았다")
    put("")
    put("- 기준 V0: 커밋 `%s` 의 제품 (03_src 묶음 `%s`) — 지금 제품"
        % (base["base"][0][:7], base["base"][1][:8]))
    put("- **V1** D1(뒤에 본문)이 눈금 대신 수준 키로 \"같거나 위\" 를 가른다 — "
        "선언 없는 문서만 바뀐다")
    put("- **V2** 선언 제목이 있는 문서에서 추론 후보의 눈금을 추론 후보끼리의 "
        "크기 순위로 준다(가장 큰 것이 지금 번호 없는 추론 제목의 자리) — 선언 "
        "있는 문서만 바뀐다")
    put("- **V3** V1 + V2")
    for name in ("V1", "V2", "V3"):
        put("- %s — 출력이 바뀐 문서 %d · 판정이 바뀐 문단 %d" % (
            name, sum(tally.count[("출력이 바뀐 문서", name, kind)]
                      for kind in CLASSES),
            sum(tally.count[("판정이 바뀐 문단", name, kind)]
                for kind in CLASSES)))
    put("- 크기는 반 포인트다 (`sz 24` = 12pt). 결과 파일 "
        "`05_external/results/Q165_report.txt` 에 수가 있다")
    put("")
    put("**읽는 법** — 등급: **선언** 문서가 스타일 · 수준으로 적은 제목 · "
        "**확정** 추론 제목(`#`) · **약함** 절을 열지 않는 굵은 문단(`**…**`) · "
        "**약함·빈 절** 빈 절이라 내린 제목(D-158) · **아님** 보통 문단 · "
        "**묶음앞 / 묶음뒤** 두 문단을 제목 한 줄로 이음(D-158). `hN` 은 판정의 "
        "수준이고 출력의 `#` 수는 절 깊이를 따른다. 눈금: 수준을 매기는 값(작을"
        "수록 위). 까닭: **D1 켜짐/꺼짐** 뒤에 본문이 온다는 신호 · **눈금 a → b** "
        "그 문단의 눈금이 바뀜 · **묶음 / 빈 절 내림 생김·풀림** · **이웃 판정의 "
        "연쇄** 문단 자신의 값은 그대로인데 꼴 · 이웃의 판정이 바뀐 몫")
    put("")
    put("## F-156 세 문서 — 갈래마다")
    put("")
    put("| 문서 | 블록 | 갈래 | 판정 | 출력 줄 | 문단 머리 40자 |")
    put("|---|---|---|---|---|---|")
    for doc, block, note, name, judged, line, row in f156_review:
        put("| %s | %s%s | %s | %s | %s | %s |" % (
            doc, block, " (%s)" % note if note else "", name, judged,
            "(앞 줄에 이음)" if line is None and row is not None
            and row["joined"] else "`%s`" % _cell(line or ""),
            "`%s`" % _cell(row["text"]) if row else ""))
    put("")
    for name in COMPARED:
        meta, docs = dumps[name]
        items = sorted(changed_docs[name], key=lambda item: names[item[0]])
        put("## %s" % name)
        put("")
        put("### ① 문서별 요약 — %d" % len(items))
        put("")
        put("| # | 문서 | 선언 갈래 | 본문 크기 | 추론 후보 크기 서열 (V0) | "
            "판정이 바뀐 문단 | 출력이 바뀐 자리 | 쪽 표지 줄 |")
        put("|---|---|---|---|---|---|---|---|")
        for number, (path, paras, hunks, page_changed, _o) in enumerate(
                items, 1):
            sizes = sorted({one["size"] for one in zero[path]["by"].values()
                            if one["tier"] is not None and not one["declared"]
                            and one["size"] is not None}, reverse=True)
            put("| %d | %s | %s | %s | %s | %d | %d | %s |" % (
                number, names[path], klass[path], zero[path].get("body"),
                " ".join(str(x) for x in sizes) or "(없음)", len(paras),
                len(hunks), "바뀜" if page_changed else "같음"))
        put("")
        flat = [(path, path_p, one, two) for path, paras, _h, _p, _o in items
                for path_p, one, two in paras]
        put("### ② 판정이 바뀐 문단 — %d" % len(flat))
        put("")
        put("| # | 문서 | 블록 | V0 | %s | 크기 | 눈금 V0 → %s | 문단 머리 40자 "
            "| 까닭 |" % (name, name))
        put("|---|---|---|---|---|---|---|---|---|")
        for number, (path, path_p, one, two) in enumerate(flat, 1):
            put("| %d | %s | %s | %s | %s | %s | %s → %s | `%s` | %s |" % (
                number, names[path], path_p, judge(one), judge(two),
                one["size"], one["tier"], "-" if two is None else two["tier"],
                _cell(one["text"]),
                "(행 없음)" if two is None else _reason(one, two)))
        put("")
        put("### ③ 출력 줄 전후 — 문서마다 (`-` V0 · `+` %s · 쪽 표지 줄은 "
            "뺐다)" % name)
        put("")
        shown = [item for item in items if item[2]]
        for number, (path, _paras, hunks, _p, _o) in enumerate(
                shown[:REVIEW_DOCS], 1):
            put("#### %d. %s" % (number, names[path]))
            put("")
            put("```diff")
            for pos, (minus, plus) in enumerate(hunks):
                if pos:
                    put("")
                for line in minus:
                    put("- " + line)
                for line in plus:
                    put("+ " + line)
            put("```")
            put("")
        if len(shown) > REVIEW_DOCS:
            put("나머지 %d문서는 수만 — %s" % (
                len(shown) - REVIEW_DOCS, " · ".join(
                    "%s %d자리" % (names[path], len(hunks))
                    for path, _p, hunks, _g, _o in shown[REVIEW_DOCS:])))
            put("")
    put("## Q-164 의 판정이 바뀐 문단 — 갈래마다 (`◀앞` Q-164 앞으로 돌아감 · "
        "`=` V0 그대로 · `✱` 다른 판정)")
    put("")
    put("| 문서 | 블록 | Q-164 앞 | V0 | V1 | V2 | V3 |")
    put("|---|---|---|---|---|---|---|")
    for key, before, after, cells in q164_rows:
        marks = [cell + (" ◀앞" if cell == before else
                         " =" if cell == after else " ✱") for cell in cells]
        put("| %s | %s | %s | %s | %s |" % (key[0], key[1], before, after,
                                            " | ".join(marks)))
    put("")
    put("## 하네스 · 골든 네 문서")
    put("")
    if not case_review:
        put("네 문서 모두 세 갈래에서 출력이 V0 와 같다.")
    for doc, name, hunks in case_review:
        put("### %s — %s" % (doc, name))
        put("")
        put("```diff")
        for pos, (minus, plus) in enumerate(hunks):
            if pos:
                put("")
            for line in minus:
                put("- " + line)
            for line in plus:
                put("+ " + line)
        put("```")
        put("")
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(out).rstrip("\n") + "\n")


def main(argv) -> int:
    if len(argv) < 2 or argv[1] not in ("dump", "report"):
        raise SystemExit(USAGE)
    return dump(argv) if argv[1] == "dump" else report(argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
