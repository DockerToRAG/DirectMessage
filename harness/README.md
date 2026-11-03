# word2md 테스트 하네스

`00_test/` 의 픽스처 규약을 그대로 실행 가능한 회귀 테스트로 만든 것입니다.
변환기가 아직 없어도 동작합니다 — 외부 변환기를 기준선으로 돌려 두고, 우리
변환기가 그 선을 넘는지 보는 용도로 씁니다.

## 픽스처 규약

    00_test/<CASE>.docx          변환 입력
    00_test/<CASE>.golden.md     정답 출력 (계약)
    00_test/<CASE>.features.md   피처 명세 (사람이 읽는 문서)
    00_test/<CASE>/              docx 를 푼 OOXML (참조용, 선택)

`<CASE>.docx` 와 `<CASE>.golden.md` 가 둘 다 있으면 케이스로 자동 인식됩니다.
`00_test/_out/` 은 변환 결과·리포트가 쌓이는 곳이라 버전 관리에서 제외합니다.

## 실행

    ./run_tests.sh                      전체
    ./run_tests.sh -e anydoc -e kordoc  특정 엔진만
    ./run_tests.sh -v                   통과 피처·블록 diff 까지
    ./run_tests.sh --reuse              변환기 재실행 없이 채점만
    python3 -m harness --list           케이스·엔진 목록

디렉터리는 전부 명령행에서 지정할 수 있습니다. 기본값은 저장소 구조를 따릅니다.

    -f, --fixtures DIR   픽스처 디렉터리        기본: 00_test/
    -o, --out      DIR   출력·리포트 디렉터리   기본: <픽스처>/_out
        --json/--md PATH 리포트 경로 개별 지정  기본: <출력>/report.{json,md}

    # 저장소 밖 코퍼스를 임시 위치에 채점
    python3 -m harness -f ~/corpus/layer2 -o /tmp/w2m-run

출력 디렉터리 구조:

    <출력>/_ooxml/<CASE>/     docx 를 푼 OOXML ({ooxml} 로 변환기에 전달)
    <출력>/<엔진>/<CASE>.md   변환 결과
    <출력>/_manual/<엔진>/    API 변환기 결과 수동 투입 슬롯
    <출력>/report.{json,md}   리포트
    python3 -m harness --self-test      하네스 자체 검증
    python3 -m harness --check-fixtures docx <-> 커밋된 OOXML 디렉터리 일치 검사

`--check-fixtures` 는 커밋된 OOXML 디렉터리(`00_test/L1_naive/`)가 원본 docx 와
내용이 같은지 봅니다. 들여쓰기 차이는 무시하고 XML 정규형으로 비교하므로,
pretty-print 된 사본이어도 통과합니다. 여기서 깨지면 **분석과 채점이 서로 다른
문서를 보고 있다는 뜻**이라 무엇보다 먼저 고쳐야 합니다.

`--mutation-test` 가 **하네스 검증의 핵심**입니다. `--self-test` 만으로는
부족합니다 — `compare(golden, golden) == 1.0` 은 항상 1.0 을 반환하는 엉터리
구현도, 항상 PASS 를 뱉는 엉터리 프로브도 통과시킵니다. 변이 테스트는 정답을
**한 군데씩 고의로 망가뜨리고** 담당 프로브가 그걸 잡는지 봅니다.

    python3 -m harness --mutation-test

변이 36종, 프로브 커버리지 35/35. 기대 프로브가 PASS 를 유지하면 그 프로브는
죽은 코드이므로 실패로 보고합니다. 프로브를 추가하면 변이도 같이 추가하십시오
(`harness/mutations.py`).

`--self-test` 는 정답 md 를 후보로 넣어 종합 1.000 / 피처 35건 전원 PASS 가
나오는지 봅니다. 여기서 깨지면 채점 로직이 망가진 것이지 변환기 문제가
아닙니다. 프로브를 고칠 때마다 먼저 돌리십시오.

## 정답지 구조 선언 (`<CASE>.tree.json`)

정답지의 블록 구조를 선언으로 고정한 오라클이다. `--self-test` 이 이것을 기준으로
파서를 검사한다. 선언이 없으면 예전처럼 정답지 자기 비교로 되돌아가고 경고를 낸다.

```
00_test/
  L1_naive_spec.golden.md     정답지
  L1_naive_spec.tree.json     그 구조 선언 (노드 64개)
```

노드는 문서 순서의 평면 목록이고 각 노드가 1-based 행 구간을 가리킨다.

```json
{ "kind": "heading", "level": 2, "lines": [14, 14], "text": "1. 개요" }
{ "kind": "table", "lines": [34, 39], "rows": 5, "cols": 2,
  "header": true, "aligns": ["none", "none"], "cells": [["약어", "정의"], "..."] }
```

생성은 1회용이다. 정답지를 고쳤으면 다시 생성하고 **사람이 검토**해야 한다.

```bash
python3 -m harness --emit-tree      # 생성 (자기 검증을 통과해야 파일을 쓴다)
python3 -m harness --self-test      # 선언 대조 + 구간 검증 + 프로브 35개
```

검사는 두 층이다.

- **구간 검증** — 선언된 내용이 선언된 행에 실제로 있는가 (위치)
- **대조** — 선언과 파싱 결과가 같은가 (내용). 노드 수·종류·헤딩 수준·표 모양·
  정렬·셀·목록 항목·이미지 경로·대체 텍스트·frontmatter

