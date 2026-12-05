# Q-69 · 84자리 `TOC` 캐시 오라클 — 단계마다

오라클은 Q-65 가 세운 세 문서 **84자리**다 (`dtf` 40 · `e374310f…` 33 ·
`ga_technical_148546` 11). 판정은 `05_external/tools/q65_judge.py` 가 한다.

제품은 **작업 트리에서 읽지 않았다.** `git archive <커밋> 03_src` 로 꺼낸
사본을 겨누고, 적재한 파일을 `q65_judge.py` 가 표 머리에 찍는다.

| 이름 | 무엇인가 | `03_src` 묶음 해시 |
|---|---|---|
| `base` | Q-69 앞 (`dca5c52`) | `d0d3168e14c3ec8980806c722c322124a01e8ad1` |
| `s2` | 2단계 F-54 뒤 (`80e2380`) | `9024d5ca29b8e145f64a2c3a7897046ac84b560b` |
| `s3` | 3단계 F-51 뒤 (`e2cf3b0`) | `36808acd335ae0b1eed7f33b51e331dece375338` |
| `sh` | `s3` + **모래상자 변이 SH** | — (`Q69_mutants.txt`) |
| `shd` | `s3` + **모래상자 변이 SHD** | — (`Q69_mutants.txt`) |

`sh`·`shd` 는 **저장소의 제품에 없다.** 모래상자 사본에만 넣은 탐침이고
수정안이 아니다 — 사람 결정이 필요한 정책이다.

1단계(`4e0a13c`)는 `03_src` 묶음 해시가 `base` 와 **같다**
(`d0d3168e14c3ec8980806c722c322124a01e8ad1`) — 출력이 바뀔 자리가 없다.

## 점수

| 제품 | `dtf` | `e374310f…` | `ga_technical` | **합** | 내려감 | 올라감 | 못 가름 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `base` | 17/40 | 33/33 | 11/11 | **61/84** | 18 | 2 | 3 |
| `s2` (F-54) | 1/40 | 33/33 | 11/11 | **45/84** | 39 | 0 | 0 |
| `s3` (F-54+F-51) | 1/40 | 33/33 | 11/11 | **45/84** | 39 | 0 | 0 |
| `sh` (탐침) | 40/40 | 33/33 | 11/11 | **84/84** | 0 | 0 | 0 |
| `shd` (탐침) | 36/40 | 33/33 | 11/11 | **80/84** | 4 | 0 | 0 |

**둘째 깨끗한 오라클 `e374310f…` 는 다섯 벌 전부 33/33 이다.**
`ga_technical` 도 전부 11/11 이다.

## 자리마다 — 되살아남과 죽음을 **같은 표에**

| 옮김 | 되살아난 번호 | 죽은 번호 | 맞음→맞음 | 틀림→틀림 |
|---|---:|---:|---:|---:|
| `base` → `s2` | **1** | **17** | 44 | 22 |
| `s2` → `s3` | 0 | 0 | 45 | 39 |
| `base` → `s3` | **1** | **17** | 44 | 22 |
| `sh` → `shd` | 0 | **4** | 80 | 0 |

되살아난 1자리: `dtf _Toc210213993` (`About this report`) — 캐시 `1` ·
`base` 가 `2` 였다.

죽은 17자리: `dtf _Toc210213994` · `_Toc210214000`…`_Toc210214015`.
전부 `같다 → 내려감` 이고 첫 성분이 1 낮아진다.

`shd` 가 죽이는 4자리: `_Toc210213996`…`_Toc210213999` —
`2.2 2.3 2.4 2.5` 를 `2.1 2.2 2.3 2.4` 로 낸다 (둘째 성분이 1 낮다).

## 재현

```bash
cd <저장소>
SP=<모래상자>
mkdir -p $SP/base $SP/s2 $SP/s3
git archive dca5c52 03_src 04_check | tar -x -C $SP/base
git archive 80e2380 03_src 04_check | tar -x -C $SP/s2
git archive e2cf3b0 03_src 04_check | tar -x -C $SP/s3
# 사본에 00_test 를 꺼내지 않는다 (한글 파일명 NFC/NFD). 심링크로 건다
for d in base s2 s3; do for x in 00_test harness 08_output 05_external; do
  ln -s "$PWD/$x" $SP/$d/$x; done; done

for n in dtf:au_gov/dtf_annual_2024-25 \
         e374310f:docx-corpus/files/e374310fdb53db51d541c4dedd0f2a7eef71b20fe03c7a508f4a6c42ad3428ef \
         ga_technical:au_gov/ga_technical_148546; do
  python3 -I 05_external/tools/q65_judge.py \
      --product s3=$SP/s3/03_src \
      --docx 05_external/data/${n#*:}.docx > /tmp/judge_${n%%:*}.md
done
```

합산과 자리마다의 옮김은 보고서
`05_external/reports/Q-69.report.md` 의 주장 1·2 에 명령이 있다.
