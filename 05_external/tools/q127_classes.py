# -*- coding: utf-8 -*-
"""Q-127 — 꼴(class) 단위 제목 판정의 초안 전 측정 (D-159). 측정 전용.

    python3 -I -B 05_external/tools/q127_classes.py --src <사본의 03_src> \\
        --tree <묶음 해시> <경로 목록 파일> <결과 .txt>

판정을 바꾸지 않는다 — 사본 제품의 등급을 읽어 꼴로 모으고 센다. 목록의
상대 경로는 저장소 뿌리에서 연다(도구가 뿌리로 옮겨 간다). 결과의 문서 차례는
NFC 경로의 차례다 — 목록 파일의 차례와 NFC/NFD 에 결과가 기대지 않는다.

## 제품은 `git archive` 사본으로 읽는다

`--src` 는 `git archive <커밋> 03_src` 로 꺼낸 사본의 `03_src` 다. 작업 트리의
`03_src` 는 다른 작업자가 고치는 중일 수 있다. `--src` · `--tree` 는 import
보다 먼저 `sys.argv` 에서 꺼낸다(뒤에서 넣으면 작업 트리가 앞에 온다). 다음
가운데 하나면 스스로 멈춘다.

    ㉠ `--src` 가 이 저장소 안이다 — 작업 트리를 겨눴다
    ㉡ `--src` 를 git 의 tree 객체 규칙으로 다시 센 해시가 `--tree` 와 다르다
       (blob · tree 의 SHA-1 · 모드 100644/100755 · `__pycache__` 는 뺀다)
    ㉢ import 된 `word2md` 가 `--src` 밖에서 왔다
    ㉣ 사본의 C4 정의가 아래 글자와 다르다

적재 자리는 표준오류로만 찍는다. 결과 머리에는 다시 센 묶음 해시를 적고
사본의 자리(절대 경로)는 적지 않는다.

## 판정 범위 · 구성원

판정 범위는 지금 제품이 추론 제목을 판정하는 범위다 — `pipeline.run` 의
`labels.grades`(`_outside_box` — 글상자 밖 · 파트 밖) 가운데 `container` 가
`body` 인 문단. 표 칸 문단을 빼는 것은 D-72(표 칸은 E1) 그대로다.

    선언 문단   `Grade.declared` — `declared_tier` 가 잡는 것 · Title 스타일.
                꼴에 넣지 않고 수만 적는다 (D-159)
    글자 없음   `site.text.strip()` 가 빈 문단 — 꼴에 넣지 않는다 (갈래 ㈀)
    구성원      그 밖의 문단

## 꼴 키 = (문서, 번호 모양, 서식 서명 σ)

꼴은 문서 안에서만 모은다 — σ 의 크기 서열 · 앞 간격 서열이 그 문서의 것이다.
번호 모양은 하나만이고 위에서부터 첫째다.

    auto:<ilvl>  `numbers.effective(para)` 가 있다 — 스타일 사슬 포함 · ilvl 은
                 0 부터 (갈래 ㈁)
    dot:<깊이>   C1 — 사본의 신호(`Grade.signals`). 깊이 = `headings._DOTTED`
                 의 마디 수 (`1.` 1 · `1.1` 2 · `1.1.1` 3)
    head:<낱말>  C4 — D-159 로 늘린 목록 `C4_WIDE`. 낱말은 소문자 정규형,
                 `제 1 장` 꼴은 숫자를 N 으로 (`제N장`)
    num:other    위에 들지 않는 줄 머리 번호 `OTHER_NUM`
    none         그 밖

지금 제품의 C4 — 사본 `headings._HEAD_WORD` (대소문자 무시)를 읽어 확인했다:

    ^\\s*(제\\s*\\d+\\s*[장절조항편부]|부록|Chapter|Section|Part|Appendix|Annex)\\b

D-159 가 더한 낱말은 `Article` · `Статья` · `Глава` · `Раздел` 이다.

`OTHER_NUM` 은 줄 머리(앞 공백 허용)의 다음 꼴이다. 토큰 = 숫자 열 · 로마
숫자 · 라틴 글자 하나 · 한글 음절 하나 · 키릴 글자 하나.

    (토큰) · （토큰）
    토큰) · 토큰）
    로마 숫자 · 글자 하나 + `.` + 공백          `IV. ` · `a. ` · `가. `
    숫자 마디(`.` · `-` 로 잇고 끝 `.` · `)` 허용) + 공백
                                              C1 밖 — 점 없는 정수 · 세 자리 마디
    둘레 문자 (U+2460–24FF · U+2776–2793 · U+3200–32FF)   `①` · `ⓐ` · `❶` · `㉠`

서식 서명 σ — 사본의 정의 그대로다.

    sz  실효 크기 `stats.para_size` (반 포인트) · 없으면 `stats.body_size`
    b   전체 굵음 `stats.para_bold` (B2)
    c   가운데 정렬 — B6 (`Grade.signals` · 문단 직접 `pPr/jc`)
    u   대문자 또는 밑줄 — B4 (`Grade.signals` · 런 직접)
    sp  앞 간격 서열 `stat.space_tier(stats.space_before(para))` — 0 이 최상위 ·
        `-` 는 앞 간격이 없거나 0. **변형 A 는 넣고 변형 B 는 뺀다**

## 지금 판정

`Grade.grade` 의 확정(`confirmed`) · 약함(`weak`) · 아님(빈 값). 태그는
`labels.refined` 에서 그 경로 노드의 `tag` 다. **갈리는 꼴** = 구성원의 등급이
둘 이상인 꼴. 짧음 = X1 이 없다(길이가 `stats.median_len` 이하) — 본문 중위가
0 인 문서는 X1 이 걸리지 않으므로 `-` 다. 문장 끝 = C3 이 없다.

## 정의가 갈리는 자리 — 두 값을 적는다

    ㈀ 글자 없는 문단 — 본 값은 꼴에 넣지 않는다 · 넣은 값을 따로 적는다
    ㈁ `numId` 가 빈 값 · `0` 인 실효 번호 — 본 값은 카드의 글자대로
       `numbers.effective` 가 있으면 `auto` (X3 · A6 과 같은 눈). 다른 값은
       목록 판정(`blocks.py`)과 `numbers.label` 의 눈 — 그 둘은 빈 값 · `0`
       을 "번호 제거" 로 보고 번호로 세지 않는다
    ㈂ ④ 의 "판정이 다른 A 꼴 쌍" — 등급 집합이 다르다 · 둘 다 한 등급이고 그
       등급이 다르다
    ㈃ 문서당 꼴 수의 중위 — 변환한 모든 문서 · 꼴이 하나 이상인 문서

꼴 사이 포함 관계로 수준을 정하는 측정과 문단을 이름과 본문으로 나누는 측정은
하지 않는다 (D-159 가 이번 범위에서 뺐다).
"""

