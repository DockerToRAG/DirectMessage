#!/bin/sh
# DLA 산출물을 다시 만든다. 검토용이고 채점에는 쓰지 않는다.
cd "$(dirname "$0")/.."
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=03_src python3 -I 08_output/emit.py "$@"
