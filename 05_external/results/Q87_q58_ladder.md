# Q-87 ③ — `q58_numshape.py` 의 분모가 줄어든 자리 (L6)

같은 **도구 한 판본**(아래 sha256)으로 `03_src` 세 벌을 겨눴다.
제품만 다르고 도구·경로 목록은 같다.

    도구  05_external/tools/q58_numshape.py
    경로  05_external/results/Q22_paths.txt (325줄)

## 만드는 방법 (바이트로 다시 낼 수 있다)

    SB=<저장소 밖 모래상자>      # 사본을 두는 자리
    for pair in "pre:80e2380^" "post:80e2380" "base:833d773"; do
      name=${pair%%:*}; cmt=${pair##*:}
      mkdir -p "$SB/$name/05_external/tools"
      git archive "$cmt" 03_src | tar -x -C "$SB/$name"
      cp 05_external/tools/q58_numshape.py "$SB/$name/05_external/tools/"
      python3 -I "$SB/$name/05_external/tools/q58_numshape.py" \
          --paths 05_external/results/Q22_paths.txt --examples 0
    done

`q58_numshape.py` 는 `--src` 를 받지 않고 **자기 파일 자리에서**
`ROOT/03_src` 를 유도한다. 그래서 도구를 사본 안에 두어 겨눴다 —
`PYTHONPATH` 로는 작업 트리가 앞에 와서 거짓 값을 본다 (Q-46 의 함정).

## 수

| 벌 | 커밋 | `03_src` 묶음 해시 | 분모 | 0번 | 1번 | 2번 이상 |
|---|---|---|---:|---:|---:|---:|
| `pre` | `4e0a13c` | `d0d3168e14c3ec8980806c722c322124a01e8ad1` | 1811문단 · 86문서 | 277 · 7문서 | 1526 · 84문서 | 8 · 1문서 |
| `post` | `80e2380` | `9024d5ca29b8e145f64a2c3a7897046ac84b560b` | 1534문단 · 84문서 | 0 · 0문서 | 1526 · 84문서 | 8 · 1문서 |
| `base` | `833d773` | `dc7ad9134c6bed7156a533752c64a84e75ec3ffa` | 1534문단 · 84문서 | 0 · 0문서 | 1526 · 84문서 | 8 · 1문서 |

`pre` 는 `80e2380` 의 **부모**다 (4e0a13cccf675670d98315b9d9f3b17785a3b0d1).

## 읽는 법

분모가 `1811 → 1534` 로 **277** 줄었고 그 277 이 `pre` 의 **0번** 칸
(277문단 · 7문서)과 같은 수다. **1번(1526) 과 2번 이상(8) 은 세 벌이
모두 같다** — 고쳐진 것이 없고 그 자리가 셈에서 빠졌을 뿐이다.

커밋 `80e2380` (2026-12-06 · Q-69 2단계 · D-102) 의 한 줄
`if not site.para.text.strip(): continue` 가 **카운터와 라벨을 함께**
끊는다. `5fc5a62` (D-106) 가 표 칸 안을 `blank_cell` 로 갈라 카운터만
되살렸고 라벨은 그대로 끊어 둔다.

## 도구 해시

| `q58_numshape.py` | 660 | `06b8b0623b9504905613d501b6b3ec696169de1214f9d74aba1fad614e4a23b1` |
