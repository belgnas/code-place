"""独立直接博弈暴力 + 实际 C++ 批量对拍；仅在本脚本所在目录读写。"""
from functools import lru_cache
from itertools import combinations_with_replacement, product
from pathlib import Path
import random
import subprocess
import time

ROOT = Path(__file__).resolve().parent
log = []
start = time.perf_counter()

def report(text):
    print(text, flush=True)
    log.append(text)

@lru_cache(maxsize=None)
def brute(state):
    # state 为正数升序元组；空状态当前玩家已经输了。
    if not state:
        return False
    # 对手可以选择任意堆；当前玩家必须对每一种选择都有获胜回应。
    for i, value in enumerate(state):
        if i and value == state[i - 1]:
            continue
        winning_response = False
        for remainder in range(value):
            child = list(state)
            if remainder == 0:
                child.pop(i)
            else:
                child[i] = remainder
            child.sort()
            if not brute(tuple(child)):
                winning_response = True
                break
        if not winning_response:
            return False
    return True

cases = []
expected = []
batch_n = 0
batch_index = 0
total = 0

def flush():
    global batch_n, batch_index, total
    if not cases:
        return
    stem = f"batch_{batch_index:02d}"
    inp = ROOT / (stem + '.in')
    out = ROOT / (stem + '.out')
    err = ROOT / (stem + '.err')
    ans = ROOT / (stem + '.expected')
    with inp.open('w', encoding='utf-8') as f:
        f.write(str(len(cases)) + '\n')
        for state in cases:
            f.write(str(len(state)) + '\n')
            f.write(' '.join(map(str, state)) + '\n')
    ans.write_text('\n'.join(expected) + '\n', encoding='utf-8')
    with inp.open('rb') as fi, out.open('wb') as fo, err.open('wb') as fe:
        result = subprocess.run([str(ROOT / 'solution.exe')], stdin=fi,
                                stdout=fo, stderr=fe, cwd=ROOT, timeout=30)
    if result.returncode:
        raise RuntimeError(f'{stem}: program exit {result.returncode}')
    actual = out.read_text(encoding='utf-8').split()
    if actual != expected:
        for idx in range(max(len(actual), len(expected))):
            got = actual[idx] if idx < len(actual) else '<missing>'
            want = expected[idx] if idx < len(expected) else '<extra>'
            if got != want:
                raise AssertionError(f'{stem} case {idx}: {cases[idx]}, got={got}, want={want}')
    report(f'PASS {stem}: T={len(cases)}, sum_n={batch_n}')
    total += len(cases)
    batch_index += 1
    cases.clear()
    expected.clear()
    batch_n = 0

def add(state, winner):
    global batch_n
    if len(cases) >= 10000 or batch_n + len(state) > 200000:
        flush()
    cases.append(tuple(state))
    expected.append('Alice' if winner else 'Bob')
    batch_n += len(state)

try:
    count = 0
    for n in range(1, 11):
        for state in combinations_with_replacement(range(1, 9), n):
            add(state, brute(state))
            count += 1
    report(f'Exhaustive canonical: n=1..10, ai=1..8, cases={count}')

    count = 0
    for n in range(1, 8):
        for state in product(range(1, 5), repeat=n):
            add(state, brute(tuple(sorted(state))))
            count += 1
    report(f'Exhaustive ordered: n=1..7, ai=1..4, cases={count}')

    rng = random.Random(20260724)
    for _ in range(5000):
        n = rng.randrange(1, 9)
        state = tuple(rng.randrange(1, 10) for _ in range(n))
        add(state, brute(tuple(sorted(state))))
    report('Random brute comparison: 5000 cases, n=1..8, ai=1..9, seed=20260724')
    flush()
    report(f'Independent brute cache: {brute.cache_info()}')
    brute.cache_clear()

    # 以下大数据只检查已证明的边界结论，不冒称可运行独立指数暴力。
    stresses = [
        ((1,), True),
        ((1000000000,), True),
        ((1, 1000000000), False),
        ((1, 1, 1000000000), True),
        ((1000000000,) * 200000, True),
        ((1,) * 200000, False),
        ((1,) * 199999, True),
        ((1,) * 199999 + (1000000000,), False),
        ((1,) * 199998 + (2, 1000000000), True),
        (tuple(rng.randrange(2, 1000000001) for _ in range(200000)), True),
    ]
    for state, winner in stresses:
        add(state, winner)
    flush()
    report('Boundary/performance checks: 10 cases including n=200000 and ai=1000000000')
    report(f'ALL PASS: {total} cases, {batch_index} legal input batches, elapsed={time.perf_counter()-start:.3f}s')
except Exception as exc:
    report(f'FAIL: {type(exc).__name__}: {exc}')
    raise
finally:
    (ROOT / 'verification.log').write_text('\n'.join(log) + '\n', encoding='utf-8')
    print('Log saved to verification.log', flush=True)
    print('No online judge submission performed.', flush=True)

# 不用 subprocess.PIPE：输入、输出、错误均为本目录文件句柄。
