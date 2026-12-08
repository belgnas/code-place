#!/usr/bin/env python3
"""检查生成数据的约束、格式、哈希，并可与当前 C++ 标程交叉验证。"""
from __future__ import annotations

import argparse
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
SOURCES = {'I': 'I.cpp', 'J': 'J.cpp', 'K': 'K.cpp', 'L': 'L.cpp',
           'PREFIX': '最长公共前缀.cpp', 'GRAPH': '图论.cpp'}


def module_for(problem):
    if problem in 'IJKL':
        from data_tools import primary
        return primary
    from data_tools import backup
    return backup


def tokens(path):
    with path.open('r', encoding='utf-8') as f:
        for line in f:
            yield from line.split()


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def contained(base, name):
    path = (base / name).resolve()
    if not path.is_relative_to(base) or not path.is_file():
        raise ValueError(f'评测文件不存在或不在数据目录内：{name}')
    return path


def compare_files(actual, expected):
    for index, (a, b) in enumerate(zip_longest(tokens(actual), tokens(expected)), start=1):
        if a != b:
            raise ValueError(f'输出第 {index} 个 token 不一致：actual={a!r}, expected={b!r}')


def output_format(problem, input_text, output_path):
    required = 1 if problem == 'GRAPH' else int(input_text.split(None, 1)[0])
    count = 0
    for token in tokens(output_path):
        count += 1
        if problem == 'K':
            if token not in ('Deepseek', 'Doubao'):
                raise ValueError('K 输出只能为 Deepseek 或 Doubao')
        else:
            number = int(token)
            if problem == 'I':
                if number != -1 and (number < 2 or number % 2):
                    raise ValueError('I 输出必须是 -1 或正偶数')
            elif number < 0:
                raise ValueError('输出不能为负数')
            if problem == 'L' and number >= 998244353:
                raise ValueError('L 输出未正确取模')
    if count != required:
        raise ValueError(f'输出 token 数量为 {count}，预期 {required}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=ROOT / '评测数据', help='生成的数据目录')
    parser.add_argument('--python', action='store_true', help='重新用 Python 标准答案检查所有输出')
    parser.add_argument('--cpp', action='store_true', help='编译当前根目录 C++ 标程并逐文件交叉验证')
    parser.add_argument('--compiler', default='g++', help='C++ 编译器命令或路径，默认 g++')
    parser.add_argument('--timeout', type=float, default=30, help='每次标程运行的超时秒数，默认 30')
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error('--timeout 必须为正数')
    base = args.data.resolve()
    try:
        manifest = json.loads((base / 'manifest.json').read_text(encoding='utf-8'))
        if manifest.get('format_version') != 1 or not manifest.get('complete'):
            raise ValueError('数据清单版本不支持，或上次生成未完成')
        records = manifest.get('problems', {})
        selected = manifest['config']['problems']
        expected_count = manifest['config']['count_per_problem']
        if not selected or set(selected) != set(records) or any(p not in SOURCES for p in selected):
            raise ValueError('数据清单中的题目集合不正确')
        compiler = shutil.which(args.compiler) if args.cpp else None
        if args.cpp and not compiler:
            raise ValueError(f'找不到编译器 {args.compiler!r}，请安装 GNU C++ 或使用 --compiler 指定路径')
        run_dir = ROOT / 'data_tools' / '验证' / ('run-' + uuid.uuid4().hex[:12])
        run_dir.mkdir(parents=True, exist_ok=False)
        report = {'data': str(base), 'python_recompute': args.python,
                  'cpp_crosscheck': args.cpp, 'problems': {}, 'passed': False}
        started = time.perf_counter()
        for problem in selected:
            cases = records[problem]['cases']
            if len(cases) != expected_count or [c['index'] for c in cases] != list(range(1, expected_count + 1)):
                raise ValueError(f'{problem} 文件编号/数量与清单不一致')
            exe = None
            if args.cpp:
                suffix = '.exe' if sys.platform == 'win32' else ''
                exe = run_dir / (problem + suffix)
                compile_log = run_dir / (problem + '_compile.log')
                with compile_log.open('w', encoding='utf-8') as f:
                    result = subprocess.run([compiler, '-std=c++17', '-O2', '-Wall', '-Wextra', '-pedantic',
                                             str(ROOT / SOURCES[problem]), '-o', str(exe)],
                                            stdout=f, stderr=f, timeout=120)
                if result.returncode:
                    raise ValueError(f'{problem} 编译失败，请查看 {compile_log}')
            module = module_for(problem)
            details = []
            for case in cases:
                ip = contained(base, case['input'])
                op = contained(base, case['output'])
                if ip.stat().st_size != case['input_bytes'] or op.stat().st_size != case['output_bytes']:
                    raise ValueError(f'{problem}/{case["index"]} 文件大小与生成清单不符')
                if digest(ip) != case['input_sha256'] or digest(op) != case['output_sha256']:
                    raise ValueError(f'{problem}/{case["index"]} SHA-256 校验不符')
                input_text = ip.read_text(encoding='utf-8')
                module.validate(problem, input_text)
                output_format(problem, input_text, op)
                if args.python:
                    expected = module.solve(problem, input_text).split()
                    actual = list(tokens(op))
                    if actual != expected:
                        raise ValueError(f'{problem}/{case["index"]} 与重新计算的 Python 答案不一致')
                elapsed = None
                if exe is not None:
                    actual_path = run_dir / f'{problem}_{case["index"]}.actual'
                    error_path = run_dir / f'{problem}_{case["index"]}.stderr'
                    begin = time.perf_counter()
                    with ip.open('rb') as fi, actual_path.open('wb') as fo, error_path.open('wb') as fe:
                        result = subprocess.run([str(exe)], stdin=fi, stdout=fo, stderr=fe, timeout=args.timeout)
                    elapsed = time.perf_counter() - begin
                    if result.returncode:
                        raise ValueError(f'{problem}/{case["index"]} C++ 标程运行失败，见 {error_path}')
                    compare_files(actual_path, op)
                details.append({'index': case['index'], 'label': case['label'],
                                'passed': True, 'cpp_seconds': elapsed})
            report['problems'][problem] = {'count': len(details), 'cases': details}
            print(f'[{problem}] PASS：{len(details)} 对文件', flush=True)
        report['passed'] = True
        report['elapsed_seconds'] = time.perf_counter() - started
        report_path = run_dir / 'report.json'
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(f'ALL CHECKS PASSED；报告：{report_path}', flush=True)
        return 0
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        print(f'验证失败：{exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
