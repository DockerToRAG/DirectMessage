# -*- coding: utf-8 -*-
"""IR₀ 를 JSON 으로. **결정적이고 무손실이다.**

사람이 읽는 덤프는 `04_check/dump_ir0.py` 가 한다. 이쪽은 **스냅샷 비교용**
이므로 사람의 편의를 위해 값을 줄이거나 바꾸지 않는다.

## 결정성

- 사전 키를 정렬한다 (`sort_keys=True`). `props` 는 `Dict` 라 삽입 순서가
  남는데, 정렬하지 않으면 파서 구현을 바꿀 때 내용이 같은데도 스냅샷이 깨진다.
- 튜플은 **문서 순서**이므로 정렬하지 않는다.
- 기본값을 빼지 않는다 — 빼면 스키마가 바뀔 때 조용히 사라진 필드를 못 본다.
- 인코딩 UTF-8, 줄바꿈 `\\n`, `ensure_ascii=False`.

## 타입 표시

노드마다 `_` 에 타입 이름을 둔다. 없으면 `Drawing` 과 `Chart` 처럼 필드가 겹치는
노드를 구별할 수 없고, 스냅샷 차이를 읽을 수 없다.
"""

from __future__ import annotations

import dataclasses
import json
from typing import Any

from . import ir0


def _plain(value: Any) -> Any:
    """데이터클래스·튜플·사전을 JSON 이 받는 모양으로. 값을 바꾸지 않는다."""
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        out = {"_": type(value).__name__}
        for field in dataclasses.fields(value):
            out[field.name] = _plain(getattr(value, field.name))
        return out
    if isinstance(value, tuple):
        return [_plain(item) for item in value]
    if isinstance(value, dict):
        return {key: _plain(value[key]) for key in sorted(value)}
    return value


def to_json(doc: ir0.Document, indent: int = 1) -> str:
    """IR₀ 한 문서를 JSON 문자열로. 끝에 줄바꿈 하나를 둔다."""
    return json.dumps(_plain(doc), ensure_ascii=False, sort_keys=True,
                      indent=indent) + "\n"
