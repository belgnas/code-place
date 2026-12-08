"""统一入口的可复现性、独立种子和不覆盖保护验证；仅用标准库。"""
from pathlib import Path
import argparse
import hashlib
import json
import runpy
import subprocess
import sys
import uuid

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
ENTRY = runpy.run_path(str(ROOT / '生成评测数据.py'))
RUN = Path(__file__).resolve().parent / ('cli-' + uuid.uuid4().hex[:12])
RUN.mkdir()

def content_hashes(directory):
    manifest = json.loads((directory / 'manifest.json').read_text(encoding='utf-8'))
    names = ['manifest.json', '覆盖清单.md']
    for data in manifest['problems'].values():
        for case in data['cases']:
            names += [case['input'], case['output']]
    return {name: hashlib.sha256((directory / name).read_bytes()).hexdigest() for name in names}

selected = list(ENTRY['PROBLEMS'])
a, b = RUN / 'repeat-A', RUN / 'repeat-B'
ENTRY['generate'](a, selected, 20, 778899, False)
ENTRY['generate'](b, selected, 20, 778899, False)
assert content_hashes(a) == content_hashes(b)
print('PASS: identical configuration produces byte-identical files and manifests', flush=True)

before = content_hashes(a)
try:
    ENTRY['generate'](a, selected, 1, 123, False)
except FileExistsError:
    pass
else:
    raise AssertionError('existing directory was not refused')
assert before == content_hashes(a)
print('PASS: existing output directory is refused; all previous files are unchanged', flush=True)

isolated = RUN / 'isolated'
ENTRY['generate'](isolated, ['PREFIX', 'GRAPH'], 20, 778899, False)
manifest = json.loads((a / 'manifest.json').read_text(encoding='utf-8'))
for problem in ['PREFIX', 'GRAPH']:
    for case in manifest['problems'][problem]['cases']:
        for key in ['input', 'output']:
            name = case[key]
            assert (a / name).read_bytes() == (isolated / name).read_bytes()
print('PASS: per-problem random seeds are independent of selected problem set', flush=True)
assert ENTRY['problem_id']('图论') == 'GRAPH'
assert ENTRY['problem_id']('最长公共前缀') == 'PREFIX'
assert ENTRY['problem_id']('prefix') == 'PREFIX'
for value in ['0', '-1', 'abc']:
    try:
        ENTRY['positive'](value)
    except argparse.ArgumentTypeError:
        pass
    else:
        raise AssertionError('invalid count was accepted')

invalid_output = RUN / 'must-not-exist'
with (RUN / 'invalid_cli.log').open('wb') as output:
    code = subprocess.run([sys.executable, '-B', str(ROOT / '生成评测数据.py'), '--count', '0',
                           '--out', str(invalid_output)], stdout=output, stderr=output).returncode
assert code == 2 and not invalid_output.exists()
print('PASS: invalid CLI arguments fail before creating output directory', flush=True)

for name, expected in before.items():
    content = (a / name).read_bytes()
    assert not content.startswith(b'\xef\xbb\xbf') and b'\r' not in content and content.endswith(b'\n')
report = {'passed': True, 'reproducible_all_files': True, 'independent_problem_seeds': True,
          'no_overwrite': True, 'invalid_args_no_side_effect': True, 'utf8_no_bom_lf': True}
(RUN / 'report.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print('ALL CLI CHECKS PASSED; report=' + str(RUN / 'report.json'), flush=True)
