# 软件概要设计文档 Skill

**[English](README.md) | 简体中文**

根据需求、现有代码或已有文档编写、修订和评审软件概要设计（HLD）。新建完整概要设计默认交付 Word（.docx）。如需 Markdown，可指定“仅生成 Markdown”或“同时生成 Markdown 和 Word”。只有需求、还没建工程也能用。

## 指定参考文档路径

```text
/software-design-doc
参考模板 "D:\设计资料\项目 A\概要设计.docx"，基于当前工程编写日志模块的概要设计。
```

```text
/software-design-doc
参考模板 "docs/参考设计.doc"，为现有工程设计日志导出功能。
用户可选择时间范围，导出压缩包，失败时显示原因。
```

相对路径从调用 Skill 时的工作目录解析。路径需要在执行环境中可读。Skill 会先运行 `scripts/extract_ref_style.py` 提取参考文档的页边距、中英文字体、字号、主题色与表格样式（输出 `style-profile.json` 及配套图表主题），再按目标工程重画图表并逐页对照验收。详见[参考文档工作流程](references/reference-design.md)。

## 看看输出效果

假设已知配置写入失败时会沿用旧值，文档会直接写“写入失败时，配置服务继续使用上一次保存的配置”。如果需求没有规定失败后的行为，就把这个问题留给评审。

