#!/usr/bin/env python3
"""生成六道题的 .in/.out 评测数据；使用 --help 查看参数。"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import random
import sys

# 不在学习仓库中生成 __pycache__。
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent
PROBLEMS = {
    'I': ('I', 'Sub-RBS 简单版', 11),
    'J': ('J', '战争策略', 23),
    'K': ('K', 'Deepseek vs Doubao', 37),
    'L': ('L', 'Sub-RBS 困难版', 53),
    'PREFIX': ('最长公共前缀', '最长公共前缀', 71),
    'GRAPH': ('图论', '降低配送费用', 89),
}
ALIASES = {'最长公共前缀': 'PREFIX', '图论': 'GRAPH'}


def problem_id(value: str) -> str:
    result = ALIASES.get(value, value.upper())
    if result not in PROBLEMS:
        raise argparse.ArgumentTypeError('题目只能为 I J K L PREFIX GRAPH（也可用中文备用题名称）')
    return result


def positive(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError('必须为正整数') from exc
    if number <= 0:
        raise argparse.ArgumentTypeError('必须为正整数')
    return number


def module_for(problem: str):
    if problem in 'IJKL':
        from data_tools import primary
        return primary
    from data_tools import backup
    return backup


def encode_text(text: str) -> bytes:
    if not isinstance(text, str) or not text.strip():
        raise ValueError('评测输入/答案必须为非空文本')
    # 固定 UTF-8 无 BOM、LF 换行，以确保跨平台可复现。
    return (text.replace('\r\n', '\n').replace('\r', '\n').rstrip('\n') + '\n').encode('utf-8')


def json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def generate(output: Path, selected: list[str], count: int, seed: int, full: bool) -> dict:
    output = output.resolve()
    if output.exists() or output.is_symlink():
        raise FileExistsError(f'输出目录已存在，不覆盖任何文件：{output}\n请更换 --out 目录。')
    # 仅创建新目录；既不删除，也不重用原数据目录。
    output.mkdir(parents=True, exist_ok=False)
    manifest = {
        'format_version': 1,
        'complete': False,
        'config': {'problems': selected, 'count_per_problem': count, 'seed': seed,
                   'profile': 'full' if full else 'small'},
        'problems': {},
    }
    manifest_path = output / 'manifest.json'
    manifest_path.write_bytes(json_bytes(manifest))
    for problem in selected:
        folder, title, offset = PROBLEMS[problem]
        problem_seed = seed + offset
        print(f'[{problem}] 生成 {count} 组：{title}，seed={problem_seed}', flush=True)
        module = module_for(problem)
        cases = module.generate(problem, count, random.Random(problem_seed), full=full)
        if len(cases) != count:
            raise ValueError(f'{problem} 返回了 {len(cases)} 组，预期 {count} 组')
        directory = output / folder
        directory.mkdir()
        entries = []
        for index, case in enumerate(cases, start=1):
            module.validate(problem, case.input_text)
            input_data = encode_text(case.input_text)
            output_data = encode_text(case.output_text)
            input_name, output_name = f'{index}.in', f'{index}.out'
            (directory / input_name).write_bytes(input_data)
            (directory / output_name).write_bytes(output_data)
            entries.append({
                'index': index,
                'label': case.label,
                'tags': list(case.tags),
                'input': f'{folder}/{input_name}',
                'output': f'{folder}/{output_name}',
                'input_bytes': len(input_data),
                'output_bytes': len(output_data),
                'input_sha256': hashlib.sha256(input_data).hexdigest(),
                'output_sha256': hashlib.sha256(output_data).hexdigest(),
            })
        manifest['problems'][problem] = {'title': title, 'folder': folder,
                                        'seed': problem_seed, 'cases': entries}
        manifest_path.write_bytes(json_bytes(manifest))
        print(f'[{problem}] 完成，输入约束检查通过。', flush=True)
    manifest['complete'] = True
    manifest_path.write_bytes(json_bytes(manifest))
    index_lines = ['# 评测数据覆盖清单', '',
                   f'- 随机种子：{seed}',
                   f'- 数据规模：{"full" if full else "small"}',
                   f'- 每题文件数：{count}',
                   '- 每个编号对应一份完整输入与一份标准输出，不是程序内测试用例数。',
                   '- 完整性和 SHA-256 校验记录在 [manifest.json](<manifest.json>)。', '']
    for problem in selected:
        data = manifest['problems'][problem]
        index_lines += [f'## {problem}：{data["title"]}', '', '| 编号 | 覆盖内容 | 标签 |',
                        '|---|---|---|']
        for entry in data['cases']:
            label = entry['label'].replace('|', '\\|')
            tags = ', '.join(entry['tags'])
            index_lines.append(f'| {entry["index"]} | {label} | {tags} |')
        index_lines.append('')
    (output / '覆盖清单.md').write_bytes(('\n'.join(index_lines) + '\n').encode('utf-8'))
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--problems', nargs='+', type=problem_id, default=list(PROBLEMS),
                        help='选择题目，默认六题全部；如 I J K L GRAPH')
    parser.add_argument('--count', type=positive, default=20, help='每题生成的文件对数量，默认 20')
    parser.add_argument('--seed', type=int, default=20261001, help='基础随机种子，默认 20261001')
    parser.add_argument('--profile', choices=['full', 'small'], default='full',
                        help='full 包含上限数据；small 用于快速验证，默认 full')
    parser.add_argument('--out', type=Path, default=ROOT / '评测数据',
                        help='必须不存在的输出目录，默认脚本旁的“评测数据”')
    parser.add_argument('--list', action='store_true', help='列出题目后退出')
    parser.add_argument('--self-check', action='store_true', help='运行模块自检，不生成评测文件')
    args = parser.parse_args()
    selected = list(dict.fromkeys(args.problems))
    if args.list:
        for problem, (folder, title, _) in PROBLEMS.items():
            print(f'{problem:6}  {title}  -> {folder}/编号.in + 编号.out')
        return 0
    try:
        if args.self_check:
            checked = set()
            for problem in selected:
                module = module_for(problem)
                if module.__name__ not in checked:
                    callback = getattr(module, 'self_check', None)
                    if callback is not None:
                        callback()
                    checked.add(module.__name__)
                cases = module.generate(problem, 3, random.Random(args.seed), full=False)
                if len(cases) != 3:
                    raise ValueError('自检数量不正确')
                for case in cases:
                    module.validate(problem, case.input_text)
                    if module.solve(problem, case.input_text).split() != case.output_text.split():
                        raise ValueError(f'{problem} 的生成答案与重新计算结果不同')
                print(f'[{problem}] SELF CHECK PASS', flush=True)
            return 0
        manifest = generate(args.out, selected, args.count, args.seed, args.profile == 'full')
        pairs = sum(len(p['cases']) for p in manifest['problems'].values())
        print(f'完成：{pairs} 对 .in/.out，目录 {args.out.resolve()}', flush=True)
        return 0
    except (ValueError, FileExistsError) as exc:
        print(f'错误：{exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
