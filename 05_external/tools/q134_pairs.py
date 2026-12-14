# -*- coding: utf-8 -*-
"""Q-134 — 확정 제목 바로 뒤의 같은 서식 비후보 줄 (D-161 의 사용자 행 · D-158). 측정 전용.

    python3 -I -B 05_external/tools/q134_pairs.py \\
        --src <base 사본의 03_src> --tree <그 묶음 해시> \\
        --old-src <Q-130 사본의 03_src> --old-tree <그 묶음 해시> \\
        <경로 목록 파일> <결과 .txt> [--review <검토 폴더>]

판정을 바꾸지 않는다 — 제품 사본의 라벨 · 등급 · 묶음 · 내림을 읽어 쌍을 세고
쌍마다 신호를 적는다. 규칙을 정하지 않는다. 목록의 상대 경로는 저장소 뿌리에서
연다. 문서 차례는 NFC 경로의 차례다. `--review` 를 주면 그 폴더(이미 있어야
한다 — 만들거나 지우지 않는다)에 사람 확인 목록 `_Q134_쌍.md` 를 쓴다.

## 쌍 — Q-130 곁 셈과 같은 정의

`q130_hj.py` 의 `_beside` 그대로다. 제목 H 마다

    ① H 의 마지막 문단에 글자 밖 내용(그림 · 차트 · 수식 · 개체 · 각주 참조)이
       있으면 건너뛴다 — 제품이 그것을 제목 줄 바로 뒤에 낸다 (F-3)
    ② 그 뒤로 글자도 글자 밖 내용도 없는 문단을 건너뛴 첫 블록 P 가 표가
       아니고 후보가 아니며 글자가 있으면 **곁** 이다
    ③ P 의 (전체 굵음 `stats.para_bold`, 가운데 — 문단 직접 `pPr/jc`) 가 H 의
       **첫** 문단의 것과 같으면 **같음**, 같고 둘 가운데 하나 이상 켜졌으면
       **쌍** 이다

후보는 제품 등급에 `Grade.tier` 가 있는 문단이다. 제목 H 는 본문 흐름(본문
문단 — 글상자에서 펼친 것 · `w:sdt` 안 포함 — 과 중첩 아닌 표를 경로의 숫자 열
차례로)의 문단 가운데 문서 제목 · 묶음의 뒤 문단이 아니고 등급이 확정인 것이다.
묶음이면 앞 문단이 열고 뒤 문단까지가 H 이고, 묶음이 아니면 글자가 있어야
한다. 출처는 선언(선언 라벨) · 추론 · 묶음이다.

## 상태 다섯 — Q-130 에서 지금까지

    Q-130    Q-130 사본에서 `q130_hj.py` 의 본 값 그대로 (내리기 전 트리 · 묶음 포함)
    +Q-131   거기에 F-115(머리 낱말 뒤 숫자를 번호로) · A 문단의 D2 없음
    +Q-132   거기에 base 사본의 `headings._SEGMENT`(줄표 번호)
    제품 전   base 사본 — 내린 제목(`Grade.why`)을 되살린 트리
    제품      base 사본 — HJ-1 뒤 (본 값 · 내린 제목은 제목이 아니다)

+Q-131 · +Q-132 의 메모리 패치는 Q-133 오라클의 P2 · P3 · P1 과 같은 글자다
(`02_docs/plan/tasks/Q-133.md` 의 "오라클을 어디서 돌리는가"). 앞의 셋은 다른
`word2md` 라 자식 프로세스(`--old`)에서 돌고 표준 출력으로 문서마다 JSON 한
줄을 넘긴다 — `q130_hj.py` · `q129_hc2.py` · `q127_classes.py` 는 고치지
않는다. 이웃한 두 상태의 쌍을 P 로 맞대 빠진 것 · 더한 것을 까닭과 함께 센다.

## 멈춤

    ㉠ `--src` · `--old-src` 가 저장소 안이다 — 작업 트리를 겨눴다
    ㉡ 다시 센 묶음 해시(git tree 객체 규칙 · `__pycache__` 뺌)가 다르다
    ㉢ import 된 `word2md` 가 사본 밖에서 왔다 · 끝에 적재된 `word2md.*` 가
       사본 밖이다 (자식은 `q127_classes.py` 가 ㉠ ㉡ ㉢ 을 한다)
    ㉣ Q-130 상태의 곁 셈이 `HJ0_report.txt` "곁 셈" 절의 본 값 수와 다르거나
       그 절의 예 행이 Q-130 상태의 쌍에 없다
    ㉤ 제품의 제목(등급으로 센 것)이 `labels.headings` 와 다르다
    ㉥ 꼴 구성원인 제목의 꼴 키(이 도구가 다시 센 것)가 `Grade.cls` 와 다르다
    ㉦ 한 상태에서 같은 P 가 곁 둘에 든다 — P 로 맞대는 셈이 서지 않는다
    ㉧ 옛 상태와 제품의 변환 문서 집합이 다르다

+Q-132 와 제품 전의 차이는 멈추지 않고 "오라클 → 제품" 단계로 센다.

## 쌍마다 신호 (제품 · 본 값)

    길이 · 낱말    P 글자(앞뒤 공백 뺌)의 글자 수 · 공백으로 나눈 낱말 수
    본문 중위      P 가 문서의 본문 중위 길이(`stats.median_len`)보다 긴가 (X1 의 눈)
    문장 끝        `headings._sentence` (C3 의 반대)
    P 첫 글자      첫 글자가 소문자 · 대문자 · 숫자 · 대소문자 없는 글자 · 기호
    대문자         대소문자가 있는 글자 가운데 대문자의 몫 — 전부 · 일부 · 없음 ·
                   `-`(대소문자 없음). 글자 런이 모두 `rPr/caps` 면 `caps` 를 붙인다
    크기           P 의 실효 크기(없으면 본문 크기)와 H 첫 문단의 것 — 같음 · 작음 · 큼
    밑줄           글자 런의 직접 `rPr/u` — 전부 · 일부 · 없음
    keepNext       H 의 마지막 문단 · P — 직접 `pPr/keepNext` 또는 스타일 (B7 의 눈)
    간격           H 마지막 문단의 뒤 · P 의 앞 · 뒤 — `heights.effective`(문단 직접 ·
                   스타일 사슬 · 문서 기본값) · pt
    다음           P 뒤 첫 블록(빈 문단 건너뜀) — 제목 · 후보 문단(약함 · 내림) ·
                   글자 문단 · 그림 문단 · 표 · 끝 — 와, 문단이면 (굵음, 가운데) 가
                   P 와 같은가
    목차 꼴        P 끝이 탭 + 숫자 (`headings._TOC_TAIL` · E8 의 눈)
    태그           H · P 의 최종 태그(`labels.refined`) — D-153 의 캡션이 보인다 ·
                   `figure` 는 문단에 `w:drawing` 이 든 것(DB 의 블록 태그) · P 가
                   글상자에서 왔으면 `상자`
    꼴 키          H 첫 문단의 (번호 모양, σ) — 제품 `headings._class_key` 를 그
                   문단의 신호로 부른 것. 선언 제목도 같은 식으로 센다
    되풀이         같은 문서에서 꼴 키가 같은 제목 가운데 쌍을 가진 것이 둘 이상

카드가 부른 신호 밖에 더한 것 — P 첫 글자 · 목차 꼴 · 태그 · 켜짐(굵음 · 가운데
가운데 무엇) · H 번호 모양(꼴 키의 앞 마디). 가설 칸(결과 머리)은 작업자가 목록을
읽고 세운 것이고 판정에 쓰지 않는다 — 사람 답이 오면 맞대 볼 칸이다.

## §6.6 세 갈래

쌍은 P 하나에 제목 하나다(㉦). 두 상태의 P 합집합에서 상태마다 0번 · 1번 ·
2번 이상을 함께 적는다.
"""

