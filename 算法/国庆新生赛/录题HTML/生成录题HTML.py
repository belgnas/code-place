#!/usr/bin/env python3
"""把核心题面 md 转成可直接粘贴到牛客录题端的 HTML。

- 行内/行间公式转成牛客的 equation 图片地址，不用再手动插公式
- **加粗** 转 <strong>，`代码` 转 <code>，链接转 <a>，列表转 <ul>/<ol>
- 样例不转 HTML，附在文件末尾的注释里保持纯文本

用法：python 生成录题HTML.py
"""
from __future__ import annotations

import html
import re
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / '新建文件夹'
EQ = 'https://www.nowcoder.com/equation?tex='

# (输出文件名, 源 md 文件名)
FILES = [
    ('I.html', 'I-核心题面.md'),
    ('J.html', 'J-核心题面.md'),
    ('K.html', 'K-核心题面.md'),
    ('L.html', 'L-核心题面.md'),
    ('图论.html', '图论-核心题面.md'),
    ('最长公共前缀.html', '最长公共前缀-核心题面.md'),
]

PLACEHOLDER = '\x00M{}\x00'
FENCE = re.compile(r'^```')


# ---------------------------------------------------------------- 公式处理
def eq_img(latex: str) -> str:
    """生成牛客公式图片标签，编码规则与录题端一致。"""
    url = EQ + quote(latex, safe='()')
    alt = html.escape(latex, quote=True)
    return f'<img src="{url}" alt="{alt}" />'


def extract_math(text: str) -> tuple[str, list[str]]:
    """把 $...$ 和 $$...$$ 换成占位符，返回替换后的文本和公式列表。"""
    store: list[str] = []

    def take(latex: str) -> str:
        store.append(latex.strip())
        return PLACEHOLDER.format(len(store) - 1)

    text = re.sub(r'\$\$(.+?)\$\$', lambda m: take(m.group(1)), text, flags=re.S)
    text = re.sub(r'\$([^$\n]+?)\$', lambda m: take(m.group(1)), text)
    return text, store


