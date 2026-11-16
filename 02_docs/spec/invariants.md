# 불변식 — **동결**

모든 작업마다 실행한다. 패스별 TDD 는 하지 않는다 — **합격 판정은 이 불변식과
정답지 채점뿐이다.**

승인 없이 수정하지 않는다. 관련: [IR₁ 스키마](ir1_schema.md) ·
[재귀 규약](recursion_contract.md)

---

## I1 — 텍스트 보존 {#i1}

IR₁ 리프의 글자를 이어 붙인 결과가 IR₀ 의 글자와 같다.

`Artifact` 도 표시만 하고 남긴다. 모르는 요소는 `Unsupported(kind, raw_text)`
로 글자를 보존한다. **버려졌으면 여기서 검출된다.**

> 개수 비교로는 부족하다. 실측으로 두 번 당했다 — 인라인 `w:sdt` 안의 문서
> 제목이 `Paragraph.text` 에서 빠졌는데 `w:t` 개수는 맞았고, 차트 27개가 빈
> `Drawing` 이 됐는데 `Drawing` 개수는 맞았다. **이어붙인 글자를 비교해야
> 한다.**

## I2 — 라벨 하나 {#i2}

모든 노드가 라벨을 **정확히 하나** 가진다. 없으면 결함이고, 둘이면 어느 것으로
파싱할지 알 수 없다.

우선순위는 `dla/refined.py` 한곳에서 정한다 —
`Heading > Caption > 표 라벨 > DB 의 블록 라벨`.

## I3 — 선언은 추론이 덮지 않는다 {#i3}

`provenance` 가 `schema` 또는 `style` 인 라벨을 추론 패스가 바꾸지 않는다.

> 선언이 **맞다는 보증은 아니다.** 실측 반례: `sample body[10]` 이
> `style='heading 3'` 인데 실제로는 그림 캡션이다. 이 불변식은 "선언이 옳다" 가
> 아니라 **"추론이 선언을 조용히 덮지 않는다"** 는 뜻이다. 어긋남은 I6 과
> 라벨 출력에서 보이게 둔다.

## I4 — 추적성 {#i4}

모든 IR₀ 블록이 IR₁ 노드 하나 이상의 `src` 에 들어 있다.

DLA 단계에서는 `src = [id]` 로 1:1 이므로 I2 와 겹친다. **Materialize 에서
splice(1:N)와 merge(N:1)가 생기면 독립적인 검사가 된다.**

## I5′ — 선형 확장 불변 {#i5}

멱등성 `P(P(x)) = P(x)` 를 **쓰지 않는다.** 패스가 `IR₀ → labels` 이므로
`P(P(x))` 가 타입이 맞지 않는다.

대신 **의존 부분순서의 모든 선형 확장에서 출력이 같다.**

```
04_check/order.py
  제약을 만족하는 순열 전부를 돌려 출력을 바이트 비교한다
  제약을 어기는 순열은 예외가 나야 한다
  현재: 패스 6개 · 순열 720개 · 만족 15개가 10문서 전부 바이트 동일
```

이 불변식이 **거짓 제약을 막는다** — 필요 없는 제약을 적으면 선형 확장 수가
줄어 검증력이 떨어지는 것이 수치로 보인다.

## I6 — 수준 건너뛰기 {#i6}

트리 구성 뒤 제목 수준이 건너뛰지 않는다. **보정한 경우 `attrs.corrected` 에
원래 수준을 기록한다.**

> 조용히 보정하면 신호가 사라진다. 실측: `sample` 의 `1 → 3` 건너뜀 한 건이
> `Figure 1.` 그림 캡션이 `heading 3` 로 오선언된 자리다. 그 한 건이 유일한
> 오선언 검출기였다.

---

## 실행

```bash
PYTHONPATH=03_src python3 04_check/invariants.py      # I1 · I2 · I3 · I4 · I6
PYTHONPATH=03_src python3 04_check/order.py           # I5′
```

정답지 채점은 따로 둔다 — 불변식은 **정답지 없이** 성립해야 한다.

```bash
PYTHONPATH=03_src python3 04_check/headings.py        # 제목
PYTHONPATH=03_src python3 04_check/tables.py          # 표
PYTHONPATH=03_src python3 04_check/captions.py        # 캡션
PYTHONPATH=03_src python3 04_check/numbering.py       # 목록
PYTHONPATH=03_src python3 04_check/rels.py            # 참조
PYTHONPATH=03_src python3 04_check/roundtrip.py       # IR₀ 전사 손실
```
