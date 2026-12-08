from pathlib import Path
import random
import subprocess
import time

# 所有路径相对于本脚本所在的 J 目录；不读取目录外文件，不使用 PIPE。
HERE = Path(__file__).resolve().parent
LOG = HERE / 'run_tests.log'


def run_program(input_path, output_path, error_path):
    start = time.perf_counter()
    with input_path.open('rb') as fi, output_path.open('wb') as fo, error_path.open('wb') as fe:
        result = subprocess.run([str(HERE / 'solution.exe')], stdin=fi, stdout=fo,
                                stderr=fe, cwd=HERE, check=False)
    if result.returncode != 0:
        raise RuntimeError(f'Program exited with {result.returncode}')
    return time.perf_counter() - start


def reference(n, m, k):
    # 与优化公式不同的实现：枚举要占据的数量，并逐个搜索能容纳它的最小半径。
    # 大数据只作公式实现回归；真正独立的操作暴力在 verify.cpp。
    A, B = k - 1, n - k
    answer = 1
    for q in range(1, n):
        lo, hi = 1, max(A, B)
        while lo < hi:
            mid = (lo + hi) // 2
            if min(A, mid) + min(B, mid) >= q:
                hi = mid
            else:
                lo = mid + 1
        if q + lo - 1 <= m:
            answer = q + 1
        else:
            break
    return answer


def compare_cases(cases, name, log):
    assert 1 <= len(cases) <= 10000
    assert sum(c[0] for c in cases) <= 200000
    inp = HERE / f'{name}.in'
    out = HERE / f'{name}.out'
    err = HERE / f'{name}.stderr'
    inp.write_text(str(len(cases)) + '\n' + ''.join(f'{n} {m} {k}\n' for n, m, k in cases), encoding='utf-8')
    expected = [reference(*case) for case in cases]
    (HERE / f'{name}.expected').write_text(''.join(f'{v}\n' for v in expected), encoding='utf-8')
    elapsed = run_program(inp, out, err)
    actual = list(map(int, out.read_text(encoding='utf-8').split()))
    assert actual == expected, f'{name}: mismatch'
    log.write(f'PASS {name}: cases={len(cases)}, sum_n={sum(c[0] for c in cases)}, process_seconds={elapsed:.6f}\n')
    log.flush()


def main():
    with LOG.open('w', encoding='utf-8') as log:
        elapsed = run_program(HERE / 'exhaustive.in', HERE / 'exhaustive.out', HERE / 'exhaustive.stderr')
        actual = (HERE / 'exhaustive.out').read_text(encoding='utf-8').split()
        expected = (HERE / 'exhaustive.expected').read_text(encoding='utf-8').split()
        assert actual == expected and len(actual) == 675
        log.write(f'PASS actual compiled executable vs independent BFS: 675 cases, process_seconds={elapsed:.6f}\n')
        rng = random.Random(20260724)
        stress = []
        for i in range(10000):
            n = 20
            k = rng.randint(1, n)
            m = rng.randint(1, 40) if i % 3 else rng.randint(1, 10**9)
            stress.append((n, m, k))
        compare_cases(stress, 'stress', log)
        boundary_small = []
        for n in range(1, 101):
            for k in sorted({1, n, (n + 1) // 2}):
                a = min(k - 1, n - k)
                full = n - 1 + max(k - 1, n - k) - 1 if n > 1 else 0
                for m in sorted({1, max(1, 3*a-2), max(1, 3*a-1), max(1, 3*a), max(1, full-1), max(1, full), max(1, full+1), 10**9}):
                    boundary_small.append((n, m, k))
        # 将测试按题面的 sum n 分组。
        batch, total, idx = [], 0, 0
        for case in boundary_small:
            if total + case[0] > 200000:
                compare_cases(batch, f'boundary_small_{idx}', log)
                idx += 1
                batch, total = [], 0
            batch.append(case)
            total += case[0]
        if batch:
            compare_cases(batch, f'boundary_small_{idx}', log)
        large = []
        for k in (1, 2, 33333, 50000, 99999, 100000):
            n = 100000
            a = min(k-1, n-k)
            full = n-1 + max(k-1, n-k) - 1
            for m in sorted({1, 2, 3, max(1, 3*a-2), max(1, 3*a-1), max(1, 3*a), full-1, full, full+1, 10**9}):
                large.append((n, m, k))
        for i in range(0, len(large), 2):
            compare_cases(large[i:i+2], f'boundary_large_{i//2}', log)
        log.write(f'PASS large boundary total_cases={len(large)}, n=100000, max_m=1000000000\n')
        log.write('All tests PASS. Independent exhaustive BFS is a local check, not official AC.\n')
    print('Compiled executable differential, stress, and boundary tests PASS. Details: run_tests.log')


if __name__ == '__main__':
    main()
