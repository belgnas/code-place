from pathlib import Path
from functools import lru_cache
from itertools import product, combinations_with_replacement
import random
import re
import subprocess
import time

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
OUT = BASE / '提交检查'
OUT.mkdir(exist_ok=True)
LOG = []

def log(text):
    print(text, flush=True)
    LOG.append(text)
    (OUT / 'verification.log').write_text('\n'.join(LOG) + '\n', encoding='utf-8')

def compile_cpp(source, name):
    exe = OUT / (name + '.exe')
    with (OUT / (name + '_build.log')).open('w', encoding='utf-8') as f:
        result = subprocess.run(['g++', '-std=c++17', '-O2', '-Wall', '-Wextra', '-pedantic', str(source), '-o', str(exe)], stdout=f, stderr=f, timeout=120)
    assert result.returncode == 0, (name, 'compile failed')
    return exe

def execute(name, exe, text):
    ip = OUT / (name + '.in')
    op = OUT / (name + '.out')
    ip.write_text(text, encoding='utf-8')
    with ip.open('r', encoding='utf-8') as fi, op.open('w', encoding='utf-8') as fo:
        result = subprocess.run([str(exe)], stdin=fi, stdout=fo, stderr=fo, timeout=30)
    assert result.returncode == 0, (name, 'runtime error')
    return op.read_text(encoding='utf-8').split()

def case_n(name, case):
    return len(case) if name in 'ILK' else case[0]

def encode(name, cases):
    if name in 'IL':
        body = ''.join(f'{len(s)}\n{s}\n' for s in cases)
    elif name == 'J':
        body = ''.join(f'{n} {m} {k}\n' for n, m, k in cases)
    else:
        body = ''.join(f'{len(a)}\n' + ' '.join(map(str, a)) + '\n' for a in cases)
    return str(len(cases)) + '\n' + body

def check(name, cases, expected, reference=None):
    cap_t, cap_n = (30, 100) if name == 'L' else (10000, 200000)
    batches = []
    batch = []
    total = 0
    for case in cases:
        size = case_n(name, case)
        assert 1 <= size <= cap_n
        if batch and (len(batch) == cap_t or total + size > cap_n):
            batches.append(batch)
            batch, total = [], 0
        batch.append(case)
        total += size
    if batch:
        batches.append(batch)
    answers = []
    refs = []
    for batch in batches:
        text = encode(name, batch)
        answers.extend(execute(name, EXES[name], text))
        if reference:
            refs.extend(execute(name + '_reference', reference, text))
    if expected is not None:
        assert answers == list(map(str, expected)), (name, 'wrong answer')
    if reference:
        assert answers == refs, (name, 'reference mismatch')
    return len(batches)

def legal_strings(pairs):
    def dfs(s, left, right):
        if left == pairs and right == pairs:
            yield s
            return
        if left < pairs:
            yield from dfs(s + '(', left + 1, right)
        if right < left:
            yield from dfs(s + ')', left, right + 1)
    yield from dfs('', 0, 0)

def legal_subseq(s):
    def dfs(i, balance, text):
        if i == len(s):
            if balance == 0 and text:
                yield text
            return
        yield from dfs(i + 1, balance, text)
        if s[i] == '(':
            yield from dfs(i + 1, balance + 1, text + '(')
        elif balance > 0:
            yield from dfs(i + 1, balance - 1, text + ')')
    yield from dfs(0, 0, '')

@lru_cache(None)
def brute_score(s):
    key = s.translate(str.maketrans('()', '10'))
    return max((len(r) for r in legal_subseq(s)
                if r.translate(str.maketrans('()', '10')) > key), default=0)

@lru_cache(None)
def win(state):
    if not state:
        return False
    for i, pile in enumerate(state):
        can_win = False
        for remain in range(pile):
            nxt = state[:i] + state[i+1:] + ((remain,) if remain else ())
            if not win(tuple(sorted(nxt))):
                can_win = True
                break
        if not can_win:
            return False
    return True

started = time.perf_counter()
EXES = {name: compile_cpp(ROOT / (name + '.cpp'), 'root_' + name) for name in 'IJKL'}
log('PASS all four root sources compile with C++17 -O2 -Wall -Wextra -pedantic')
for name in 'IJKL':
    md = (ROOT / (name + '.md')).read_text(encoding='utf-8')
    blocks = re.findall(r'```text\n(.*?)\n```', md, re.S)
    assert len(blocks) == 2
    actual = execute(name, EXES[name], blocks[0] + '\n')
    assert actual == blocks[1].split(), (name, 'sample mismatch')
    log('PASS ' + name + ': original sample')

