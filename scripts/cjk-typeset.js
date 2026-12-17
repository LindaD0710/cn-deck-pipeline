/**
 * cjk-typeset.js —— 中文断行与自适应字号引擎
 *
 * 为什么需要它：PowerPoint / Keynote 的自动换行只按字符宽度断行，
 * 而且中文禁则会把行尾前一个字挤到下一行，产生「团队已经在用 AI ／ 了，你先别慌」
 * 这类断句错误。本模块在生成阶段就把行断好，渲染器不再有机会自作主张。
 *
 * 用法：
 *   const T = require('./cjk-typeset')({ pxPerPt: 2 });   // 1pt = 2px 时
 *   const { text, size } = T.RT(内容, 框宽px, 框高px, 最大pt, 最小pt, 主色, 高亮色);
 *   slide.addText(text, { ..., fontSize: size });
 *
 * pxPerPt：画布 1pt 等于多少 px。
 *   1920×1080 画布映射到 13.333×7.5 in 时，1px = 0.5pt，故 pxPerPt = 2。
 *
 * 内容格式：字符串，或 [{ t: '文字' }, { t: '高亮词', hl: true }]。
 * 只在显式 \n 处硬断；高亮词与前文保持同行。
 */

module.exports = function createTypesetter(opt) {
  const PXPT = (opt && opt.pxPerPt) || 2;
  const SAFE = (opt && opt.safeRatio) || 0.97;   // 留 3% 余量，防字体度量差异触发自动换行
  // ================= 中文断行引擎 =================
  // 不依赖 PowerPoint 自动换行（它只按字符宽度断，会把「了，」这类半句尾甩到下一行）。
  // 由脚本按标点断句，并遵守中文禁则：闭标点不另起行、开标点不留行尾。

  const CJK_RE = /[⺀-鿿＀-￯　-〿]/;
  function emLen(t) {
    let n = 0;
    for (const ch of String(t)) n += CJK_RE.test(ch) ? 1 : 0.55;
    return n;
  }

  // 闭标点：跟在前文之后，断点在其**后**
  const CLOSE = '，。、；：？！）》」』】〉…—～·,.;:?!)%”’';
  // 开标点：断点在其**前**，不可留在行尾
  const OPEN = '“‘《（「『【〈(';

  // 把整句切成"语义原子"（子句），标点归属正确
  function atomize(text) {
    const out = []; let cur = '';
    const chars = [...String(text)];
    for (let i = 0; i < chars.length; i++) {
      const c = chars[i], nx = chars[i + 1];
      cur += c;
      // 闭标点之后断（但连续闭标点要一起收，如 ？」）
      if (CLOSE.includes(c) && (nx === undefined || !CLOSE.includes(nx))) { out.push(cur); cur = ''; continue; }
      // 下一个是开标点则在此断
      if (nx !== undefined && OPEN.includes(nx)) { out.push(cur); cur = ''; }
    }
    if (cur) out.push(cur);
    return out;
  }

  // 子句的占位宽度。**不做标点悬挂**：PowerPoint 不支持悬挂，反而会用禁则把行尾前一个字挤到下一行，
  // 正是「团队已经在用 AI / 了，你先别慌」这类断句错误的来源。宁可保守，让子句整体留在一行。
  function atomFitW(a) { return emLen(a); }

  // 被迫逐字断行的文本（内容过长，需人工缩写）——构建结束时打印
  const WARN = new Set();

  // 贪心排版：返回 [[{t,hl},…], …]，每个内层数组是一行
  function wrapLines(input, wPx, pt, rec) {
    const arr = (typeof input === 'string') ? [{ t: input }] : input;
    // 展开为带 hl 标记的字符流，保留显式 \n 作硬断
    const chars = [];
    arr.forEach(r => [...String(r.t)].forEach(c => chars.push({ c, hl: !!r.hl })));
    const cpl = (wPx * SAFE) / (PXPT * pt);   // 留 3% 余量，防止字体度量差异触发 PPT 自动换行
    const lines = []; let line = []; let lineW = 0;

    const pushLine = () => { lines.push(line); line = []; lineW = 0; };
    const addChars = cs => cs.forEach(x => { line.push(x); lineW += CJK_RE.test(x.c) ? 1 : 0.55; });

    // 先按硬断切段
    const hard = [[]];
    chars.forEach(x => { if (x.c === '\n') hard.push([]); else hard[hard.length - 1].push(x); });

    hard.forEach((seg, si) => {
      const text = seg.map(x => x.c).join('');
      let idx = 0;
      for (const atom of atomize(text)) {
        const aw = atomFitW(atom);
        const cs = seg.slice(idx, idx + [...atom].length); idx += [...atom].length;
        if (lineW > 0 && lineW + aw > cpl + 0.01) pushLine();      // 放不下 → 换行，整个子句一起走
        if (aw > cpl) {                                            // 单个子句超一行 → 退回逐字断
          if (rec) WARN.add(text);
          cs.forEach(x => {
            const w = CJK_RE.test(x.c) ? 1 : 0.55;
            // 禁则一：闭标点不另起行 —— 悬挂在行尾，不计宽
            if (CLOSE.includes(x.c)) { line.push(x); return; }
            if (lineW + w > cpl + 0.01 && lineW > 0) {
              // 禁则二：开标点不留行尾 —— 把它带到下一行
              const last = line[line.length - 1];
              if (last && OPEN.includes(last.c)) { line.pop(); pushLine(); addChars([last]); }
              else pushLine();
            }
            addChars([x]);
          });
        } else addChars(cs);
      }
      if (si < hard.length - 1) pushLine();                        // 显式 \n
    });
    if (line.length) pushLine();
    return lines.filter(l => l.length);
  }

  // 最长子句的宽度（em）——决定"不拆断子句"所需的最小行宽
  function maxAtomEm(input) {
    const flat = (typeof input === 'string') ? input : input.map(r => r.t).join('');
    let m = 0;
    flat.split('\n').forEach(seg => atomize(seg).forEach(a => { m = Math.max(m, atomFitW(a)); }));
    return m;
  }

  // 选字号：优先保证**任何子句都不被拆断**，其次才是塞进框里
  function fitSize(input, wPx, hPx, maxPt, minPt, lh) {
    lh = lh || 1.3;
    const need = maxAtomEm(input);
    // 第一轮：子句完整不断
    for (let pt = maxPt; pt >= minPt; pt -= 2) {
      if (need > (wPx * SAFE) / (PXPT * pt)) continue;
      const n = wrapLines(input, wPx, pt).length;
      if (n * pt * lh * PXPT <= hPx) return pt;
    }
    // 第二轮：子句实在放不下（超长句）。此时字号越大断得越碎，直接取下限
    return minPt;
  }

  // 排好版的行 → pptxgenjs 富文本（同色相邻字符合并成一个 run）
  function runsFrom(lines, baseColor, hlColor, bold) {
    const out = [];
    lines.forEach((ln, li) => {
      let buf = '', hl = ln[0] ? ln[0].hl : false;
      const flush = last => {
        if (!buf) return;
        out.push({ text: buf, options: { color: hl ? hlColor : baseColor, bold: bold !== false, breakLine: !!last } });
        buf = '';
      };
      ln.forEach(x => { if (x.hl !== hl) { flush(false); hl = x.hl; } buf += x.c; });
      flush(li < lines.length - 1);
    });
    return out;
  }

  // 一步到位：返回 {text, size}，直接铺进 addText
  function RT(input, wPx, hPx, maxPt, minPt, baseColor, hlColor, opt) {
    opt = opt || {};
    const lh = opt.lh || 1.3;
    const size = fitSize(input, wPx, hPx, maxPt, minPt, lh);
    return { text: runsFrom(wrapLines(input, wPx, size, opt.rec !== false), baseColor, hlColor, opt.bold), size };
  }
  return { emLen, atomize, atomFitW, maxAtomEm, wrapLines, fitSize, runsFrom, RT, WARN,
           CLOSE, OPEN,
           /** 构建收尾时调用：列出被迫逐字硬断的文案 */
           report() {
             if (WARN.size) {
               console.log('\n⚠️  以下文案过长，已被迫逐字断行，建议缩写：');
               [...WARN].forEach(t => console.log('   ·', t));
             } else console.log('\n✅ 全部文案均按标点断句，无逐字硬断');
             return WARN.size;
           } };
};
