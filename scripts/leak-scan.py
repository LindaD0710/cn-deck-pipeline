#!/usr/bin/env python3
"""leak-scan.py —— 扫描"制作说明混进屏上文字"

这是最容易犯、也最难自己发现的错误：策划文件里给设计/剪辑看的说明
（「（流程箭头随后生长）」「超大"问"字 accent-blue · 300pt」）
被当成内容写进了数据，最后原样印在了屏幕上。

用法：
    python3 leak-scan.py <生成脚本.js> [--fields text,title,head,body,...]

原理：只检查**屏上文字字段**，跳过 note / prompt 等本来就该写说明的字段。
命中制作术语或整段括号说明就报警。
"""
import re, sys, argparse

# 屏上文字字段（会被渲染出来的）
DEFAULT_FIELDS = ['text', 'title', 'head', 'body', 'footer', 'hook',
                  'answer', 'leftLabel', 'rightLabel', 'kicker']
# 数组型屏上文字字段
ARRAY_FIELDS = ['items', 'lines', 'asks', 'left', 'right']

# 制作术语：出现在屏上文字里几乎一定是泄漏
TERMS = [
    r'accent-\w+', r'#[0-9A-Fa-f]{6}', r'\d+\s*pt\b', r'\d+\s*px\b',
    r'生长', r'淡入', r'淡出', r'动效', r'停留', r'停\s*\d+\s*秒',
    r'描边', r'剪影', r'构图', r'版式', r'变体', r'模板',
    r'录屏', r'实拍位', r'真照片位', r'出图', r'STYLE-BASE', r'Ken\s*Burns',
    r'左栏', r'右栏', r'居左', r'居右', r'画面',
]
TERM_RE = re.compile('|'.join(TERMS))
PAREN_RE = re.compile(r'^\s*[（(].{2,}[）)]\s*$')     # 整段被括号包住 = 说明而非内容


def scan(path, fields):
    src = open(path, encoding='utf-8').read()
    hits = []
    fpat = '|'.join(fields)
    for m in re.finditer(rf"(?:^|[\s{{,])({fpat})\s*:\s*'((?:[^'\\]|\\.)*)'", src):
        fld, val = m.group(1), m.group(2)
        line = src[:m.start()].count('\n') + 1
        if TERM_RE.search(val):
            hits.append((line, fld, val, '含制作术语'))
        elif PAREN_RE.match(val):
            hits.append((line, fld, val, '整段括号说明'))
    for m in re.finditer(rf"({'|'.join(ARRAY_FIELDS)})\s*:\s*\[([^\]]*)\]", src):
        fld = m.group(1)
        line = src[:m.start()].count('\n') + 1
        for v in re.findall(r"'((?:[^'\\]|\\.)*)'", m.group(2)):
            if TERM_RE.search(v):
                hits.append((line, fld, v, '含制作术语'))
            elif PAREN_RE.match(v):
                hits.append((line, fld, v, '整段括号说明'))
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('--fields', default=','.join(DEFAULT_FIELDS))
    a = ap.parse_args()
    hits = scan(a.script, a.fields.split(','))
    if not hits:
        print('✅ 屏上文字里没有混入制作说明')
        return 0
    print(f'⚠️  发现 {len(hits)} 处制作说明混进屏上文字：\n')
    for ln, fld, val, why in hits:
        print(f'  L{ln}  [{fld}]  {why}')
        print(f'        {val}\n')
    print('处理原则：不是删掉了事。先问这条说明描述的版式意图是否值得实现——')
    print('值得就把它做成真的版式（例如"被一条横线划掉"→ 真的画一条线），不值得再删。')
    return 1


if __name__ == '__main__':
    sys.exit(main())
