# -*- coding: utf-8 -*-
"""Q-169 — 출력의 쪽 번호가 빠지거나 건너뛰는 자리와 그 원인. 측정 전용.

    find 05_external/data 00_test -name '*.docx' ! -name '~$*' \\
        | LC_ALL=C sort > <경로 목록 파일>          # 저장소 뿌리에서
    git archive <커밋> 03_src 04_check | tar -x -C <사본 자리>
    python3 -I -B 05_external/tools/q169_pages.py --src <사본의 03_src> \\
        --tree <묶음 해시> --known <사본의 04_check/pages.py> \\
        --word 05_external/results/Q151_word_pages.tsv \\
        [--people <사람 확인 목록 .md>] -l <경로 목록 파일>

제품 · 검사기를 바꾸지 않는다. 결과는 표준출력에 쓰고 끝값은 0 이다. 끝값
1 은 아래 "스스로 멈춘다" 의 자리뿐이다.

## 원문 글자를 찍지 않는다

표준출력(커밋하는 결과)에는 경로 · 블록 경로(`body[N]`) · 쪽 번호 · 경계의
원천 조각 · 수만 찍는다. 원문 글자(문단 머리 40자)는 `--people` 이 가리키는
사람 확인 목록에만 쓴다 — 저장소에 두지 않는 자리(`08_output/external/`)를
겨눈다. 공백이 든 경로는 목록 파일(`-l` · 한 줄에 하나)로 넘긴다. 상대 경로는
지금 자리에서 연다. 결과에는 NFC 로 고친 경로를 적고, 이름이 64자리 16진수인
받은 코퍼스 문서는 앞 16 글자만 적는다. 문서 차례는 NFC 경로 차례다.

## 사본을 읽는다 — 스스로 멈춘다

`--src` 는 `git archive <커밋> 03_src` 로 꺼낸 사본의 `03_src` 다. 인자는
import 보다 먼저 `sys.argv` 에서 꺼낸다(뒤에서 넣으면 다른 자리가 앞에 올 수
있다). 다음 가운데 하나면 멈춘다.

    ㉠ `--src` 를 git 의 tree 객체 규칙으로 다시 센 해시가 `--tree` 로 시작하지
       않는다 — 처음 · 문서 절반 · 끝에 다시 센다
    ㉡ import 된 `word2md` 가 `--src` 밖에서 왔다
    ㉢ 증인(아래) 가운데 하나라도 기대한 갈래가 아니다 — 표지 없는 쪽과 한
       자리 무리의 빈 쪽 둘 다
    ㉣ 문서 하나라도 변환하지 못한다

결과 머리에는 다시 센 묶음 해시를 적고 사본의 자리는 표준오류로만 찍는다.
`word2md` 는 이름공간 꾸러미라 `__file__` 이 없다 — `__path__` 와
`word2md.parse.__file__` 을 찍는다.

## 한 문서에서 읽는 것

제품의 `convert` 와 같은 사슬(parse → pipeline → materialize → emit)을 한 번
돌려 출력 Markdown 과 `Labels` · IR₁(`result`)을 얻는다. IR₂ 는 `emit.render`
가 부르는 `lower.lower` 를 메모리 안에서 감싸 그 반환값을 받아 둔다(반환값을
바꾸지 않는다). 같은 문서를 `convert` 로도 돌려 출력이 바이트로 같은지 본다 —
다르면 그 수를 머리에 적는다.

`Pages` 는 원문 묶음의 `docProps/app.xml` 에서 **독립으로** 읽는다(`zipfile` +
`xml.etree` · Q-140 과 같은 규칙). Word 실측은 `--word` 의 표에서 읽는다.
알려진 실패(`KNOWN`)는 `--known` 이 가리키는 검사기 파일의 `KNOWN = (…)` 을
`ast` 로 읽는다 — 실행하지 않는다.

## 낱말

    표지          출력의 줄 가운데 `^\\[Page_(\\d+)\\]$` 또는 `^\\[Page_(\\d+)-(\\d+)\\]$`
                  인 것. 범위 표지 `[Page_a-b]` 는 a..b 로 편다. `[Page_` 를 담았는데
                  두 꼴이 아닌 줄은 따로 센다
    덮는 수       쪽 p 를 편 범위에 담은 표지의 수 — 0번 · 1번 · 2번 이상(§6.6)
    여는 수       첫 번호가 p 인 표지의 수
    우리 쪽 수    P₁ 의 쪽 수(`verdict.pages`) — N
    마지막 번호   표지가 덮은 가장 큰 쪽 — L (표지가 없으면 0)
    빈 번호       1..L 가운데 덮는 수가 0 인 쪽 (카드의 정의)
    꼬리 쪽       L+1..N 가운데 덮는 수가 0 인 쪽 — 마지막 표지 뒤에 남은 쪽
    표지 없는 쪽  빈 번호 ∪ 꼬리 쪽 — 원인을 가르는 단위
    여는 자리     쪽 p 를 연 것 — p = 1 이면 문서 시작, 아니면 `bounds1` 가운데
                  `page == p` 인 경계(P₁ 의 다시 매기기에서 경계마다 쪽 하나를
                  열므로 많아야 하나다)
    시작 블록     `pages1` 에서 시작 쪽이 p 인 블록. 첫 것이 `page` 속성을 받는다
    걸친 블록     `pages1` 에서 시작 쪽 < p ≤ 끝 쪽 인 블록
    `page` 를 받는가  `materialize._carry_pages` 의 규칙을 여기서 따로 센다 —
                  시작 쪽이 앞 블록들의 가장 큰 시작 쪽보다 크면 받는다 (D-54)

## 원인 갈래 — 표지 없는 쪽 하나를 위에서부터 차례로 본다

    ㉢ 빈 쪽         p ≥ 2 · 여는 자리가 없고 p+1 을 연 경계의 원천에
                    `sectPr@… oddPage|evenPage` 가 있다 — **정당**(D-35)
    ── 한 자리 ──     p 의 여는 자리와 p+1 의 여는 자리(마지막 쪽이면 문서 끝)가
                    한 자리면 p 에 놓일 것이 없다. 한 자리는 셋이다
        문서 시작    p = 1 이고 `body[0]` 에 머리 경계가 있다
        같은 문단    두 자리가 걷는 차례의 같은 문단이고 사이 글자가 공백뿐이며
                     사이(양 끝 포함)에 그림 · 차트 · 수식 · 개체 · 각주 참조 ·
                     하이퍼링크 · 인라인 `Sdt` 가 없다. 블록 머리 경계의 자리는
                     첫 문단의 0 이다
        블록 끝      p 의 여는 자리가 표 칸 밖 블록 안 경계이고 그 뒤 블록 안에
                     놓일 것이 없으며 p+1 의 여는 자리가 다음 블록 머리(또는
                     문서 끝)다. 표 칸 안 자리는 보지 않는다 — 한 행의 다른 칸이
                     그 쪽에 걸칠 수 있다
        한 자리가 이어진 쪽들을 **무리**로 묶는다 — 무리의 여는 경계 G(마지막 빈
        쪽 다음 쪽을 연 경계까지). **F-132 의 셈**으로 그 자리의 넘김을 센다 —
        선언 넘김 D(머리 경계는 선언 조각이 있으면 1 · 블록 안 `w:br` 은 1씩) ·
        캐시 C(조각 `page_marks[…]` 의 수) · 넘김 = max(D, C)(캐시는 D 개까지
        선언 넘김의 기록이고 넘는 것은 자연 넘김이다). 남는 경계
        E = |G| − max(D, C) 만큼의 빈 쪽(앞에서부터)이 ㉤ⓑ 이고 나머지는 ㉣ⓑ ·
        ㉣ⓒ 다. 문서 시작 무리는 모두 ㉤ⓐ 다
    ㉤ 한 자리 이중 밀기 — **결함 후보**
        ⓐ 문서 시작   문서 시작과 첫 블록 머리 경계
        ⓑ 같은 자리 · 넘김보다 경계가 많다
    ㉣ 내용 없는 쪽
        ⓐ 낸 것 없음  p 의 시작 블록이나 `page` 를 받은 걸친 블록이 있는데 그
                     쪽의 시작 블록 · 걸친 블록이 IR₂ 에 아무것도 내지 않는다 —
                     **정당**(낼 글자가 없다)
        ⓑ 같은 자리 넘김 여럿 — 표 칸 안   **확인 필요** — Word 가 표 칸 안
                     `w:br` 을 쪽 넘김으로 따르는지 이 도구는 모른다
        ⓒ 같은 자리 넘김 여럿 — 표 밖      **정당**(원문의 넘김 수와 같다)
    ㉠ 열렸는데 표지가 없다 (F-66 꼴)   p 의 시작 블록이 있거나 걸친 블록이
                    `page` 를 받았는데 출력이 p 를 덮지 않는다. 그 블록(첫 시작
                    블록 · 없으면 걸친 블록)의 IR₁ 자리로 가른다
        목록 하위    조상 묶음에 `list` 가 둘 이상 — **정책**(D-160 이 끊지 않는다)
        목록 글자 없음  맨 위 목록의 직속 · 머리가 아님 · 글자 없음 — **정책**(D-160)
        목록 글자 있음  맨 위 목록의 직속 · 머리가 아님 · 글자 있음 — **결함 후보**
                     (D-160 이 끊어야 할 자리)
        목록 머리    목록 묶음의 머리 항목 — **결함 후보**
        목록 칸 · 상자 안  목록의 조상에 표 · 행 · 상자 묶음이 있다 — **결함 후보**
        표 칸 안     조상에 `table` · `row` — **결함 후보**
        글상자 안    조상에 `box_group` · `box` — **결함 후보**
        걸러진 블록  IR₁ 노드가 없다 — **결함 후보**
        맨 위        위 어디에도 들지 않는다 — **결함 후보**
    ㉡ 블록 안 걸침 (D-108 `span` 만)   p 의 시작 블록이 없고 걸친 블록이
                    `page` 를 받지 않았다 — 그 블록은 앞 블록이 연 쪽의 가운데서
                    시작해 범위 표지를 내지 않는다(D-108 의 넷째 갈래 "`page_span`
                    만 → 내지 않는다"). **정책**. 여는 경계의 원천으로 가른다 —
                    캐시 · 선언 w:br · 걸침(추정 · F-93)
    ㉥ 그 밖         위 어디에도 들지 않는다 — 하나씩 적는다

판정은 네 칸이다 — **정당**(사실이 그렇다) · **정책**(결정이 내지 않기로 했다 —
사용자가 다시 볼 수 있다) · **확인 필요**(Word 를 보아야 가른다) · **결함 후보**.

표지와 무관하게 **한 자리 무리의 빈 쪽 전부**(덮인 쪽 포함)도 센다 — 이중
밀기는 표지가 있어도 쪽 수를 부풀린다.

`KNOWN`(검사기 `pages` 의 알려진 실패)의 쪽은 같은 갈래로 세고 따로 표시한다.

## 블록 안 경계의 자리

`bounds1` 의 블록 안 경계는 `sources` 만 가진다 — 선언 `w:br` 은 글자 자리가
없다. 그래서 P₀ 의 블록 안 신호 열(`_signals` 의 둘째 값)을 **같은 규칙으로
다시 걸어** 신호마다 (걷는 차례의 문단 번호, 글자 offset)을 얻는다 —
`w:br` 은 그 앞 인라인 글자의 길이(`ir0.text_of`)다. 다시 건 (원천, 조각) 열이
제품의 `_signals` 열과 블록마다 같은지 보고, 다른 블록은 자리를 모르는 것으로
두고 그 수를 머리에 적는다. P₁ 의 추정 블록 안 경계(걸침)는 자리를 모른다.
자리를 모르면 ㉤ 이 아니다.

## 건너뜀과 단조성

표지를 출력 차례로 읽는다. 지금까지 덮은 가장 큰 쪽을 T(처음 0)라 하면 표지
(a, b)에서 a − T ≥ 2 인 곳이 **건너뜀**이고 크기는 a − T − 1(건너뛴 쪽 수)이다.
이웃한 두 표지 (a₁, b₁) → (a₂, b₂) 의 단조성은 넷으로 가른다 —
줄어듦 a₂ < a₁ · 같은 첫 번호 a₂ = a₁ · 범위 안으로 a₁ < a₂ < b₁ ·
범위 끝에 닿음 a₂ = b₁ > a₁ (걸친 블록의 끝 쪽에서 다음 블록이 시작한다 —
D-54 의 뜻이다).

## 증인 여섯 — 메모리의 IR₀ (저장소에 두지 않는다)

파일과 같은 사슬과 같은 셈을 지난다. 기댓값은 글자로 적는다. 쪽 기하가 없어
P₁ 이 추정하지 않는다.

    ① 글자 문단 셋 · 부착 절 `nextPage`(body[1] 끝) · 본문 끝 절 `oddPage`
         표지 없는 쪽 {2: ㉢}
    ② 문단 · 둘째 글자 앞에 캐시가 있는 문단 · 머리에 캐시가 있는 문단
         표지 없는 쪽 {2: ㉡ 캐시}
    ③ 문단 · 첫 글자 뒤에 `w:br` 과 같은 자리 캐시가 있는 문단 · 머리에 캐시가
       있는 문단 — D 1 · C 1 · 경계 2
         표지 없는 쪽 {2: ㉤ⓑ, 3: ㉡ 캐시}
    ④ `pageBreakBefore` 문단 · 문단
         표지 없는 쪽 {1: ㉤ⓐ}
    ⑤ 문단 · 첫 글자 뒤에 `w:br` 둘이 붙은 문단 · 머리에 캐시가 있는 문단 —
       D 2 · C 0 · 경계 2
         표지 없는 쪽 {2: ㉣ⓒ, 3: ㉡ 선언 w:br}
    ⑥ 문단 · 머리 캐시 둘과 첫 글자 앞 `w:br` 의 문단(F-132 가 접지 않는
       C > L) · 머리에 캐시가 있는 문단 — D 1 · C 2 · 경계 2(머리 캐시 둘은
       경계 하나다)
         표지 없는 쪽 없음(그 문단이 범위 표지를 낸다) · 한 자리 무리의 빈 쪽
         {2: ㉣ⓒ} — 머리 캐시를 경계의 `sources` 로 세면(접혀 하나) ㉤ 가 된다
"""

