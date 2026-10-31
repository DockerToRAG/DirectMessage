"""테스트 묶음.

번호 붙은 디렉터리 배치에서 `03_src` 를 모듈 검색 경로에 넣는다. 번호로 시작하는
이름은 `from 03_src import ...` 같은 import **문장**으로 쓸 수 없으므로(구문 오류),
번호 디렉터리는 `sys.path` 항목으로만 쓰고 그 안의 디렉터리를 패키지 이름으로 쓴다.

`unittest discover -s 04_tests -t .` 이 테스트 모듈을 `04_tests.test_*` 로 불러오므로
이 파일이 먼저 실행된다. 덕분에 `PYTHONPATH` 를 손으로 주지 않아도 테스트가 돈다.

`harness` 는 저장소 뿌리에 있고 `-m` 실행이 현재 디렉터리를 경로에 넣어 주므로 따로
추가하지 않는다.
"""

import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SRC = os.path.join(_ROOT, "03_src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
