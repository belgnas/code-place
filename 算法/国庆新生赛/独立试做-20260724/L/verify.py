import itertools
import random
import subprocess
import time
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MOD = 998244353


def valid_subsequences(s):
    # 独立枚举所有选/不选分支。只剪掉已经出现负前缀的分支。
    # 相同字符串对应不同位置集合时仍会重复 yield，保留位置重数。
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


def order_key(s):
    # Python 的字典序也把真前缀排在较小处；1 对应更优的左括号。
    return s.translate(str.maketrans('()', '10'))


@lru_cache(None)
def brute_score(u):
    result = 0
    key = order_key(u)
    for v in valid_subsequences(u):
        if order_key(v) > key:
            result = max(result, len(v))
    return result


def brute_total(s):
    return sum(brute_score(u) for u in valid_subsequences(s)) % MOD


def predicted_score(u):
    p = u.find(')')
    return len(u) - 2 if p >= 0 and u[p + 1:].count('(') >= 2 else 0


def enumerate_legal(n):
    def dfs(text, balance, opens):
        if len(text) == n:
            if balance == 0:
                yield text
            return
        if opens < n // 2:
            yield from dfs(text + '(', balance + 1, opens + 1)
        if balance:
            yield from dfs(text + ')', balance - 1, opens)
    yield from dfs('', 0, 0)


def reference_dp(s):
    # 边界压力测试参考：保留完整长度维度，而非 C++ 的长度和压缩。
    states = {(0, 0, 0): 1}
    for ch in s:
        nxt = states.copy()
        for (balance, phase, length), count in states.items():
            if ch == '(':
                key = (balance + 1, min(3, phase + 1) if phase else 0, length + 1)
            else:
                if not balance:
                    continue
                key = (balance - 1, phase or 1, length + 1)
            nxt[key] = (nxt.get(key, 0) + count) % MOD
        states = nxt
    return sum((length - 2) * count for (balance, phase, length), count in states.items()
               if balance == 0 and phase == 3) % MOD


def run_batches(cases):
    # 每个测试文件严格满足 T<=30、sum(n)<=100。
    batches, current, total = [], [], 0
    for s in cases:
        if current and (len(current) == 30 or total + len(s) > 100):
            batches.append(current)
            current, total = [], 0
        current.append(s)
        total += len(s)
    if current:
        batches.append(current)
    answers = []
    for batch in batches:
        (ROOT / 'verify_input.txt').write_text(str(len(batch)) + '\n' + ''.join(
            f'{len(s)}\n{s}\n' for s in batch), encoding='utf-8')
        with (ROOT / 'verify_input.txt').open('r', encoding='utf-8') as inp, \
             (ROOT / 'verify_output.txt').open('w', encoding='utf-8') as out, \
             (ROOT / 'verify_stderr.txt').open('w', encoding='utf-8') as err:
            subprocess.run([str(ROOT / 'solution.exe')], stdin=inp, stdout=out,
                           stderr=err, cwd=ROOT, check=True)
        answers.extend(int(x) for x in (ROOT / 'verify_output.txt').read_text().split())
    assert len(answers) == len(cases)
    return answers, len(batches)


def main():
    started = time.perf_counter()
    lines = []
    def log(text):
        print(text, flush=True)
        lines.append(text)
        (ROOT / 'verification.log').write_text('\n'.join(lines) + '\n', encoding='utf-8')

    rng = random.Random(20260724)
    log('seed=20260724; C++17 independent verification')
    legal_count = 0
    for n in range(2, 15, 2):
        for u in enumerate_legal(n):
            actual = brute_score(u)
            predicted = predicted_score(u)
            assert actual == predicted, (u, actual, predicted)
            legal_count += 1
    log(f'PASS score lemma: all {legal_count} legal strings of even lengths 2..14')

    exhaustive = [''.join(t) for n in range(1, 11)
                  for t in itertools.product('()', repeat=n)]
    randomized = [''.join(rng.choice('()') for _ in range(rng.randint(1, 14)))
                  for _ in range(2000)]
    cases = exhaustive + randomized
    expected = [brute_total(s) for s in cases]
    actual, batches = run_batches(cases)
    for s, a, b in zip(cases, actual, expected):
        assert a == b, (s, a, b)
    log(f'PASS final output against independent nested-subsequence brute: '
        f'{len(exhaustive)} exhaustive strings n=1..10 + '
        f'{len(randomized)} random strings n=1..14; {batches} compliant batches')

    stress = ['(' * 100, ')' * 100, '(' * 50 + ')' * 50,
              '()' * 50, ')(' * 50, '()(())' * 16 + '(())',
              '(' * 48 + ')' + '((' + ')' * 49]
    stress += [''.join(rng.choice('()') for _ in range(100)) for _ in range(100)]
    expected = [reference_dp(s) for s in stress]
    actual, batches = run_batches(stress)
    for s, a, b in zip(stress, actual, expected):
        assert a == b, (s, a, b)
    log(f'PASS n=100 length-dimension reference DP: {len(stress)} cases; '
        f'{batches} compliant batches (not brute-force verification)')
    log(f'Cached independently brute-scored legal strings: {brute_score.cache_info().currsize}')
    log(f'Elapsed seconds: {time.perf_counter() - started:.3f}')
    log('ALL CHECKS PASSED. No online judge submission; no formal AC claim.')


if __name__ == '__main__':
    main()