from __future__ import annotations

import collections
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import traceback
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.realpath(__file__))))
TOOLS = os.path.dirname(os.path.realpath(__file__))
USAGE = ("사용법: q134_pairs.py --src <base 사본의 03_src> --tree <묶음 해시> "
         "--old-src <Q-130 사본의 03_src> --old-tree <묶음 해시> "
         "<경로 목록 파일> <결과 .txt> [--review <검토 폴더>]")
# Q-130 의 결과 — ㉣ 의 기댓값을 여기서 읽는다 (수를 이 파일에 적지 않는다)
HJ0 = os.path.join("05_external", "results", "HJ0_report.txt")
HJ0_SECTION = "## 곁 셈"
HJ0_ROWS = (("곁", "제목 바로 뒤 첫 블록이 비후보 글자 문단"),
            ("쌍", "(굵음, 가운데) 같음 · 하나 이상 켜짐"),
            ("선언", "제목 출처 선언"), ("추론", "제목 출처 추론"),
            ("묶음", "제목 출처 묶음"),
            ("같음", "(굵음, 가운데) 그대로 같음 (켜짐 묻지 않음)"))
# 옛 상태 셋의 이름 — 자식이 거는 메모리 패치
PATCHES = ("q130", "q131", "q132")
STATES = ("Q-130", "+Q-131", "+Q-132", "제품 전", "제품")
STEPS = (("Q-131", 0, 1), ("Q-132", 1, 2), ("오라클 → 제품", 2, 3),
         ("내리기", 3, 4))
SOURCES = ("선언", "추론", "묶음")
# Q-131 의 F-115 — 머리 낱말 꼴의 번호 (Q-133 오라클 P2 의 글자 그대로)
HEAD_NUM = re.compile(
    r"^\s*(?:제\s*(\d+)\s*[장절조항편부]|(?:부록|Chapter|Section|Part|Appendix"
    r"|Annex|Article|Статья|Глава|Раздел)\s*(\d+(?:\.\d+)*))", re.IGNORECASE)
