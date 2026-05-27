# read-pdf — Claude Code PDF 阅读技能

让 Claude Code 帮你阅读 PDF 书籍和论文，支持大纲导航、页码映射、OCR 影印版识别，自动管理阅读笔记和问答记录。

## 功能

- **大纲导航** — 查看 PDF 目录结构，按章节号或关键词定位
- **页码映射** — 自动处理前页偏移，让印刷页码与 PDF 页码对应
- **按页/按节读取** — 支持指定页码范围或按章节提取
- **OCR 影印版** — 对扫描版 PDF 进行中文+英文 OCR
- **笔记管理** — 自动整理阅读笔记，记录问答

## 仓库结构

```
read-pdf/
├── SKILL.md           # Claude Code 技能定义
├── scripts/           # Python 工具脚本
│   ├── list_outline.py
│   ├── read_page.py
│   ├── read_section.py
│   └── ocr_page.py
└── README.md
```

## 安装

### 1. 安装技能

将 `SKILL.md` 放入 Claude Code 的技能目录：

```bash
mkdir -p ~/.claude/skills/read-pdf
cp SKILL.md ~/.claude/skills/read-pdf/
```

### 2. 安装工具脚本

两种方式任选其一：

**方式 A — 项目级**（推荐，每个项目独立）：
```bash
cp scripts/*.py /path/to/your-project/tools/
```

**方式 B — 全局共享**：
```bash
mkdir -p ~/.claude/tools/pdf-tools
cp scripts/*.py ~/.claude/tools/pdf-tools/
```

### 3. 安装 Python 依赖

```bash
# 创建虚拟环境
uv venv --python 3

# 基础依赖（必装）
uv pip install PyPDF2

# 影印版 PDF 额外依赖（按需）
uv pip install pytesseract pdf2image Pillow

# 系统依赖（OCR 时需要）
sudo apt install tesseract-ocr tesseract-ocr-chi-sim
```

## 使用

在 Claude Code 中直接输入 `/read-pdf` 即可激活技能。技能激活后：

```
# 查看 PDF 大纲
/read-pdf outline

# 读取第 60 页
/read-pdf 60

# 读取 60-65 页
/read-pdf 60-65

# 按章节号读取
/read-pdf 2.1

# 对影印版页面进行 OCR
/read-pdf ocr 60 65
```

常见使用场景：在包含 PDF 文件的项目目录中，Claude 会自动检测 PDF 并引导你完成配置。

## 依赖

| 包 | 用途 | 必需 |
|---|---|---|
| PyPDF2 | 文本 PDF 读取 | 是 |
| pytesseract | OCR 引擎 | 影印版需要 |
| pdf2image | PDF 转图片 | 影印版需要 |
| Pillow | 图像处理 | 影印版需要 |
| tesseract-ocr | 系统 OCR 支持 | 影印版需要 |

## 许可

MIT
