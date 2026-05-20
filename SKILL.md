---
name: paper-reading
version: 1.0.0
description: "论文精读笔记生成。当用户要求精读论文、撰写论文笔记、读paper、做论文汇报材料时使用。将 arxiv 论文转化为结构化的中文精读笔记 markdown 文档。"
metadata:
  paper_dir: "paper/"
---

# Paper Reading — 论文精读笔记生成

将 arxiv 论文 URL 转化为结构化的中文精读笔记，输出到 `paper/` 目录。

## Skill 目录结构

```
paper-reading/
├── SKILL.md                    # 本文件 — 工作流定义
├── references/                 # 参考风格示例（3 篇已发布笔记）
│   ├── CPiRi_ICLR2026.md
│   ├── MixLinear_ICLR2026.md
│   └── PHAT_ICLR2026.md
└── scripts/
    └── convert_figures.py      # PDF 图片批量转 PNG 工具
```

## 核心流程

```
arxiv URL → 获取论文内容 → 读取参考风格 → 撰写笔记 → 处理图片 → 输出 markdown
```

## Step 1: 获取论文内容

### 1.1 从 arxiv 获取摘要页

```bash
curl -sL "https://arxiv.org/abs/<paper-id>" | head -200
```

解析 meta 标签获取：标题、作者、摘要、提交日期、会议/期刊归属。

### 1.2 下载 PDF 和 LaTeX 源码包

```bash
mkdir -p /tmp/<paper-name>
curl -sL "https://arxiv.org/pdf/<paper-id>" -o /tmp/<paper-name>/paper.pdf
curl -sL "https://arxiv.org/src/<paper-id>" -o /tmp/<paper-name>/source.tar.gz
mkdir -p /tmp/<paper-name>/source
tar -xzf /tmp/<paper-name>/source.tar.gz -C /tmp/<paper-name>/source/
```

### 1.3 提取论文文本

**方式 A — pdftotext（推荐，保留排版结构）：**
```bash
pdftotext -layout /tmp/<paper-name>/paper.pdf /tmp/<paper-name>/paper.txt
```

**方式 B — 阅读 LaTeX 源码（更精确，推荐补充使用）：**
先读 `main.tex` 了解整体结构，再逐个阅读 `Sections/` 下的 tex 文件。重点关注：
- `Introduction.tex` — 研究背景、动机、贡献
- `Related-Works.tex` — 相关工作
- `Methodology.tex` 或 `Model.tex` — 模型设计
- `Experiments.tex` — 实验设置、结果、消融
- `Conclusion.tex` — 总结、局限性

**方式 C — WebFetch 兜底**：当 curl 被网络策略阻止时，使用 WebFetch 工具获取 arxiv 摘要页。

## Step 2: 读取参考风格

**优先读取 Skill 自带的参考范例**（位于 `${SKILL_DIR}/references/`），它们代表了目标风格：

```bash
ls ${SKILL_DIR}/references/
# CPiRi_ICLR2026.md  MixLinear_ICLR2026.md  PHAT_ICLR2026.md
```

至少通读其中 **2 篇**，把握风格后再动笔。

如果用户项目的 `paper/` 目录下还有更多笔记，也一并参考以感知项目特定的写作习惯：

```bash
ls paper/*.md
```

核心风格要点（从参考笔记归纳）：

- **标题格式**：`# <PaperName>(<Venue-Year>)`，如 `# CPiRi(ICLR-2026)`
- **头部信息**：论文链接、源码仓库（用 `>` 引用块）
- **章节结构**：
  - `## 引言` → 研究背景 + 本文提出的XXX框架 + 主要贡献
  - `## 相关工作` → 按子方向分节，每个方向：代表方法 + 局限性 + 与本文关系
  - `## 模型` → 问题定义 + 框架总览 + 各模块详细设计 + 理论基础（如有）
  - `## 实验` → 实验设置 + 主要结果 + 消融研究 + 探索性分析
  - `## 总结` → 核心贡献与设计原则 + 实验验证与关键特性 + 局限性与未来工作
- **写作语言**：中文
- **关键术语**：中文叙述 + 英文原文附注，如"通道依赖 (Channel-Dependent, CD) 模型"
- **数学公式**：行内 `$...$`，块级 `$$...$$`
- **图片**：用飞书云空间链接或 PDF 内页引用
- **强调手法**：用 `**粗体**` 标记核心概念、关键洞察、重要结论
- **列表**：用 `-` 分层展开，关键对比用冒号引导
- **表格**：用于实验结果对比、组件消融等结构化数据

## Step 3: 提取与处理图片

按以下优先级尝试获取论文图片：

### 3.1 检查 LaTeX 源码中的图文件

```bash
ls /tmp/<paper-name>/source/Figures/
```

LaTeX 源码包中通常包含论文插图（多为 PDF 矢量图，偶有 PNG/JPG）。

### 3.2 用 PyMuPDF 批量转换 PDF 图为 PNG（主力方案）