SHORT = 40      # 결과 파일 칸의 글자 수
LONG = 120      # 사람 확인 목록의 H · P 글자 수
NEXT = 60       # 다음 블록의 첫 글자 수 (카드)
REVIEW = "_Q134_쌍.md"
WORDS = re.compile(r"\S+")


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q127_classes.tree_hash` 와 같은 규칙이다 — 파일은 blob 의 SHA-1, 디렉터리는
    항목을 이름 차례(디렉터리는 끝에 `/` 를 붙여 견준다)로 이은 tree 의 SHA-1,
    실행 비트가 있으면 모드 100755. `__pycache__` 는 뺀다.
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


MODE = "old" if "--old" in sys.argv else "main"
if MODE == "main":
    _OPTS, _REST = _take(sys.argv, ("--src", "--tree", "--old-src",
                                    "--old-tree", "--review"))
    SRC, TREE = _copy(_OPTS.get("--src"), _OPTS.get("--tree"))
    OLD_SRC, OLD_TREE = _copy(_OPTS.get("--old-src"), _OPTS.get("--old-tree"))
    sys.path.insert(0, SRC)
    import word2md  # noqa: E402

    _WHERE = os.path.realpath(list(word2md.__path__)[0])
    if not _WHERE.startswith(SRC + os.sep):
        raise SystemExit("㉢ word2md 가 사본이 아닌 곳에서 왔다: %s" % _WHERE)
    sys.stderr.write("word2md <- %s\n" % _WHERE)
    from word2md import parse  # noqa: E402
    from word2md.dla import (  # noqa: E402
        headings, heights, pipeline, stats, walk)


# ── 자식 — Q-130 사본의 옛 상태 ────────────────────────────────────────

def _patch_q131(q130, counts) -> None:
    """Q-131 이 Q-130 의 계산과 달리 한 것 둘을 `q129.measure` 뒤에 건다.

    Q-133 오라클의 P2(F-115 — 번호 없는 구성원이 머리 낱말로 시작하면 머리
    낱말 뒤 숫자 · `제 N 장` 은 낱말 안 숫자) · P3(A 문단의 D2 없음 — ㈑ 본 값
    후보 집합 위의 D1 ∨ D3 로 다시 센다) 그대로다.
    """
    q129, q127, heads = q130.q129, q130.q127, q130.headings
    confirmed, weak = q130.CONFIRMED, q130.WEAK
    original = q129.measure

    def head_nums(text):
        if heads._SEGMENT.match(text) or not q127.C4_WIDE.match(text):
            return None
        got = HEAD_NUM.match(text)
        if not got:
            return None
        return tuple(int(x) for x in (got.group(1) or got.group(2)).split("."))

    def measure(rel):
        doc = original(rel)
        members = []
        for one in doc.members:
            got = one.nums if one.nums is not None else head_nums(one.text)
            if got != one.nums:
                counts["p2"] += 1
                doc.where[one.path] = (doc.where[one.path][0], got)
                one = one._replace(nums=got)
            members.append(one)
        doc.members = members
        final = q129.Opts(cand="final")
        _, keys, verdicts, _ = q129.judge(doc, final)
        kinds = [q129._kind(one, final) for one in doc.members]
        tier = q130._candidates(doc, final, kinds, keys, verdicts)
        has1, has3 = q129.d1(doc, tier), q129.d3(doc, tier)
        members = []
        for kind, one in zip(kinds, doc.members):
            if kind == "A" and one.grade in (confirmed, weak):
                counts["p3"] += 1
                new = (confirmed if (one.path in has1 or one.path in has3)
                       else weak)
                counts["p3_moved"] += new != one.grade
                sig = [s for s in one.signals if s not in ("D2", "D3")]
                if one.path in has3:
                    sig.append("D3")
                one = one._replace(grade=new, signals=tuple(
                    n for n in heads.SIGNALS if n in sig))
            members.append(one)
        doc.members = members
        return doc

    q129.measure = measure


def old_main() -> int:
    """자식 — Q-130 사본에서 `q130_hj.py` 를 메모리 패치와 함께 돌린다.

    표준 출력에 문서마다 JSON 한 줄, 끝에 요약 한 줄. 사본 확인(㉠ ㉡ ㉢)은
    `q127_classes.py` 가 적재될 때 `sys.argv` 의 `--src` · `--tree` 로 한다.
    """
    opts, rest = _take(sys.argv, ("--patch", "--segment", "--src", "--tree"))
    patch, segment = opts.get("--patch"), opts.get("--segment")
    if patch not in PATCHES or not segment or len(rest) != 3:
        raise SystemExit(USAGE)
    listfile = os.path.realpath(rest[2])
    real_out, sys.stdout = sys.stdout, sys.stderr
    spec = importlib.util.spec_from_file_location(
        "q130_hj", os.path.join(TOOLS, "q130_hj.py"))
    q130 = importlib.util.module_from_spec(spec)
    sys.modules["q130_hj"] = q130
    spec.loader.exec_module(q130)
    q129, heads = q130.q129, q130.headings
    counts = collections.Counter()
    before = heads._SEGMENT.pattern
    if patch == "q132":
        if segment == before:
            raise SystemExit("Q-132 의 `_SEGMENT` 가 사본의 것과 같다")
        heads._SEGMENT = re.compile(segment)
    if patch in ("q131", "q132"):
        _patch_q131(q130, counts)
    # 본 값과 참고 둘만 — Q-133 오라클의 P5 와 같다 (다른 갈래는 보지 않는다)
    q130.WAYS = ((q130.MAIN_NAME, q130.Way()),
                 (q130.REF_NAME, q130.Way(cand="step2")))
    stash = {}
    original = q130.compute

    def compute(base, info, way):
        got = original(base, info, way)
        if way == q130.Way():
            opts = q129.Opts(cand=way.cand)
            _, keys, verdicts, _ = q129.judge(base, opts)
            kinds = [q129._kind(one, opts) for one in base.members]
            stash[base.rel] = (info, q130._candidates(base, opts, kinds, keys,
                                                      verdicts))
        return got

    q130.compute = compute
    with io.open(listfile, encoding="utf-8") as handle:
        paths = [line.rstrip("\n") for line in handle if line.strip()]
    os.chdir(q130.ROOT)
    for rel in sorted(paths, key=nfc):
        try:
            result = q130.measure(rel)
        except SystemExit:
            raise
        except Exception as exc:  # noqa: BLE001 — 변환 실패는 부모가 센다
            traceback.print_exc(file=sys.stderr)
            record = {"rel": nfc(rel), "skip": type(exc).__name__}
        else:
            hj = result.ways[q130.MAIN_NAME]
            info, tier = stash.pop(result.rel)
            record = {
                "rel": result.rel,
                "heads": [[h.path, h.second, h.source] for h in hj.heads],
                "tier": [e.path for e in info.flow if e.path in tier],
                "sides": [[row[0].path, row[1], bool(row[3]), bool(row[4])]
                          for row in hj.beside],
                "bundles": [[b.first, b.second, b.grade]
                            for b in hj.bundles],
                "grades": [[e.path, hj.grades[e.path]] for e in info.flow
                           if e.path in hj.grades]}
        real_out.write(json.dumps(record, ensure_ascii=False) + "\n")
    _modules_inside(q129.SRC)
    real_out.write(json.dumps(
        {"end": patch, "tree": q129.TREE, "segment": heads._SEGMENT.pattern,
         "p2": counts["p2"], "p3": counts["p3"],
         "p3_moved": counts["p3_moved"]}, ensure_ascii=False) + "\n")
    return 0


# ── 상태 ───────────────────────────────────────────────────────────────

Head = collections.namedtuple("Head", "start end path second source")
Side = collections.namedtuple("Side", "head p on same")
State = collections.namedtuple("State", "heads tier sides joined grade "
                                        "demoted")
Pair = collections.namedtuple("Pair", "rel head side sig raw")

GRADE_NAME = {"confirmed": "확정", "weak": "약함", "": "아님"}


def _mix(first: bool, second: bool) -> str:
    """묶음 출처 — `q130_hj._source` 와 같은 글자."""
    if first and second:
        return "선언+선언"
    if not first and not second:
        return "추론+추론"
    return "섞임 (%s)" % ("선언+추론" if first else "추론+선언")


def _family(source: str) -> str:
    return "묶음" if source.startswith("묶음") else source


def _old_state(record) -> State:
    """자식이 낸 한 문서 → 상태."""
    heads = collections.OrderedDict(
        (path, (second, source)) for path, second, source in record["heads"])
    grade = {path: GRADE_NAME[value] for path, value in record["grades"]}
    for path in heads:
        grade.setdefault(path, "선언")
    return State(heads=heads, tier=frozenset(record["tier"]),
                 sides=[Side(*row) for row in record["sides"]],
                 joined={second: first for first, second, _ in
                         record["bundles"]},
                 grade=grade, demoted=frozenset())


def _run_old(patch: str, listfile: str, segment: str) -> dict:
    """자식 하나를 돌린다 — (문서 → 기록, 요약)."""
    command = [sys.executable, "-I", "-B", os.path.realpath(__file__),
               "--old", "--patch", patch, "--segment", segment,
               "--src", OLD_SRC, "--tree", OLD_TREE, listfile]
    done = subprocess.run(command, stdout=subprocess.PIPE, check=True)
    records, summary = collections.OrderedDict(), None
    for line in done.stdout.decode("utf-8").split("\n"):
        if not line:
            continue
        record = json.loads(line)
        if "end" in record:
            summary = record
            continue
        records[record["rel"]] = record
    if summary is None or summary["end"] != patch:
        raise SystemExit("자식 %s 가 끝을 알리지 않았다" % patch)
    if not summary["tree"].startswith(OLD_TREE):
        raise SystemExit("㉡ 자식의 묶음 해시가 다르다: " + summary["tree"])
    return records, summary


# ── 제품 — base 사본 ───────────────────────────────────────────────────

def _full(site) -> bool:
    """글자나 글자 밖 내용이 있는 문단인가 (`q130_hj.Entry.full` 의 눈)."""
    return (bool(site.text.strip())
            or headings._beyond_text(site.para.inlines))


def _face(site):
    """(전체 굵음, 문단 직접 가운데) — 곁 셈이 견주는 서식."""
    jc = site.para.props.get("pPr/jc")
    return (stats.para_bold(site.para), jc is not None and jc.val == "center")


def _product_heads(flow, pos, grade_of, held, title, pre: bool):
    """제품 등급으로 센 제목. `pre` 면 내린 제목(`Grade.why`)을 되살린다."""
    seconds = {one.joins for one in grade_of.values() if one.joins}
    out = []
    for index, item in enumerate(flow):
        if (not isinstance(item, walk.Site) or item.path == title
                or item.path in seconds):
            continue
        one = grade_of.get(item.path)
        if one is None:
            continue
        on = (one.grade == headings.CONFIRMED
              or (pre and one.why == headings.EMPTY))
        if one.joins:
            if on:
                out.append(Head(index, pos[one.joins], item.path, one.joins,
                                "묶음 " + _mix(item.path in held,
                                               one.joins in held)))
            continue
        if on and item.text.strip():
            out.append(Head(index, index, item.path, "",
                            "선언" if item.path in held else "추론"))
    return out


def _sides(flow, heads, tier):
    """곁 — `q130_hj._beside` 와 같은 셈."""
    out = []
    for head in heads:
        if headings._beyond_text(flow[head.end].para.inlines):
            continue
        index = head.end + 1
        while (index < len(flow) and isinstance(flow[index], walk.Site)
               and not _full(flow[index])):
            index += 1
        if index >= len(flow):
            continue
        nxt = flow[index]
        if (not isinstance(nxt, walk.Site) or nxt.path in tier
                or not nxt.text.strip()):
            continue
        one, two = _face(flow[head.start]), _face(nxt)
        out.append(Side(head.path, nxt.path, one == two and any(one),
                        one == two))
    return out


def _state(heads, tier, grade_of, held, demoted) -> State:
    grade = {}
    for path, one in grade_of.items():
        if one.why == headings.EMPTY:
            grade[path] = "내림"
        elif one.declared and path in held:
            grade[path] = "선언"
        else:
            grade[path] = GRADE_NAME[one.grade]
    return State(
        heads=collections.OrderedDict((h.path, (h.second, h.source))
                                      for h in heads),
        tier=tier, sides=None, joined={one.joins: one.path for one in
                                       grade_of.values() if one.joins},
        grade=grade, demoted=demoted)


class Product:
    """문서 하나 — base 사본의 흐름 · 제목 · 곁 · 쌍의 신호."""

    def __init__(self, rel: str) -> None:
        doc = parse.parse(rel)
        labels = pipeline.run(doc)
        self.rel = nfc(rel)
        self.stat = stat = labels.stats
        sites = walk.paragraphs(doc) + walk.parts(doc)
        tsites = walk.tables(doc)
        scope = pipeline._outside_box(sites)
        blocked = frozenset(item.path for item in labels.tocs
                            if item.field >= 0 or item.style is not None)
        first = headings.label(scope, stat, blocked=blocked, inferred=False)
        self.title = title = next(
            (item.path for item in labels.headings if item.title), "")
        held = {item.path for item in first
                if item.source == "declared" and not item.title}
        self.grade_of = grade_of = {item.path: item for item in labels.grades}
        self.flow = flow = [item for _, item in sorted(
            [(headings._order(s.path), s) for s in sites
             if s.container == "body"]
            + [(headings._order(t.path), t) for t in tsites if not t.nested],
            key=lambda entry: entry[0])]
        self.pos = pos = {item.path: i for i, item in enumerate(flow)}
        tier = frozenset(
            item.path for item in flow if isinstance(item, walk.Site)
            and item.path in grade_of and grade_of[item.path].tier is not None)
        self.tier = tier
        post = _product_heads(flow, pos, grade_of, held, title, pre=False)
        pre = _product_heads(flow, pos, grade_of, held, title, pre=True)
        labelled = {item.path for item in labels.headings
                    if not item.title and item.path in pos and item.text}
        if {head.path for head in post} != labelled:
            raise SystemExit("㉤ 제품의 제목이 labels.headings 와 다르다: "
                             + rel)
        self.heads = post
        demoted = frozenset(one.path for one in grade_of.values()
                            if one.why == headings.EMPTY)
        self.pre = _state(pre, tier, grade_of, held, frozenset())
        self.pre = self.pre._replace(sides=_sides(flow, pre, tier))
        self.post = _state(post, tier, grade_of, held, demoted)
        self.post = self.post._replace(sides=_sides(flow, post, tier))
        self.level = {item.path: item.level for item in labels.headings}
        self.tag = {node.path: node.tag for node in labels.refined}
        self.decl = heights.declarations(doc)
        book = headings._Book(doc, scope, sites, blocked, first)
        self.keys, self.shapes, self.checked = {}, {}, 0
        for head in post:
            site = flow[head.start]
            found = headings._signals(site, stat, book, blocked,
                                      headings._caption_shape)
            key = headings._class_text(headings._class_key(site, found, stat))
            cls = grade_of[head.path].cls
            if cls:
                if cls != key:
                    raise SystemExit("㉥ 꼴 키가 Grade.cls 와 다르다: %s %s"
                                     % (rel, head.path))
                self.checked += 1
            self.keys[head.path] = key
            self.shapes[head.path] = headings._shape(site, found)
        self.pairs = self._pairs()

    def _pairs(self):
        flow, pos = self.flow, self.pos
        starts = {head.path for head in self.heads}
        by_head = {head.path: head for head in self.heads}
        sides = [side for side in self.post.sides if side.on]
        per_key = collections.Counter(self.keys[side.head] for side in sides)
        all_key = collections.Counter(self.keys.values())
        out = []
        for side in sides:
            head = by_head[side.head]
            first, last = flow[head.start], flow[head.end]
            index = pos[side.p]
            para = flow[index]
            text = para.text.strip()
            raw = {"길이": len(text), "낱말": len(WORDS.findall(text))}
            sig = collections.OrderedDict()
            sig["출처"] = _family(head.source)
            bold, center = _face(first)
            sig["켜짐"] = " · ".join(name for name, on in (("굵음", bold),
                                                         ("가운데", center))
                                   if on)
            sig["H 태그"] = self.tag.get(head.path, "-")
            sig["P 태그"] = self.tag.get(side.p, "-") + (
                " · 상자" if getattr(para.para, "origin", "") == "textbox"
                else "")
            sig["본문 중위"] = ("-" if not self.stat.median_len else
                             "김" if len(text) > self.stat.median_len
                             else "짧음")
            sig["문장 끝"] = "예" if headings._sentence(text) else "아니오"
            sig["P 첫 글자"] = _lead(text)
            sig["대문자"] = _upper(para, text)
            sig["크기"] = self._size(first, para)
            sig["밑줄"] = _under(para)
            sig["keepNext H"] = "예" if _keep(last.para) else "아니오"
            sig["keepNext P"] = "예" if _keep(para.para) else "아니오"
            h_form = heights.effective(last.para, None, self.decl)
            p_form = heights.effective(para.para, None, self.decl)
            sig["H 뒤 간격"] = _pt(h_form.after)
            sig["P 앞 간격"] = _pt(p_form.before)
            sig["P 뒤 간격"] = _pt(p_form.after)
            kind, same, show = self._next(index, starts)
            sig["다음"] = kind
            sig["다음 서식"] = same
            sig["목차 꼴"] = ("예" if headings._TOC_TAIL.search(text)
                            else "아니오")
            sig["H 번호 모양"] = self.shapes[head.path].split(":")[0]
            sig["H 꼴 키"] = self.keys[head.path]
            sig["되풀이"] = ("예" if per_key[self.keys[head.path]] >= 2
                           else "아니오")
            raw["다음 글자"] = show
            raw["같은 꼴"] = "%d/%d" % (per_key[self.keys[head.path]],
                                      all_key[self.keys[head.path]])
            raw["H 수준"] = self.level.get(head.path)
            out.append(Pair(self.rel, head, side, sig, raw))
        return out

    def _size(self, first, para) -> str:
        one, two = _size(first.para, self.stat), _size(para.para, self.stat)
        if one is None or two is None:
            return "-"
        return "같음" if one == two else ("작음" if two < one else "큼")

    def _next(self, index, starts):
        """P 뒤 첫 블록 — (종류, P 와 서식이 같은가, 첫 글자)."""
        flow = self.flow
        at = index + 1
        while (at < len(flow) and isinstance(flow[at], walk.Site)
               and not _full(flow[at])):
            at += 1
        if at >= len(flow):
            return "끝", "-", "[끝]"
        nxt = flow[at]
        if not isinstance(nxt, walk.Site):
            return "표", "-", "[표]"
        if nxt.path in starts:
            kind = "제목"
        elif nxt.path in self.tier:
            kind = "후보 문단"
        elif nxt.text.strip():
            kind = "글자 문단"
        else:
            kind = "그림 문단"
        same = "같음" if _face(nxt) == _face(flow[index]) else "다름"
        return kind, same, nxt.text.strip()[:NEXT]

    def text(self, path: str) -> str:
        at = self.pos.get(path)
        if at is None or not isinstance(self.flow[at], walk.Site):
            return ""
        return self.flow[at].text.strip()


def _size(para, stat):
    got = stats.para_size(para)
    return stat.body_size if got is None else got


def _upper(site, text: str) -> str:
    cased = [ch for ch in text if ch.isupper() or ch.islower()]
    if not cased:
        out = "-"
    else:
        upper = sum(1 for ch in cased if ch.isupper())
        out = ("전부" if upper == len(cased) else "없음" if not upper
               else "일부")
    runs = headings._text_runs(site.para)
    caps = [run.props.get("rPr/caps") for run in runs]
    if runs and all(prop is not None and prop.val not in ("0", "false", "off")
                    for prop in caps):
        out += " · caps"
    return out


def _lead(text: str) -> str:
    ch = text[:1]
    if ch.islower():
        return "소문자"
    if ch.isupper():
        return "대문자"
    if ch.isdigit():
        return "숫자"
    return "대소문자 없음" if ch.isalpha() else "기호"


def _under(site) -> str:
    runs = headings._text_runs(site.para)
    marks = []
    for run in runs:
        prop = run.props.get("rPr/u")
        marks.append(prop is not None and (prop.val or "single") != "none")
    if runs and all(marks):
        return "전부"
    return "일부" if any(marks) else "없음"


def _keep(para) -> bool:
    keep = para.props.get("pPr/keepNext")
    return ((keep is not None and keep.val not in ("0", "false"))
            or para.style.keep_next)


def _pt(value) -> str:
    return "-" if value is None else "%g" % (value / 20.0)


# ── 맞대기 ─────────────────────────────────────────────────────────────

Change = collections.namedtuple("Change", "step kind why rel p before after")


def _why(p, side, here, there, there_all, lost: bool) -> str:
    """`here` 의 쌍(P)이 `there` 에서 쌍이 아닌 까닭. `lost` 면 here 가 앞 상태다."""
    head = side.head
    other = there_all.get(p)
    if other is not None:
        return ("제목 머리가 바뀜 (묶음)" if other.head != head
                else "켜짐이 바뀜")
    if p in there.tier:
        return "P 가 후보가 됨" if lost else "P 가 후보에서 빠짐"
    if head not in there.heads:
        if head in there.joined:
            return "H 가 묶음의 뒤가 됨" if lost else "H 가 묶음의 뒤에서 풀림"
        if head in there.demoted:
            return "H 가 내려감"
        early, late = ((here, there) if lost else (there, here))
        return "%s (%s → %s)" % (
            "H 가 제목에서 빠짐" if lost else "H 가 새로 제목",
            early.grade.get(head, "?"), late.grade.get(head, "?"))
    if there.heads[head] != here.heads[head]:
        return "제목 끝이 바뀜 (묶음)"
    return "기타"


def _diff(step: str, rel: str, a: State, b: State, order) -> list:
    """이웃한 두 상태의 쌍을 P 로 맞댄다 — 빠짐 · 더함 · 같은 P 다른 H."""
    a_all = {side.p: side for side in a.sides}
    b_all = {side.p: side for side in b.sides}
    a_on = {p: side for p, side in a_all.items() if side.on}
    b_on = {p: side for p, side in b_all.items() if side.on}
    out = []
    for p in sorted(set(a_on) | set(b_on), key=order):
        if p in a_on and p in b_on:
            if a_on[p].head != b_on[p].head:
                out.append(Change(step, "같은 P · 다른 H",
                                  "제목 머리가 바뀜 (묶음)", rel, p,
                                  a_on[p].head, b_on[p].head))
            continue
        if p in a_on:
            out.append(Change(step, "빠짐", _why(p, a_on[p], a, b, b_all, True),
                              rel, p, a_on[p].head,
                              b_all[p].head if p in b_all else ""))
        else:
            out.append(Change(step, "더함",
                              _why(p, b_on[p], b, a, a_all, False), rel, p,
                              a_all[p].head if p in a_all else "",
                              b_on[p].head))
    return out


# ── 글자 ───────────────────────────────────────────────────────────────

def _name(rel: str) -> str:
    """문서 이름 — `q130_hj._name` 과 같다 (`05_external/data/` · `.docx` 를 떼고
    docx-corpus 해시는 12자)."""
    name = rel[:-len(".docx")] if rel.endswith(".docx") else rel
    if name.startswith("05_external/data/"):
        name = name[len("05_external/data/"):]
    corpus = "docx-corpus/files/"
    if name.startswith(corpus):
        name = "docx-corpus/" + name[len(corpus):][:12]
    return name


def _show(text: str, keep: int) -> str:
    """표 칸의 글자 — 앞 `keep` 자 · 탭 ⇥ · 줄바꿈 ⏎ · `|` 막음."""
    cut = text[:keep] + ("…" if len(text) > keep else "")
    return (cut.replace("\t", "⇥").replace("\n", "⏎").replace("\r", "⏎")
            .replace("|", "\\|"))


def _table(head, rows):
    out = ["| " + " | ".join(head) + " |",
           "|" + "|".join("---" for _ in head) + "|"]
    out.extend("| " + " | ".join(str(cell) for cell in row) + " |"
               for row in rows)
    return out


def _cells(line: str):
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line)[1:-1]]


def _read_hj0(path: str):
    """Q-130 결과의 곁 셈 절 — (이름 → 본 값 열 글자, 예 행 [(문서, 제목 경로,
    출처, 다음 경로)])."""
    with io.open(path, encoding="utf-8") as handle:
        lines = handle.read().split("\n")
    start = next(i for i, line in enumerate(lines)
                 if line.startswith(HJ0_SECTION))
    end = next(i for i in range(start + 1, len(lines))
               if lines[i].startswith("## "))
    labels = {label: key for key, label in HJ0_ROWS}
    values, examples, inside = {}, [], False
    for line in lines[start:end]:
        if line.startswith("### "):
            inside = True
            continue
        if not line.startswith("| ") or line.startswith("|---"):
            continue
        cells = _cells(line)
        if not inside and cells[0] in labels:
            values[labels[cells[0]]] = cells[1]
        elif inside and cells[0] != "#":
            examples.append((cells[1], cells[2], cells[4], cells[6]))
    if len(values) != len(HJ0_ROWS) or not examples:
        raise SystemExit("㉣ HJ0_report.txt 의 곁 셈 절을 읽지 못했다")
    return values, examples


def _counts(docs, states, k: int) -> dict:
    """상태 k 의 수 — HJ0_report.txt 의 곁 셈 칸과 같은 글자."""
    sides = [(doc.rel, side) for doc in docs for side in states[doc.rel][k]
             .sides]
    pairs = [(rel, side) for rel, side in sides if side.on]
    same = [(rel, side) for rel, side in sides if side.same]
    heads = {doc.rel: states[doc.rel][k].heads for doc in docs}
    out = {"곁": str(len(sides)),
           "쌍": "%d (%d문서)" % (len(pairs), len({rel for rel, _ in pairs})),
           "같음": "%d (%d문서)" % (len(same), len({rel for rel, _ in same})),
           "제목": str(sum(len(one) for one in heads.values()))}
    for source in SOURCES:
        out[source] = str(sum(1 for rel, side in pairs
                              if _family(heads[rel][side.head][1]) == source))
    return out


def _check_hj0(expect, docs, states):
    """㉣ — Q-130 상태가 HJ0_report.txt 의 곁 셈 절과 같은가."""
    values, examples = expect
    got = _counts(docs, states, 0)
    for key, _ in HJ0_ROWS:
        if got[key] != values[key]:
            raise SystemExit("㉣ Q-130 재현 실패 — %s: %s ≠ %s"
                             % (key, got[key], values[key]))
    have = set()
    for doc in docs:
        state = states[doc.rel][0]
        for side in state.sides:
            if side.on:
                have.add((_name(doc.rel), side.head,
                          state.heads[side.head][1], side.p))
    missing = [row for row in examples if row not in have]
    if missing:
        raise SystemExit("㉣ Q-130 예 행이 재현에 없다: %r" % (missing[:3],))
    return got, len(examples)


# ── 결과 ───────────────────────────────────────────────────────────────

NUMERIC = ("길이", "낱말")


def _quart(values) -> str:
    """최소 · 1사분위 · 중위 · 3사분위 · 최대 — 정렬한 값의 자리로 고른다."""
    if not values:
        return "-"
    ordered = sorted(values)
    last = len(ordered) - 1
    return " · ".join(str(ordered[last * k // 4]) for k in range(5))


def _ranked(counter) -> list:
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))


def _groups(pairs):
    yes = [pair for pair in pairs if pair.sig["되풀이"] == "예"]
    no = [pair for pair in pairs if pair.sig["되풀이"] != "예"]
    return (("전체", pairs), ("되풀이", yes), ("되풀이 아님", no))


def _section_counts(docs, states):
    rows = []
    got = [_counts(docs, states, k) for k in range(len(STATES))]
    names = (("제목 (본문 흐름 · 문서 제목 뺌)", "제목"),
             ("곁 — 제목 바로 뒤 첫 블록이 비후보 글자 문단", "곁"),
             ("쌍 — (굵음, 가운데) 같음 · 하나 이상 켜짐", "쌍"),
             ("  제목 출처 선언", "선언"), ("  제목 출처 추론", "추론"),
             ("  제목 출처 묶음", "묶음"),
             ("같음 — 켜짐 묻지 않음", "같음"))
    for label, key in names:
        rows.append([label] + [one[key] for one in got])
    out = ["## ① 쌍 — 상태마다", "",
           "Q-130 열은 `HJ0_report.txt` 곁 셈 절의 본 값을 다시 낸 것이다(㉣). "
           "**제품 열이 이 과업의 본 값이다.**", ""]
    out.extend(_table(("값",) + STATES, rows))
    out.append("")
    return out


def _section_diff(docs, states):
    changes = []
    for doc in docs:
        order = doc.pos.get
        for step, a, b in STEPS:
            changes.extend(_diff(step, doc.rel, states[doc.rel][a],
                                 states[doc.rel][b], order))
    got = [_counts(docs, states, k) for k in range(len(STATES))]
    pair_of = [int(one["쌍"].split()[0]) for one in got]
    rows = []
    for step, a, b in STEPS:
        mine = [one for one in changes if one.step == step]
        moved = _moved(docs, states, a, b)
        rows.append((step, pair_of[a],
                     sum(1 for one in mine if one.kind == "빠짐"),
                     sum(1 for one in mine if one.kind == "더함"),
                     sum(1 for one in mine if one.kind == "같은 P · 다른 H"),
                     pair_of[b]) + moved)
    out = ["## ② Q-130 의 쌍과의 차이 — 단계 · 까닭", "",
           "이웃한 두 상태의 쌍을 P 로 맞댄다. 앞 − 빠짐 + 더함 = 뒤. "
           "**묶기는 Q-130 의 곁 셈에 이미 들어 있다**(내리기 전 트리 · 출처 "
           "묶음) — 묶음이 달라진 것은 그것을 바꾼 단계(Q-131 · Q-132)의 "
           "까닭으로 센다", ""]
    out.extend(_table(("단계", "앞 쌍", "빠짐", "더함", "같은 P · 다른 H",
                       "뒤 쌍", "제목 빠짐", "제목 더함", "후보 바뀜",
                       "곁 바뀜", "움직인 문서"), rows))
    out.append("")
    out.append("제목 빠짐 · 더함 = 그 단계에서 제목 첫 경로가 없어지거나 생긴 것"
               "(끝 경로 · 출처가 바뀐 것은 양쪽에 하나씩) · 후보 바뀜 = 본문 "
               "흐름에서 후보 집합에 들고 나간 문단 · 곁 바뀜 = (제목, P, 같음, "
               "켜짐) 이 한쪽에만 있는 곁 · 움직인 문서 = 넷 가운데 하나라도 "
               "움직인 문서")
    out.append("")
    tally = collections.Counter((one.step, one.kind, one.why)
                                for one in changes)
    if not tally:
        out.extend(["바뀐 쌍 없음 — 네 단계 모두 빠짐 · 더함 · 같은 P · 다른 H "
                    "가 0 이다", ""])
        return out, changes
    out.extend(_table(("단계", "갈래", "까닭", "수", "문서"), [
        (step, kind, why, count,
         len({one.rel for one in changes
              if (one.step, one.kind, one.why) == (step, kind, why)}))
        for (step, kind, why), count in sorted(
            tally.items(), key=lambda kv: ([s for s, _, _ in STEPS]
                                           .index(kv[0][0]), kv[0][1],
                                           -kv[1], kv[0][2]))]))
    out.append("")
    by_rel = {doc.rel: doc for doc in docs}
    out.append("### 바뀐 쌍 전부 — 단계 차례 · 문서 차례")
    out.append("")
    rows = []
    for step, _, _ in STEPS:
        for one in changes:
            if one.step != step:
                continue
            doc = by_rel[one.rel]
            rows.append((len(rows) + 1, one.step, one.kind, one.why,
                         _name(one.rel), one.before or "-",
                         _show(doc.text(one.before), SHORT) or "-",
                         one.after or "-",
                         _show(doc.text(one.after), SHORT) or "-", one.p,
                         _show(doc.text(one.p), SHORT)))
    out.extend(_table(("#", "단계", "갈래", "까닭", "문서", "앞 H", "앞 H 글자",
                       "뒤 H", "뒤 H 글자", "P", "P 글자"), rows))
    out.append("")
    return out, changes


def _moved(docs, states, a: int, b: int):
    """두 상태 사이에서 제목 · 후보 · 곁이 움직인 수 (쌍의 맞댐과 따로)."""
    lost = gained = tier = sides = 0
    where = set()
    for doc in docs:
        one, two = states[doc.rel][a], states[doc.rel][b]
        heads_a, heads_b = set(one.heads.items()), set(two.heads.items())
        side_a, side_b = set(one.sides), set(two.sides)
        counts = (len(heads_a - heads_b), len(heads_b - heads_a),
                  len(one.tier ^ two.tier), len(side_a ^ side_b))
        lost += counts[0]
        gained += counts[1]
        tier += counts[2]
        sides += counts[3]
        if any(counts):
            where.add(doc.rel)
    return lost, gained, tier, sides, len(where)


def _section_three(docs, states):
    """§6.6 — 상태마다 P · H 의 횟수 (합집합 위)."""
    rows = []
    for what, pick in (("P", lambda side: side.p),
                       ("H", lambda side: side.head)):
        union = set()
        for doc in docs:
            for state in states[doc.rel]:
                union.update((doc.rel, pick(side)) for side in state.sides
                             if side.on)
        for k, name in enumerate(STATES):
            seen = collections.Counter()
            for doc in docs:
                seen.update((doc.rel, pick(side))
                            for side in states[doc.rel][k].sides if side.on)
            many = collections.Counter(min(seen.get(item, 0), 2)
                                       for item in union)
            rows.append((what, name, len(union), many[0], many[1], many[2]))
    out = ["## ③ §6.6 세 갈래 — 쌍에 든 횟수", "",
           "다섯 상태의 쌍에 한 번이라도 든 P(문서, 경로) · H(제목 첫 경로)의 "
           "합집합 위에서 상태마다 센다. 2번 이상은 ㉦ 이 막는다(곁 하나에 P "
           "하나 · 제목 하나에 곁 하나)", ""]
    out.extend(_table(("무엇", "상태", "합집합", "0번", "1번", "2번 이상"),
                      rows))
    out.append("")
    return out


def _section_signals(pairs):
    out = ["## ④ 신호별 분포 — 제품의 쌍 %d" % len(pairs), "",
           "되풀이 = 같은 문서에서 꼴 키가 같은 제목 가운데 쌍을 가진 것이 둘 "
           "이상. 수는 쌍의 수", ""]
    groups = _groups(pairs)
    head = ("신호", "값") + tuple("%s (%d)" % (name, len(part))
                                 for name, part in groups)
    rows = []
    for name in NUMERIC:
        rows.append((name, "최소 · 1사분위 · 중위 · 3사분위 · 최대")
                    + tuple(_quart([pair.raw[name] for pair in part])
                            for _, part in groups))
    for name in pairs[0].sig if pairs else ():
        if name in ("H 꼴 키", "되풀이"):
            continue
        total = collections.Counter(pair.sig[name] for pair in pairs)
        for value, _ in _ranked(total):
            rows.append((name, value) + tuple(
                sum(1 for pair in part if pair.sig[name] == value)
                for _, part in groups))
    out.extend(_table(head, rows))
    out.append("")
    return out


def _section_repeat(docs):
    out = ["## ⑤ 같은 꼴 되풀이 — 쌍을 가진 꼴", "",
           "꼴 키 = H 첫 문단의 (번호 모양, σ). 그 꼴의 제목 = 같은 문서에서 "
           "꼴 키가 같은 제목(본 값)", ""]
    rows = []
    for doc in docs:
        keys = collections.OrderedDict()
        for pair in doc.pairs:
            keys.setdefault(pair.sig["H 꼴 키"], []).append(pair)
        for key, part in keys.items():
            total = sum(1 for value in doc.keys.values() if value == key)
            rows.append((_name(doc.rel), key, total, len(part),
                         "예" if len(part) >= 2 else "아니오",
                         " / ".join(_show(doc.text(pair.head.path), 24)
                                    for pair in part[:3])
                         + (" …" if len(part) > 3 else "")))
    out.extend(_table(("문서", "H 꼴 키", "그 꼴의 제목", "그 가운데 쌍",
                       "되풀이", "H 글자 (처음 셋)"), rows))
    out.append("")
    return out


def _pair_rows(pairs, docs):
    by_rel = {doc.rel: doc for doc in docs}
    rows = []
    for pair in pairs:
        doc = by_rel[pair.rel]
        head = pair.head
        h_text = doc.text(head.path) + ((" " + doc.text(head.second))
                                        if head.second else "")
        rows.append((pair, doc, h_text))
    return rows


def _section_list(pairs, docs):
    out = ["## ⑥ 쌍 전부 — 제품 (문서 차례 · 흐름 차례)", "",
           "칸 — 길이/낱말 · 문장 끝 · 크기(P 가 H 와) · 다음(종류 · 서식). "
           "신호 전부와 긴 글자는 사람 확인 목록 `%s`" % REVIEW, ""]
    rows = []
    for n, (pair, doc, h_text) in enumerate(_pair_rows(pairs, docs), 1):
        sig = pair.sig
        rows.append((n, _name(pair.rel), pair.head.path, pair.side.p,
                     sig["출처"], _show(h_text, SHORT),
                     _show(doc.text(pair.side.p), SHORT),
                     "%d/%d" % (pair.raw["길이"], pair.raw["낱말"]),
                     sig["문장 끝"], sig["크기"],
                     "%s · %s" % (sig["다음"], sig["다음 서식"]),
                     "%s %s" % (sig["되풀이"], pair.raw["같은 꼴"])))
    out.extend(_table(("#", "문서", "H 경로", "P 경로", "출처", "H 글자",
                       "P 글자", "길이/낱말", "문장 끝", "크기", "다음",
                       "되풀이 (쌍/그 꼴 제목)"), rows))
    out.append("")
    return out


HYPOTHESIS = (
    ("㉠ (라) 쪽", "P 가 목차 꼴이거나 P · H 의 태그가 캡션이다"),
    ("㉡ (다) 쪽", "㉠ 밖에서 P 가 문장으로 끝나거나 문서 본문 중위보다 길다"),
    ("㉢ (가) 쪽", "㉠ ㉡ 밖에서 P 가 H 와 크기가 같다 — P 첫 글자가 소문자(앞 "
                  "줄을 잇는 꼴)거나 같은 꼴 H 마다 되풀이되면 더 그렇다"),
    ("㉣ 섞임", "그 밖 — P 가 H 보다 작거나 크다. (나) 기준일 줄은 다음 블록이 "
               "표인 쪽에 있을 것이다"))


def _bucket(pair) -> str:
    """가설의 칸 — 차례로 첫째. 판정이 아니다."""
    sig = pair.sig
    if (sig["목차 꼴"] == "예" or sig["H 태그"] == "caption"
            or sig["P 태그"].split(" · ")[0] == "caption"):
        return HYPOTHESIS[0][0]
    if sig["문장 끝"] == "예" or sig["본문 중위"] == "김":
        return HYPOTHESIS[1][0]
    if sig["크기"] == "같음":
        return HYPOTHESIS[2][0]
    return HYPOTHESIS[3][0]


def _hypothesis(pairs, docs):
    """가설 — 채택하지 않는다. 사람 답이 오면 이 칸으로 맞댄다."""
    by_rel = {doc.rel: doc for doc in docs}
    out = ["## 가설 — 작업자가 목록을 읽고 세운 것 · **채택하지 않는다**", "",
           "사람 답((가)~(라))이 아직 없다. 아래 칸은 판정이 아니라 사람 답이 "
           "오면 맞대 볼 칸이다 — 맞지 않는 칸이 나오면 가설이 틀린 것이다. "
           "고정 수치 · 낱말 목록을 쓰지 않는다(본문 중위는 문서마다의 값)", ""]
    for name, text in HYPOTHESIS:
        out.append("- %s — %s" % (name, text))
    out.append("")
    rows = []
    for name, _ in HYPOTHESIS:
        part = [pair for pair in pairs if _bucket(pair) == name]
        rows.append((name, len(part), len({pair.rel for pair in part}),
                     sum(1 for pair in part if pair.sig["되풀이"] == "예"),
                     sum(1 for pair in part if pair.sig["P 첫 글자"]
                         == "소문자"),
                     sum(1 for pair in part if pair.sig["다음"] == "표"),
                     " / ".join(_show(by_rel[pair.rel].text(pair.side.p), 24)
                                for pair in part[:3])
                     + (" …" if len(part) > 3 else "")))
    out.extend(_table(("칸", "쌍", "문서", "되풀이", "P 첫 글자 소문자",
                       "다음이 표", "P 글자 (흐름 차례 처음 셋)"), rows))
    out.append("")
    return out


def render(docs, states, summaries, skipped, total, checked):
    pairs = [pair for doc in docs for pair in doc.pairs]
    got, examples = checked
    out = ["# Q-134 — 확정 제목 바로 뒤의 같은 서식 비후보 줄 (D-161 의 사용자 "
           "행 · D-158 · 측정 전용) · 묶음 해시 %s · Q-130 사본 %s"
           % (TREE, OLD_TREE), ""]
    out.append("만든 명령: `python3 -I -B 05_external/tools/q134_pairs.py "
               "--src <git archive 사본의 03_src> --tree %s --old-src <Q-130 "
               "사본(git archive)의 03_src> --old-tree %s <경로 목록> "
               "05_external/results/Q134_report.txt --review "
               "08_output/external` — 경로 목록은 `find 05_external/data "
               "00_test -name '*.docx' ! -name '~$*' | LC_ALL=C sort`"
               % (TREE[:8], OLD_TREE[:8]))
    out.append("")
    out.append("경로 %d · 변환 %d · 건너뜀 %d — %s"
               % (total, len(docs), len(skipped),
                  " · ".join("%s (%s)" % item for item in skipped) or "없음"))
    out.append("확인 ㉣ — Q-130 상태의 곁 셈이 `HJ0_report.txt` 본 값과 같다: "
               "곁 %s · 쌍 %s · 출처 선언 %s · 추론 %s · 묶음 %s · 같음 %s · "
               "예 행 %d 모두 재현에 있다"
               % (got["곁"], got["쌍"], got["선언"], got["추론"], got["묶음"],
                  got["같음"], examples))
    out.append("확인 ㉤ — 제품의 제목 %d 이 `labels.headings` 와 같다 · ㉥ 꼴 "
               "구성원인 제목 %d 의 꼴 키가 `Grade.cls` 와 같다"
               % (sum(len(doc.heads) for doc in docs),
                  sum(doc.checked for doc in docs)))
    differ = [doc.rel for doc in docs
              if (list(states[doc.rel][2].heads.items())
                  != list(states[doc.rel][3].heads.items())
                  or states[doc.rel][2].tier != states[doc.rel][3].tier
                  or states[doc.rel][2].sides != states[doc.rel][3].sides)]
    out.append("확인 — +Q-132 와 제품 전의 제목(첫 경로 · 끝 경로 · 출처 · "
               "차례) · 본문 흐름 후보 · 곁이 문서마다 같다: 다른 문서 %d%s"
               % (len(differ), (" — " + " · ".join(_name(rel) for rel in
                                                   differ[:5]))
                  if differ else ""))
    patch = summaries[2]
    out.append("메모리 패치 (Q-133 오라클과 같은 글자) — +Q-131: F-115 번호를 "
               "얻은 구성원 %d · A 문단 %d (등급이 바뀐 것 %d) · +Q-132: "
               "`_SEGMENT` = `%s`"
               % (summaries[1]["p2"], summaries[1]["p3"],
                  summaries[1]["p3_moved"], patch["segment"]))
    out.append("")
    out.extend(_hypothesis(pairs, docs))
    out.extend(_section_counts(docs, states))
    diff, _ = _section_diff(docs, states)
    out.extend(diff)
    out.extend(_section_three(docs, states))
    out.extend(_section_signals(pairs))
    out.extend(_section_repeat(docs))
    out.extend(_section_list(pairs, docs))
    return out


