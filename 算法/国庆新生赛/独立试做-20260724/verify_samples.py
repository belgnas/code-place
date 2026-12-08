"""主智能体验收：不向选手提供样例/答案；各选手结束后才运行。"""
from pathlib import Path
import re
import subprocess
import shutil
import json

ROOT = Path(__file__).resolve().parent
SAMPLES = {
    'I': ('3\n2\n()\n8\n(()(()))\n6\n(())()\n', '-1 6 -1'),
    'J': ('7\n3 1 3\n3 3 2\n4 2 2\n3 2 1\n4 3 3\n7 7 4\n100000 1000000000 100000\n', '2 3 3 2 3 6 100000'),
    'K': ('3\n3\n1 2 3\n1\n1\n5\n10 3 4 7 4\n', 'Bob Alice Alice'),
    'L': ('5\n1\n(\n6\n()()()\n6\n(())()\n8\n(())()()\n22\n()()())()()(()()()((()\n', '0 4 0 22 563070'),
}

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--letters', default='IJKL')
    args = parser.parse_args()
    if not args.letters or any(name not in SAMPLES for name in args.letters):
        raise ValueError('letters must be selected from IJKL')
    compiler = shutil.which('g++')
    if not compiler:
        raise RuntimeError('g++ not available; no compilation performed')
    results = {}
    for name in args.letters:
        sample, expected = SAMPLES[name]
        directory = ROOT / name
        source = directory / 'solution.cpp'
        if not source.exists():
            results[name] = {'status': 'missing source'}
            continue
        exe = ROOT / ('accept_' + name + '.exe')
        build_log = ROOT / ('accept_' + name + '_build.log')
        with build_log.open('w', encoding='utf-8') as output:
            build = subprocess.run([compiler, '-std=c++17', '-O2', str(source), '-o', str(exe)], stdout=output, stderr=output, timeout=120)
        if build.returncode:
            results[name] = {'status': 'compile failed', 'returncode': build.returncode}
            continue
        input_path = ROOT / ('accept_' + name + '.in')
        output_path = ROOT / ('accept_' + name + '.out')
        input_path.write_text(sample, encoding='utf-8')
        with input_path.open('r') as input_file, output_path.open('w') as output_file:
            run = subprocess.run([str(exe)], stdin=input_file, stdout=output_file, stderr=output_file, timeout=30)
        actual = output_path.read_text(encoding='utf-8').split()
        results[name] = {'status': 'PASS' if run.returncode == 0 and actual == expected.split() else 'FAIL', 'returncode': run.returncode, 'actual': actual, 'expected': expected.split()}
    (ROOT / 'acceptance.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    for name, result in results.items():
        print(name + ': ' + result['status'])
    if any(result['status'] != 'PASS' for result in results.values()):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