from __future__ import annotations

import collections
import hashlib
import io
import os
import re
import statistics
import sys
import traceback
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))
USAGE = ("사용법: q127_classes.py --src <사본의 03_src> --tree <묶음 해시> "
         "<경로 목록 파일> <결과 .txt>")


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    파일은 `blob <길이>\\0<바이트>` 의 SHA-1 이고, 디렉터리는 항목
    `<모드> <이름>\\0<해시 20바이트>` 를 이름 차례(디렉터리 이름은 끝에 `/` 를
    붙여 견준다)로 이은 것의 SHA-1 이다. 실행 비트가 있으면 모드 100755 다.
    `__pycache__` 는 import 가 만드는 것이라 뺀다.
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
    """`--src` · `--tree` 를 꺼내 사본인지 확인하고 `sys.path[0]` 에 넣는다."""
    found = {"--src": None, "--tree": None}
    rest = [argv[0]]
    index = 1
    while index < len(argv):
        if argv[index] in found and index + 1 < len(argv):
            found[argv[index]] = argv[index + 1]
            index += 2
            continue
        rest.append(argv[index])
        index += 1
    src, tree = found["--src"], found["--tree"]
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
    return src, got, rest


SRC, TREE, ARGV = _take(sys.argv)

import word2md  # noqa: E402

_WHERE = os.path.realpath(list(word2md.__path__)[0])
if not _WHERE.startswith(SRC + os.sep):
    raise SystemExit("word2md 가 사본이 아닌 곳에서 왔다: %s" % _WHERE)
sys.stderr.write("word2md <- %s\n" % _WHERE)

from word2md import parse  # noqa: E402
from word2md.dla import headings, numbers, pipeline, stats, walk  # noqa: E402

# 지금 제품의 C4. 사본의 정의와 글자로 맞대 본다 (㉣)
C4_NOW = (r"^\s*(제\s*\d+\s*[장절조항편부]|부록|Chapter|Section|Part|Appendix"
          r"|Annex)\b")
