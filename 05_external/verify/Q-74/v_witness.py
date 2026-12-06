"""F-57 의 증인 짜임을 base 와 M3 에서 돌린다. 04_check/numcount.py 의
합성기(para·cell·made·labels)만 빌려 쓰고 기댓값은 내가 적는다."""
import importlib.util, sys
src = sys.argv[1]            # <사본>/04_check/numcount.py
spec = importlib.util.spec_from_file_location("nc", src)
nc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nc)
plan = (nc.para("1", 0, "A"), nc.para("1", 1, "B"),
        nc.cell(nc.para("1", 0, ""), nc.para("1", 1, "C")))
path = nc.made("v_f57", "".join(plan))
print(list(nc.labels(path)))