rng = random.Random(20260725)
i_cases = [s for p in range(1, 8) for s in legal_strings(p)]
i_expected = [brute_score(s) or -1 for s in i_cases]
check('I', i_cases, i_expected)
log(f'PASS I: all {len(i_cases)} legal strings n=2..14 against independent subsequence brute')
i_random = []
for _ in range(2000):
    p = rng.randint(1, 80)
    s, left, right = '', 0, 0
    while right < p:
        if left < p and (left == right or rng.randrange(2)):
            s += '('; left += 1
        else:
            s += ')'; right += 1
    i_random.append(s)
i_random += ['(' * 100000 + ')' * 100000, '()' * 100000,
             '(' * 99999 + ')' * 99999 + '()', '(' * 99998 + ')' * 99998 + '()()']
i_expected = [len(s)-2 if len(s)//2-len(s)+len(s.lstrip('(')) >= 2 else -1 for s in i_random]
check('I', i_random, i_expected)
check('I', ['()'] * 10000, [-1] * 10000)
log('PASS I: 2000 random strings, four n=200000 boundaries, maximum T')

j_cases, j_expected = [], []
for n in range(1, 21):
    for k in range(1, n + 1):
        for m in range(1, 31):
            best = max(a+b+1 for a in range(k) for b in range(n-k+1)
                       if (0 if a+b == 0 else a+b+max(a,b)-1) <= m)
            j_cases.append((n,m,k)); j_expected.append(best)
check('J', j_cases, j_expected)
log('PASS J: 6300 exhaustive allocation checks, n<=20, m<=30')
j_cases = [(rng.randint(1,100000), rng.randint(1,1000000000), 0) for _ in range(2000)]
j_cases = [(n,m,rng.randint(1,n)) for n,m,_ in j_cases]
j_cases += [(1,1,1), (100000,1000000000,1), (100000,1000000000,100000),
            (100000,1,50000), (100000,2,50000), (100000,74999,50000)]
j_expected = []
for n,m,k in j_cases:
    a, B = min(k-1,n-k), m+1
    q = min(n-1, (B+a)//2 if B>=3*a else 2*B//3)
    j_expected.append(q+1)
check('J', j_cases, j_expected)
check('J', [(20,1000000000,10)] * 10000, [20] * 10000)
log('PASS J: 2000 random full-range inputs plus boundaries and maximum T/sum n')

k_cases = [s for n in range(1,7) for s in combinations_with_replacement(range(1,6),n)]
check('K', k_cases, ['Alice' if win(s) else 'Bob' for s in k_cases])
log(f'PASS K: {len(k_cases)} multisets n<=6, ai<=5 against independent minimax')
k_cases = [tuple([1]*200000), tuple([1]*199999), tuple([1]*199999+[1000000000]), tuple([1000000000]*200000)]
check('K', k_cases, ['Bob','Alice','Bob','Alice'])
check('K', [(1,)] * 10000, ['Alice'] * 10000)
log('PASS K: maximum n, maximum ai, mixed/all-one piles and maximum T')

l_cases = [''.join(bits) for n in range(1,11) for bits in product('()',repeat=n)]
l_cases += [''.join(rng.choice('()') for _ in range(rng.randint(1,14))) for _ in range(1000)]
l_expected = [sum(brute_score(u) for u in legal_subseq(s)) % 998244353 for s in l_cases]
check('L', l_cases, l_expected)
log('PASS L: 2046 exhaustive original strings n=1..10 and 1000 random n<=14 against nested-subsequence brute')
l_ref = compile_cpp(BASE / 'L' / 'solution.cpp', 'L_reference')
l_stress = ['(' * 100, ')' * 100, '(' * 50 + ')' * 50, '()' * 50, ')(' * 50]
l_stress += [''.join(rng.choice('()') for _ in range(100)) for _ in range(100)]
check('L', l_stress, None, l_ref)
check('L', ['('] * 30, [0] * 30)
log('PASS L: 105 n=100 cases against separately implemented O(n^2) DP, plus maximum T')
log(f'ALL CHECKS PASSED in {time.perf_counter()-started:.3f} seconds; all generated test batches obey original limits; no online submission')