if (headings._HEAD_WORD.pattern != C4_NOW
        or not headings._HEAD_WORD.flags & re.IGNORECASE):
    raise SystemExit("사본의 C4 정의가 머리말의 글자와 다르다")
# D-159 로 늘린 목록 — 지금 목록 뒤에 더한다 (지금 낱말이 먼저 맞는다)
C4_WIDE = re.compile(
    r"^\s*(제\s*\d+\s*[장절조항편부]|부록|Chapter|Section|Part|Appendix|Annex"
    r"|Article|Статья|Глава|Раздел)\b", re.IGNORECASE)
# 더한 낱말의 정규형 — 곁 셈이 이 차례로 적는다
ADDED = ("article", "статья", "глава", "раздел")

_ROMAN_UPPER = (r"(?=[IVXLCDM])M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})"
                r"(?:IX|IV|V?I{0,3})")
_ROMAN_LOWER = (r"(?=[ivxlcdm])m{0,3}(?:cm|cd|d?c{0,3})(?:xc|xl|l?x{0,3})"
                r"(?:ix|iv|v?i{0,3})")
_ONE = r"(?:%s|%s|[A-Za-z]|[가-힣]|[А-Яа-яЁё])" % (_ROMAN_UPPER, _ROMAN_LOWER)
_TOKEN = r"(?:\d+|%s)" % _ONE
OTHER_NUM = re.compile(
    r"^\s*(?:"
    r"[(（]\s*" + _TOKEN + r"\s*[)）]"
    r"|" + _TOKEN + r"\s*[)）]"
    r"|" + _ONE + r"\.(?=\s)"
    r"|\d+(?:[.\-]\d+)*[.)]?(?=\s)"
    r"|[①-⓿❶-➓㈀-㋿]"
    r")")

# 갈래 ㈁ — 목록 판정이 번호로 세지 않는 `numId`
_REMOVED = ("", "0")
FAMILIES = ("auto", "dot", "head", "num", "none")
_FAMILY_NAME = {"auto": "auto:*", "dot": "dot:*", "head": "head:*",
                "num": "num:other", "none": "none"}
GRADES = (("confirmed", "확정"), ("weak", "약함"), ("", "아님"))
_GRADE_NAME = dict(GRADES)
TOP = 30
EXAMPLES = 3
EXAMPLE_KEEP = 40
SHOW_KEEP = 50
# 카드 ⑤ 가 이름을 부른 두 문서
SHOW = ("05_external/data/bizdocbench/files/legal_021.docx",
        "00_test/sample/sample.docx")

Member = collections.namedtuple(
    "Member", "path text grade tag shape plain sig short sentence ratio "
              "empty num_id added")
Doc = collections.namedtuple(
    "Doc", "rel median members declared declared_added")


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _word(found: str) -> str:
    """머리 낱말의 정규형 — 소문자. `제 1 장` 꼴은 `제N장` 이다."""
    if found.startswith("제"):
        return re.sub(r"\s*\d+\s*", "N", found)
    return found.lower()


def _shape(got, text: str, signals, plain: bool) -> str:
    """번호 모양 하나. `plain` 이면 빈 값 · `0` 의 `numId` 는 번호가 아니다."""
    if got is not None and not (plain and got[0] in _REMOVED):
        return "auto:%d" % got[1]
    if "C1" in signals:
        return "dot:%d" % len(headings._DOTTED.match(text).group(1).split("."))
    found = C4_WIDE.match(text)
    if found:
        return "head:" + _word(found.group(1))
    if OTHER_NUM.match(text):
        return "num:other"
    return "none"


def measure(rel: str) -> Doc:
    """문서 하나 — 판정 범위의 선언 문단 수와 구성원(글자 없는 문단 포함)."""
    doc = parse.parse(rel)
    labels = pipeline.run(doc)
    stat = labels.stats
    site = {one.path: one for one in walk.paragraphs(doc)}
    tag = {node.path: node.tag for node in labels.refined}
    members, declared, declared_added = [], 0, 0
    for item in labels.grades:
        one = site.get(item.path)
        if one is None or one.container != "body":
            continue
        text = one.text.strip()
        found = C4_WIDE.match(text)
        added = _word(found.group(1)) if found else ""
        added = added if added in ADDED else ""
        if item.declared:
            declared += 1
            declared_added += bool(added)
            continue
        para, signals = one.para, item.signals
        got = numbers.effective(para)
        size = stats.para_size(para)
        if size is None:
            size = stat.body_size
        sig = (size, stats.para_bold(para), "B6" in signals, "B4" in signals,
               stat.space_tier(stats.space_before(para)))
        members.append(Member(
            path=item.path, text=text, grade=item.grade,
            tag=tag.get(item.path, ""),
            shape=_shape(got, text, signals, False),
            plain=_shape(got, text, signals, True), sig=sig,
            short=("X1" not in signals) if stat.median_len else None,
            sentence="C3" not in signals,
            ratio=len(text) / stat.median_len if stat.median_len else None,
            empty=not text, num_id=got[0] if got is not None else None,
            added=added))
    return Doc(rel=nfc(rel), median=stat.median_len, members=members,
               declared=declared, declared_added=declared_added)


