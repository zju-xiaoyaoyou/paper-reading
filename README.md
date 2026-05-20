<p align="center">
  <h1 align="center">📄 Paper Reading</h1>
  <p align="center"><strong>Claude Code Skill — 论文精读笔记自动生成</strong></p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Claude%20Code-Skill-blue" alt="Claude Code Skill">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License: MIT">
  <img src="https://img.shields.io/badge/language-中文-red" alt="Language: Chinese">
</p>

---

## 简介

`paper-reading` 是一个 [Claude Code](https://claude.ai/code) 的 Skill，将 arxiv 论文 URL 自动转化为结构化的**中文精读笔记** Markdown 文档。

从论文链接到成稿，包含**全文解析 → 参照范例风格 → 图片提取 → 结构化输出**的完整流水线。

### 输出示例

| 参考范例 | 主题 | 会议 |
|----------|------|------|
| [CPiRi](references/CPiRi_ICLR2026.md) | 通道置换不变性的关系交互框架 | ICLR 2026 |
| [MixLinear](references/MixLinear_ICLR2026.md) | 时频双域极致轻量预测 | ICLR 2026 |
| [PHAT](references/PHAT_ICLR2026.md) | 周期异质性感知 Transformer | ICLR 2026 |

> 以上 3 篇为 Skill 自带的参考范例，代表了目标风格。详见 [`references/`](references/)。

---

## 安装

### 前置条件

- 已安装 [Claude Code](https://docs.anthropic.com/en/docs/claude-code)
- Python 3.8+（用于图片转换）
- `pdftotext`（来自 [poppler](https://poppler.freedesktop.org/)，用于 PDF 文本提取）
- `curl`（用于下载论文）

### 安装步骤

```bash
# 1. 克隆或复制到项目的 .claude/skills/ 目录
git clone https://github.com/<your-org>/paper-reading.git
cp -r paper-reading /path/to/your-project/.claude/skills/

# 2. 安装 Python 依赖（用于图片转换）
pip install PyMuPDF
```

安装完成后，在 Claude Code 会话中输入论文链接即可触发。无需额外配置。

---

## 使用方法

### 触发方式

在 Claude Code 会话中说出以下任一关键词即可自动调用：

- "精读论文 https://arxiv.org/abs/2509.22295"
- "帮我做论文笔记"
- "读paper"
- "/paper-reading https://arxiv.org/pdf/2509.22295"

### 工作流概览

```
arxiv URL → 获取论文内容 → 读取参考风格 → 提取图片 → 撰写笔记 → 输出 Markdown
```

| 步骤 | 说明 |
|------|------|
| **Step 1** | 通过 `curl` 下载论文 PDF + LaTeX 源码包，`pdftotext` / 阅读 `.tex` 提取内容 |
| **Step 2** | 通读 `references/` 中的参考范例，把握章节结构、语言风格、公式规范 |
| **Step 3** | 从 LaTeX 源码包的 `Figures/` 提取 PDF 矢量图，用 PyMuPDF 转 PNG |
| **Step 4** | 按「引言→相关工作→模型→实验→总结」结构撰写中文笔记 |
| **Step 5** | 输出到 `paper/<PaperName>_<Venue>.md`，汇报行数与图片获取情况 |

### 图片提取脚本

Skill 自带 `scripts/convert_figures.py`，支持两种模式：

```bash
# 模式 1：批量转换 LaTeX Figures 目录下所有 PDF → PNG
python scripts/convert_figures.py /tmp/paper/source/Figures/ paper/figures/paper/

# 模式 2：从论文 PDF 正文截取指定页面
python scripts/convert_figures.py /tmp/paper/paper.pdf paper/figures/paper/
```

当环境缺少转换工具时，自动降级为描述性占位符。

---

## 笔记风格

生成的笔记遵循以下规范（由参考范例归纳）：

- **中文撰写**，核心术语中英对照（首次出现时）
- **四段式结构**：引言（背景 → 方案 → 贡献）→ 相关工作 → 模型（问题定义 → 框架 → 模块详解）→ 实验（设置 → 结果 → 消融 → 分析）→ 总结（设计原则 → 验证 → 局限）
- **动机优先**：强调"为什么这样设计"而非"公式写了什么"
- **关键数字加粗**：性能提升百分比、排名统计用 `**粗体**` 突出
- **篇幅控制**：~300 行，每个子方向点到要害

---

## 目录结构

```
paper-reading/
├── SKILL.md                        # Skill 工作流定义
├── README.md                       # 本文件
├── references/                     # 参考风格范例（3 篇已发表笔记）
│   ├── CPiRi_ICLR2026.md
│   ├── MixLinear_ICLR2026.md
│   └── PHAT_ICLR2026.md
└── scripts/
    └── convert_figures.py          # PDF 图片批量转 PNG 工具
```

---

## 许可证

本项目采用 [MIT License](LICENSE)。

## 贡献

欢迎贡献！贡献方式：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

以下类型的贡献尤其受欢迎：
- **新的参考范例**：在 `references/` 中添加其他会议/期刊风格的笔记示例
- **工具增强**：改进 `scripts/convert_figures.py`，增加更多图片格式支持
- **多语言**：增加英文或其他语言的撰写规范

## 致谢

- [Claude Code](https://claude.ai/code) — Anthropic 的 AI 编程助手
- 参考范例中的论文作者们

---

<p align="center">
  <sub>Made with ❤️ for AI-assisted paper reading</sub>
</p>