REVIEW_HEAD = ("#", "갈래 (가~라)", "문서", "H → P 경로", "출처 · 수준",
               "H 글자", "P 글자", "다음 (종류 · 서식)", "다음 첫 60자",
               "길이/낱말 · 본문 중위", "문장 끝", "대문자", "크기", "밑줄",
               "keepNext H · P", "간격 H 뒤 · P 앞 · P 뒤 (pt)", "켜짐",
               "태그 H · P", "목차 꼴", "H 꼴 키", "되풀이 (쌍/그 꼴 제목)")


def review(docs, folder):
    pairs = [pair for doc in docs for pair in doc.pairs]
    lines = ["# Q-134 확정 제목 바로 뒤의 같은 서식 비후보 줄 — 사람 확인 목록 "
             "(사본 03_src %s…)" % TREE[:8], "",
             "쌍 %d (%d문서) — 제목 H 바로 뒤 첫 블록 P 가 후보가 아닌 글자 "
             "문단이고 (굵음, 가운데) 가 H 첫 문단과 같으며 하나 이상 켜짐. "
             "**갈래 칸에 적는다** — (가) 두 줄 제목 · (나) 부제 · 기준일 줄 · "
             "(다) 제목 아래 본문 첫 줄 · (라) 다른 것(목차 줄 · 캡션 다음 "
             "캡션 · 하위 항목 이름 …). 신호의 정의는 "
             "`05_external/results/Q134_report.txt` 와 도구 머리말"
             % (len(pairs), len({pair.rel for pair in pairs})), ""]
    rows = []
    for n, (pair, doc, h_text) in enumerate(_pair_rows(pairs, docs), 1):
        sig, raw = pair.sig, pair.raw
        rows.append((
            n, "", _name(pair.rel), "%s → %s" % (pair.head.path, pair.side.p),
            "%s · h%s" % (sig["출처"], raw["H 수준"]), _show(h_text, LONG),
            _show(doc.text(pair.side.p), LONG),
            "%s · %s" % (sig["다음"], sig["다음 서식"]),
            _show(raw["다음 글자"], NEXT),
            "%d/%d · %s" % (raw["길이"], raw["낱말"], sig["본문 중위"]),
            sig["문장 끝"], sig["대문자"], sig["크기"], sig["밑줄"],
            "%s · %s" % (sig["keepNext H"], sig["keepNext P"]),
            "%s · %s · %s" % (sig["H 뒤 간격"], sig["P 앞 간격"],
                              sig["P 뒤 간격"]),
            sig["켜짐"], "%s · %s" % (sig["H 태그"], sig["P 태그"]),
            sig["목차 꼴"], sig["H 꼴 키"],
            "%s %s" % (sig["되풀이"], raw["같은 꼴"])))
    lines.extend(_table(REVIEW_HEAD, rows))
    lines.append("")
    with io.open(os.path.join(folder, REVIEW), "w", encoding="utf-8",
                 newline="\n") as handle:
        handle.write("\n".join(lines))