# ── 꼴 ─────────────────────────────────────────────────────────────────

def group(docs, variant: str, *, empty: bool = False, plain: bool = False):
    """꼴 키 → 구성원 목록. 문서 차례 · 처음 나온 차례다 (dict 삽입 차례)."""
    out = {}
    for doc in docs:
        for one in doc.members:
            if one.empty and not empty:
                continue
            sig = one.sig if variant == "A" else one.sig[:4]
            key = (doc.rel, one.plain if plain else one.shape, sig)
            out.setdefault(key, []).append(one)
    return out


def _family(key) -> str:
    return key[1].split(":")[0]


def _split(members) -> bool:
    return len({one.grade for one in members}) > 1


def _minority(members) -> int:
    """다수 등급과 다른 구성원 수 — 규모를 재는 값이다 (판정 규칙이 아니다)."""
    return len(members) - max(collections.Counter(
        one.grade for one in members).values())


def summarize(classes, docs):
    per = collections.Counter(key[0] for key in classes)
    counts = [per.get(doc.rel, 0) for doc in docs]
    most = max(counts) if counts else 0
    split = {key: value for key, value in classes.items() if _split(value)}
    return {
        "classes": len(classes),
        "members": sum(len(value) for value in classes.values()),
        "median_all": statistics.median(counts) if counts else 0,
        "median_some": (statistics.median([n for n in counts if n])
                        if any(counts) else 0),
        "some": sum(1 for n in counts if n),
        "max": most,
        "max_doc": next((doc.rel for doc, n in zip(docs, counts)
                         if n == most), ""),
        "single": sum(1 for value in classes.values() if len(value) == 1),
        "split": split,
        "split_members": sum(len(value) for value in split.values()),
        "split_docs": len({key[0] for key in split}),
        "minority": sum(_minority(value) for value in split.values()),
    }


# ── 글자 ───────────────────────────────────────────────────────────────

def _n(value) -> str:
    """중위 같은 수 — 정수면 정수로 적는다."""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _frac(part: int, whole: int) -> str:
    return "%d / %d (%.4f)" % (part, whole, part / whole if whole else 0.0)


def _diff(a, b) -> str:
    return "%+d" % (b - a)


def _show(text: str, keep: int) -> str:
    """표 칸에 넣는 글자 — 앞 `keep` 자 · 탭 ⇥ · 줄바꿈 ⏎ · `|` 막음."""
    cut = text[:keep] + ("…" if len(text) > keep else "")
    return (cut.replace("\t", "⇥").replace("\n", "⏎").replace("\r", "⏎")
            .replace("|", "\\|"))


def _sig_text(sig) -> str:
    size, bold, center, marked = sig[:4]
    out = "sz=%s b=%d c=%d u=%d" % ("-" if size is None else size,
                                    bold, center, marked)
    if len(sig) == 5:
        out += " sp=%s" % ("-" if sig[4] is None else sig[4])
    return out


def _key_text(key) -> str:
    return "%s · %s" % (key[1], _sig_text(key[2]))


def _grades_text(members) -> str:
    count = collections.Counter(one.grade for one in members)
    return " · ".join("%s %d" % (name, count.get(grade, 0))
                      for grade, name in GRADES)


def _short_text(members) -> str:
    known = [one for one in members if one.short is not None]
    if not known:
        return "-"
    return "%d/%d" % (sum(1 for one in known if one.short), len(known))


def _sentence_text(members) -> str:
    return "%d/%d" % (sum(1 for one in members if one.sentence), len(members))


def _examples(members) -> str:
    """등급마다 첫 구성원 · 모자라면 문서 차례로 채워 셋."""
    picked = []
    for grade, _ in GRADES:
        for one in members:
            if one.grade == grade:
                picked.append(one)
                break
    for one in members:
        if len(picked) >= EXAMPLES:
            break
        if one not in picked:
            picked.append(one)
    picked.sort(key=members.index)
    return " / ".join("[%s] %s" % (_GRADE_NAME[one.grade],
                                   _show(one.text, EXAMPLE_KEEP))
                      for one in picked[:EXAMPLES])