[中文改写示例](references/document-rules.md#editing-pass) · [总体架构图](references/diagram-standards.md#logical-architecture) · [处理流程图](references/diagram-standards.md#flowchart)

同一份配置变更需求默认推荐用 `scripts/render_diagram.py` 从 JSON 规格直接生成网格对齐的 SVG（[架构图示例](examples/diagrams/components.svg)、[泳道流程图示例](examples/diagrams/activity.svg)），自动继承参考文档配色与中文字体栈；需要正式 UML 或复用已有源文件时，也可搭配生成的主题文件使用 PlantUML 或 Mermaid。

## 工作模式

- **需求驱动 / Greenfield（绿地项目）**：只有需求，没有代码，甚至没有项目工程目录。直接根据需求从 0 生成概要设计。
- **代码驱动 / Brownfield（棕地项目）**：已有代码，但概要设计缺失或过时。根据现有实现反向恢复软件架构。
- **Hybrid（混合模式）**：同时存在需求和代码，结合两者生成设计，并检查需求遗漏、实现偏差和架构漂移。
- **Review-only（仅审查）**：只审查已有的软件架构或概要设计，不强制重新生成整份文档。

## 安装 Skill（Claude Code / Pi）

### Claude Code

个人级安装：

```bash
git clone https://github.com/smallfishworld/software-design-doc-skill.git
mkdir -p ~/.claude/skills/software-design-doc
cp -r software-design-doc-skill/* ~/.claude/skills/software-design-doc/
```

项目级安装：

```bash
mkdir -p .claude/skills/software-design-doc
cp -r /path/to/software-design-doc-skill/* .claude/skills/software-design-doc/
```

启动 Claude Code 后可直接调用 `/software-design-doc`。

### Pi

将仓库目录放入 Pi 读取的 skills 目录（用户级 `~/.pi/agent/skills/software-design-doc/` 或项目级 `.pi/skills/software-design-doc/`，以你当前 Pi 配置为准），或直接让 Pi 读取该目录下的 `SKILL.md` 执行四阶段流水线即可。

> 对于全新项目，安装 Skill 不要求先建好目标代码工程；可以在任意目录调用并传入外部需求文档。

## 各平台绘图与文档工具安装（Windows / Linux 服务器 / macOS）

### 先看哪些是必需的

| 工具 | 是否必需 | 用途 | 适用 Agent |
| --- | --- | --- | --- |
| **Python 3.9+** | 必需 | 运行内置 `extract_ref_style.py`、`render_diagram.py`、`validate_docx.py`、`check_environment.py` | Claude Code / Pi |
| **`python-docx`** | 生成 `.docx` 时推荐 | 直接读写 Word 文档并精确设置 `w:rFonts` 四槽位与 `w:sz`/`w:szCs` | Claude Code / Pi |
| **中文字体** | **Linux 服务器强烈推荐** | 避免渲染图或转 PDF 时中文变空白/方块（macOS/Windows 自带） | Claude Code / Pi |
| **SVG 转 PNG 工具**（`rsvg-convert` / `cairosvg`） | 可选（推荐） | 将 SVG 转为高分辨率 PNG，兼容旧版 Word / LibreOffice | Claude Code / Pi |
| **LibreOffice + poppler（`pdftoppm` / `pdftotext`）** | 可选（推荐） | 供 `scripts/preview_docx.py` 逐页预览 DOCX 与索引图题 | Claude Code / Pi |
| **Mermaid CLI（`mmdc`）** | 可选 | 仅在需要渲染 `.mmd` 简单时序/状态图时安装；无浏览器依赖的 `render_diagram.py` 已覆盖架构图/流程图 | Claude Code / Pi |
| **PlantUML + Java + Graphviz（`dot`）** | 可选 | 仅在需要渲染 `.puml` 正式 UML 组件/部署/活动图时安装 | Claude Code / Pi |

> **核心原则**：想让 Claude Code 或 Pi 在任意环境稳稳画出协调美观的中文架构图和流程图，**首选内置的 `scripts/render_diagram.py`（纯标准库，零外部依赖）**。只有需要正式 UML 或复用旧 `.mmd`/`.puml` 时，才需要装 Mermaid / PlantUML。

### macOS（Homebrew）

```bash
# 1. 文档与 SVG->PNG 基础工具（推荐）
python3 -m pip install --user python-docx
brew install librsvg libreoffice poppler

# 2. 可选：Mermaid CLI（如需渲染 .mmd）
brew install node
npm install -g @mermaid-js/mermaid-cli

# 3. 可选：PlantUML + Graphviz（如需渲染 .puml）
brew install openjdk graphviz plantuml
```

macOS 自带 `PingFang SC`、`Hiragino Sans GB` 等中文字体，通常无需额外安装。

### Linux 服务器（Ubuntu / Debian 无头环境）

```bash
# 1. Python、中文字体、SVG->PNG 与 DOCX 逐页预览（强烈推荐）
sudo apt-get update
sudo apt-get install -y python3 python3-pip fontconfig fonts-noto-cjk \
  librsvg2-bin libreoffice poppler-utils
python3 -m pip install --user python-docx

# 刷新字体缓存（关键：否则图/PDF 可能识别不到中文字体）
fc-cache -fv
fc-list :lang=zh | head

# 2. 可选：Mermaid CLI（无桌面服务器需 Chromium 依赖）
# 若已有 Node.js >= 18：
npm install -g @mermaid-js/mermaid-cli
# 无 GUI 服务器运行 mmdc 时，若报沙箱/启动错误，准备 puppeteer-config.json：
# { "executablePath": "/usr/bin/chromium", "args": ["--no-sandbox", "--disable-setuid-sandbox"] }
# 然后通过 mmdc -p puppeteer-config.json 或设置环境变量 MMDC_PUPPETEER_CONFIG 使用

# 3. 可选：PlantUML + Java + Graphviz
sudo apt-get install -y openjdk-17-jre-headless graphviz plantuml
# 或手动下载 plantuml.jar 后设置环境变量：
# export PLANTUML_JAR=/opt/tools/plantuml.jar
```

CentOS / Rocky / AlmaLinux 可用 `dnf install -y google-noto-sans-cjk-fonts librsvg2-tools libreoffice poppler-utils graphviz java-17-openjdk-headless` 替代对应包。

### Windows（PowerShell）

```powershell
# 1. 基础 Python 与 python-docx（推荐）
winget install -e --id Python.Python.3.12
python -m pip install --user python-docx

# 2. 可选：DOCX 预览（已装 Microsoft Word 可直接用；否则装 LibreOffice）
winget install -e --id TheDocumentFoundation.LibreOffice

# 3. 可选：Mermaid CLI（如需渲染 .mmd）
winget install -e --id OpenJS.NodeJS.LTS
npm install -g @mermaid-js/mermaid-cli

# 4. 可选：PlantUML + Java + Graphviz（如需渲染 .puml）
winget install -e --id EclipseAdoptium.Temurin.17.JDK
winget install -e --id Graphviz.Graphviz
# 下载 plantuml.jar 后设置环境变量：
setx PLANTUML_JAR "C:\tools\plantuml.jar"
```

Windows 自带 `Microsoft YaHei`、`SimHei`、`SimSun` 等中文字体，SVG 转 PNG 若未装 `librsvg`，也可以用 `python -m pip install --user cairosvg` 或直接用 Edge/Chrome 无头模式截图替代。

### 安装后一键自检

```bash
python3 scripts/check_environment.py --scope diagrams --scope docx
python3 -m unittest discover -s tests -v
```

输出中看到 `[OK] cjk-fonts` 和 `[OK] python-docx` 即可稳定产出中文 Word 文档与 `render_diagram.py` 矢量图；`plantuml` / `mmdc` / `soffice` 均为可选增强项，未安装也不阻塞核心流程。

## 使用示例

### 示例 1：完全没有代码和工程目录

```text
/software-design-doc
这是一个全新的项目，目前没有任何源代码，也没有项目工程骨架。
请读取 requirements.docx，根据需求从 0 生成中文软件概要设计。
所有架构、模块和接口方案都视为设计决策，并明确列出假设和待确认项。
```

### 示例 2：按完整样稿设计新增功能

```text
/software-design-doc
以 docs/参考概要设计.docx 为样稿，为现有工程新增本地日志导出功能。
支持选择时间范围，压缩导出日志，失败时告知原因。
```

### 示例 3：只做架构审查

```text
/software-design-doc
只审查当前软件架构，指出模块耦合、依赖方向、循环依赖和职责划分问题，
暂时不要生成完整概要设计文档。
```

更多示例见 `examples/example-request.md`。

## 仓库结构

```text
software-design-doc-skill/
├── SKILL.md
├── README.md
├── README.zh-CN.md
├── references/
│   ├── architecture-analysis.md
│   ├── reference-design.md
│   ├── document-rules.md
│   ├── platform-profiles.md
│   ├── diagram-standards.md
│   ├── diagram-guide.md
│   ├── tool-integration.md
│   └── docx-template.md
├── examples/
│   ├── diagrams/
│   │   ├── components.json / .svg / .puml
│   │   └── activity.json / .svg / .puml
│   └── example-request.md
├── scripts/
│   ├── extract_ref_style.py
│   ├── render_diagram.py
│   ├── validate_docx.py
│   ├── preview_docx.py
│   └── check_environment.py
└── tests/
    ├── test_diagrams.py
    ├── test_reference.py
    ├── test_skill.py
    └── test_style_and_diagrams.py
```

## 四阶段构建与校验流水线

1. **提取参考基线**：有参考 `.docx` 时先跑 `python3 scripts/extract_ref_style.py "<ref.docx>" -o work/style-profile.json --emit-theme-dir work/themes`。
2. **统一视觉出图**：架构图与泳道流程图优先用 `python3 scripts/render_diagram.py fig.json -o out/fig.svg --style-profile work/style-profile.json`；需 Mermaid / PlantUML 时加载 `work/themes/` 下生成的主题文件。
3. **填充目标 DOCX**：基于参考稿副本写入正文和图表，严格同步 `w:rFonts` 四槽位（含 `eastAsia`）与 `w:sz`/`w:szCs`。
4. **机器校验与逐页预览**：运行 `python3 scripts/validate_docx.py out.docx --strict-tables --scan-placeholders --reference-style work/style-profile.json`，再用 `scripts/preview_docx.py` 或 Word 逐页检查。

## 当前状态

欢迎使用真实项目验证，尤其欢迎以下场景的反馈：

- 只有需求、没有代码的从 0 概要设计
- 公司软件概要设计 Word 模板适配
- Embedded Linux / RTOS / MCU 项目
- 后端、Web、桌面软件
- 现有代码架构逆向
- Word / DOCX 自动生成流程