글자가 덧붙은 변경은 구간 검증을 통과하고 대조가 잡는다. 책임을 나눠 둔 것이며,
그래야 구간 검증이 마크다운 문법 제거를 재구현하지 않는다.

## 채점 방식

features.md §3 의 3층 판정을 그대로 구현했습니다. 완전 문자열 일치는
취약해서 쓰지 않습니다.

| 층 | 보는 것 | 가중치 |
|---|---|---:|
| 구조 | 헤딩 트리(레벨·순서·텍스트) 편집거리 | 0.35 |
| 블록 | 표 행렬·정렬·헤더, 이미지 개수·순서, 목록 항목 수 | 0.35 |
| 텍스트 | 블록별 정규화 후 문자 단위 Levenshtein >= 0.98 | 0.25 |
| frontmatter | 키·값 일치 | 0.05 |

**자산(ASSETS) 열은 종합 점수와 별개**입니다. features.md 는 media/*.png 를
"변환기가 추출한 결과와 대조용"으로 규정하므로, 변환기가 떨군 이미지 파일을
원본 임베드 PNG 와 **sha256 으로 대조**합니다. 마크다운이 아무리 정확해도
이미지 파일을 안 내놓거나 재인코딩했다면 여기서 드러납니다. §3 이 3층만
정의하므로 종합 점수 공식은 건드리지 않았습니다.

여기에 **피처 프로브 F01~F35** 가 따로 붙습니다. 점수는 "얼마나 닮았나"를,
프로브는 "무엇이 깨졌나"를 답합니다. 회귀를 잡는 건 대부분 프로브 쪽입니다.

## 엔진 등록

`harness/engines.json` 에 추가합니다.

    "내엔진": {
      "kind": "cli",
      "cmd": ["python3", "-m", "word2md", "{docx}", "-o", "{out}"],
      "note": "설명"
    }

치환 가능한 플레이스홀더: `{docx} {ooxml} {out} {outdir} {mediadir} {stem} {root}`.

`{ooxml}` 은 docx 를 `00_test/_out/_ooxml/<CASE>/` 에 풀어놓은 디렉터리입니다.
이 프로젝트의 변환기는 README 대로 unzip 한 OOXML 트리를 직접 읽으므로
`word2md` 항목은 `{docx}` 가 아니라 `{ooxml}` 을 받습니다. 하네스가 매 실행마다
docx 에서 다시 풀기 때문에 커밋된 `00_test/L1_naive/` 와 달리 **원본과 어긋날 수
없습니다.**

API 기반 변환기처럼 직접 실행하기 어려운 경우 `kind: "dir"` 로 등록하고
결과 md 를 `00_test/_out/_manual/<엔진>/<CASE>.md` 에 떨궈 두면 됩니다.

`requires_network: true` 인 어댑터는 `--allow-network` 를 명시해야 실행됩니다.
문서를 외부 서비스로 업로드하는 동작이라 기본값으로 돌리지 않습니다.

## 케이스 추가 (Layer 2/3)

1. `00_test/L2_xxx.docx` 와 `00_test/L2_xxx.golden.md` 를 넣습니다.
2. `harness/probes.py` 의 `REGISTRY` 에 `"L2_xxx": [...]` 로 프로브를 등록합니다.
   프로브가 없으면 3층 점수만 나오고 피처 판정은 비어 있습니다.
3. `python3 -m harness --self-test` 로 정답 md 가 만점인지 확인합니다.


## 알려진 한계

정직하게 적습니다. 여기 적힌 것들은 **조용히 틀리지 않고 경고를 냅니다**
(`unsupported_constructs()`), 점수가 의심스러우면 경고부터 보십시오.

| 구문 | 현재 동작 | 영향 |
|---|---|---|
| grid 표 (`+---+`) | 문단 취급 + 경고 | pandoc 기본 markdown writer 사용 시 |
| 각주 (`[^1]`) | 문단 취급 + 경고 | Layer 2 에서 필요해짐 |
| 4칸 들여쓰기 코드 | 문단 취급 + 경고 | L1 정답에는 없음 |
| raw HTML 블록 (`<ul>`, `<blockquote>`) | 문단 취급 + 경고 | 엔진에 따라 발생 |
| 중첩 목록 | 한 목록으로 평탄화 | L1 정답에 없음. Layer 2 에서 수정 필요 |
| `[![img](x)](url)` | 블록이 아닌 인라인 이미지로 계수 | 클릭 가능한 이미지 |

지원하는 것: ATX·setext 헤딩, 파이프 표, **HTML `<table>`**, 마크다운·HTML
이미지, 인라인/참조식 링크, loose·tight 목록, 인용, 펜스 코드, frontmatter.

그 밖에:

- 변이 테스트는 **프로브**를 검증합니다. 3층 점수 공식 자체는 변이 시 점수가
  내려가는 것만 확인할 뿐, 특정 값을 단정하지는 않습니다.
- 프로브는 `L1_naive_spec` 전용입니다. Layer 2/3 케이스는 프로브를 새로
  써야 하며, 없으면 3층 점수만 나옵니다.
- 종합 점수의 가중치(구조 .30 / 블록 .30 / 텍스트 .20 / 자산 .15 / fm .05)는
  판단이지 명세에서 유도된 값이 아닙니다. `Result.overall` 에서 바꾸십시오.
