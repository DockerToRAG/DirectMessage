# -*- coding: utf-8 -*-
"""Q-140 — 출력 쪽 번호가 한 번에 2 이상 뛰는 자리의 경계 근거. 측정 전용.

    python3 -I -B 05_external/tools/q140_jumps.py --src <사본의 03_src> \\
        --tree <묶음 해시> [-l <경로 목록 파일>]... [<.docx 경로>]...

제품 · 검사기를 바꾸지 않는다. 결과는 표준출력에 쓰고 끝값은 0 이다. 끝값 1 은
아래 "스스로 멈춘다" 의 자리뿐이다.

## 원문 글자를 찍지 않는다

찍는 것은 경로 · 블록 경로(`body[N]`) · 쪽 번호 · 경계의 원천 조각(`sources`
그대로)뿐이다. 저장소 밖 문서에도 돌린다 — 경로는 인자로 받는다. 공백이 든
경로는 목록 파일(`-l` · 한 줄에 하나)로 넘긴다. 상대 경로는 지금 자리에서 연다.
결과에는 NFC 로 고친 경로를 적고, 이름이 64자리 16진수인 받은 코퍼스 문서는
앞 16 글자만 적는다. 문서 차례는 NFC 경로 차례다.

## 사본을 읽는다 — 스스로 멈춘다

`--src` 는 `git archive <커밋> 03_src` 로 꺼낸 사본의 `03_src` 다. `--src` ·
`--tree` 는 import 보다 먼저 `sys.argv` 에서 꺼낸다(뒤에서 넣으면 작업 트리가
앞에 온다). 다음 가운데 하나면 멈춘다.

    ㉠ `--src` 가 이 저장소 안이다 — 작업 트리를 겨눴다
    ㉡ `--src` 를 git 의 tree 객체 규칙으로 다시 센 해시가 `--tree` 로 시작하지
       않는다
    ㉢ import 된 `word2md` 가 `--src` 밖에서 왔다
    ㉣ 증인 둘(아래) 가운데 하나라도 기대한 뛰는 자리 · 서명이 아니다

결과 머리에는 다시 센 묶음 해시를 적고 사본의 자리는 적지 않는다.

## 한 문서에서 읽는 것

제품의 `convert` 와 같은 사슬(parse → pipeline → materialize → emit)을 한 번
돌려 출력 Markdown 과 `Labels` 를 함께 얻는다. 같은 문서를 `convert` 로도
돌려 출력이 바이트로 같은지 본다 — 다르면 이 도구의 사슬이 제품과 어긋난
것이고 그 수를 머리에 적는다.

`Pages` 는 원문 묶음의 `docProps/app.xml` 에서 **독립으로** 읽는다 —
`zipfile` + `xml.etree` 이고 제품의 `doc.props` 를 쓰지 않는다. 뿌리의 직속
원소 가운데 이름공간을 뗀 이름이 `Pages` 인 것의 글이 음 아닌 정수면 그 값이고,
파트나 원소가 없거나 정수가 아니면 `-` 다(셋을 갈라 센다).

## 낱말 (카드 Q-140)

    경계          `Labels.bounds1` — P₁ 뒤의 경계 (`dla/pages.py` 의 `Boundary`)
    원천 갈래     `sources` 의 **조각마다** 가른다. 이은 표시 글자(`evidence`)는
                  보지 않는다 (D-88 · F-38)
        선언      조각이 `pageBreakBefore` · `br type="page"` · `sectPr@…` —
                  조각 종류까지 적는다: `선언:pageBreakBefore` · `선언:w:br` ·
                  `선언:절:<종류>`(종류는 조각의 마지막 낱말)
        캐시      조각이 `page_marks[` 로 시작한다
        꼬리넘침  경계의 `source` 가 `estimated` · `inside == 0` (D-156)
        걸침      경계의 `source` 가 `estimated` · `inside ≥ 1` (F-93)
        모름      위 어디에도 들지 않는 조각 — `모름:<조각>` 으로 그대로 적는다
    자리          `@머리`(inside 0) · `@안`(inside ≥ 1). 꼬리넘침 · 걸침은 이름이
                  자리를 정하므로 붙이지 않는다
    원소          경계 하나 — 조각 종류를 갈래 차례(선언 · 캐시 · 꼬리넘침 · 걸침
                  · 모름)와 글자 차례로 줄 세워 `&` 로 잇고 자리를 붙인다
    서명          뛰는 자리 하나의 원소들 — 같은 원소는 `×n` 으로 묶고 첫 갈래의
                  차례 · 글자 차례로 줄 세워 ` + ` 로 잇는다
    뛰는 자리     출력의 `^\\[Page_(\\d+)\\]$` 줄을 차례로 읽어 이웃한 둘 m → m′
                  에서 m′ − m ≥ 2 인 곳. 문서 처음은 1쪽이다. **범위 꼴
                  `[Page_a-b]` 줄은 이 차례에 들지 않는다**(카드의 정의) — 그래서
                  두 줄 사이의 범위 표지를 함께 적는다
    함께 민 원천  m < page ≤ m′ 인 경계 전부
    보이지 않는 쪽  m 과 m′ 사이의 쪽 가운데 출력의 어느 표지(두 꼴)에도 없는 쪽
    같은 블록 겹침  한 블록의 경계들이 갈래 둘 이상을 담는다
        합침      경계 **하나**가 갈래 둘 이상 — 그 자리에서 쪽을 한 번 올렸다
        따로      갈래가 하나도 겹치지 않는 경계 둘 — 각각 쪽을 올렸다
        짝        같은 블록의 (캐시 없는 선언 경계, 선언 없는 캐시 경계) 짝의
                  수 — 두 수의 작은 값이다. 둘이 같은 넘김의 기록이면 그만큼
                  쪽이 이중으로 올랐다 — **위쪽 한계**다

뛰는 자리의 겹침은 그 자리의 경계만 보고, 겹친 자리 목록은 블록의 경계 전부를
본다 — 쪽을 하나만 올린 겹침(합침)도 목록에 나온다.

범위 꼴이 차례에 들지 않으므로 **마지막 `[Page_n]` 뒤에서 범위 표지 앞의 쪽이
비면** 그 자리는 뛰는 자리로 잡히지 않는다. 그래서 2쪽부터 출력의 가장 큰 쪽까지
어느 표지에도 없고 뛰는 자리에도 들지 않은 쪽을 **뛰는 자리 밖 보이지 않는 쪽**
으로 따로 적고 그 쪽을 연 경계를 붙인다. 1쪽은 문서 처음이라 세지 않는다.

## 우리 쪽 수와 `Pages`

우리 쪽 수는 출력 표지(두 꼴)가 보인 가장 큰 쪽 번호다 — 표지가 없으면 1.
`verdict.pages` 와 다르면 둘 다 적는다. `Pages` 와의 세 갈래(우리 < `Pages` ·
같음 · 우리 > `Pages`)는 출력의 수로 가른다.

## 귀속 — 우리 > `Pages` 인 문서

넘친 쪽 D = 우리 − `Pages`. 경계마다 올린 쪽(그 경계의 쪽 − 앞 경계의 쪽 ·
처음은 1 에서)을 **한 무리에만** 넣는다 — 선언만 · 캐시만 · 합침(갈래 둘 이상)
· 꼬리넘침 · 걸침 · 모름. 무리의 합은 P₁ 쪽 수 − 1 이다.

카드가 든 셋 — 짝(겹침으로 생긴 쪽) · 꼬리넘침이 연 쪽 · 걸침이 연 쪽 — 가운데
**합이 D 이상인 가장 작은 묶음**을 모두 적는다(`/` 로 가른다). 그런 묶음이
없으면(셋을 다 더해도 D 보다 작으면) `가를 수 없다` 와 남는 쪽 수를 적는다.
"덮는다" 는 셈일 뿐이다 — 그 쪽이 실제로 틀렸다는 판정이 아니다.

## 증인 셋 — 메모리의 IR₀ (저장소에 두지 않는다)

파일과 같은 사슬(pipeline → materialize → emit)과 같은 셈을 지난다. 기댓값은
글자로 적는다. ① ② 는 카드가 정한 증인이고 ③ 은 위 "뛰는 자리 밖" 을 지킨다.

    ① 글자 문단 셋 · 부착 절 `nextPage`(body[1] 끝) · 본문 끝 절 `oddPage` ·
       쪽 기하 없음 — 1쪽에서 끝난 절 뒤가 다음 홀수 쪽 3 을 연다
         뛰는 자리 1 → 3 · 서명 `선언:절:oddPage@머리` · 보이지 않는 쪽 2
    ② 쪽 높이 1000 twip · 행 다섯(`trHeight` 500)의 표 · 문단(줄 400) —
       F-93 증인 ㉠ 의 꼴(쪽 높이의 2.5배 블록)
         뛰는 자리 1 → 3 · 서명 `걸침×2` · 사이 범위 표지 `[Page_1-3]` ·
         보이지 않는 쪽 없음
    ③ 문단 · 둘째 글자 앞에 캐시가 있는 문단 · 머리와 둘째 글자 앞에 캐시가
       있는 문단 · 쪽 기하 없음 — 둘째 문단은 쪽을 열지 않고 2쪽에 걸쳐 표지가
       없고, 셋째 문단이 `[Page_3-4]` 다
         뛰는 자리 없음 · 뛰는 자리 밖 보이지 않는 쪽 2
"""

