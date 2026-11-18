# 11. 진입점 — `__main__.py`

> **기록 문서 — 다시 쓰기 전 엔진을 적은 것이다.**
>
> 이 문서는 `reader → 패스 1…15 → writer` 구조와 `04_tests/` · `06_mutate/` ·
> `05_run_tests.sh` 를 전제로 쓰였다. **그 구조와 그 파일들은 지금 없다.**
> 현재 구조는 `IR₀ → DLA → IR₁ → Materialize → Emitter` 이고
> 검사는 `04_check/` 16 종이다.
>
> 지우지 않는 이유: 왜 그 구조를 버렸는지가 여기 적혀 있다. 지금 상태를 알고
> 싶으면 `02_docs/spec/` 과 `02_docs/DECISIONS.md` 를 본다.

> **한 줄**: 파이프라인 **배선이 있는 유일한 곳**이다. 60행.

---

## 1. 배선

```python
try:
    package.validate(args.source)
    pkg = package.Package(args.source)
    document = normalize.apply(reader.read(args.source))
    document, plan = media.assign(document, pkg.rels("word/document.xml"))
    document = meta.collect(document, pkg, args.source)
    if args.media:
        media.extract(pkg, plan, args.media)
except (ValueError, OSError) as error:
    print("변환 실패: %s" % error, file=sys.stderr)
    return 1

text = writer.write(document)
```

```
validate → Package → read → normalize.apply → media.assign → meta.collect
                                                    │
                                              media.extract (선택)
                                                    │
                                                 write
```

**배선이 한 곳에만 있는 것이 요점이다.** 모듈끼리 서로를 부르지 않으므로, 단계를
바꿀 때 고칠 곳이 여기뿐이다.

---

## 2. 순서의 근거

| 자리 | 이유 |
|---|---|
| `validate` 가 가장 먼저 | 신뢰할 수 없는 입력을 파싱하기 전에 모양을 본다 |
| `media` 가 패스 **뒤** | 평탄화(패스 3)가 이미지 등장 순서를 바꾸고, 장식 제거(패스 7) 뒤여야 아이콘을 파일로 안 떨군다 |
| `meta` 가 패스 **뒤** | 본문 메타 문단이 문자 정규화(패스 9)를 거친 뒤여야 하고, 제목 판정도 패스 0 이 먼저 돌아야 한다 |
| `extract` 가 `assign` 뒤 | `assign` 이 만든 계획을 쓴다 |

`media` 와 `meta` 는 **패스가 아니다.** 묶음 바이트와 입력 파일명이 필요한데
패스는 IR 만 본다 (→ `09_미디어_메타.md`).

---

## 3. 명령행

```bash
python3 -m word2md <source> [-o OUT] [--media DIR]
```

| 인자 | 뜻 |
|---|---|
| `source` | `.docx` 파일 **또는 풀어놓은 OOXML 디렉터리** |
| `-o`, `--out` | 출력 경로. `-` 는 표준 출력 (기본값) |
| `--media` | 이미지를 떨굴 디렉터리. 비우면 쓰지 않는다 |

### 실행 예

```bash
# 번호 디렉터리는 sys.path 항목으로만 쓴다
PYTHONPATH=03_src python3 -m word2md 00_test/L1_naive_spec.docx \
    -o out.md --media out_media

# 풀어놓은 트리도 같은 결과.
# 단, 디렉터리 **이름이 원본 묶음 이름과 같아야** 한다 —
# source_file 을 디렉터리 이름에서 되돌리기 때문이다 (→ 09 B2).
PYTHONPATH=03_src python3 -m word2md 00_test/_out/_ooxml/L1_naive_spec -o out2.md
cmp out.md out2.md        # 같다 (실측 확인)
```

이름이 다른 디렉터리로 부르면 `source_file` 한 줄만 달라진다.

```
< source_file: L1_naive_spec.docx      # 00_test/L1_naive_spec.docx
> source_file: L1_naive.docx           # 00_test/L1_naive
```

---

## 4. 예외 처리

```python
except (ValueError, OSError) as error:
    print("변환 실패: %s" % error, file=sys.stderr)
    return 1
```

| 종류 | 올리는 곳 |
|---|---|
| `ValueError` | `package.validate`, `Length.from_universal`, 주 파트 부재 |
| `OSError` | 파일 입출력 |

**`ET.ParseError` 는 여기 걸리지 않는다.** `SyntaxError` 의 하위이기 때문이다.
그래서 `meta.py` 가 자체적으로 흡수한다 (→ `09_미디어_메타.md` B4).

이것은 실제로 겪은 사고다. 깨진 `header1.xml` 하나로 전체 변환이 트레이스백과
함께 죽었다.

---

## 5. 출력 쓰기

```python
parent = os.path.dirname(os.path.abspath(args.out))
if parent:
    os.makedirs(parent, exist_ok=True)
with io.open(args.out, "w", encoding="utf-8", newline="\n") as handle:
    handle.write(text)
```

`newline="\n"` 이 중요하다. 없으면 윈도에서 CRLF 가 되어 **같은 입력에 다른
바이트**가 나온다.

---

## 6. 범위 — 최소형이다

전체 명령행 요구사항은 8단계 소관이다. 지금은 **하네스에 붙여 점수를 측정할 수
있을 만큼만** 둔다.

없는 것:

- 패스 개별 on/off 플래그 (`normalize.apply(doc, passes=...)` 는 있지만 노출 안 됨)
- 로그 수준, 진행 표시
- 여러 파일 일괄 처리
- 출력 형식 선택

---

## 7. 관련 명령

```bash
# 단위 테스트 (04_tests/__init__.py 가 03_src 를 경로에 넣어 준다)
python3 -m unittest discover -s 04_tests -t .

# 단위 테스트 + 하네스 자가검증 + 채점
./05_run_tests.sh
./05_run_tests.sh -e word2md          # 우리 변환기만
python3 -m harness -c L1_spec02       # 특정 케이스만

# 결정성 확인
PYTHONPATH=03_src python3 -m word2md 00_test/L1_naive_spec.docx -o /tmp/a.md
PYTHONPATH=03_src python3 -m word2md 00_test/L1_naive_spec.docx -o /tmp/b.md
cmp /tmp/a.md /tmp/b.md

# 변이 검사 (PYTHONDONTWRITEBYTECODE=1 필수)
PYTHONDONTWRITEBYTECODE=1 python3 06_mutate/run.py
```

**채점 시 주의**: 두 케이스가 `00_test/_out/word2md/media` 를 공유하므로 연속
실행이나 `--reuse` 에서 이미지 점수가 서로를 덮는다. 케이스마다
`rm -rf 00_test/_out/word2md` 후 단독 실행한 값을 기준으로 삼는다.

**변이 검사에 `PYTHONDONTWRITEBYTECODE=1` 이 필수인 이유**: 같은 크기의 수정을
같은 초 안에 하면 파이썬이 **낡은 바이트코드를 재사용**한다. 변이가 적용되지 않은
채로 테스트가 통과해 거짓 "포획"이 된다.