def _ranked(split):
    return sorted(split.items(),
                  key=lambda kv: (-len(kv[1]), kv[0][0], _key_text(kv[0])))


def _table(head, rows):
    out = ["| " + " | ".join(head) + " |",
           "|" + "|".join("---" for _ in head) + "|"]
    out.extend("| " + " | ".join(str(cell) for cell in row) + " |"
               for row in rows)
    return out


# ── 결과 ───────────────────────────────────────────────────────────────

def render(docs, skipped, total: int):
    out = []
    members = [one for doc in docs for one in doc.members]
    full = [one for one in members if not one.empty]
    empty = [one for one in members if one.empty]
    declared = sum(doc.declared for doc in docs)
    classes = {"A": group(docs, "A"), "B": group(docs, "B")}
    sums = {name: summarize(value, docs) for name, value in classes.items()}
    a, b = sums["A"], sums["B"]

    out.append("# Q-127 — 꼴(class) 단위 제목 판정의 초안 전 측정 (D-159 · "
               "측정 전용) · 묶음 해시 %s" % TREE)
    out.append("")
    out.append("만든 명령: `python3 -I -B 05_external/tools/q127_classes.py "
               "--src <git archive 사본의 03_src> --tree %s <경로 목록> "
               "05_external/results/Q127_classes.txt` — 경로 목록은 "
               "`find 05_external/data 00_test -name '*.docx' ! -name '~$*' "
               "| LC_ALL=C sort`" % TREE[:8])
    out.append("")
    out.append("경로 %d · 변환 %d · 건너뜀 %d — %s"
               % (total, len(docs), len(skipped),
                  " · ".join("%s (%s)" % item for item in skipped) or "없음"))
    out.append("판정 범위 문단(본문 흐름 · 표 칸 밖 · 글상자 밖 · 파트 밖) %d "
               "— 선언 %d (꼴에 넣지 않음) · 글자 없음 %d (꼴에 넣지 않음 · "
               "갈래 ㈀) · **구성원 %d**"
               % (declared + len(members), declared, len(empty), len(full)))
    out.append("구성원의 등급 — %s" % _grades_text(full))
    out.append("σ 의 글자: sz 실효 크기(반 포인트) · b 전체 굵음(B2) · "
               "c 가운데(B6) · u 대문자 또는 밑줄(B4) · sp 앞 간격 서열(0 이 "
               "최상위 · `-` 는 앞 간격 없음 또는 0). 변형 A 는 sp 를 넣고 "
               "B 는 뺀다. 등급: 확정 · 약함 · 아님(사본 `labels.grades`). "
               "꼴은 문서 안에서만 모은다")
    out.append("")

    out.append("## ① 꼴 수")
    out.append("")
    out.extend(_table(("값", "A (sp 넣음)", "B (sp 뺌)", "B − A"), [
        ("꼴", a["classes"], b["classes"],
         _diff(a["classes"], b["classes"])),
        ("문서당 중위 — 변환 %d문서 (㈃)" % len(docs), _n(a["median_all"]),
         _n(b["median_all"]), ""),
        ("문서당 중위 — 꼴이 있는 문서 (㈃)",
         "%s (%d문서)" % (_n(a["median_some"]), a["some"]),
         "%s (%d문서)" % (_n(b["median_some"]), b["some"]), ""),
        ("문서당 최대", "%d — %s" % (a["max"], a["max_doc"]),
         "%d — %s" % (b["max"], b["max_doc"]), ""),
        ("구성원 문단", a["members"], b["members"],
         _diff(a["members"], b["members"])),
    ]))
    out.append("")
    out.append("번호 모양별 (구성원 문단 · 꼴)")
    out.append("")
    rows = []
    for family in FAMILIES:
        rows.append((_FAMILY_NAME[family],
                     sum(1 for one in full
                         if one.shape.split(":")[0] == family),
                     sum(1 for key in classes["A"] if _family(key) == family),
                     sum(1 for key in classes["B"] if _family(key) == family)))
    out.extend(_table(("번호 모양", "구성원 문단", "A 꼴", "B 꼴"), rows))
    out.append("")

    out.append("## ② 구성원 하나짜리 꼴")
    out.append("")
    out.extend(_table(("값", "A", "B", "B − A"), [
        ("꼴 기준 (하나짜리 꼴 / 꼴)", _frac(a["single"], a["classes"]),
         _frac(b["single"], b["classes"]), _diff(a["single"], b["single"])),
        ("문단 기준 (하나짜리 꼴의 문단 / 구성원)",
         _frac(a["single"], a["members"]), _frac(b["single"], b["members"]),
         _diff(a["single"], b["single"])),
    ]))
    out.append("")

    out.append("## ③ 지금 판정이 꼴 안에서 갈리는 꼴 (확정 · 약함 · 아님 "
               "가운데 둘 이상)")
    out.append("")
    rows = []
    for family in FAMILIES + ("합",):
        cells = [_FAMILY_NAME.get(family, family)]
        for name in ("A", "B"):
            split = {key: value for key, value in sums[name]["split"].items()
                     if family == "합" or _family(key) == family}
            cells.extend((len(split), sum(len(v) for v in split.values()),
                          len({key[0] for key in split})))
        rows.append(cells)
    out.extend(_table(("번호 모양", "A 꼴", "A 문단", "A 문서", "B 꼴",
                       "B 문단", "B 문서"), rows))
    out.append("")
    out.append("갈리는 꼴에서 다수 등급과 다른 구성원(규모를 재는 값 · 판정 규칙이 "
               "아니다): A %d · B %d" % (a["minority"], b["minority"]))
    out.append("갈리는 꼴의 구성원 등급: A %s · B %s" % tuple(
        _grades_text([one for value in sums[name]["split"].values()
                      for one in value]) for name in ("A", "B")))
    out.append("")
    out.append("번호 모양 전체 글자별 (갈리는 꼴 · 문단)")
    out.append("")
    shapes = sorted({key[1] for name in ("A", "B")
                     for key in sums[name]["split"]})
    rows = []
    for shape in shapes:
        cells = [shape]
        for name in ("A", "B"):
            split = [v for k, v in sums[name]["split"].items()
                     if k[1] == shape]
            cells.extend((len(split), sum(len(v) for v in split)))
        rows.append(cells)
    out.extend(_table(("번호 모양", "A 꼴", "A 문단", "B 꼴", "B 문단"), rows))
    out.append("")
    out.append("짧음 = 길이가 본문 중위 이하(X1 없음)인 구성원 / 본문 중위가 "
               "있는 구성원 (`-` 는 그 문서의 본문 중위가 0). 문장 끝 = C3 이 "
               "없는 구성원 / 구성원. 예시는 등급마다 첫 구성원 · 모자라면 문서 "
               "차례로 채운 셋이고 앞 %d자다" % EXAMPLE_KEEP)
    for name in ("A", "B"):
        ranked = _ranked(sums[name]["split"])
        out.append("")
        out.append("### ③-%s 상위 %d (구성원 수 차례) — 갈리는 꼴 %d 가운데"
                   % (name, TOP, len(ranked)))
        out.append("")
        out.extend(_table(
            ("#", "문서", "꼴 키", "구성원", "등급 분포", "짧음", "문장 끝",
             "예시"),
            [(index, key[0], _key_text(key), len(value), _grades_text(value),
              _short_text(value), _sentence_text(value), _examples(value))
             for index, (key, value) in enumerate(ranked[:TOP], 1)]))
        if len(ranked) > TOP:
            out.append("")
            out.append("### ③-%s 나머지 갈리는 꼴 %d" % (name, len(ranked) - TOP))
            out.append("")
            out.extend(_table(
                ("#", "문서", "꼴 키", "구성원", "등급 분포", "짧음",
                 "문장 끝"),
                [(index, key[0], _key_text(key), len(value),
                  _grades_text(value), _short_text(value),
                  _sentence_text(value))
                 for index, (key, value) in enumerate(ranked[TOP:], TOP + 1)]))
    out.append("")
    out.extend(_merges(classes, sums))
    out.append("")
    out.extend(_forks(docs, sums))
    out.append("")
    out.extend(_side(docs, full))
    out.append("")
    for rel in SHOW:
        out.extend(_listing(docs, classes, rel))
    return out