LaTeX 源码包中的图多为 PDF 矢量格式，无法直接在 Markdown 中展示。**PyMuPDF (fitz) 是最可靠的 Python 转换方案**。

使用 Skill 自带的转换脚本：

```bash
# 先确保安装 PyMuPDF
pip install PyMuPDF

# 批量转换 LaTeX Figures 目录下所有 PDF → PNG
python ${SKILL_DIR}/scripts/convert_figures.py \
    /tmp/<paper>/source/Figures/ \
    paper/figures/<paper>/

# 也可以从 PDF 正文截取指定页面
python ${SKILL_DIR}/scripts/convert_figures.py \
    /tmp/<paper>/paper.pdf \
    paper/figures/<paper>/
```

> **⚠️ Windows 注意**：MSYS2 环境下的 `python3` 可能是 Windows Store 的空壳（exit code 49），应使用 `python`（Anaconda 路径）。

### 3.3 从 PDF 正文中截取页面（当 LaTeX 源码无对应图时）

```bash
# 方式 A — pdftoppm（poppler 工具链）
pdftoppm -png -r 200 -f <page> -l <page> paper.pdf figures/page

# 方式 B — PyMuPDF 截取整页
python -c "
import fitz
doc = fitz.open('paper.pdf')
page = doc[<page>-1]
pix = page.get_pixmap(dpi=200)
pix.save('figures/page_<page>.png')
"
```

### 3.4 其他转换工具（按可用性选择）

```bash
pdftocairo -png -r 200 figure.pdf figure.png    # poppler 系列
convert -density 200 figure.pdf figure.png       # ImageMagick
```

### 3.5 兜底方案 — 占位符

当以上所有方式均不可用时，使用描述性占位符：
```markdown
![图片描述](https://arxiv.org/pdf/<paper-id> Page <N> Figure <M>)
```

## Step 4: 撰写精读笔记

### 4.1 笔记结构模板

```markdown
# <PaperName>(<Venue-Year>)

> 论文链接: https://arxiv.org/pdf/<paper-id>
>
> 源码仓库: <github-link>（如有）

## 引言

### 研究背景
...问题背景、现有方法困境、核心挑战...

### 本文提出的XXX框架
...核心设计理念，分两大模块展开...

### 主要贡献
1. ...
2. ...
3. ...
4. ...

## 相关工作

### 方向一
- 代表方法与进展
- 关键局限性
- 与本文的关系

### 方向二
...

## 模型

### 问题定义
形式化定义 + 数学符号表

### 框架总览
架构图 + 两阶段/三阶段概述

### 模块一：XXX
详细设计 + 公式 + 动机

### 模块二：XXX
详细设计 + 公式 + 动机

### 理论基础（如有）
定理 + 证明思路

## 实验

### 实验设置
- 数据集
- 评估指标
- 基线模型
- 实现细节

### 主要结果
- 对比实验
- 关键数字指标（加粗突出）

### 消融研究
- 组件消融
- 设计选择验证

### 探索性分析
- 可视化
- 效率分析
- 超参数敏感性

## 总结

### 核心贡献与设计原则
两大基本原则的凝练

### 实验验证与关键特性
SOTA性能 + 鲁棒性 + 泛化性 + 效率

### 局限性与未来工作
```

### 4.2 撰写要点

- **引言核心**：说清楚"为什么现有方法不行 → 本文怎么解决 → 效果如何"这条故事线
- **模型核心**：公式不是重点，**设计动机和直觉**才是重点；每个模块解释"为什么这样设计"而非"公式写了什么"
- **实验核心**：关键数字用粗体标注，与最强基线对比的百分比提升必须写明
- **总结核心**：将模型提炼为 2-3 个核心设计原则，概述实验亮点，客观讨论局限
- **逻辑铺陈**：延续参考笔记的写法——先诊断问题（现有方法哪里不行），再引出方案（本文怎么解决），最后验证（实验证明什么）
- **避免流水账**：不逐段翻译摘要，要按逻辑脉络重新组织

## Step 5: 输出

将笔记写入 `paper/` 目录：

```bash
# 文件命名：<PaperShortName>_<VenueYear>.md
# 如 Aurora_ICLR2026.md
```

完成后向用户汇报：文件路径、行数、图片获取情况（成功/占位符数量）。

## 关键原则

- **不要浅读**：必须读完论文全文（含附录关键部分），而非仅读摘要和结论就动笔
- **不要直接翻译**：用中文重新组织逻辑，紧扣"问题-方案-验证"主线
- **术语处理**：核心术语首次出现时中英对照，后续用中文简称
- **图片优先**：优先从 LaTeX 源码包获取矢量图，其次从 PDF 截取，最后才用占位符
- **数字标注**：关键性能提升百分比、排名统计等用粗体突出
- **收敛篇幅**：控制在约 300 行，避免过度展开；每个子方向点到要害即可