from __future__ import annotations

import ast
import collections
import hashlib
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

USAGE = ("사용법: q169_pages.py --src <사본의 03_src> --tree <묶음 해시> "
         "--known <사본의 04_check/pages.py> --word <Q151 표> "
         "[--people <사람 확인 목록 .md>] -l <경로 목록 파일>")


def tree_hash(path: str) -> str:
    """디렉터리의 git tree 객체 해시 — `git rev-parse <커밋>:<경로>` 와 같다.

    `q140_jumps.py` 의 것과 같다. `__pycache__` 는 import 가 만드는 것이라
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
    """인자를 꺼내고 사본의 묶음 해시를 확인한다 (㉠)."""
    want = {"--src": None, "--tree": None, "--known": None, "--word": None,
            "--people": None}
    lists = []
    index = 1
    while index < len(argv):
        one = argv[index]
        if one in want and index + 1 < len(argv):
            want[one] = argv[index + 1]
            index += 2
            continue
        if one == "-l" and index + 1 < len(argv):
            lists.append(argv[index + 1])
            index += 2
            continue
        raise SystemExit(USAGE)
    if (not want["--src"] or not want["--tree"] or not want["--known"]
            or not want["--word"] or not lists
            or not os.path.isdir(os.path.join(want["--src"], "word2md"))):
        raise SystemExit(USAGE)
    src = os.path.realpath(want["--src"])
    got = tree_hash(src)
    if len(want["--tree"]) < 7 or not got.startswith(want["--tree"].lower()):
        raise SystemExit("--src 의 묶음 해시 %s 가 --tree %s 와 다르다"
                         % (got, want["--tree"]))
    sys.path.insert(0, src)
    paths = []
    for name in lists:
        with open(name, encoding="utf-8") as handle:
            paths.extend(line.rstrip("\n") for line in handle if line.strip())
    return src, got, want, paths


SRC, TREE, OPTS, PATHS = _take(sys.argv)

import word2md  # noqa: E402

_WHERE = os.path.realpath(list(word2md.__path__)[0])
if not _WHERE.startswith(SRC + os.sep):
    raise SystemExit("word2md 가 사본이 아닌 곳에서 왔다: %s" % _WHERE)

from word2md import emit, ir0, ir2, lower, materialize, parse  # noqa: E402
from word2md.__main__ import convert                          # noqa: E402
from word2md.dla import pages as _pages                       # noqa: E402
from word2md.dla import pipeline, walk                        # noqa: E402
from word2md.ir1 import tree as _tree                         # noqa: E402

sys.stderr.write("03_src 묶음 해시 %s · 사본 %s\n" % (TREE, SRC))
sys.stderr.write("word2md.__path__ %s · word2md.parse.__file__ %s\n"
                 % (list(word2md.__path__), parse.__file__))

# ── IR₂ 받아 두기 — `emit.render` 가 부르는 `lower.lower` 를 감싼다 ──────
_CAUGHT = {}
_LOWER = lower.lower


def _caught(doc, result, pen):
    out = _LOWER(doc, result, pen)
    _CAUGHT["ir2"] = out
    return out


lower.lower = _caught

SINGLE = re.compile(r"^\[Page_(\d+)\]$")
RANGE = re.compile(r"^\[Page_(\d+)-(\d+)\]$")
BODY = re.compile(r"^body\[(\d+)\]")
IN_SDT = re.compile(r"^(body\[\d+\])sdt\[")
SKIP_PARITY = ("oddPage", "evenPage")
# 사이에 있으면 ㉤ 가 아니게 하는 인라인 — 글자가 없어도 출력에 나간다
OBJECTS = (ir0.Drawing, ir0.Chart, ir0.Math, ir0.Embed, ir0.FootnoteRef,
           ir0.Hyperlink, ir0.Sdt)

# 갈래 · 소갈래 · 판정. 표의 줄 차례가 이 차례다
CAUSES = (
    ("㉢", "빈 쪽 (oddPage · evenPage)", "정당"),
    ("㉤", "ⓐ 문서 시작", "결함 후보"),
    ("㉤", "ⓑ 같은 자리 · 넘김보다 경계가 많다", "결함 후보"),
    ("㉣", "ⓐ 낸 것 없음", "정당"),
    ("㉣", "ⓑ 같은 자리 넘김 여럿 — 표 칸 안", "확인 필요"),
    ("㉣", "ⓒ 같은 자리 넘김 여럿 — 표 밖", "정당"),
    ("㉠", "목록 하위", "정책"),
    ("㉠", "목록 글자 없음", "정책"),
    ("㉠", "목록 글자 있음", "결함 후보"),
    ("㉠", "목록 머리", "결함 후보"),
    ("㉠", "목록 칸 · 상자 안", "결함 후보"),
    ("㉠", "표 칸 안", "결함 후보"),
    ("㉠", "글상자 안", "결함 후보"),
    ("㉠", "걸러진 블록", "결함 후보"),
    ("㉠", "맨 위", "결함 후보"),
    ("㉡", "캐시", "정책"),
    ("㉡", "선언 w:br", "정책"),
    ("㉡", "걸침 (추정)", "정책"),
    ("㉡", "그 밖 원천", "정책"),
    ("㉥", "그 밖", "결함 후보"),
)
VERDICT = {(code, sub): judge for code, sub, judge in CAUSES}


# ── 출력의 표지 ───────────────────────────────────────────────────────────


def markers(markdown: str):
    """((첫 쪽, 끝 쪽) 열, 두 꼴이 아닌 `[Page_` 줄 수)."""
    out = []
    odd = 0
    for line in markdown.split("\n"):
        one = SINGLE.match(line)
        if one:
            out.append((int(one.group(1)), int(one.group(1))))
            continue
        two = RANGE.match(line)
        if two:
            out.append((int(two.group(1)), int(two.group(2))))
            continue
        if "[Page_" in line:
            odd += 1
    return out, odd


def sequence(marks):
    """(건너뜀 열, 단조성 자리 열).

    건너뜀은 (표지 차례, a, T, 건너뛴 쪽 수) — T 는 그때까지 덮은 가장 큰 쪽.
    단조성 자리는 (표지 차례, (a₁, b₁), (a₂, b₂), 갈래).
    """
    jumps = []
    places = []
    top = 0
    for index, (first, last) in enumerate(marks):
        if first - top >= 2:
            jumps.append((index, first, top, first - top - 1))
        top = max(top, last)
    for index in range(1, len(marks)):
        (a1, b1), (a2, b2) = marks[index - 1], marks[index]
        if a2 < a1:
            kind = "줄어듦"
        elif a2 == a1:
            kind = "같은 첫 번호"
        elif a2 < b1:
            kind = "범위 안으로"
        elif a2 == b1:
            kind = "범위 끝에 닿음"
        else:
            continue
        places.append((index, (a1, b1), (a2, b2), kind))
    return jumps, places


# ── 블록 안 경계의 자리 — P₀ 의 블록 안 신호를 같은 규칙으로 다시 건다 ───


def _break_offsets(para) -> list:
    """맨 위 인라인의 `w:br page` 자리 — 그 앞 글자의 길이."""
    out = []
    offset = 0
    for item in para.inlines:
        if isinstance(item, ir0.Break) and item.kind == "page":
            out.append(offset)
        offset += len(ir0.text_of(item))
    return out


def _objects(para) -> list:
    """출력에 나가는 글자 없는 인라인의 자리(앞 글자의 길이)."""
    out = []
    offset = 0
    for item in para.inlines:
        if isinstance(item, OBJECTS):
            out.append(offset)
        offset += len(ir0.text_of(item))
    return out


def _initial_schema(doc) -> list:
    """블록마다 처리를 시작할 때 머리에 선언 신호가 있는가 (`_signals` 의 차례)."""
    size = len(doc.body)
    out = [False] * size
    for section, following in zip(doc.sections, doc.sections[1:]):
        if section.at < 0 or following.kind in _pages.NO_BREAK:
            continue
        if section.at + 1 < size:
            out[section.at + 1] = True
    for index, block in enumerate(doc.body):
        if _pages._break_before(block):
            out[index] = True
        if index + 1 < size:
            for para, _, _, _ in _pages._paragraphs(block):
                count, trailing = _pages._page_break_in(para)
                if count and trailing:
                    out[index + 1] = True
    return out


def positions(doc):
    """({블록 번호: [(원천, 조각, 문단 번호, offset)]}, 걷는 문단, 어긋난 블록 수,
    제품의 머리 신호).

    `_signals` 의 블록 안 신호 열과 같은 차례 · 같은 규칙이다. 제품 열과
    (원천, 조각)이 다른 블록은 넣지 않는다. 머리 신호는 제품 것을 그대로
    돌려준다 — 경계의 `sources` 는 같은 조각을 하나로 접으므로(머리 캐시 둘이
    `page_marks[0]` 하나가 된다) F-132 의 셈은 접기 전 열로 한다.
    """
    size = len(doc.body)
    initial = _initial_schema(doc)
    signals, product = _pages._signals(doc)
    out = {}
    walked = {}
    bad = 0
    for index, block in enumerate(doc.body):
        found = list(_pages._paragraphs(block))
        walked[index] = found
        carried = _pages._carried(found)
        schema = initial[index]
        seen_text = False
        counted = set()
        nth = {}
        seq = []
        for number, (para, at_row, at_cell, seat) in enumerate(found):
            places = []
            for off in para.page_marks:
                if at_row is not None:
                    order = nth.get(at_cell, 0)
                    nth[at_cell] = order + 1
                    if order == 0 and seat[:2] in carried:
                        continue
                    if (at_row, order) in counted:
                        continue
                    counted.add((at_row, order))
                before = seen_text or bool(para.text[:off].strip())
                places.append((before, off))
            count, trailing = _pages._page_break_in(para)
            opens = trailing and index + 1 < size
            lead = min(_pages._lead(para), count - (1 if opens else 0))
            heads = sum(1 for before, _ in places if not before)
            fold = 1 <= heads <= lead and not schema
            spots = _break_offsets(para)
            for k in range(count):
                if k == count - 1 and opens:
                    continue
                if k == 0 and fold:
                    schema = True
                    continue
                seq.append(("schema", 'br type="page"', number, spots[k]))
            for before, off in places:
                if before:
                    seq.append(("cached", "%s[%d]" % (_pages.CACHE_EVIDENCE,
                                                       off), number, off))
            if para.text.strip():
                seen_text = True
        if [(s, e) for s, e, _, _ in seq] != list(product[index]):
            bad += 1
            continue
        out[index] = seq
    return out, walked, bad, signals


def _blank(text: str) -> bool:
    return not text.strip()


def nothing_between(para, start: int, end: int) -> bool:
    """한 문단의 [start, end] 사이에 놓일 것이 없는가 (양 끝 포함)."""
    if end < start:
        return False
    if not _blank(para.text[start:end]):
        return False
    return not any(start <= at <= end for at in _objects(para))


def nothing_after(found, number: int, offset: int) -> bool:
    """걷는 차례에서 (문단, offset) 뒤에 놓일 것이 없는가."""
    para = found[number][0]
    if not nothing_between(para, offset, len(para.text)):
        return False
    for later, _, _, _ in found[number + 1:]:
        if not _blank(later.text) or _objects(later):
            return False
    return True


# ── IR₁ 자리 · IR₂ 출력 ──────────────────────────────────────────────────


def chains(root) -> dict:
    """잎 경로 → 조상 묶음 (종류, 머리) 열."""
    out = {}

    def walk_group(group, chain):
        for member in group.members:
            if isinstance(member, _tree.Group):
                walk_group(member, chain + ((member.kind, member.head),))
            else:
                out[member.path] = chain

    walk_group(root, ())
    return out


def emitted_blocks(document) -> set:
    """IR₂ 에 무엇이든 낸 본문 블록 번호 — 쪽 표식은 세지 않는다."""
    found = set()

    def visit(node):
        if isinstance(node, ir2.PageMark):
            return
        if isinstance(node, (list, tuple)):
            for one in node:
                visit(one)
            return
        if hasattr(node, "__dataclass_fields__"):
            src = getattr(node, "src", "")
            if isinstance(src, str):
                hit = BODY.match(src)
                if hit:
                    found.add(int(hit.group(1)))
            for name in node.__dataclass_fields__:
                visit(getattr(node, name))

    visit(document.blocks)
    return found


# ── 한 문서 ──────────────────────────────────────────────────────────────


def chain(doc, read):
    """제품의 `convert` 와 같은 사슬 — (Labels, Result, IR₂, 출력 Markdown)."""
    labels = pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc), pages=labels.pages1)
    _CAUGHT.clear()
    out = emit.render(doc, labels, result, prefix="media", read=read)
    return labels, result, _CAUGHT["ir2"], out.markdown


def _index(path: str) -> int:
    return int(BODY.match(path).group(1))


def _source_kind(bound) -> str:
    """㉡ 의 소갈래 — 여는 경계의 원천."""
    if bound is None:
        return "그 밖 원천"
    if bound.source == "estimated":
        return "걸침 (추정)"
    if any(piece.startswith(_pages.CACHE_EVIDENCE + "[")
           for piece in bound.sources):
        return "캐시"
    if 'br type="page"' in bound.sources:
        return "선언 w:br"
    return "그 밖 원천"


def measure(doc, labels, result, document, markdown):
    """한 문서의 셈. 원문 글자는 담지 않는다 (사람 확인 목록용 자리만)."""
    marks, odd = markers(markdown)
    pages1 = tuple(labels.pages1)
    bounds = tuple(labels.bounds1)
    total = labels.verdict.pages
    last = max((b for _, b in marks), default=0)
    top = max(total, last)
    cover = collections.Counter()
    opening = collections.Counter()
    for first, end in marks:
        opening[first] += 1
        for page in range(first, end + 1):
            cover[page] += 1
    jumps, mono_places = sequence(marks)

    by_page = {}
    for bound in bounds:
        by_page.setdefault(bound.page, []).append(bound)
    starts = collections.defaultdict(list)
    host = {}
    gets = {}
    previous = 0
    for label in pages1:
        starts[label.page].append(label)
        for page in range(label.span[0] + 1, label.span[1] + 1):
            host[page] = label
        gets[label.path] = label.page > previous
        previous = max(previous, label.page)

    seats, walked, misfit, heads = positions(doc)
    where = chains(result.tree) if result.tree is not None else {}
    nodes = {node.path: node for node in result.nodes}
    sdt_first = {}
    for node in result.nodes:
        hit = IN_SDT.match(node.path)
        if hit and hit.group(1) not in sdt_first:
            sdt_first[hit.group(1)] = node
    shown = emitted_blocks(document)

    def opener(page):
        """여는 자리 — ("start",) · ("head", i) · ("in", i, 문단, offset) ·
        ("unknown", i) · ("end",) · 없으면 None."""
        if page == 1:
            return ("start",)
        if page > total:
            return ("end",)
        got = by_page.get(page)
        if not got:
            return None
        bound = got[0]
        block = _index(bound.block)
        if bound.inside == 0:
            return ("head", block)
        if bound.source == "estimated" or block not in seats:
            return ("unknown", block)
        _, _, number, offset = seats[block][bound.inside - 1]
        return ("in", block, number, offset)

    def counts(bound):
        """F-132 의 셈의 (D, C) 몫. 머리 경계는 제품의 접기 전 머리 신호로 —
        선언이 있으면 D 1 · 캐시는 신호마다. 블록 안 경계는 조각 하나다.
        추정 경계는 둘 다 0 이다."""
        if bound.source == "estimated":
            return 0, 0
        if bound.inside == 0:
            signals = heads.get(_index(bound.block), [])
            return (int(any(source == "schema" for source, _ in signals)),
                    sum(1 for source, _ in signals if source == "cached"))
        cached = sum(1 for piece in bound.sources
                     if piece.startswith(_pages.CACHE_EVIDENCE + "["))
        return len(bound.sources) - cached, cached

    def place(page):
        """p 를 연 자리와 p+1 을 연 자리가 한 자리면 (꼴, 표 칸 안인가)."""
        here, there = opener(page), opener(page + 1)
        if here is None or there is None:
            return None
        if here == ("start",):
            return ("문서 시작", False) if there == ("head", 0) else None
        if here[0] in ("head", "in") and there[0] == "in" \
                and here[1] == there[1]:
            block = here[1]
            first = (0, 0) if here[0] == "head" else (here[2], here[3])
            if first[0] != there[2] or not walked.get(block):
                return None
            para, row, _, _ = walked[block][first[0]]
            if not nothing_between(para, first[1], there[3]):
                return None
            return ("같은 문단", row is not None)
        if here[0] == "in" and there in (("end",), ("head", here[1] + 1)):
            found = walked.get(here[1]) or []
            if any(row is not None for _, row, _, _ in found):
                return None
            if nothing_after(found, here[2], here[3]):
                return ("블록 끝", False)
        return None

    # ── 한 자리 무리 — F-132 의 셈 ──
    same = {}
    page = 1
    while page <= total:
        if place(page) is None:
            page += 1
            continue
        run = [page]
        while run[-1] + 1 <= total and place(run[-1] + 1) is not None:
            run.append(run[-1] + 1)
        kinds = [place(one) for one in run]
        if kinds[0][0] == "문서 시작":
            for one in run:
                same[one] = ("㉤", "ⓐ 문서 시작", kinds[0][0])
        else:
            group = [by_page[one][0] for one in run]
            if run[-1] + 1 <= total:
                group.append(by_page[run[-1] + 1][0])
            got = [counts(bound) for bound in group]
            turns = max(sum(d for d, _ in got), sum(c for _, c in got))
            excess = len(group) - turns
            cell = any(in_cell for _, in_cell in kinds)
            for order, one in enumerate(run):
                if order < excess:
                    same[one] = ("㉤", "ⓑ 같은 자리 · 넘김보다 경계가 많다",
                                 kinds[order][0])
                else:
                    same[one] = ("㉣", "ⓑ 같은 자리 넘김 여럿 — 표 칸 안"
                                 if cell else "ⓒ 같은 자리 넘김 여럿 — 표 밖",
                                 kinds[order][0])
        page = run[-1] + 1

    def where_of(path):
        """㉠ 의 소갈래 — 블록의 IR₁ 자리."""
        node = nodes.get(path) or sdt_first.get(path)
        if node is None:
            return "걸러진 블록"
        chain_of = where.get(node.path, ())
        kinds = [kind for kind, _ in chain_of]
        lists = [i for i, kind in enumerate(kinds) if kind == "list"]
        if len(lists) >= 2:
            return "목록 하위"
        if len(lists) == 1:
            above = kinds[:lists[0]]
            if any(kind in ("table", "row", "box_group", "box")
                   for kind in above):
                return "목록 칸 · 상자 안"
            if chain_of[lists[0]][1] == node.path:
                return "목록 머리"
            block = doc.body[_index(path)]
            text = block.text if isinstance(block, ir0.Paragraph) else ""
            return "목록 글자 있음" if text.strip() else "목록 글자 없음"
        if any(kind in ("table", "row") for kind in kinds):
            return "표 칸 안"
        if any(kind in ("box_group", "box") for kind in kinds):
            return "글상자 안"
        return "맨 위"

    lost = []
    for page in range(1, top + 1):
        if cover[page]:
            continue
        spot = "빈 번호" if page <= last else "꼬리"
        got = by_page.get(page)
        bound = got[0] if got else None
        block = None
        if page >= 2 and bound is None:
            after = by_page.get(page + 1)
            kinds_after = [piece.rsplit(" ", 1)[-1]
                           for piece in (after[0].sources if after else ())
                           if piece.startswith("sectPr@")]
            if any(kind in SKIP_PARITY for kind in kinds_after):
                code, sub = "㉢", "빈 쪽 (oddPage · evenPage)"
                block = after[0].block
            else:
                code, sub = "㉥", "그 밖"
            lost.append((page, spot, code, sub, block, bound))
            continue
        if page in same:
            block = bound.block if bound is not None else "body[0]"
            lost.append((page, spot, same[page][0], same[page][1], block,
                         bound))
            continue
        owners = starts.get(page, [])
        span = host.get(page)
        if owners or (span is not None and gets[span.path]):
            owner = owners[0] if owners else span
            near = list(owners) + ([span] if span is not None else [])
            if not any(_index(one.path) in shown for one in near):
                code, sub = "㉣", "ⓐ 낸 것 없음"
            else:
                code, sub = "㉠", where_of(owner.path)
            lost.append((page, spot, code, sub, owner.path, bound))
            continue
        if span is not None:
            code, sub = "㉡", _source_kind(bound)
            lost.append((page, spot, code, sub, span.path, bound))
            continue
        lost.append((page, spot, "㉥", "그 밖", None, bound))

    # 한 자리 무리의 빈 쪽 전부 — 표지와 무관하게 (덮인 쪽은 `덮임`)
    pairs = [(page, code, sub, kind, bool(cover[page]))
             for page, (code, sub, kind) in sorted(same.items())]

    tags = {}
    for _, _, _, _, path, _ in lost:
        if path:
            node = nodes.get(path) or sdt_first.get(path)
            tags[path] = node.tag if node is not None else "-"
    return dict(marks=marks, odd=odd, total=total, last=last, top=top,
                cover=cover, opening=opening, jumps=jumps,
                mono_places=mono_places, lost=lost, misfit=misfit,
                pairs=pairs, by_page={page: got[0]
                                      for page, got in by_page.items()},
                spans={label.path: label.span for label in pages1},
                provenance=labels.verdict.provenance, tags=tags,
                seats=seats, walked=walked)


# ── 원문에서 독립으로 — Pages ─────────────────────────────────────────────


def app_pages(path: str):
    """(`Pages` 값 또는 None, 갈래) — `q140_jumps.app_pages` 와 같은 규칙."""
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


def read_word(path: str) -> dict:
    """Q151 표 — NFC 경로 → Word 실측 쪽 수(정수가 아니면 넣지 않는다)."""
    out = {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("#") or not line.strip():
                continue
            cells = line.rstrip("\n").split("\t")
            if len(cells) < 6 or cells[0] == "묶음":
                continue
            if cells[5].isdigit():
                out[_nfc(cells[1])] = int(cells[5])
    return out


def read_known(path: str) -> tuple:
    """검사기 파일의 `KNOWN = (…)` 을 실행하지 않고 읽는다."""
    with open(path, encoding="utf-8") as handle:
        module = ast.parse(handle.read())
    for node in module.body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id == "KNOWN"):
            return tuple(tuple(one) for one in ast.literal_eval(node.value))
    raise SystemExit("--known 에 KNOWN 이 없다: %s" % path)


# ── 증인 ─────────────────────────────────────────────────────────────────


def _para(text, marks=(), props=None, inlines=None):
    return ir0.Paragraph(inlines=inlines or (ir0.Run(text=text),),
                         page_marks=marks, props=props or {})


def _witness_odd():
    """① 글자 문단 셋 · 부착 절 nextPage · 본문 끝 절 oddPage."""
    return ir0.Document(body=(_para("가"), _para("가"), _para("가")),
                        sections=(ir0.Section(at=1, kind="nextPage"),
                                  ir0.Section(at=-1, kind="oddPage")))


def _witness_span():
    """② 문단 · 둘째 글자 앞 캐시 문단 · 머리 캐시 문단."""
    return ir0.Document(body=(_para("가"), _para("가나", (1,)),
                              _para("다", (0,))))


def _witness_double():
    """③ 문단 · 첫 글자 뒤 `w:br` 과 같은 자리 캐시 · 머리 캐시 문단."""
    middle = _para("", (1,), inlines=(ir0.Run(text="가"),
                                      ir0.Break(kind="page"),
                                      ir0.Run(text="나")))
    return ir0.Document(body=(_para("가"), middle, _para("다", (0,))))


def _witness_first():
    """④ `pageBreakBefore` 문단 · 문단."""
    return ir0.Document(body=(
        _para("가", props={"pPr/pageBreakBefore": ir0.Prop()}),
        _para("나")))


def _witness_twice():
    """⑤ 문단 · 첫 글자 뒤 `w:br` 둘 · 머리 캐시 문단."""
    middle = _para("", inlines=(ir0.Run(text="가"), ir0.Break(kind="page"),
                                ir0.Break(kind="page"), ir0.Run(text="나")))
    return ir0.Document(body=(_para("가"), middle, _para("다", (0,))))


def _witness_natural():
    """⑥ 문단 · 머리 캐시 둘과 첫 글자 앞 `w:br` 의 문단 · 머리 캐시 문단."""
    middle = _para("", (0, 0), inlines=(ir0.Break(kind="page"),
                                        ir0.Run(text="나")))
    return ir0.Document(body=(_para("가"), middle, _para("다", (0,))))


_DOUBLE = ("㉤", "ⓑ 같은 자리 · 넘김보다 경계가 많다")
_OUTSIDE = ("㉣", "ⓒ 같은 자리 넘김 여럿 — 표 밖")

# (이름, IR₀, 기대 표지 없는 쪽, 기대 한 자리 무리의 빈 쪽 — 덮임과 무관)
WITNESSES = (
    ("① oddPage 절의 빈 쪽", _witness_odd,
     {2: ("㉢", "빈 쪽 (oddPage · evenPage)")}, {}),
    ("② D-108 `span` 만", _witness_span, {2: ("㉡", "캐시")}, {}),
    ("③ 한 문단 같은 자리의 w:br 과 캐시", _witness_double,
     {2: _DOUBLE, 3: ("㉡", "캐시")}, {2: _DOUBLE}),
    ("④ 첫 블록의 pageBreakBefore", _witness_first,
     {1: ("㉤", "ⓐ 문서 시작")}, {1: ("㉤", "ⓐ 문서 시작")}),
    ("⑤ 한 문단 같은 자리의 w:br 둘", _witness_twice,
     {2: _OUTSIDE, 3: ("㉡", "선언 w:br")}, {2: _OUTSIDE}),
    ("⑥ 머리 캐시 둘과 w:br — 자연 넘김 (F-132 의 C > D)", _witness_natural,
     {}, {2: _OUTSIDE}),
)


def witnesses():
    """증인 줄. 기대와 다르면 멈춘다 (㉢)."""
    lines = []
    for name, build, want, want_pairs in WITNESSES:
        doc = build()
        labels, result, document, markdown = chain(doc, read=lambda t: None)
        got = measure(doc, labels, result, document, markdown)
        seen = {page: (code, sub) for page, _, code, sub, _, _ in got["lost"]}
        pairs = {page: (code, sub) for page, code, sub, _, _ in got["pairs"]}
        if seen != want or pairs != want_pairs:
            raise SystemExit("증인 %s — %r · %r (기대 %r · %r)"
                             % (name, seen, pairs, want, want_pairs))
        lines.append("증인 %s — 표지 %s · 표지 없는 쪽 %s · 한 자리 무리의 빈 쪽 %s"
                     % (name, " ".join(_mark(m) for m in got["marks"]),
                        " · ".join("%d %s %s" % (page, code, sub)
                                   for page, (code, sub)
                                   in sorted(seen.items())) or "없음",
                        " · ".join("%d %s %s" % (page, code, sub)
                                   for page, (code, sub)
                                   in sorted(pairs.items())) or "없음"))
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


def _mark(pair) -> str:
    first, last = pair
    return ("[Page_%d]" % first if first == last
            else "[Page_%d-%d]" % (first, last))


def _pages_text(pages) -> str:
    """쪽 번호 열을 `2-5,9` 꼴로."""
    pages = sorted(pages)
    out = []
    start = prev = None
    for page in pages:
        if start is None:
            start = prev = page
        elif page == prev + 1:
            prev = page
        else:
            out.append(str(start) if start == prev else "%d-%d" % (start, prev))
            start = prev = page
    if start is not None:
        out.append(str(start) if start == prev else "%d-%d" % (start, prev))
    return ",".join(out) or "없음"


def _case(path: str) -> str:
    return _nfc(os.path.basename(path))[:-len(".docx")]


def _around(marks, page: int) -> str:
    """빈 쪽 앞뒤의 표지 — 출력 차례에서 그 쪽보다 앞인 마지막 표지 · 뒤인 첫 표지."""
    before = [m for m in marks if m[1] < page]
    after = [m for m in marks if m[0] > page]
    return "앞 표지 %s · 뒤 표지 %s" % (_mark(before[-1]) if before else "없음",
                                    _mark(after[0]) if after else "없음")


def _span_text(got, block) -> str:
    span = got["spans"].get(block) if block else None
    if not span:
        return "-"
    return "%d쪽" % span[0] if span[0] == span[1] else "%d–%d쪽" % span


def _bound_text(bound) -> str:
    if bound is None:
        return "여는 경계 없음"
    return "%s 안 %d · %s" % (bound.block, bound.inside,
                             " + ".join("`%s`" % piece
                                        for piece in bound.sources))


def _head(text: str, size: int = 40) -> str:
    text = " ".join(text.split())
    return text[:size] + ("…" if len(text) > size else "")


def _block_text(doc, path) -> str:
    """사람 확인 목록의 문단 머리 — 블록에서 글자가 있는 첫 문단."""
    if not path:
        return ""
    block = doc.body[_index(path)]
    for para, _, _, _ in _pages._paragraphs(block):
        if para.text.strip():
            return _head(para.text)
    return "(글자 없음)"


def _turn_text(got, bound) -> str:
    """넘김 자리의 문단 머리 — 블록 안 경계의 자리를 알 때만."""
    if bound is None or bound.inside == 0 or bound.source == "estimated":
        return ""
    block = _index(bound.block)
    seats = got["seats"].get(block)
    if not seats:
        return ""
    _, _, number, offset = seats[bound.inside - 1]
    para = got["walked"][block][number][0]
    return "%s ⟪넘김⟫ %s" % (_head(para.text[:offset][-20:], 20),
                            _head(para.text[offset:], 20))


# ── 요약 ─────────────────────────────────────────────────────────────────


def _print_of(paths) -> str:
    """목록의 지문 — NFC 로 고친 경로를 줄 세워 이은 글의 sha256 앞 16 글자."""
    joined = "\n".join(sorted(_nfc(p) for p in paths))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:16]


def summary(rows, known_rows, write) -> None:
    """요약. `rows` 는 (경로, 셈, Pages, Pages 갈래, Word) 열이다."""
    known = {(case, page) for case, page, _ in known_rows}
    total = len(rows)
    write("## 1. 요약")
    write("")
    write("### 1-1. 표지 열 — 분모 문서 %d" % total)
    write("")
    none = [r for r in rows if not r[1]["marks"]]
    first = [r for r in rows if r[1]["marks"] and r[1]["marks"][0][0] != 1]
    empty = [r for r in rows if any(p == "빈 번호" for _, p, *_ in r[1]["lost"])]
    tail = [r for r in rows if any(p == "꼬리" for _, p, *_ in r[1]["lost"])]
    n_empty = sum(1 for r in rows for _, p, *_ in r[1]["lost"] if p == "빈 번호")
    n_tail = sum(1 for r in rows for _, p, *_ in r[1]["lost"] if p == "꼬리")
    write("| 칸 | 수 |")
    write("|---|---:|")
    write("| 표지가 하나라도 있는 문서 | %d |" % (total - len(none)))
    write("| 표지가 하나도 없는 문서 | %d |" % len(none))
    write("| └ 그 가운데 우리 쪽 수가 1 인 문서 | %d |"
          % sum(1 for r in none if r[1]["total"] == 1))
    write("| 첫 표지가 1 이 아닌 문서 | %d |" % len(first))
    write("| 빈 번호 (1..마지막 번호 안) — 쪽 | %d |" % n_empty)
    write("| 빈 번호가 있는 문서 | %d |" % len(empty))
    write("| 꼬리 쪽 (마지막 번호 뒤 · 우리 쪽 수까지) — 쪽 | %d |" % n_tail)
    write("| 꼬리 쪽이 있는 문서 | %d |" % len(tail))
    write("| 표지 합 (범위 표지 %d) | %d |"
          % (sum(1 for r in rows for a, b in r[1]["marks"] if b > a),
             sum(len(r[1]["marks"]) for r in rows)))
    write("| 두 꼴이 아닌 `[Page_` 줄 | %d |" % sum(r[1]["odd"] for r in rows))
    write("| 마지막 번호가 우리 쪽 수보다 큰 문서 | %d |"
          % sum(1 for r in rows if r[1]["last"] > r[1]["total"]))
    write("| 블록 안 경계 자리를 다시 걸지 못한 블록 (제품 열과 다름) | %d |"
          % sum(r[1]["misfit"] for r in rows))
    write("")
    if first:
        write("첫 표지가 1 이 아닌 문서 — %s"
              % " · ".join("%s(첫 표지 %s)" % (short(r[0]), _mark(r[1]["marks"][0]))
                           for r in first))
        write("")

    write("### 1-2. 쪽마다 표지 출력 횟수 (§6.6 양방향) — 분모 쪽은 문서마다 "
          "1..max(우리 쪽 수, 마지막 번호)")
    write("")
    write("덮는 수는 범위 표지를 편 셈 · 여는 수는 표지의 첫 번호만 센 셈이다.")
    write("")
    denominator = sum(r[1]["top"] for r in rows)
    cover = collections.Counter()
    opening = collections.Counter()
    for _, got, *_ in rows:
        for page in range(1, got["top"] + 1):
            c = got["cover"][page]
            o = got["opening"][page]
            cover["0" if c == 0 else "1" if c == 1 else "2+"] += 1
            opening["0" if o == 0 else "1" if o == 1 else "2+"] += 1
    write("| 횟수 | 덮는 수 — 쪽 | 여는 수 — 쪽 |")
    write("|---|---:|---:|")
    for key, name in (("0", "0번"), ("1", "1번"), ("2+", "2번 이상")):
        write("| %s | %d | %d |" % (name, cover[key], opening[key]))
    write("| 합 (분모) | %d | %d |" % (denominator, denominator))
    write("")

    write("### 1-3. 표지 없는 쪽의 원인 갈래")
    write("")
    write("판정 — **정당**(사실이 그렇다) · **정책**(결정이 내지 않기로 했다) · "
          "**확인 필요**(Word 를 보아야 가른다) · **결함 후보**. `KNOWN` 은 "
          "검사기 `pages` 의 알려진 실패(같은 갈래로 세고 따로 적는다).")
    write("")
    per = collections.Counter()
    docs = collections.defaultdict(set)
    kn = collections.Counter()
    for path, got, *_ in rows:
        for page, place, code, sub, _, _ in got["lost"]:
            per[(code, sub, place)] += 1
            docs[(code, sub)].add(path)
            if (_case(path), page) in known:
                kn[(code, sub)] += 1
    write("| 갈래 | 소갈래 | 판정 | 빈 번호 | 꼬리 | 쪽 합 | 문서 | 그 가운데 KNOWN |")
    write("|---|---|---|---:|---:|---:|---:|---:|")
    sums = collections.Counter()
    for code, sub, judge in CAUSES:
        a = per[(code, sub, "빈 번호")]
        b = per[(code, sub, "꼬리")]
        sums[judge] += a + b
        write("| %s | %s | %s | %d | %d | %d | %d | %d |"
              % (code, sub, judge, a, b, a + b, len(docs[(code, sub)]),
                 kn[(code, sub)]))
    all_docs = {path for (code, sub), got in docs.items() for path in got}
    write("| 합 | | | %d | %d | %d | %d | %d |"
          % (n_empty, n_tail, n_empty + n_tail, len(all_docs), sum(kn.values())))
    write("")
    judges = ("정당", "정책", "확인 필요", "결함 후보")
    write("판정별 — %s" % " · ".join(
        "%s 쪽 %d · 문서 %d" % (judge, sums[judge], len(
            {p for (c, s), g in docs.items() if VERDICT[(c, s)] == judge
             for p in g})) for judge in judges))
    write("")
    blocks = {(path, block) for path, got, *_ in rows
              for _, _, code, _, block, _ in got["lost"] if code == "㉡"}
    write("㉡ 의 걸친 블록 — %d블록 · %d문서" % (
        len(blocks), len({path for path, _ in blocks})))
    write("")
    write("㉡ 의 걸친 블록 — IR₁ 태그별 쪽 수: %s"
          % (" · ".join("%s %d" % (tag, n) for tag, n in sorted(
              collections.Counter(
                  got["tags"].get(path, "-")
                  for _, got, *_ in rows
                  for _, _, code, _, path, _ in got["lost"] if code == "㉡"
              ).items())) or "없음"))
    write("")
    fired = {(_case(path), page) for path, got, *_ in rows
             for page, *_ in got["lost"]}
    write("`KNOWN` %d줄 — %s" % (len(known_rows), " · ".join(
        "%s %d쪽 %s(%s)" % (case, page, code,
                            "발화" if (case, page) in fired else "발화 안 함")
        for case, page, code in sorted(known_rows))))
    write("")

    write("### 1-3′. 한 자리 무리의 빈 쪽 — 표지와 무관하게 전부 (우리 쪽 1..N)")
    write("")
    write("p 를 연 자리와 p+1 을 연 자리가 한 자리인 쪽 p. 표지가 그 쪽을 덮었으면 "
          "`덮임` 이다 — ㉤ 는 덮여도 쪽 수를 그만큼 늘렸다.")
    write("")
    write("| 갈래 | 소갈래 | 판정 | 쪽 | 그 가운데 덮임 | 문서 |")
    write("|---|---|---|---:|---:|---:|")
    tally = collections.Counter()
    shown_tally = collections.Counter()
    pair_docs = collections.defaultdict(set)
    for path, got, *_ in rows:
        for _, code, sub, _, covered in got["pairs"]:
            tally[(code, sub)] += 1
            shown_tally[(code, sub)] += covered
            pair_docs[(code, sub)].add(path)
    for code, sub, judge in CAUSES:
        if code not in ("㉤", "㉣") or sub.startswith("ⓐ 낸"):
            continue
        write("| %s | %s | %s | %d | %d | %d |"
              % (code, sub, judge, tally[(code, sub)],
                 shown_tally[(code, sub)], len(pair_docs[(code, sub)])))
    write("| 합 | | | %d | %d | %d |"
          % (sum(tally.values()), sum(shown_tally.values()),
             len({p for g in pair_docs.values() for p in g})))
    write("")

    write("### 1-4. 건너뜀 — 표지 차례에서 첫 번호가 그때까지 덮은 가장 큰 쪽보다 "
          "2 이상 큰 곳")
    write("")
    jumps = [(path, item) for path, got, *_ in rows for item in got["jumps"]]
    write("건너뜀 %d곳 · 문서 %d · 건너뛴 쪽 합 %d (빈 번호와 같아야 한다 — %d) · "
          "문서 처음(T = 0)에서 건너뛴 곳 %d"
          % (len(jumps), len({p for p, _ in jumps}),
             sum(item[3] for _, item in jumps), n_empty,
             sum(1 for _, item in jumps if item[2] == 0)))
    size = collections.Counter(item[3] for _, item in jumps)
    write("건너뛴 쪽 수의 분포 — %s" % (" · ".join(
        "%d쪽 ×%d" % (k, size[k]) for k in sorted(size)) or "없음"))
    write("")

    write("### 1-5. 단조성 — 이웃한 두 표지 (a₁, b₁) → (a₂, b₂)")
    write("")
    mono = collections.Counter()
    mono_docs = collections.defaultdict(set)
    for path, got, *_ in rows:
        for _, _, _, kind in got["mono_places"]:
            mono[kind] += 1
            mono_docs[kind].add(path)
    write("| 갈래 | 자리 | 문서 |")
    write("|---|---:|---:|")
    for kind in ("줄어듦", "같은 첫 번호", "범위 안으로", "범위 끝에 닿음"):
        write("| %s | %d | %d |" % (kind, mono[kind], len(mono_docs[kind])))
    write("")

    write("### 1-6. 맥락 (결론 아님) — 마지막 번호 L · 우리 쪽 수 N 과 Word 실측 · "
          "`Pages`")
    write("")
    word = [(path, got, w) for path, got, _, _, w in rows if w is not None]
    pages = [(path, got, p) for path, got, p, _, _ in rows if p is not None]
    for name, items in (("Word 실측 (Q151)", word), ("`Pages` (app.xml)", pages)):
        for label, key in (("L", "last"), ("N", "total")):
            diffs = [got[key] - value for _, got, value in items]
            write("%s · %s — 문서 %d · 같음 %d · 우리 적음 %d · 우리 많음 %d · "
                  "|차| 합 %d"
                  % (name, label, len(items), sum(1 for d in diffs if d == 0),
                     sum(1 for d in diffs if d < 0),
                     sum(1 for d in diffs if d > 0),
                     sum(abs(d) for d in diffs)))
    reasons = collections.Counter(reason for _, _, _, reason, _ in rows)
    write("`Pages` 가 없는 문서 — %s" % " · ".join(
        "%s %d" % (k, reasons[k]) for k in sorted(reasons) if k != "값"))
    write("")


def detail(rows, known, write) -> None:
    """문서별 표지 없는 쪽 · 단조성 자리 · ㉥."""
    busy = [r for r in rows if r[1]["lost"]]
    write("## 2. 표지 없는 쪽 — 문서별 (%d문서)" % len(busy))
    write("")
    write("문서 줄: 우리 쪽 수 N · 마지막 번호 L · 표지 수 · provenance · Word · "
          "Pages. 쪽 줄: 쪽 · 자리(빈 번호/꼬리) · 갈래 · 그 블록 · 태그 · 그 "
          "블록의 쪽(P₁) · 앞뒤 표지 · 여는 경계. ㉢ 의 블록은 다음 쪽을 여는 "
          "블록이다. 같은 블록 · 같은 갈래의 이웃 쪽은 한 줄로 묶는다.")
    write("")
    for path, got, pages, _, word in busy:
        write("문서 %s · N %d · L %d · 표지 %d · %s · Word %s · Pages %s"
              % (short(path), got["total"], got["last"], len(got["marks"]),
                 got["provenance"], "-" if word is None else word,
                 "-" if pages is None else pages))
        groups = []
        for page, place, code, sub, block, bound in got["lost"]:
            mark = " · KNOWN" if (_case(path), page) in known else ""
            key = (place, code, sub, block, mark)
            if groups and groups[-1][0] == key and groups[-1][1][-1] == page - 1:
                groups[-1][1].append(page)
                groups[-1][2].append(bound)
            else:
                groups.append((key, [page], [bound]))
        for (place, code, sub, block, mark), group, bounds in groups:
            tag = got["tags"].get(block, "-") if block else "-"
            if len(group) == 1:
                where = _bound_text(bounds[0])
            else:
                kinds = collections.Counter(_source_kind(b) for b in bounds)
                where = "여는 경계 %d — %s" % (len(bounds), " · ".join(
                    "%s %d" % (k, kinds[k]) for k in sorted(kinds)))
            write("  쪽 %s · %s · %s %s%s · %s · %s · %s · %s · %s"
                  % (_pages_text(group), place, code, sub, mark,
                     block or "-", tag, _span_text(got, block),
                     _around(got["marks"], group[0]), where))
        write("")

    pairs = [(path, got, item) for path, got, *_ in rows
             for item in got["pairs"]]
    write("## 2′. 한 자리 무리의 빈 쪽 — 전부 (%d)" % len(pairs))
    write("")
    for path, got, (page, code, sub, kind, covered) in pairs:
        write("%s · 쪽 %d · %s %s · 한 자리 꼴 %s · %s · 이 쪽을 연 경계 %s · "
              "다음 쪽을 연 경계 %s"
              % (short(path), page, code, sub, kind,
                 "덮임" if covered else "표지 없음",
                 _bound_text(got["by_page"].get(page)),
                 _bound_text(got["by_page"].get(page + 1))))
    write("")

    places = [(path, item) for path, got, *_ in rows
              for item in got["mono_places"]]
    write("## 3. 단조성 자리 — 전부 (%d)" % len(places))
    write("")
    for path, (index, before, after, kind) in places:
        write("%s · 표지 %d → %d · %s → %s · %s"
              % (short(path), index - 1, index, _mark(before), _mark(after),
                 kind))
    write("")


def people(rows, known, docs, write) -> None:
    """사람 확인 목록 — 원문 글자(문단 머리 40자)를 담는다. 저장소에 두지 않는다."""
    write("# Q-169 사람 확인 — 출력의 쪽 번호가 빠지거나 건너뛰는 자리")
    write("")
    write("사본 `%s` · 경로 %d · 원문 글자가 있는 목록이다 — 저장소에 올리지 "
          "않는다. 결과 파일 `05_external/results/Q169_report.txt` 의 §2 와 같은 "
          "차례다." % (TREE[:8], len(rows)))
    write("")
    write("갈래 — ㉢ oddPage · evenPage 빈 쪽(정당) · ㉤ 한 자리 이중 밀기 — 캐시가 "
          "다른 경계의 넘김을 다시 적었다(결함 후보) · ㉣ 내용 없는 쪽 — 낸 것이 "
          "없거나 같은 자리에 넘김이 둘 선언됐다(표 칸 안은 Word 확인 필요) · "
          "㉠ 쪽이 열렸는데 표지가 없다(F-66 꼴 — 목록 하위는 D-160 정책) · "
          "㉡ 블록 안 걸침(D-108 — 앞 블록이 연 쪽 가운데서 시작한 블록이 여러 "
          "쪽에 걸치면 범위 표지를 내지 않는다) · ㉥ 그 밖")
    write("")
    for path, got, pages, _, word in rows:
        if not got["lost"]:
            continue
        doc = docs[path]
        write("## %s" % _nfc(path))
        write("")
        write("우리 쪽 %d · 마지막 번호 %d · Word %s · Pages %s · 표지 %s"
              % (got["total"], got["last"], "-" if word is None else word,
                 "-" if pages is None else pages,
                 " ".join(_mark(m) for m in got["marks"][:12])
                 + (" …" if len(got["marks"]) > 12 else "")))
        write("")
        for page, place, code, sub, block, bound in got["lost"]:
            mark = " · **KNOWN**" if (_case(path), page) in known else ""
            text = _block_text(doc, block)
            turn = _turn_text(got, bound)
            write("- 쪽 %d (%s) · %s %s (%s)%s · %s%s (%s) · 「%s」%s · %s"
                  % (page, place, code, sub, VERDICT[(code, sub)], mark,
                     "다음 쪽을 여는 블록 " if code == "㉢" else "",
                     block or "-", _span_text(got, block), text,
                     " · 넘김 「%s」" % turn if turn else "",
                     _around(got["marks"], page)))
        write("")


def main() -> int:
    head = witnesses()
    known_rows = read_known(OPTS["--known"])
    known = {(case, page) for case, page, _ in known_rows}
    word = read_word(OPTS["--word"])
    order = sorted(PATHS, key=lambda p: _nfc(p).encode("utf-8"))
    rows, drift, docs = [], [], {}
    middle = len(order) // 2
    for count, path in enumerate(order):
        if count == middle and tree_hash(SRC) != TREE:
            raise SystemExit("사본의 묶음 해시가 도중에 바뀌었다")
        try:
            doc = parse.parse(path)
            labels, result, document, markdown = chain(
                doc, read=lambda target, src=path: parse.part(src, target))
            got = measure(doc, labels, result, document, markdown)
            if convert(path)[0] != markdown:
                drift.append(path)
            pages, reason = app_pages(path)
        except Exception as exc:  # noqa: BLE001 — 변환 실패는 멈춘다 (㉣)
            raise SystemExit("변환 실패 — %s %s" % (short(path),
                                                type(exc).__name__))
        if OPTS["--people"]:
            docs[path] = doc
        rows.append((path, got, pages, reason, word.get(_nfc(path))))
    if tree_hash(SRC) != TREE:
        raise SystemExit("사본의 묶음 해시가 끝에서 다르다")

    lines = []
    write = lines.append
    write("# Q-169 — 출력의 쪽 번호가 빠지거나 건너뛰는 자리 (측정 전용)")
    write("")
    write("03_src 묶음 해시 %s · 도구 05_external/tools/q169_pages.py · "
          "문서 차례는 NFC 경로 차례" % TREE)
    write("목록 — 경로 %d · 지문 %s · 변환 %d · 실패 0 · convert 와 다른 출력 %d%s"
          % (len(PATHS), _print_of(PATHS), len(rows), len(drift),
             " (%s)" % " · ".join(short(p) for p in drift) if drift else ""))
    write("Word 실측 표 — 읽은 문서 %d · 목록과 겹친 문서 %d"
          % (len(word), sum(1 for r in rows if r[4] is not None)))
    write("KNOWN — %s" % " · ".join("%s %d쪽 %s" % one for one in known_rows))
    for line in head:
        write(line)
    write("")
    summary(rows, known_rows, write)
    detail(rows, known, write)
    sys.stdout.write("\n".join(lines) + "\n")

    if OPTS["--people"]:
        out = []
        people(rows, known, docs, out.append)
        with open(OPTS["--people"], "w", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