def _merges(classes, sums):
    """④ — B 의 꼴 하나에 드는 A 의 꼴들."""
    a, b = sums["A"], sums["B"]
    inside = collections.OrderedDict()
    for key in classes["A"]:
        inside.setdefault((key[0], key[1], key[2][:4]), []).append(key)
    merged = {key: value for key, value in inside.items() if len(value) > 1}
    pairs = differ = uniform = 0
    for value in merged.values():
        sets = [{one.grade for one in classes["A"][key]} for key in value]
        for i in range(len(sets)):
            for j in range(i + 1, len(sets)):
                pairs += 1
                differ += sets[i] != sets[j]
                uniform += (len(sets[i]) == 1 and len(sets[j]) == 1
                            and sets[i] != sets[j])
    fresh = [key for key in b["split"]
             if not any(_split(classes["A"][part]) for part in inside[key])]
    out = ["## ④ 앞 간격 서열을 넣을 때(A)와 뺄 때(B)", ""]
    out.extend(_table(("값", "A", "B", "B − A"), [
        ("① 꼴", a["classes"], b["classes"],
         _diff(a["classes"], b["classes"])),
        ("② 하나짜리 꼴", a["single"], b["single"],
         _diff(a["single"], b["single"])),
        ("③ 갈리는 꼴", len(a["split"]), len(b["split"]),
         _diff(len(a["split"]), len(b["split"]))),
        ("③ 갈리는 꼴의 문단", a["split_members"], b["split_members"],
         _diff(a["split_members"], b["split_members"])),
        ("③ 갈리는 꼴의 문서", a["split_docs"], b["split_docs"],
         _diff(a["split_docs"], b["split_docs"])),
        ("③ 다수 등급과 다른 구성원", a["minority"], b["minority"],
         _diff(a["minority"], b["minority"])),
    ]))
    out.append("")
    out.extend(_table(("B 에서 합쳐지는 A 의 꼴", "값"), [
        ("A 꼴 둘 이상이 합쳐진 B 꼴",
         "%d (그 안의 A 꼴 %d · 문단 %d)"
         % (len(merged), sum(len(v) for v in merged.values()),
            sum(len(classes["A"][k]) for v in merged.values() for k in v))),
        ("합쳐지는 A 꼴 쌍", pairs),
        ("그 가운데 지금 판정이 다른 쌍 — 등급 집합이 다르다 (㈂)", differ),
        ("그 가운데 지금 판정이 다른 쌍 — 둘 다 한 등급이고 다르다 (㈂)",
         uniform),
        ("B 에서 새로 갈리는 꼴 — A 의 구성 꼴이 모두 한 등급",
         "%d (문단 %d · 문서 %d)"
         % (len(fresh), sum(len(b["split"][k]) for k in fresh),
            len({k[0] for k in fresh}))),
    ]))
    out.append("")
    out.append("### ④ B 에서 새로 갈리는 꼴 %d — 구성 A 꼴(sp · 등급 분포)"
               % len(fresh))
    out.append("")
    rows = []
    for key in sorted(fresh, key=lambda k: (-len(b["split"][k]), k[0],
                                            _key_text(k))):
        parts = " / ".join(
            "sp=%s %s(%s)" % ("-" if part[2][4] is None else part[2][4],
                              len(classes["A"][part]),
                              _grades_text(classes["A"][part]))
            for part in inside[key])
        rows.append((key[0], _key_text(key), len(b["split"][key]), parts))
    out.extend(_table(("문서", "B 꼴 키", "구성원", "구성 A 꼴"), rows))
    return out


