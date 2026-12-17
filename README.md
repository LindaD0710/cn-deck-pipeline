# 中文 PPT 一键生成（`cn-deck-pipeline`）

这是一个教 AI **从零直接生成整套 `.pptx` 文件**的 Skill。

你只需要把课程大纲、讲稿或汇报文案发给 AI，它会把内容拆成结构化页面数据，自动写代码生成可直接打开的 `.pptx` 幻灯片。以后改文案、整体换配色、增删页数，都不用在 PowerPoint 里一页页手拖——跟 AI 说一声，重新跑一遍脚本整套秒更新。

## 怎么用（3 步出整套 PPT）

1. **装好 Skill**：在支持 Skill 的 AI 工具（WorkBuddy、Codex、Claude Code、Hermes 等）里发一句：
   ```text
   帮我安装这个 skill：https://github.com/LindaD0710/cn-deck-pipeline
   ```
2. **丢大纲或讲稿给 AI**：直接说「用 `cn-deck-pipeline` 帮我把这份大纲做成一套中文 PPTX」（*可选*：如果有品牌色或喜欢的参考图也可以顺手发给它，不发也能直接出片），AI 会自动写脚本生成成品 `.pptx`。
3. **反复改稿零返工**：老板要换整体配色、改某几页文案，直接让 AI 改数据重跑脚本，几秒钟整套重新出片。

> 最适合：**系列课程课件、发布会 deck、月度/季度复盘汇报**（≥5 页、需要统一视觉、会反复改稿的中文 PPT）。

## 为什么生成的中文 PPT 不会「丑、乱、一股 AI 味」

除了完整的「内容 → 代码 → `.pptx`」生成架构，这个 Skill 还内置了 4 道实战兜底：

- **中文按标点断句**（`scripts/cjk-typeset.js`）：字号服从断句，杜绝 PowerPoint 把「了，」「的。」单独甩到下一行
- **几何防重叠自检**（`scripts/deck-qa.py`）：生成 `.pptx` 后自动检查文字溢出、元素越界和文本块重叠
- **制作备注防泄漏**（`scripts/leak-scan.py`）：自动拦截「超大字号」「箭头淡入」等给设计/剪辑看的说明文字，避免误印在屏幕上
- **反 AI 味审美规范**（`SKILL.md`）：从真实物料取色、删掉 AI 最爱的标题装饰线、用版式比例本身表达论点

详细安装依赖与验证方式见 [INSTALL.md](INSTALL.md)，完整方法论见 [SKILL.md](SKILL.md)。
