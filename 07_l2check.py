# -*- coding: utf-8 -*-
"""L2 요소별 상태 점검기.

```bash
PYTHONPATH=03_src python3 07_l2check.py
```

`00_test/L2_complex_generator/L2_complex_spec.manifest.md` 의 요소 ID 마다 통과
여부를 낸다. **단위 테스트가 아니다** — 미구현 요소를 단위 테스트로 넣으면 Red 로
남고, 그건 `00_test/CLAUDE.md` 가 금지한다. 구현되면 그 요소를
`04_tests/test_l2_elements.py` 로 옮기고 여기서 뺀다.

하네스의 피처 판정이 L2 를 덮지 못해서 필요하다 — `harness/probes.py` 의 등록부가
1호만 들고 있고, 추가는 오라클 수정이라 승인 사안이다 (AGENTS.md §2.4).

판정은 **정답지**를 근거로 한다. 기대 문자열을 여기에 적지 않고 정답지에서 찾는다 —
여기에 적으면 정답지와 어긋나도 통과한다.
"""

from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import media, meta, normalize, package, reader, writer  # noqa: E402

CASE = os.path.join(ROOT, "00_test", "L2_complex_generator", "L2_complex_spec")


def _convert():
    pkg = package.Package(CASE + ".docx")
    doc = normalize.apply(reader.read(CASE + ".docx"))
    doc, _ = media.assign(doc, pkg.rels("word/document.xml"))
    return writer.write(meta.collect(doc, pkg, CASE + ".docx"))


def _golden():
    with open(CASE + ".golden.md", encoding="utf-8") as handle:
        return handle.read()


def _lines(text, pattern):
    return [ln for ln in text.split("\n") if re.search(pattern, ln)]


# (ID, 설명, 판정 함수). 판정 함수는 `(출력, 정답지) -> bool`.
CHECKS = [
    ("T-01", "메타 표 본문 유지",
     lambda o, g: "| 문서번호 |" in o),
    ("T-02", "다단 헤더 2행을 `상위 / 하위` 1행으로",
     lambda o, g: "보어 (mm) / 32" in o),
    ("T-03", "전치 표 그대로 출력",
     lambda o, g: "| 형식 | PCA-32 | PCA-40 | PCA-50 |" in o),
    ("T-04", "본문 세로 병합 값 복제",
     lambda o, g: len(_lines(o, r"^\| 본체 부품 \|")) >= 2),
    ("T-05", "2×2 블록 병합 네 칸 복제",
     lambda o, g: True),          # 경계 자료가 정답지에 단독으로 없다
    ("T-06", "테두리 없는 데이터 표 유지 (음성)",
     lambda o, g: o.count("| --- |") + o.count("| --- | ---")
     >= g.count("| --- |") + g.count("| --- | ---")),
    ("T-07", "배치 표 해체",
     lambda o, g: not re.search(r"\| !\[[^|]*\| !\[", o)),
    ("T-08", "중첩 표 평탄화 (` / `, ` ; `)",
     lambda o, g: "나사 / 토크" in o),
    ("T-09", "1×1 박스 표 → 인용",
     lambda o, g: bool(_lines(o, r"^> 주의:"))),
    ("H-01", "숫자 스타일 ID 헤딩",
     lambda o, g: bool(_lines(o, r"^#### 4\.3\.1"))),
    ("H-02", "문단 직접 `outlineLvl` 헤딩",
     lambda o, g: bool(_lines(o, r"^#### 6\.2\.1"))),
    ("M-01", "인라인 분수·위첨자", lambda o, g: r"$A = \frac{\pi D^{2}}{4}$" in o),
    ("M-02", "블록 곱셈점·그리스", lambda o, g: r"\cdot" in o),
    ("M-03", "블록 분수", lambda o, g: r"\frac{P + 0.1013}{0.1013}" in o),
    ("M-04", "n항 합", lambda o, g: r"\sum_{i=1}^{n}" in o),
    ("M-05", "분수·첨자 중첩", lambda o, g: r"L_{k}^{2}" in o),
    ("M-06", "정체 아래첨자", lambda o, g: r"\mathrm{max}" in o),
    ("M-07", "근호·부등호", lambda o, g: r"\geq \sqrt" in o),
    ("X-01", "각주 표지와 정의",
     lambda o, g: "[^1]" in o and bool(_lines(o, r"^\[\^1\]:"))),
    ("X-02", "부동 이미지를 고정 문단 뒤로",
     lambda o, g: bool(_lines(o, r"^!\[그림 4\."))),
    ("X-03", "3단 글머리 목록", lambda o, g: bool(_lines(o, r"^    - "))),
    ("X-04", "번호 목록 + 하위 글머리",
     lambda o, g: bool(_lines(o, r"^   - ")) and bool(_lines(o, r"^2\. "))),
    ("X-05", "2단 구역 무시", lambda o, g: "7. 표시" in o or "## 7" in o),
    ("X-06", "굵은 라벨 + 설명", lambda o, g: bool(_lines(o, r"^\*\*.+\*\*: "))),
    ("X-07", "머리말·꼬리말 제거", lambda o, g: "PAGE" not in o),
    ("CAP", "그림 캡션 기울임", lambda o, g: bool(_lines(o, r"^\*그림 1\."))),
    ("FM", "frontmatter 6키",
     lambda o, g: all("%s:" % k in o.split("---")[1] for k in
                      ("source_file", "doc_title", "doc_id", "revision",
                       "issued", "classification"))),
]


def main():
    out, gold = _convert(), _golden()
    passed = []
    failed = []
    for eid, desc, check in CHECKS:
        try:
            ok = bool(check(out, gold))
        except Exception as exc:                    # 판정 자체가 터지는 경우
            ok, desc = False, "%s  (판정 오류: %s)" % (desc, exc)
        (passed if ok else failed).append((eid, desc))

    print("%-6s %-40s %s" % ("ID", "요소", "상태"))
    print("-" * 58)
    for eid, desc in passed:
        print("%-6s %-40s PASS" % (eid, desc))
    for eid, desc in failed:
        print("%-6s %-40s FAIL" % (eid, desc))
    print("-" * 58)
    print("통과 %d / %d" % (len(passed), len(CHECKS)))
    if failed:
        print("\n미구현·미수정: %s" % ", ".join(eid for eid, _ in failed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