def _forks(docs, sums):
    """갈래 ㈀ ㈁ 의 다른 값 — ① ② ③ 의 머리 수만."""
    out = ["## 정의가 갈리는 자리 — ① ② ③ 의 머리 수", ""]
    rows = []
    for name, keys in (("본 값", {}),
                       ("㈀ 글자 없는 문단을 꼴에 넣는다", {"empty": True}),
                       ("㈁ numId 빈 값 · 0 은 번호가 아니다 (목록 판정의 눈)",
                        {"plain": True})):
        cells = [name]
        for variant in ("A", "B"):
            got = (sums[variant] if not keys
                   else summarize(group(docs, variant, **keys), docs))
            cells.extend((got["members"], got["classes"], got["single"],
                          "%d (%d · %d)" % (len(got["split"]),
                                            got["split_members"],
                                            got["split_docs"])))
        rows.append(cells)
    out.extend(_table(("갈래", "A 구성원", "A 꼴", "A 하나짜리",
                       "A 갈리는 꼴 (문단 · 문서)", "B 구성원", "B 꼴",
                       "B 하나짜리", "B 갈리는 꼴 (문단 · 문서)"), rows))
    return out


def _side(docs, full):
    """곁 셈 — 늘린 C4 · 선언 문단 · num:other · 갈래 ㈁ 의 문단."""
    out = ["## 곁 셈", ""]

    def where(items):
        return len({rel for rel, _ in items})

    added = [(doc.rel, one) for doc in docs for one in doc.members
             if not one.empty and one.added]
    fresh = [(rel, one) for rel, one in added if one.shape.startswith("head:")]
    rows = [("구성원 가운데 늘린 낱말로 시작 (모양과 무관)", len(added),
             where(added)),
            ("그 가운데 새로 head: 가 된 것", len(fresh), where(fresh))]
    for word in ADDED:
        got = [(rel, one) for rel, one in fresh if one.added == word]
        rows.append(("  head:%s" % word, len(got), where(got)))
    shadow = [(rel, one) for rel, one in added
              if not one.shape.startswith("head:")]
    rows.append(("늘린 낱말로 시작하나 auto · dot 이 앞선 것", len(shadow),
                 where(shadow)))
    rows.append(("선언 문단 가운데 늘린 낱말로 시작 (꼴 밖)",
                 sum(doc.declared_added for doc in docs),
                 sum(1 for doc in docs if doc.declared_added)))
    rows.append(("선언 문단 (꼴 밖)", sum(doc.declared for doc in docs),
                 sum(1 for doc in docs if doc.declared)))
    other = [(doc.rel, one) for doc in docs for one in doc.members
             if not one.empty and one.shape == "num:other"]
    rows.append(("num:other 구성원", len(other), where(other)))
    for num_id in _REMOVED:
        got = [(doc.rel, one) for doc in docs for one in doc.members
               if not one.empty and one.num_id == num_id]
        rows.append(("auto 구성원 가운데 numId %s (갈래 ㈁)"
                     % ("빈 값" if not num_id else num_id), len(got),
                     where(got)))
    out.extend(_table(("값", "문단", "문서"), rows))
    return out


