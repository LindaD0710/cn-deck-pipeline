# 安装说明

## 一、放到技能目录

把整个 `cn-deck-pipeline` 文件夹解压到：

| 平台 | 路径 |
|---|---|
| macOS / Linux | `~/.claude/skills/cn-deck-pipeline/` |
| Windows | `%USERPROFILE%\.claude\skills\cn-deck-pipeline\` |

解压后应该是这个结构（注意 `SKILL.md` 要直接在 `cn-deck-pipeline/` 下，不能多一层）：

```
~/.claude/skills/cn-deck-pipeline/
├── SKILL.md
├── 安装说明.md
└── scripts/
    ├── cjk-typeset.js
    ├── deck-qa.py
    └── leak-scan.py
```

重开 Claude Code 即可。技能名：**cn-deck-pipeline**

---

## 二、依赖

三个脚本各自需要的东西，**用到哪个装哪个**：

```bash
# 生成 PPTX（cjk-typeset.js 配套）
npm install pptxgenjs

# 几何自检（deck-qa.py）
pip install python-pptx

# 代码绘制插画
pip install Pillow

# 泄漏扫描（leak-scan.py）——只用标准库，无需安装
```

**Python 版本**：`deck-qa.py` 与 `leak-scan.py` 兼容 3.9+。

---

## 三、字体

方法论里默认用**思源黑体**（Source Han Sans，开源免费）配 **Georgia**（数字/编号/引号）。

字体名只是写进 PPTX 的一个字符串，**渲染发生在打开文件的那台机器上**。所以：

- 出片的机器必须装有对应字体，否则会回退成系统默认，版面会走样
- 若目标机器只有系统字体，把生成脚本里的 `FONT` 常量改成 **PingFang SC**（macOS 自带）或 **微软雅黑**（Windows 自带）——只改一处，全部重新生成即可

---

## 四、快速验证装好了

```bash
# 断行引擎
node -e "const T=require(process.env.HOME+'/.claude/skills/cn-deck-pipeline/scripts/cjk-typeset.js')({pxPerPt:2});
const r=T.RT('团队已经在用 AI 了，你先别慌',1180,360,88,46,'231916','EF7D1B');
console.log(r.size+'pt', T.wrapLines('团队已经在用 AI 了，你先别慌',1180,r.size).map(l=>l.map(x=>x.c).join('')));"
```

正确输出：

```
56pt [ '团队已经在用 AI 了，', '你先别慌' ]
```

断在逗号后就对了。若断成 `团队已经在用 AI` / `了，你先别慌`，说明没走这个引擎。

```bash
# 泄漏扫描（拿任意 js 试）
python3 ~/.claude/skills/cn-deck-pipeline/scripts/leak-scan.py 你的build.js
```

---

## 五、版本

v1.0 · 2026-08-03
提炼自真实系列课程课件与商业汇报项目：8 份系列 PPTX、50+ 张代码绘制插画、多轮文案与配色迭代。
