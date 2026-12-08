"""离线附加验证；从 workspace 使用 python -B 调用，不产生缓存。"""
import random
import sys
import time
from functools import lru_cache
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from data_tools import primary as p

lines = []
def report(message):
    print(message, flush=True)
    lines.append(message)

start = time.perf_counter()
p.self_check()
report(f"self_check PASSED ({time.perf_counter()-start:.3f}s): 4 original samples; I all 22 RBS through n=8; L all 510 strings n=1..8; K all 209 sorted states n<=6,a<=4; J all 90 (n,k,m) n<=5,m<=6 using exact legal moves; invalid input tests; deterministic count 0/1/3/20 full+small.")

@lru_cache(None)
def score(s):
    best = 0
    original = s.translate(str.maketrans('()', '10'))
    for mask in range(1, 1 << len(s)):
        t = ''.join(c for i, c in enumerate(s) if mask >> i & 1)
        if p._legal(t) and t.translate(str.maketrans('()', '10')) > original:
            best = max(best, len(t))
    return best

def brute_l(s):
    total = 0
    for mask in range(1, 1 << len(s)):
        t = ''.join(c for i, c in enumerate(s) if mask >> i & 1)
        if p._legal(t):
            total += score(t)
    return total % p.MOD

start = time.perf_counter()
i_count = l_count = 0
for n in (9, 10):
    for chars in product('()', repeat=n):
        s = ''.join(chars)
        assert p._answer_l(s) == brute_l(s), s
        l_count += 1
        if p._legal(s):
            assert p._answer_i(s) == (score(s) or -1), s
            i_count += 1
rng = random.Random(20260725)
for _ in range(100):
    s = ''.join(rng.choice('()') for _ in range(rng.randint(1, 12)))
    assert p._answer_l(s) == brute_l(s), s
report(f"additional independent subsequence brute PASSED ({time.perf_counter()-start:.3f}s): {l_count} strings n=9/10, {i_count} RBS n=10, 100 random L n<=12; no score formula in brute.")

# 三维完整长度计数仅作独立实现压力参考，绝不用于正式答案模块。
def reference_l(s):
    dp = {(0, 0, 0): 1}
    for char in s:
        nxt = dp.copy()
        for (balance, phase, length), count in dp.items():
            nb = balance + (1 if char == '(' else -1)
            if nb < 0:
                continue
            np = (0 if phase == 0 else min(3, phase + 1)) if char == '(' else max(1, phase)
            key = (nb, np, length + 1)
            nxt[key] = (nxt.get(key, 0) + count) % p.MOD
        dp = nxt
    return sum(count * (length - 2) for (balance, phase, length), count in dp.items() if balance == 0 and phase == 3) % p.MOD

start = time.perf_counter()
large = ['('*100, ')'*100, '('*50+')'*50, '()'*50, ')('*50, '()'*49+'(', '('*48+')'*48+'()()']
large += [''.join(rng.choice('()') for _ in range(100)) for _ in range(12)]
for s in large:
    assert p._answer_l(s) == reference_l(s), s
report(f"L full-length reference DP PASSED ({time.perf_counter()-start:.3f}s): {len(large)} length99/100 structured/random cases; checks modulo and length-sum implementation (not independent theorem brute).")

for problem in p.PROBLEMS:
    for full in (False, True):
        start = time.perf_counter()
        cases = p.generate(problem, 20, random.Random(20260725), full)
        elapsed = time.perf_counter()-start
        max_t = max(int(case.input_text.split()[0]) for case in cases)
        max_sum = max(sum(len(t) if problem != 'J' else t[0] for t in p._parse(problem, case.input_text)) for case in cases)
        assert len(cases) == 20
        if full:
            assert max_t == (30 if problem == 'L' else 10000), (problem, max_t)
            assert max_sum == (100 if problem == 'L' else 200000), (problem, max_sum)
        report(f"generate {problem} full={full}: 20 cases, {elapsed:.3f}s, input bytes={sum(len(c.input_text.encode()) for c in cases)}, maxT={max_t}, maxSumN={max_sum}.")

# 证明 count=0 不触发固定生成器，count=1 不访问后续满尺寸案。
original = p._fixed
try:
    def guarded(problem, full):
        yield ['()'] if problem in ('I','L') else [(1,1,1)] if problem == 'J' else [[1]], 'guard', ('guard',)
        raise AssertionError('constructed an unrequested fixed case')
    p._fixed = guarded
    for problem in p.PROBLEMS:
        assert p.generate(problem, 0, random.Random(1)) == []
        assert len(p.generate(problem, 1, random.Random(1))) == 1
finally:
    p._fixed = original
report('lazy count truncation guard PASSED; zero/one case never requests later factories.')
report('ALL CHECKS PASSED. No unresolved algorithm/interface issues; no online judge submission.')
Path(__file__).with_name('verification.log').write_text('\n'.join(lines)+'\n', encoding='utf-8')
