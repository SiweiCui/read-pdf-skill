---
name: read-pdf
description: 读取 PDF 书籍/论文，支持页码映射、大纲导航、OCR 影印版，自动管理阅读笔记和问答记录
allowed-tools: [Bash, Read, Write, Edit, Glob, Grep, WebSearch]
argument-hint: [page|section|outline|ocr]
---

# PDF 阅读助手

帮助用户高效阅读 PDF 书籍/论文，提取内容，管理笔记和问答。

## 环境与工具路径

Python 虚拟环境用 uv 管理。

**工具路径优先级**（按此顺序查找，使用第一个存在的）：
1. 当前项目的 `tools/` 目录
2. `~/.claude/tools/pdf-tools/`（共享工具）

如果都不存在，先从 `~/.claude/tools/pdf-tools/` 复制到项目 `tools/`，然后使用。

### 首次使用 — 环境初始化

```bash
# 创建虚拟环境（如无 .venv）
uv venv --python 3

# 基础依赖（必装）
uv pip install PyPDF2

# 影印版 PDF 额外依赖（按需）
uv pip install pytesseract pdf2image Pillow
# 系统依赖: sudo apt install tesseract-ocr tesseract-ocr-chi-sim
```

运行时使用 `.venv/bin/python3`。

## 工具速查

| 工具 | 用途 |
|------|------|
| `list_outline.py` | 查看 PDF 大纲/目录，支持关键词搜索 |
| `read_page.py` | 按页码读取，支持印刷页码映射 |
| `read_section.py` | 按章节号/关键词提取整节 |
| `ocr_page.py` | OCR 影印版页面 |

### 通用参数

所有工具接受：
- `--pdf <path>`：PDF 文件路径（必需）
- `--offset N`：前页页数。印刷页码 = PDF 页码 − offset（默认 0）

### list_outline.py — 大纲查询

```bash
# 完整大纲
.venv/bin/python3 <tools_dir>/list_outline.py --pdf <path> [--offset N]

# 按关键词搜索
.venv/bin/python3 <tools_dir>/list_outline.py --pdf <path> "关键词"
```

### read_page.py — 读取页面

```bash
# 按印刷页码（默认）
.venv/bin/python3 <tools_dir>/read_page.py --pdf <path> --offset N 60

# 连续多页
.venv/bin/python3 <tools_dir>/read_page.py --pdf <path> --offset N 60 65

# 按 PDF 页码（访问前页用）
.venv/bin/python3 <tools_dir>/read_page.py --pdf <path> --pdf-page 5
```

如果提取的文本为空，说明是影印版，改用 OCR。

### read_section.py — 读取章节

```bash
# 按章节号
.venv/bin/python3 <tools_dir>/read_section.py --pdf <path> --offset N 2.1

# 按关键词
.venv/bin/python3 <tools_dir>/read_section.py --pdf <path> --offset N "关键词"

# 列出所有章节
.venv/bin/python3 <tools_dir>/read_section.py --pdf <path> --list
```

### ocr_page.py — OCR 影印版

```bash
# OCR 指定页面（中文+英文）
.venv/bin/python3 <tools_dir>/ocr_page.py --pdf <path> --lang eng+chi_sim 60 65

# 查看可用语言
.venv/bin/python3 <tools_dir>/ocr_page.py --list-langs
```

## 初始配置流程

第一次在项目中使用时，按以下步骤设置：

1. **确认工具可用** — 检查 `tools/` 或 `~/.claude/tools/pdf-tools/`，必要时安装依赖
2. **确认 PDF 路径** — 检查当前目录的 PDF 文件，或请用户指定路径
3. **解析大纲** — 运行 `list_outline.py` 获取大纲，了解 PDF 结构
4. **确定 offset** — 对比用户看到的页码与 PDF 实际页码，确定 offset 值：
   - 论文通常无前页 → offset = 0
   - 教材通常有目录/前言等前页 → offset = 前页页数（如正文从 PDF p.35 开始则 offset = 34）
5. **检查文本可提取性** — 读取正文第一页，如果无文本输出，说明是影印版，需要 OCR
6. **确认笔记文件名** — 询问用户："笔记文件叫什么名字？"
   - 论文：默认 `<论文简称>-notes.md`
   - 教材：默认按章节分文件 `ChapterN.md`

## 阅读流程

当用户要求读取页面/章节时：

1. **确定目标** — 根据用户输入决定使用哪个工具
   - "第60页" / "60-65页" → `read_page.py`
   - "第2.1节" / "Bell不等式那节" → `read_section.py`
   - 输出时同时显示印刷页码和 PDF 页码
2. **执行提取** — 运行对应工具
3. **检查结果** — 如果文本为空或乱码，提示用户是否需要 OCR
4. **内容呈现** — 用中文总结内容：
   - 所属章节和主题
   - 核心概念和关键公式（LaTeX 语法：`$...$` 行内，`$$...$$` 独立行）
   - 与前后文的关联
   - 重要结论用引用块 `>` 标出
5. **询问笔记** — 总结完毕后**必须询问**："需要把这段内容记录到笔记中吗？"
   - 如果当前目录没有笔记文件，先询问用户笔记文件名
   - 如果用户说"不用"，则跳过

## 笔记格式

笔记文件为 Markdown 格式。建议结构：

```markdown
# <书名> 阅读笔记

## <章节标题>

### <小节标题>（pp.<起止页码>）

<内容总结：中文为主，关键术语保留英文，公式用 LaTeX>

> 重要结论或公式引用块

- 要点列表

#### Q&A

> **Q:** <用户的问题>
>
> **A:** <回答>
```

## 问答记录规则

1. 用户在阅读过程中的提问，**默认**需要记录到笔记中
2. **除非**用户明确说"这个不用记"、"不用记录"等
3. 记录位置：在对应小节内容下方找到或创建 `#### Q&A` 块
4. 每个问答格式：
   ```
   > **Q:** <问题>
   >
   > **A:** <回答>
   ```
5. 多个问答按时间顺序排列，空行分隔
6. 记录完毕后告知用户记录的位置（文件名、小节）

## 注意事项

- PDF 中数学符号通过 PyPDF2 提取可能失真，检查并还原正确的符号
- 笔记用中文撰写，关键术语首次出现时标注英文原文
- 公式统一使用 LaTeX 语法
- 对同一个 PDF，offset 在整个会话中保持不变
- 如果 PDF 大纲为空（没有书签/目录），告知用户并用 `read_page.py` 按页码读取
- 对于包含大量公式的页面，PyPDF2 提取效果可能很差，建议用 OCR