def main() -> int:
    folder = _OPTS.get("--review")
    if len(_REST) != 3:
        raise SystemExit(USAGE)
    listfile, target = os.path.realpath(_REST[1]), os.path.realpath(_REST[2])
    if folder is not None:
        folder = os.path.realpath(folder)
        if not os.path.isdir(folder):
            raise SystemExit("검토 폴더가 없다 — 만들지 않는다: " + folder)
    with io.open(listfile, encoding="utf-8") as handle:
        paths = [line.rstrip("\n") for line in handle if line.strip()]
    expect = _read_hj0(os.path.join(ROOT, HJ0))
    olds, summaries = [], []
    for patch in PATCHES:
        records, summary = _run_old(patch, listfile, headings._SEGMENT.pattern)
        olds.append(records)
        summaries.append(summary)
    os.chdir(ROOT)
    docs, skipped = [], []
    for count, rel in enumerate(sorted(paths, key=nfc), 1):
        try:
            docs.append(Product(rel))
        except SystemExit:
            raise
        except Exception as exc:  # noqa: BLE001 — 변환 실패는 건너뛰고 센다
            traceback.print_exc(file=sys.stderr)
            why = str(exc).replace(ROOT + os.sep, "")[:80]
            skipped.append((nfc(rel), "%s: %s" % (type(exc).__name__, why)))
        if count % 50 == 0:
            sys.stderr.write("%d/%d\n" % (count, len(paths)))
    _modules_inside(SRC)
    done = [doc.rel for doc in docs]
    for patch, records in zip(PATCHES, olds):
        if [rel for rel, one in records.items() if "skip" not in one] != done:
            raise SystemExit("㉧ 옛 상태 %s 와 제품의 변환 문서가 다르다" % patch)
    states = {}
    for doc in docs:
        states[doc.rel] = ([_old_state(records[doc.rel]) for records in olds]
                           + [doc.pre, doc.post])
        for name, state in zip(STATES, states[doc.rel]):
            seen = [side.p for side in state.sides]
            if len(set(seen)) != len(seen):
                raise SystemExit("㉦ 같은 P 가 곁 둘에 든다: %s %s"
                                 % (name, doc.rel))
    checked = _check_hj0(expect, docs, states)
    lines = render(docs, states, summaries, skipped, len(paths), checked)
    with io.open(target, "w", encoding="utf-8", newline="\n") as out:
        out.write("\n".join(lines) + "\n")
    if folder is not None:
        review(docs, folder)
    return 0


if __name__ == "__main__":
    raise SystemExit(old_main() if MODE == "old" else main())
