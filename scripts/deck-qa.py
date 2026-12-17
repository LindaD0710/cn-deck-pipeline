#!/usr/bin/env python3
"""deck-qa.py —— PPTX 几何自检

检查三类会被观众看见的缺陷：
  1. 形状越出画布
  2. 文字溢出画布底部 / 明显超出所在文本框
  3. 文本块互相重叠

用法：
    python3 deck-qa.py <目录或文件> [--safe-x 10.0] [--ignore "“,”"]

--safe-x   人像安全区左边界（英寸）。设了就检查有没有文字侵入右侧留给主讲人的区域。
--safe-skip  逗号分隔的模板 ID。讲者备注里含这些字样的页跳过安全区检查
             （全屏金句卡、行动卡、封面本来就允许铺满整幅）。
--ignore   逗号分隔，这些文本内容跳过所有检查（水印、安全区标注、装饰性引号等）。

中文宽度按全角 1em、半角 0.55em 估算；行数按**段落**统计（同一段落内的多个 run
会先合并），否则富文本高亮词会被误判成独立行。
"""
import sys, os, glob, zipfile, re, math, argparse
from pptx import Presentation

EMU = 914400
CJK = re.compile(r'[⺀-鿿＀-￯　-〿]')


def emlen(t: str) -> float:
    return sum(1 if CJK.match(c) else 0.55 for c in t)


def check(path, safe_x=None, ignore=(), safe_skip=()):
    name = os.path.basename(path)
    out = []
    z = zipfile.ZipFile(path)
    if z.testzip():
        out.append((name, '-', 'ZIP 损坏'))
    prs = Presentation(path)
    SW, SH = prs.slide_width / EMU, prs.slide_height / EMU

    for i, sl in enumerate(prs.slides, 1):
        # 页面类型从讲者备注读取：全屏卡片类不受人像安全区限制
        notes = sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else ''
        skip_safe = any(k and k in notes for k in safe_skip)
        boxes = []
        for sh in sl.shapes:
            if sh.left is None:
                continue
            L, T = sh.left / EMU, sh.top / EMU
            W, H = sh.width / EMU, sh.height / EMU
            txt_raw = sh.text_frame.text.strip() if sh.has_text_frame else ''
            if txt_raw not in ignore and (
                    L < -0.01 or T < -0.01 or L + W > SW + 0.01 or T + H > SH + 0.01):
                out.append((name, i, f'形状越界 R={L+W:.2f} B={T+H:.2f} / 画布 {SW:.2f}×{SH:.2f}'))
            if not sh.has_text_frame:
                continue
            paras = [''.join(r.text for r in pa.runs) for pa in sh.text_frame.paragraphs]
            txt = '\n'.join(paras)
            if not txt.strip() or txt.strip() in ignore:
                continue
            sizes = [r.font.size.pt for pa in sh.text_frame.paragraphs
                     for r in pa.runs if r.font.size]
            if not sizes:
                continue
            fs = max(sizes)
            cpl = max(1.0, (W * 72) / fs)
            lines = sum(max(1, math.ceil(emlen(x) / cpl)) for x in paras)
            need = lines * fs * 1.32 / 72
            top = T + (H - need) / 2 if need > H else T
            bot = top + need
            if bot > SH - 0.05:
                out.append((name, i, f'文字溢出画布底部：「{txt[:20]}」底缘 {bot:.2f} > {SH:.2f}'))
            elif need > H + 0.25:
                out.append((name, i, f'文字超框：「{txt[:20]}」需 {need:.2f} / 框 {H:.2f}（{fs:.0f}pt）'))
            if safe_x and not skip_safe and L + W > safe_x + 0.02:
                out.append((name, i, f'侵入人像安全区：「{txt[:18]}」右缘 {L+W:.2f} > {safe_x:.2f}'))
            boxes.append((L, top, L + W, bot, txt[:14]))

        for a in range(len(boxes)):
            for b in range(a + 1, len(boxes)):
                A, B = boxes[a], boxes[b]
                ox = min(A[2], B[2]) - max(A[0], B[0])
                oy = min(A[3], B[3]) - max(A[1], B[1])
                if ox > 0.12 and oy > 0.12:
                    out.append((name, i, f'文本重叠：「{A[4]}」↔「{B[4]}」({ox:.2f}×{oy:.2f})'))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('target')
    ap.add_argument('--safe-x', type=float, default=None)
    ap.add_argument('--ignore', default='')
    ap.add_argument('--safe-skip', default='')
    a = ap.parse_args()
    files = ([a.target] if a.target.endswith('.pptx')
             else sorted(glob.glob(os.path.join(a.target, '*.pptx'))))
    # 跳过 PowerPoint 的占用锁文件（~$开头）。它存在本身说明该文件正被打开——
    # 此时磁盘上的新版本不会反映到 PowerPoint 里，改完务必让对方关闭再重开。
    locked = [os.path.basename(f)[2:] for f in files if os.path.basename(f).startswith('~$')]
    files = [f for f in files if not os.path.basename(f).startswith('~$')]
    if locked:
        print(f'⚠️  以下文件正被 PowerPoint 打开，磁盘上的新版本不会自动生效：')
        for n in locked:
            print(f'    · {n}  → 请关闭后重新打开')
        print()
    ignore = tuple(x for x in a.ignore.split(',') if x)
    probs = []
    for f in files:
        probs += check(f, a.safe_x, ignore, tuple(x for x in a.safe_skip.split(',') if x))
    print(f'检查 {len(files)} 个文件，问题 {len(probs)} 处')
    for p in probs:
        print(f'  [{p[0][:26]}] p{p[1]}: {p[2]}')
    sys.exit(1 if probs else 0)


if __name__ == '__main__':
    main()
