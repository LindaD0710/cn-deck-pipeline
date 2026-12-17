# cn-deck-pipeline — 用 AI 写代码批量做系列课件 / 汇报 PPT

不要一页页手拖文本框，用 AI 写代码搭一条**中文 PPT 批量生成管线**：把内容写成数据，交给模板函数统一渲染 `.pptx`。改配色、改文案、加页数，改一行代码就能整套重跑，彻底告别每改一轮就重做一遍的返工。

适用于：**系列课程课件、发布会 deck、月度/季度复盘汇报、需要反复改文案或换配色的中文幻灯片**。

## 解决 4 个用 AI 做中文 PPT 的真实痛点

- **中文断句乱换行**（`scripts/cjk-typeset.js`）：强制按标点断句、字号服从断句，避免 PowerPoint 把「了，」「的。」单独甩到下一行
- **文字溢出与元素重叠**（`scripts/deck-qa.py`）：生成 `.pptx` 后自动做几何边界与文本块重叠自检
- **制作备注误印上屏**（`scripts/leak-scan.py`）：自动扫描并拦截「超大字号」「箭头淡入」等给设计/剪辑看的说明文字
- **版式一股 AI 味**（`SKILL.md`）：内置反模板化审美规则（删标题装饰线、从真实物料取色、用版式比例本身表达论点）

## 怎么安装

在支持 Skill 的 AI 工具（WorkBuddy、Codex、Claude Code、Hermes 等）中直接说：

```text
帮我安装这个 skill：https://github.com/LindaD0710/cn-deck-pipeline
```

详细配置与依赖说明见 [INSTALL.md](INSTALL.md) 与 [SKILL.md](SKILL.md)。
