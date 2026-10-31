#!/usr/bin/env bash
# word2md 회귀 테스트 진입점.
#
#   ./05_run_tests.sh                          기본 픽스처(00_test/) 전체 엔진
#   ./05_run_tests.sh -e word2md -v            우리 변환기만, 상세 출력
#   ./05_run_tests.sh --reuse                  변환기 재실행 없이 기존 출력만 채점
#   ./05_run_tests.sh -f ./corpus -o /tmp/run  픽스처·출력 디렉터리 지정
#
# 나머지 인자는 그대로 `python3 -m harness` 로 넘어갑니다.
# 단위 테스트만 돌리려면: python3 -m unittest discover -s 04_tests -t .
set -euo pipefail
cd "$(dirname "$0")"

# 번호 붙은 디렉터리는 import 문장으로 쓸 수 없으므로 `sys.path` 항목으로만 쓴다.
# 변환기 패키지는 `03_src/word2md`, 채점기는 뿌리의 `harness` 에 있다.
export PYTHONPATH="$PWD/03_src${PYTHONPATH:+:$PYTHONPATH}"

# 단위 테스트가 가장 싸고 실패 지점이 좁으므로 먼저 돌린다.
# 멱등성 전수 스윕은 기본이 길이 3 까지다. 파이프라인에서는 길이 4 까지 켠다
# (22,608 입력, 약 13초). 04_tests/test_idempotency.py 참조.
WORD2MD_FULL_SWEEP=1 python3 -m unittest discover -s 04_tests -t . -q

# 다음으로 하네스가 스스로 망가졌는지 본다.
#  - self-test     : 정답 md == 정답 md → 만점이어야 함
#  - mutation-test : 정답을 고의로 망가뜨렸을 때 담당 프로브가 잡아야 함
python3 -m harness "$@" --self-test

# 변이 테스트는 **프로브가 등록된 케이스**만 대상으로 한다. 프로브가 없는 케이스에서는
# 기준선 프로브 집합이 비고, harness 가 그것을 "기준선 깨짐"으로 판정한다
# (harness/mutations.py:149-152). 프로브 추가는 harness 수정이므로 승인 사안이다.
#
# `-c` 는 단일 값이라 우리가 뒤에 붙이면 사용자가 준 `-c` 를 덮는다. 변이 테스트는
# 프로브 검증이고 케이스 선택과 무관하므로 그래도 된다.
for _case in $(python3 -c 'from harness import probes; print(" ".join(sorted(probes.REGISTRY)))'); do
  python3 -m harness "$@" -c "$_case" --mutation-test >/dev/null || {
    echo "변이 테스트 실패 ($_case) — 프로브가 제 역할을 못 하고 있습니다." >&2
    python3 -m harness "$@" -c "$_case" --mutation-test >&2 || true
    exit 1
  }
done

exec python3 -m harness "$@"
