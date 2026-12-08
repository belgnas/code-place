"""运行: python -B data_tools/验证/backup/benchmark.py PREFIX|GRAPH。"""
import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import random
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from data_tools.backup import generate, validate, solve, _prefix_spec, _graph_spec, _parse_graph


class MemoryCounters(ctypes.Structure):
    _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD),
                ('PeakWorkingSetSize', ctypes.c_size_t), ('WorkingSetSize', ctypes.c_size_t),
                ('QuotaPeakPagedPoolUsage', ctypes.c_size_t), ('QuotaPagedPoolUsage', ctypes.c_size_t),
                ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t), ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
                ('PagefileUsage', ctypes.c_size_t), ('PeakPagefileUsage', ctypes.c_size_t)]


def memory():
    counters = MemoryCounters()
    counters.cb = ctypes.sizeof(counters)
    get_current = ctypes.windll.kernel32.GetCurrentProcess
    get_current.restype = wintypes.HANDLE
    fn = ctypes.windll.psapi.GetProcessMemoryInfo
    fn.argtypes = [wintypes.HANDLE, ctypes.POINTER(MemoryCounters), wintypes.DWORD]
    if not fn(get_current(), ctypes.byref(counters), counters.cb):
        raise ctypes.WinError()
    return round(counters.PeakWorkingSetSize / 1024 ** 2, 2)


problem = sys.argv[1]
start = time.perf_counter()
cases = generate(problem, 20, random.Random(20261001), full=True)
elapsed = time.perf_counter() - start
assert len(cases) == 20
records = []
for index, case in enumerate(cases):
    start = time.perf_counter()
    validate(problem, case.input_text)
    validation = time.perf_counter() - start
    start = time.perf_counter()
    assert solve(problem, case.input_text) == case.output_text
    duration = time.perf_counter() - start
    assert case.input_text.endswith('\n') and case.output_text.endswith('\n')
    if problem == 'PREFIX':
        parts = case.input_text.split()
        size = {'n': int(parts[0]), 'total_length': sum(map(len, parts[1:]))}
        assert len(case.output_text.splitlines()) == size['n']
    else:
        parts = case.input_text.split()
        size = dict(zip(('n', 'm', 'k'), map(int, parts[:3])))
    record = {'index': index + 1, 'label': case.label, **size,
              'solve_seconds': round(duration, 6), 'validate_seconds': round(validation, 6)}
    records.append(record)
    print(record, flush=True)
# 生成 deterministic、small 尺寸，以及 count 前缀一致性。
for count in (0, 1, 2, 3, 10, 20, 25):
    subset = generate(problem, count, random.Random(20261001), full=False)
    assert len(subset) == count
    for case in subset:
        validate(problem, case.input_text)
        assert solve(problem, case.input_text) == case.output_text
    repeated = generate(problem, count, random.Random(20261001), full=False)
    assert repeated == subset
    if count <= 20:
        whole = generate(problem, 20, random.Random(20261001), full=False)
        assert subset == whole[:count]
report = {'problem': problem, 'python': sys.version, 'seed': 20261001,
          'full20_generate_seconds': round(elapsed, 6), 'full20_resolve_seconds': round(sum(r['solve_seconds'] for r in records), 6),
          'process_peak_working_set_MiB': memory(), 'cases': records,
          'checks': ['full20 legality and output recomputation', 'small count 0/1/2/3/10/20/25',
                     'same-seed deterministic', 'small generated list prefix consistency']}
output = Path(__file__).parent / (problem.lower() + '-benchmark.json')
output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