def _listing(docs, classes, rel):
    """⑤ — 한 문서의 꼴 목록 (A · B)."""
    doc = next((one for one in docs if one.rel == rel), None)
    out = ["## ⑤ %s" % rel, ""]
    if doc is None:
        return out + ["(변환하지 못했거나 목록에 없다)", ""]
    full = [one for one in doc.members if not one.empty]
    out.append("본문 중위 %d · 구성원 %d · 선언 %d (꼴 밖) · 글자 없음 %d (꼴 밖)"
               % (doc.median, len(full), doc.declared,
                  len(doc.members) - len(full)))
    for variant in ("A", "B"):
        mine = [(key, value) for key, value in classes[variant].items()
                if key[0] == rel]
        out.append("")
        out.append("### ⑤ %s — 꼴 %d" % (variant, len(mine)))
        for index, (key, value) in enumerate(mine, 1):
            out.append("")
            out.append("#### %s-%d · %s · 구성원 %d · %s%s"
                       % (variant, index, _key_text(key), len(value),
                          _grades_text(value),
                          " · **갈림**" if _split(value) else ""))
            out.append("")
            out.extend(_table(
                ("경로", "글자 앞 %d자" % SHOW_KEEP, "등급", "태그",
                 "길이 ÷ 본문 중위"),
                [(one.path, _show(one.text, SHOW_KEEP),
                  _GRADE_NAME[one.grade], one.tag,
                  "-" if one.ratio is None else "%.2f" % one.ratio)
                 for one in value]))
    out.append("")
    return out


def main() -> int:
    if len(ARGV) != 3:
        raise SystemExit(USAGE)
    listfile, target = os.path.realpath(ARGV[1]), os.path.realpath(ARGV[2])
    with io.open(listfile, encoding="utf-8") as handle:
        paths = [line.rstrip("\n") for line in handle if line.strip()]
    os.chdir(ROOT)
    docs, skipped = [], []
    for count, rel in enumerate(sorted(paths, key=nfc), 1):
        try:
            docs.append(measure(rel))
        except Exception as exc:  # noqa: BLE001 — 변환 실패는 건너뛰고 센다
            traceback.print_exc(file=sys.stderr)
            why = str(exc).replace(ROOT + os.sep, "")[:80]
            skipped.append((nfc(rel), "%s: %s" % (type(exc).__name__, why)))
        if count % 50 == 0:
            sys.stderr.write("%d/%d\n" % (count, len(paths)))
    lines = render(docs, skipped, len(paths))
    with io.open(target, "w", encoding="utf-8", newline="\n") as out:
        out.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