def inline(text: str, store: list[str]) -> str:
    """行内转换：转义 -> 图片 -> 链接 -> 加粗 -> 行内代码 -> 还原公式。"""
    text = html.escape(text, quote=False)
    text = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', r'<img src="\2" alt="\1" />', text)
    text = re.sub(r'\[([^\]]*)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    return re.sub(r'\x00M(\d+)\x00', lambda m: eq_img(store[int(m.group(1))]), text)


# ---------------------------------------------------------------- 块级处理
def to_blocks(text: str):
    lines = text.split('\n')
    blocks, i = [], 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        if s.startswith('>'):
            quote = []
            while i < len(lines):
                cur = lines[i]
                if cur.strip().startswith('>'):
                    quote.append(re.sub(r'^>\s?', '', cur.strip()))
                    i += 1
                elif cur.strip():
                    quote.append(cur.strip())       # 引用块的惰性续行
                    i += 1
                else:
                    break
            blocks.append(('quote', quote))
            continue
        if re.match(r'^[-*]\s+', s):
            items = []
            while i < len(lines) and re.match(r'^[-*]\s+', lines[i].strip()):
                items.append(re.sub(r'^[-*]\s+', '', lines[i].strip()))
                i += 1
            blocks.append(('ul', items))
            continue
        if re.match(r'^\d+\.\s+', s):
            items = []
            while i < len(lines) and re.match(r'^\d+\.\s+', lines[i].strip()):
                items.append(re.sub(r'^\d+\.\s+', '', lines[i].strip()))
                i += 1
            blocks.append(('ol', items))
            continue
        para = []
        while i < len(lines):
            cur = lines[i].strip()
            if (not cur or cur.startswith('>') or re.match(r'^[-*]\s+', cur)
                    or re.match(r'^\d+\.\s+', cur)):
                break
            para.append(cur)
            i += 1
        blocks.append(('p', para))
    return blocks


def render(text: str, store: list[str]) -> str:
    out = []
    for kind, data in to_blocks(text):
        if kind == 'quote':
            body = '<br />\n'.join(inline(x, store) for x in data)
            out.append(f'<blockquote>\n{body}\n</blockquote>')
        elif kind in ('ul', 'ol'):
            tag = kind
            items = '\n'.join(f'\t<li>{inline(x, store)}</li>' for x in data)
            out.append(f'<{tag}>\n{items}\n</{tag}>')
        else:
            body = '<br />\n'.join(inline(x, store) for x in data)
            out.append(f'<div>\n{body}\n</div>')
    return '\n<br />\n'.join(out)


# ---------------------------------------------------------------- 文档解析
def split_sections(md: str):
    """按 ## / ### 标题切分；### 也要切，否则“### 样例说明”会被样例区吞掉。"""
    title, sections, cur = '', [], None
    for line in md.split('\n'):
        if line.startswith('# ') and not line.startswith('## '):
            title = line[2:].strip()
        elif line.startswith('## ') or line.startswith('### '):
            if cur:
                sections.append(cur)
            cur = [line.lstrip('#').strip(), []]
        elif cur is not None:
            cur[1].append(line)
    if cur:
        sections.append(cur)
    return title, sections


def classify(heading: str) -> str:
    if '样例说明' in heading:
        return 'EXPLAIN'
    # 样例区里的 ### 输入 / ### 输出 属于样例，正文为空，直接丢弃
    if heading in ('输入', '输出', '输入样例', '输出样例', '样例输入', '样例输出'):
        return 'SAMPLE'
    if '样例' in heading:
        return 'SAMPLE'
    if '输入' in heading:
        return 'INPUT'
    if '输出' in heading:
        return 'OUTPUT'
    if '题目' in heading:
        return 'DESC'
    return 'NOTE'


def safe_comment(text: str) -> str:
    return text.replace('--', '- -')          # HTML 注释里不能出现连续两个减号


def convert(md_name: str, out_name: str) -> tuple[str, int, int]:
    md = (SRC / md_name).read_text(encoding='utf-8')
    title, sections = split_sections(md)

    store: list[str] = []

    # 先抽出样例代码块（保持纯文本，放注释里）
    samples, keep = [], []
    inside, buf = False, []
    for line in md.split('\n'):
        if FENCE.match(line.strip()):
            if inside:
                samples.append('\n'.join(buf).rstrip('\n'))
                buf, inside = [], False
            else:
                inside = True
            continue
        if inside:
            buf.append(line)
        else:
            keep.append(line)
    if inside:
        samples.append('\n'.join(buf).rstrip('\n'))

    # 用去掉样例后的正文重新分节
    title, sections = split_sections('\n'.join(keep))

    fields = {'DESC': [], 'INPUT': [], 'OUTPUT': [], 'NOTE': [], 'EXPLAIN': []}
    for heading, body in sections:
        kind = classify(heading)
        if kind == 'SAMPLE':
            continue
        text, local = extract_math('\n'.join(body))
        base = len(store)
        store.extend(local)
        text = re.sub(r'\x00M(\d+)\x00', lambda m: PLACEHOLDER.format(int(m.group(1)) + base), text)
        if kind == 'EXPLAIN':
            fields['EXPLAIN'].append(render(text, store))
        else:
            fields[kind].append(render(text, store))

    parts = [
        '<!-- 本文件由 生成录题HTML.py 自动生成；要改题面请改 md 后重新运行 -->',
        f'<!-- 标题（填到“标题”输入框）：{safe_comment(title)} -->',
        '',
    ]
    labels = [('DESC', '题目描述'), ('INPUT', '输入描述'), ('OUTPUT', '输出描述')]
    for key, label in labels:
        body = '\n<br />\n'.join(x for x in fields[key] if x.strip())
        parts += [f'<!-- ================= 字段：{label} ================= -->', body, '']
    note = '\n<br />\n'.join(x for x in fields['NOTE'] + fields['EXPLAIN'] if x.strip())
    parts += ['<!-- ================= 字段：补充说明 ================= -->', note, '']

    lines = ['<!-- ================= 样例：下面是纯文本，请粘到“样例输入/输出”框 =================']
    for idx in range(0, len(samples) - 1, 2):
        lines.append(f'样例 {idx // 2 + 1} 输入')
        lines.append(safe_comment(samples[idx]))
        lines.append(f'样例 {idx // 2 + 1} 输出')
        lines.append(safe_comment(samples[idx + 1]))
        lines.append('')
    lines.append('-->')
    parts += ['\n'.join(lines), '']

    content = '\n'.join(parts)
    if 'image.png' in content:
        content = content.replace(
            '<img src="image.png"',
            '<!-- 注意：image.png 是本地文件，需先上传到牛客图床并把 src 换成线上地址 -->\n'
            '<img src="image.png"'
        )
    (HERE / out_name).write_text(content, encoding='utf-8', newline='\n')
    return out_name, len(store), len(samples) // 2


if __name__ == '__main__':
    total_m, total_s = 0, 0
    for out_name, md_name in FILES:
        name, m, s = convert(md_name, out_name)
        total_m, total_s = total_m + m, total_s + s
        print(f'{name:22} 公式 {m:3} 个    样例 {s} 组')
    print(f'\n共生成 {len(FILES)} 个 HTML，公式 {total_m} 个，样例 {total_s} 组')
