from pathlib import Path
import random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
# 显式保存 UTF-8 日志，避免 Windows PowerShell 的重定向编码差异。
sys.stdout = open(ROOT / 'verification.log', 'w', encoding='utf-8')

def run(command, stdin_name=None, stdout_name=None):
    stdin = open(ROOT / stdin_name, 'rb') if stdin_name else None
    stdout = open(ROOT / stdout_name, 'wb') if stdout_name else None
    try:
        start = time.perf_counter()
        subprocess.run(command, cwd=ROOT, stdin=stdin, stdout=stdout, check=True)
        return time.perf_counter() - start
    finally:
        if stdin:
            stdin.close()
        if stdout:
            stdout.close()

def check(cases, answers, label):
    assert 1 <= len(cases) <= 10000
    assert sum(map(len, cases)) <= 200000
    (ROOT / 'stress.in').write_text(str(len(cases)) + '\n' + ''.join(f'{len(s)}\n{s}\n' for s in cases), encoding='utf-8')
    elapsed = run([str(ROOT / 'solution.exe')], 'stress.in', 'stress.out')
    actual = list(map(int, (ROOT / 'stress.out').read_text().split()))
    if actual != answers:
        raise AssertionError(f'{label}: output mismatch')
    print(f'PASS {label}: T={len(cases)}, sum_n={sum(map(len, cases))}, elapsed={elapsed:.6f}s', flush=True)

run(['g++', '-std=c++17', '-O2', '-Wall', '-Wextra', '-pedantic', 'solution.cpp', '-o', 'solution.exe'])
run(['g++', '-std=c++17', '-O2', '-Wall', '-Wextra', '-pedantic', 'verify.cpp', '-o', 'verify.exe'])
print('C++17 compilation passed for solution and independent verifier.', flush=True)
elapsed = run([str(ROOT / 'verify.exe')], stdout_name='brute.log')
print((ROOT / 'brute.log').read_text(), end='', flush=True)
print(f'Brute validation elapsed={elapsed:.6f}s', flush=True)
run([str(ROOT / 'solution.exe')], 'small_cases.in', 'small_actual.out')
assert (ROOT / 'small_actual.out').read_text().split() == (ROOT / 'small_expected.out').read_text().split()
print('PASS actual solution.exe matches every brute-generated expected output.', flush=True)

check(['()', '(())', '()()', '()()()', '(()())', '(())()', '(()())()', '()((()))'], [-1, -1, -1, 4, -1, -1, 6, 6], 'handcrafted regressions')
check(['()'] * 10000, [-1] * 10000, 'maximum T')
check(['(' * 100000 + ')' * 100000], [-1], 'maximum n fully nested')
check(['()' * 100000], [199998], 'maximum n alternating')
check(['(' * 99999 + ')' * 99999 + '()'], [-1], 'maximum n one later opening')
check(['(' * 99998 + ')' * 99998 + '()()'], [199998], 'maximum n two later openings')
check(['()' + '(' * 99999 + ')' * 99999], [199998], 'maximum n long later opening run')
print('ALL CHECKS PASSED. No online judge submission was made.', flush=True)