from __future__ import annotations

import collections
import hashlib
import itertools
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))
USAGE = ("사용법: q140_jumps.py --src <사본의 03_src> --tree <묶음 해시> "
         "[-l <경로 목록 파일>]... [<.docx 경로>]...")


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q135_cases.py` 의 것과 같다. `__pycache__` 는 import 가 만드는 것이라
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


def _take(argv):
    """`--src` · `--tree` · `-l` 와 경로를 꺼내고 사본인지 확인한다 (㉠ ㉡)."""
    src = tree = None
    lists, paths = [], []
    index = 1
    while index < len(argv):
        one = argv[index]
        if one in ("--src", "--tree", "-l") and index + 1 < len(argv):
            value = argv[index + 1]
            if one == "--src":
                src = value
            elif one == "--tree":
                tree = value
            else:
                lists.append(value)
            index += 2
            continue
        paths.append(one)
        index += 1
    if not src or not tree or not os.path.isdir(os.path.join(src, "word2md")):
        raise SystemExit(USAGE)
    src = os.path.realpath(src)
    if src == ROOT or src.startswith(ROOT + os.sep):
        raise SystemExit("--src 가 저장소 안이다 — git archive 사본을 겨눈다: "
                         + src)
    got = tree_hash(src)
    if len(tree) < 7 or not got.startswith(tree.lower()):
        raise SystemExit("--src 의 묶음 해시 %s 가 --tree %s 와 다르다"
                         % (got, tree))
    sys.path.insert(0, src)
    for name in lists:
        with open(name, encoding="utf-8") as handle:
            paths.extend(line.rstrip("\n") for line in handle if line.strip())
    return src, got, paths


SRC, TREE, PATHS = _take(sys.argv)

import word2md  # noqa: E402

_WHERE = os.path.realpath(list(word2md.__path__)[0])
if not _WHERE.startswith(SRC + os.sep):
    raise SystemExit("word2md 가 사본이 아닌 곳에서 왔다: %s" % _WHERE)

from word2md import emit, ir0, materialize, parse             # noqa: E402
from word2md.__main__ import convert                         # noqa: E402
from word2md.dla import pipeline, walk                       # noqa: E402

# 원천 갈래의 차례 — 원소 안 · 서명 · 표의 줄이 이 차례를 따른다
RANKS = ("선언", "캐시", "꼬리넘침", "걸침", "모름")
# 이름이 자리를 정하는 갈래 — 원소에 `@자리` 를 붙이지 않는다
PLACED = ("꼬리넘침", "걸침")
# 귀속에 쓰는 셋 (카드 — 겹침으로 생긴 쪽 · 꼬리 넘침 · 걸침)
SUSPECTS = ("짝", "꼬리넘침", "걸침")
# 무리 — 경계마다 올린 쪽을 하나에만 넣는다
GROUPS = ("선언만", "캐시만", "합침", "꼬리넘침", "걸침", "모름")
PROVENANCES = ("cached", "cached_low", "estimated")

SINGLE = re.compile(r"^\[Page_(\d+)\]$")
RANGE = re.compile(r"^\[Page_(\d+)-(\d+)\]$")


# ── 원천 갈래 ─────────────────────────────────────────────────────────────


def piece_kind(bound, piece: str) -> str:
    """조각 하나의 원천 갈래. 선언은 조각 종류까지 적는다."""
    if piece.startswith("page_marks["):
        return "캐시"
    if bound.source == "estimated":
        return "꼬리넘침" if bound.inside == 0 else "걸침"
    if piece == "pageBreakBefore":
        return "선언:pageBreakBefore"
    if piece == 'br type="page"':
        return "선언:w:br"
    if piece.startswith("sectPr@"):
        return "선언:절:" + piece.rsplit(" ", 1)[-1]
    return "모름:" + piece


def branch(kind: str) -> str:
    """조각 종류 → 갈래 이름 (`선언:w:br` → `선언`)."""
    return kind.split(":", 1)[0]


def _rank(kind: str):
    return (RANKS.index(branch(kind)), kind)


def kinds(bound) -> tuple:
    """경계 하나의 조각 종류 — 겹치지 않게 · 갈래 차례 · 글자 차례."""
    return tuple(sorted({piece_kind(bound, piece) for piece in bound.sources},
                        key=_rank))


def branches(bound) -> frozenset:
    return frozenset(branch(kind) for kind in kinds(bound))


def element(bound) -> str:
    """서명 원소 — 조각 종류를 `&` 로 잇고 자리를 붙인다."""
    got = kinds(bound)
    text = "&".join(got)
    if all(branch(kind) in PLACED for kind in got):
        return text
    return text + ("@머리" if bound.inside == 0 else "@안")


def signature(bounds) -> str:
    """원소들을 `×n` 으로 묶어 줄 세운다."""
    counts = collections.Counter(element(bound) for bound in bounds)
    keys = sorted(counts, key=lambda one: (_rank(one.split("&")[0]
                                                 .split("@")[0]), one))
    return " + ".join(key if counts[key] == 1 else "%s×%d" % (key, counts[key])
                      for key in keys)


def steps(bounds):
    """(블록, inside) → 그 경계가 올린 쪽. 처음은 1쪽에서 센다."""
    out = {}
    previous = 1
    for bound in bounds:
        out[(bound.block, bound.inside)] = bound.page - previous
        previous = bound.page
    return out


def group_of(bound) -> str:
    """경계 하나가 드는 무리 (귀속)."""
    got = branches(bound)
    if len(got) >= 2:
        return "합침"
    one = next(iter(got))
    return {"선언": "선언만", "캐시": "캐시만"}.get(one, one)


# ── 출력의 표지와 뛰는 자리 ───────────────────────────────────────────────


def markers(markdown: str):
    """출력의 표지 — ((첫 쪽, 끝 쪽, 범위 꼴인가) 열, 두 꼴이 아닌 `[Page_` 줄 수)."""
    out = []
    odd = 0
    for line in markdown.split("\n"):
        one = SINGLE.match(line)
        if one:
            out.append((int(one.group(1)), int(one.group(1)), False))
            continue
        two = RANGE.match(line)
        if two:
            out.append((int(two.group(1)), int(two.group(2)), True))
            continue
        if "[Page_" in line:
            odd += 1
    return out, odd


def jumps(marks, bounds, shown):
    """(뛰는 자리 열, 이웃 단일 표지가 줄어든 자리 수).

    뛰는 자리는 (m, m′, 함께 민 경계, 사이 범위 표지, 보이지 않는 쪽) 이다.
    `shown` 은 출력의 어느 표지(두 꼴)에든 나온 쪽의 집합이다.
    """
    found = []
    drops = 0
    previous = 1
    between = []
    for first, last, ranged in marks:
        if ranged:
            between.append((first, last))
            continue
        if first - previous >= 2:
            found.append((previous, first,
                          [b for b in bounds if previous < b.page <= first],
                          tuple(between),
                          tuple(p for p in range(previous + 1, first)
                                if p not in shown)))
        elif first < previous:
            drops += 1
        previous = first
        between = []
    return found, drops


# ── 같은 블록 겹침 ───────────────────────────────────────────────────────


def overlap_kind(group) -> str:
    """경계 묶음의 겹침 — `합침` · `따로` · `둘 다` · 겹침이 아니면 빈 글."""
    union = set()
    for bound in group:
        union |= branches(bound)
    if len(union) < 2:
        return ""
    merged = any(len(branches(bound)) >= 2 for bound in group)
    apart = any(not (branches(one) & branches(two))
                for one, two in itertools.combinations(group, 2))
    if merged and apart:
        return "둘 다"
    return "합침" if merged else "따로"


def pairs(group) -> int:
    """(캐시 없는 선언 경계, 선언 없는 캐시 경계) 짝의 수 — 위쪽 한계."""
    declared = sum(1 for b in group if branches(b) == frozenset(("선언",)))
    cached = sum(1 for b in group if branches(b) == frozenset(("캐시",)))
    return min(declared, cached)


def by_block(bounds):
    """블록 → 그 블록의 경계 열. 블록은 처음 나온 차례(문서 차례)다."""
    out = collections.OrderedDict()
    for bound in bounds:
        out.setdefault(bound.block, []).append(bound)
    return out


# ── 원문에서 독립으로 — Pages ─────────────────────────────────────────────


def app_pages(path: str):
    """(`Pages` 값 또는 None, 갈래).

    갈래는 값 · app 없음 · 읽을 수 없음(XML 이 깨졌다) · 원소 없음 · 정수 아님.
    """
    name = "docProps/app.xml"
    if os.path.isdir(path):
        full = os.path.join(path, *name.split("/"))
        if not os.path.isfile(full):
            return None, "app 없음"
        with open(full, "rb") as handle:
            data = handle.read()
    else:
        with zipfile.ZipFile(path) as archive:
            if name not in archive.namelist():
                return None, "app 없음"
            data = archive.read(name)
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return None, "읽을 수 없음"
    for child in root:
        if child.tag.rsplit("}", 1)[-1] == "Pages":
            text = (child.text or "").strip()
            if text.isdigit():
                return int(text), "값"
            return None, "정수 아님"
    return None, "원소 없음"


# ── 한 문서 ──────────────────────────────────────────────────────────────


def chain(doc, read):
    """제품의 `convert` 와 같은 사슬 — (Labels, 출력 Markdown)."""
    labels = pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc), pages=labels.pages1)
    out = emit.render(doc, labels, result, prefix="media", read=read)
    return labels, out.markdown


def measure(labels, markdown):
    """한 문서의 셈. 원문 글자를 담지 않는다."""
    bounds = tuple(labels.bounds1)
    marks, odd = markers(markdown)
    top = max((last for _, last, _ in marks), default=1)
    seen = set()
    for first, last, _ in marks:
        seen.update(range(first, last + 1))
    found, drops = jumps(marks, bounds, seen)
    step = steps(bounds)
    told = labels.verdict
    blocks = by_block(bounds)
    overlaps = []
    for block, group in blocks.items():
        kind = overlap_kind(group)
        if kind:
            overlaps.append((block, group, kind, pairs(group),
                             sum(step[(b.block, b.inside)] for b in group)))
    opened = collections.Counter()
    for bound in bounds:
        opened[group_of(bound)] += step[(bound.block, bound.inside)]
    caught = {page for item in found for page in item[4]}
    stray = tuple(page for page in range(2, top + 1)
                  if page not in seen and page not in caught)
    return dict(bounds=bounds, marks=marks, odd=odd, pages=top,
                p1=told.pages, provenance=told.provenance,
                geometry=told.geometry, jumps=found, drops=drops,
                step=step, overlaps=overlaps, opened=opened,
                pairs=sum(item[3] for item in overlaps), stray=stray)


# ── 증인 ─────────────────────────────────────────────────────────────────


def _witness_odd():
    """① 글자 문단 셋 · 부착 절 nextPage · 본문 끝 절 oddPage · 기하 없음."""
    def text():
        return ir0.Paragraph(inlines=(ir0.Run(text="가"),))
    return ir0.Document(body=(text(), text(), text()),
                        sections=(ir0.Section(at=1, kind="nextPage"),
                                  ir0.Section(at=-1, kind="oddPage")))


def _witness_tall():
    """② 쪽 높이 1000 twip · 행 다섯(trHeight 500)의 표 · 문단(줄 400)."""
    def para(height):
        spacing = ir0.Prop(attrs=(("line", str(height)),
                                  ("lineRule", "exact")))
        return ir0.Paragraph(inlines=(ir0.Run(text="가"),),
                             props={"pPr/spacing": spacing})
    high = {"trPr/trHeight": ir0.Prop(attrs=(("val", "500"),))}
    table = ir0.Table(rows=tuple(
        ir0.Row(cells=(ir0.Cell(blocks=(para(400),)),), props=high)
        for _ in range(5)))
    page = ir0.Section(page=(ir0.Length(12000, "twip"),
                             ir0.Length(1000, "twip")))
    return ir0.Document(body=(table, para(400)), sections=(page,))


def _witness_stray():
    """③ 문단 · 가운데 캐시 문단 · 머리와 가운데에 캐시가 있는 문단 · 기하 없음."""
    def text(body, marks):
        return ir0.Paragraph(inlines=(ir0.Run(text=body),), page_marks=marks)
    return ir0.Document(body=(text("가", ()), text("가나", (1,)),
                              text("가나", (0, 1))))


# (이름, IR₀, 기대 뛰는 자리 — (m, m′, 서명, 사이 범위 표지, 보이지 않는 쪽)
#  열, 기대 뛰는 자리 밖 보이지 않는 쪽)
WITNESSES = (
    ("① oddPage 절의 빈 쪽", _witness_odd,
     [(1, 3, "선언:절:oddPage@머리", (), (2,))], ()),
    ("② 쪽 높이 2.5배 표 (F-93 ㉠ 꼴)", _witness_tall,
     [(1, 3, "걸침×2", ((1, 3),), ())], ()),
    ("③ 마지막 범위 표지 앞의 빈 쪽", _witness_stray, [], (2,)),
)


def witnesses():
    """증인 줄. 기대와 다르면 멈춘다 (㉣)."""
    lines = []
    for name, build, want, want_stray in WITNESSES:
        labels, markdown = chain(build(), read=lambda target: None)
        got_all = measure(labels, markdown)
        got = [(m, n, signature(pushed), between, hidden)
               for m, n, pushed, between, hidden in got_all["jumps"]]
        if got != want or got_all["stray"] != want_stray:
            raise SystemExit("증인 %s — 뛰는 자리 %r · 밖 %r (기대 %r · %r)"
                             % (name, got, got_all["stray"], want, want_stray))
        lines.append("증인 %s — %s · 뛰는 자리 밖 보이지 않는 쪽 %s" % (
            name, " · ".join(
                "뛰는 자리 %d → %d · 서명 `%s` · 사이 범위 표지 %s · "
                "보이지 않는 쪽 %s" % (m, n, sig, _ranges(between),
                                     _pages(hidden))
                for m, n, sig, between, hidden in got) or "뛰는 자리 없음",
            _pages(got_all["stray"])))
    return lines


# ── 글로 적기 ────────────────────────────────────────────────────────────


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def short(path: str) -> str:
    """결과에 적는 문서 이름 — NFC 경로. 받은 코퍼스는 해시 앞 16 글자."""
    path = _nfc(path)
    name = os.path.basename(path)
    if re.fullmatch(r"[0-9a-f]{64}\.docx", name):
        return name[:16]
    return path


def _ranges(between) -> str:
    return " ".join("[Page_%d-%d]" % pair for pair in between) or "없음"


def _pages(hidden) -> str:
    return ",".join(str(p) for p in hidden) or "없음"


def _bound_line(bound) -> str:
    return "    %s 안 %d · 쪽 %d · %s · %s" % (
        bound.block, bound.inside, bound.page, element(bound),
        " · ".join("`%s`" % piece for piece in bound.sources))


def _count_line(bounds) -> str:
    """원천 갈래별 경계 수 — 합친 경계는 갈래마다 한 번씩 센다."""
    per = collections.Counter()
    sub = collections.Counter()
    merged = 0
    for bound in bounds:
        got = branches(bound)
        per.update(got)
        merged += len(got) >= 2
        sub.update(kind for kind in kinds(bound) if branch(kind) == "선언")
    detail = " · ".join("%s %d" % (kind.split(":", 1)[1], sub[kind])
                        for kind in sorted(sub, key=_rank))
    text = "경계 %d — 선언 %d%s · 캐시 %d · 꼬리넘침 %d · 걸침 %d · 합침 %d" % (
        len(bounds), per["선언"], " (%s)" % detail if detail else "",
        per["캐시"], per["꼬리넘침"], per["걸침"], merged)
    if per["모름"]:
        text += " · 모름 %d" % per["모름"]
    return text


def doc_line(path, got, pages) -> str:
    ours = "쪽 %d" % got["pages"]
    if got["p1"] != got["pages"]:
        ours += " · P₁ %d" % got["p1"]
    return "문서 %s · %s · Pages %s · %s · 기하 %s · %s" % (
        short(path), ours, "-" if pages is None else pages, got["provenance"],
        "있음" if got["geometry"] else "없음", _count_line(got["bounds"]))


def attribute(excess: int, sizes) -> str:
    """합이 `excess` 이상인 가장 작은 묶음들 — 없으면 가를 수 없다."""
    found = []
    for size in range(1, len(SUSPECTS) + 1):
        for combo in itertools.combinations(SUSPECTS, size):
            if any(not sizes[name] for name in combo):
                continue
            if sum(sizes[name] for name in combo) < excess:
                continue
            if any(set(done) <= set(combo) for done in found):
                continue
            found.append(combo)
    if not found:
        return "가를 수 없다 — 남는 쪽 %d" % (
            excess - sum(sizes[name] for name in SUSPECTS))
    return " / ".join(" + ".join(combo) for combo in found)


def suspects(got) -> dict:
    return {"짝": got["pairs"], "꼬리넘침": got["opened"]["꼬리넘침"],
            "걸침": got["opened"]["걸침"]}


def blame_line(got, pages) -> str:
    excess = got["pages"] - pages
    opened = got["opened"]
    return ("  귀속 · 넘친 쪽 %d (쪽 %d − Pages %d) · 연 쪽 %s · 짝 %d → %s"
            % (excess, got["pages"], pages,
               " · ".join("%s %d" % (name, opened[name]) for name in GROUPS
                          if name != "모름" or opened[name]),
               got["pairs"], attribute(excess, suspects(got))))


def detail(path, got, pages, write) -> None:
    """문서 줄 · (귀속) · 뛰는 자리 · 겹친 자리."""
    write(doc_line(path, got, pages))
    if pages is not None and got["pages"] > pages:
        write(blame_line(got, pages))
    for m, n, pushed, between, hidden in got["jumps"]:
        tied = []
        for block, group in by_block(pushed).items():
            kind = overlap_kind(group)
            if kind:
                tied.append("%s %s 짝 %d" % (block, kind, pairs(group)))
        write("  뛰는 자리 %d → %d (+%d) · 서명 `%s` · 같은 블록 겹침 %s · "
              "사이 범위 표지 %s · 보이지 않는 쪽 %s"
              % (m, n, n - m, signature(pushed), " · ".join(tied) or "없음",
                 _ranges(between), _pages(hidden)))
        for bound in pushed:
            write(_bound_line(bound))
    if got["stray"]:
        write("  뛰는 자리 밖 보이지 않는 쪽 %s" % _pages(got["stray"]))
        for bound in got["bounds"]:
            if bound.page in got["stray"]:
                write(_bound_line(bound))
    where = {}
    for m, n, pushed, _, _ in got["jumps"]:
        for bound in pushed:
            where.setdefault(bound.block, set()).add((m, n))
    for block, group, kind, count, raised in got["overlaps"]:
        inside = sorted(where.get(block, ()))
        write("  겹친 자리 %s · %s · 짝 %d · 올린 쪽 %d · 뛰는 자리 %s"
              % (block, kind, count, raised,
                 " · ".join("%d → %d" % pair for pair in inside) or "아님"))
        for bound in group:
            write(_bound_line(bound))


# ── 요약 ─────────────────────────────────────────────────────────────────


def _spread(values) -> str:
    """차이의 분포 — `+3 ×2 · +1 ×5` 꼴."""
    counts = collections.Counter(values)
    return " · ".join("%+d ×%d" % (key, counts[key])
                      for key in sorted(counts)) or "-"


def summary(rows, write) -> None:
    """요약 표. `rows` 는 (경로, 셈, Pages, Pages 갈래) 열이다."""
    total = len(rows)
    write("## 1. 요약")
    write("")
    write("### 1-1. 경계 (`bounds1`) — 원천 갈래별 · 분모 문서 %d" % total)
    write("")
    write("합친 경계는 갈래마다 한 번씩 센다 — 갈래 칸의 합은 경계 전체보다 크다.")
    write("")
    write("| 원천 갈래 | 경계 | 문서 |")
    write("|---|---:|---:|")
    per = collections.Counter()
    docs = collections.defaultdict(set)
    sub = collections.Counter()
    subdocs = collections.defaultdict(set)
    merged = 0
    merged_docs = set()
    every = 0
    for path, got, _, _ in rows:
        for bound in got["bounds"]:
            every += 1
            for one in branches(bound):
                per[one] += 1
                docs[one].add(path)
            if len(branches(bound)) >= 2:
                merged += 1
                merged_docs.add(path)
            for kind in kinds(bound):
                if branch(kind) == "선언":
                    sub[kind] += 1
                    subdocs[kind].add(path)
    for name in RANKS:
        if name == "모름" and not per[name]:
            continue
        write("| %s | %d | %d |" % (name, per[name], len(docs[name])))
        if name == "선언":
            for kind in sorted(sub, key=_rank):
                write("| └ %s | %d | %d |"
                      % (kind.split(":", 1)[1], sub[kind], len(subdocs[kind])))
    write("| 합침 (갈래 둘 이상인 경계) | %d | %d |" % (merged, len(merged_docs)))
    write("| 경계 전체 | %d | %d |"
          % (every, sum(1 for _, got, _, _ in rows if got["bounds"])))
    write("")

    write("### 1-2. 뛰는 자리 — 출력의 `[Page_n]` 줄 차례 · 문서 처음 1쪽")
    write("")
    places = [(path, item) for path, got, _, _ in rows for item in got["jumps"]]
    with_jump = {path for path, _ in places}
    drops = sum(got["drops"] for _, got, _, _ in rows)
    odd = sum(got["odd"] for _, got, _, _ in rows)
    write("뛰는 자리 %d · 문서 %d / %d · 이웃 `[Page_n]` 이 줄어든 자리 %d · "
          "두 꼴이 아닌 `[Page_` 줄 %d"
          % (len(places), len(with_jump), total, drops, odd))
    hidden = [p for p in places if p[1][4]]
    write("보이지 않는 쪽 — 없는 자리 %d (사이 쪽을 범위 표지가 다 보인다) · "
          "있는 자리 %d (보이지 않는 쪽 합 %d · 문서 %d)"
          % (len(places) - len(hidden), len(hidden),
             sum(len(p[1][4]) for p in hidden),
             len({path for path, _ in hidden})))
    write("뛰는 자리 밖 보이지 않는 쪽 %d · 문서 %d (1쪽은 세지 않는다)"
          % (sum(len(got["stray"]) for _, got, _, _ in rows),
             sum(1 for _, got, _, _ in rows if got["stray"])))
    write("")
    write("겹침 칸은 그 자리의 경계만 본다 — 합침 · 따로는 그 겹침이 든 블록이 "
          "하나라도 있는 자리의 수(둘 다는 양쪽에 센다) · 짝은 합이다.")
    write("")
    write("| 서명 | 자리 | 문서 | 보이지 않는 쪽이 있는 자리 | 합침 | 따로 | 짝 |")
    write("|---|---:|---:|---:|---:|---:|---:|")
    sig_count = collections.Counter()
    sig_docs = collections.defaultdict(set)
    sig_hidden = collections.Counter()
    sig_merged = collections.Counter()
    sig_apart = collections.Counter()
    sig_pairs = collections.Counter()
    for path, (_, _, pushed, _, gone) in places:
        key = signature(pushed)
        sig_count[key] += 1
        sig_docs[key].add(path)
        sig_hidden[key] += bool(gone)
        found = [overlap_kind(group) for group in by_block(pushed).values()]
        sig_merged[key] += any(kind in ("합침", "둘 다") for kind in found)
        sig_apart[key] += any(kind in ("따로", "둘 다") for kind in found)
        sig_pairs[key] += sum(pairs(group)
                              for group in by_block(pushed).values())
    for key in sorted(sig_count, key=lambda k: (-sig_count[k], k)):
        write("| `%s` | %d | %d | %d | %d | %d | %d |"
              % (key, sig_count[key], len(sig_docs[key]), sig_hidden[key],
                 sig_merged[key], sig_apart[key], sig_pairs[key]))
    write("| 합 | %d | %d | %d | %d | %d | %d |"
          % (len(places), len(with_jump), len(hidden),
             sum(sig_merged.values()), sum(sig_apart.values()),
             sum(sig_pairs.values())))
    write("")

    write("### 1-3. 같은 블록 겹침 — 블록 단위 (뛰지 않은 자리 포함)")
    write("")
    tallies = collections.Counter()
    tally_docs = collections.defaultdict(set)
    shapes = collections.Counter()
    shape_docs = collections.defaultdict(set)
    shape_pairs = collections.Counter()
    in_jump = collections.Counter()
    for path, got, _, _ in rows:
        jumped = {b.block for _, _, pushed, _, _ in got["jumps"]
                  for b in pushed}
        for block, group, kind, count, _ in got["overlaps"]:
            tallies[kind] += 1
            tally_docs[kind].add(path)
            shape = "%s | %s" % (kind, signature(group))
            shapes[shape] += 1
            shape_docs[shape].add(path)
            shape_pairs[shape] += count
            in_jump[shape] += block in jumped
    paired = [(path, item) for path, got, _, _ in rows
              for item in got["overlaps"] if item[3]]
    write("| 겹침 | 블록 | 문서 |")
    write("|---|---:|---:|")
    for kind in ("합침", "따로", "둘 다"):
        write("| %s | %d | %d |" % (kind, tallies[kind], len(tally_docs[kind])))
    write("| 짝이 있는 블록 (짝 합 %d) | %d | %d |"
          % (sum(item[3] for _, item in paired), len(paired),
             len({path for path, _ in paired})))
    write("")
    write("| 겹침 · 블록의 경계 원소 | 블록 | 문서 | 짝 합 | 뛰는 자리에 든 블록 |")
    write("|---|---:|---:|---:|---:|")
    for key in sorted(shapes, key=lambda k: (-shapes[k], k)):
        kind, sig = key.split(" | ", 1)
        write("| %s · `%s` | %d | %d | %d | %d |"
              % (kind, sig, shapes[key], len(shape_docs[key]),
                 shape_pairs[key], in_jump[key]))
    write("")

    write("### 1-4. `Pages` 세 갈래 — 우리 쪽 수는 출력 표지의 가장 큰 쪽")
    write("")
    reasons = collections.Counter(reason for _, _, _, reason in rows)
    have = [(path, got, pages) for path, got, pages, _ in rows
            if pages is not None]
    write("`Pages` 가 있는 문서 %d / %d — 없는 것: app 없음 %d · 읽을 수 없음 %d "
          "· 원소 없음 %d · 정수 아님 %d"
          % (len(have), total, reasons["app 없음"], reasons["읽을 수 없음"],
             reasons["원소 없음"], reasons["정수 아님"]))
    write("`Pages` 가 0 인 문서 %d · 출력 쪽 수와 `verdict.pages` 가 다른 문서 %d"
          % (sum(1 for _, _, pages in have if pages == 0),
             sum(1 for _, got, _, _ in rows if got["p1"] != got["pages"])))
    write("")
    write("| 갈래 | 문서 | %s | 차이(우리 − Pages)의 분포 |"
          % " | ".join(PROVENANCES))
    write("|---|---:|%s---|" % ("---:|" * len(PROVENANCES)))
    for name, test in (("우리 < Pages", lambda d: d < 0),
                       ("같음", lambda d: d == 0),
                       ("우리 > Pages", lambda d: d > 0)):
        part = [(got, got["pages"] - pages) for _, got, pages in have
                if test(got["pages"] - pages)]
        prov = collections.Counter(got["provenance"] for got, _ in part)
        write("| %s | %d | %s | %s |"
              % (name, len(part),
                 " | ".join(str(prov[p]) for p in PROVENANCES),
                 _spread(d for _, d in part)))
    write("")

    write("### 1-5. 우리 > `Pages` 문서의 귀속")
    write("")
    over = [(path, got, pages) for path, got, pages in have
            if got["pages"] > pages]
    write("귀속 = 짝 · 꼬리넘침이 연 쪽 · 걸침이 연 쪽 가운데 합이 넘친 쪽 이상인 "
          "가장 작은 묶음들 (`/` 는 \"어느 하나\"). 덮는다는 셈이지 판정이 아니다. "
          "셋을 다 더해도 넘친 쪽보다 작으면 가를 수 없다 — 남는 쪽은 그 모자란 "
          "수다.")
    write("")
    verdicts = collections.Counter()
    verdict_excess = collections.Counter()
    for _, got, pages in over:
        key = attribute(got["pages"] - pages, suspects(got))
        key = key.split(" — ", 1)[0]
        verdicts[key] += 1
        verdict_excess[key] += got["pages"] - pages
    write("| 귀속 | 문서 | 넘친 쪽 합 |")
    write("|---|---:|---:|")
    for key in sorted(verdicts, key=lambda k: (-verdicts[k], k)):
        write("| %s | %d | %d |" % (key, verdicts[key], verdict_excess[key]))
    write("| 합 | %d | %d |" % (len(over), sum(verdict_excess.values())))
    write("")
    write("| 문서 | 쪽 | Pages | 넘친 쪽 | provenance | 짝 | 꼬리넘침 | 걸침 | 귀속 |")
    write("|---|---:|---:|---:|---|---:|---:|---:|---|")
    for path, got, pages in sorted(
            over, key=lambda r: (-(r[1]["pages"] - r[2]),
                                 _nfc(r[0]).encode("utf-8"))):
        size = suspects(got)
        write("| %s | %d | %d | %d | %s | %d | %d | %d | %s |"
              % (short(path), got["pages"], pages, got["pages"] - pages,
                 got["provenance"], size["짝"], size["꼬리넘침"], size["걸침"],
                 attribute(got["pages"] - pages, size)))
    write("")


# ── 묶음 ─────────────────────────────────────────────────────────────────


def _print_of(paths) -> str:
    """목록의 지문 — NFC 로 고친 경로를 줄 세워 이은 글의 sha256 앞 16 글자."""
    joined = "\n".join(sorted(_nfc(p) for p in paths))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:16]


def main() -> int:
    if not PATHS:
        raise SystemExit(USAGE)
    head = witnesses()
    order = sorted(PATHS, key=lambda p: _nfc(p).encode("utf-8"))
    rows, failed, drift = [], [], []
    for path in order:
        try:
            doc = parse.parse(path)
            labels, markdown = chain(
                doc, read=lambda target, src=path: parse.part(src, target))
            got = measure(labels, markdown)
            if convert(path)[0] != markdown:
                drift.append(path)
            pages, reason = app_pages(path)
        except Exception as exc:  # noqa: BLE001 — 변환 실패는 세고 넘어간다
            failed.append((path, type(exc).__name__))
            continue
        rows.append((path, got, pages, reason))

    lines = []
    write = lines.append
    write("# Q-140 — 출력 쪽 번호가 한 번에 2 이상 뛰는 자리의 경계 근거 (측정 전용)")
    write("")
    write("03_src 묶음 해시 %s · 도구 05_external/tools/q140_jumps.py · "
          "문서 차례는 NFC 경로 차례" % TREE)
    write("목록 — 경로 %d · 지문 %s · 변환 %d · 실패 %d%s · convert 와 다른 출력 %d%s"
          % (len(PATHS), _print_of(PATHS), len(rows), len(failed),
             " (%s)" % " · ".join("%s %s" % (short(p), e) for p, e in failed)
             if failed else "",
             len(drift),
             " (%s)" % " · ".join(short(p) for p in drift) if drift else ""))
    for line in head:
        write(line)
    write("")
    summary(rows, write)

    def is_over(row):
        return row[2] is not None and row[1]["pages"] > row[2]

    def is_busy(row):
        return bool(row[1]["jumps"] or row[1]["overlaps"] or row[1]["stray"])

    over = [row for row in rows if is_over(row)]
    write("## 2. 우리 > `Pages` 문서 — 전부 (%d)" % len(over))
    write("")
    write("문서 줄 · 귀속 · 뛰는 자리(함께 민 경계) · 겹친 자리(블록의 경계 전부).")
    write("")
    for path, got, pages, _ in over:
        detail(path, got, pages, write)
        write("")
    busy = [row for row in rows if not is_over(row) and is_busy(row)]
    write("## 3. 그 밖의 문서 — 뛰는 자리 · 겹친 자리 · 뛰는 자리 밖 보이지 않는 "
          "쪽이 있는 것 (%d)" % len(busy))
    write("")
    for path, got, pages, _ in busy:
        detail(path, got, pages, write)
        write("")
    calm = [row for row in rows if not is_over(row) and not is_busy(row)]
    write("## 4. 그 밖의 문서 — 문서 줄만 (%d)" % len(calm))
    write("")
    for path, got, pages, _ in calm:
        write(doc_line(path, got, pages))
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
