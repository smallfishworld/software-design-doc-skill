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

相对路径从调用 Skill 时的工作目录解析。路径需要在执行环境中可读。完整样稿中的章节、正文、表格、架构图和流程图都会作为排版参考。也可以指定“架构图参考图 3-1，流程图参考图 4-2”。Skill 会按目标工程重画并逐页对照，另存为新的 DOCX。详见[参考文档工作流程](references/reference-design.md)。

## 看看输出效果

假设已知配置写入失败时会沿用旧值，文档会直接写“写入失败时，配置服务继续使用上一次保存的配置”。如果需求没有规定失败后的行为，就把这个问题留给评审。

[中文改写示例](references/document-rules.md#editing-pass) · [总体架构图](references/diagram-standards.md#logical-architecture) · [处理流程图](references/diagram-standards.md#flowchart)

同一份配置变更需求有两种看法。看调用关系可用上面的逻辑架构图，检查组件归属可看 [PlantUML 组件图](examples/diagrams/components.svg)。只关心处理结果可看流程图，核对每一步由谁执行可看 [PlantUML 泳道图](examples/diagrams/activity.svg)。

## 工作模式

- **需求驱动 / Greenfield（绿地项目）**：只有需求，没有代码，甚至没有项目工程目录。直接根据需求从 0 生成概要设计。
- **代码驱动 / Brownfield（棕地项目）**：已有代码，但概要设计缺失或过时。根据现有实现反向恢复软件架构。
- **Hybrid（混合模式）**：同时存在需求和代码，结合两者生成设计，并检查需求遗漏、实现偏差和架构漂移。
- **Review-only（仅审查）**：只审查已有的软件架构或概要设计，不强制重新生成整份文档。

先按用户要完成的操作拆解需求，再找对应模块。分析已有代码时，先说明整个工程的架构和依赖方向。只写到概要设计层级，工程搭建、详细设计和编码另行处理。

## Claude Code 安装

### 安装为个人 Skill

```bash
git clone https://github.com/smallfishworld/software-design-doc-skill.git
mkdir -p ~/.claude/skills/software-design-doc
cp -r software-design-doc-skill/* ~/.claude/skills/software-design-doc/
```

然后启动 Claude Code，可直接调用：

```text
/software-design-doc
```

当用户需求与这个 Skill 的描述匹配时，Claude Code 也可以自动发现并使用它。

### 安装为项目级 Skill

```bash
mkdir -p .claude/skills/software-design-doc
cp -r /path/to/software-design-doc-skill/* .claude/skills/software-design-doc/
```

如果某个项目需要自己的设计规则、Word 模板或公司规范，建议使用项目级安装。

> 注意：对于一个全新项目，“安装 Skill”并不意味着必须先创建目标软件工程。你可以在任意工作目录中调用 Skill，并指定外部需求文档，让它直接从 0 完成概要设计。

## 使用示例

### 示例 1：完全没有代码和工程目录

```text
/software-design-doc
这是一个全新的项目，目前没有任何源代码，也没有项目工程骨架。
请读取 requirements.docx，根据需求从 0 生成中文软件概要设计。
所有架构、模块和接口方案都视为设计决策，并明确列出假设和待确认项。
```

### 示例 2：已有代码工程

```text
/software-design-doc
分析当前代码工程，根据现有实现生成软件概要设计文档。
```

### 示例 3：需求 + 代码

```text
/software-design-doc
同时分析需求文档和当前代码，生成中文软件概要设计，
并检查需求未实现、代码无需求来源和架构漂移问题。
如果存在 docs/company-template.docx，则使用公司模板。
```

### 示例 4：按完整样稿设计新增功能

```text
/software-design-doc
以 docs/参考概要设计.docx 为样稿，为现有工程新增本地日志导出功能。
支持选择时间范围，压缩导出日志，失败时告知原因。
```

### 示例 5：只做架构审查

```text
/software-design-doc
只审查当前软件架构，指出模块耦合、依赖方向、循环依赖和职责划分问题，
暂时不要生成完整概要设计文档。
```

更多示例见 `examples/example-request.md`。

## 文档格式

章节、字体、表格和图示以提供的参考文档和明确的公司要求为准。增量修改沿用已确认的原稿。若上次停在 Markdown，可要求从现有草稿继续完成 Word。

## 可选工具集成

Skill 本身不依赖任何 MCP（Model Context Protocol，模型上下文协议）服务器。环境允许时，可以使用以下工具增强能力：

- CodeGraph 或类似代码智能工具：分析调用关系、依赖关系和架构边界
- Mermaid 和 PlantUML 可在同一份文档中按图选用，见[选型指南](references/diagram-guide.md#choose-per-figure)
- DOCX MCP、`python-docx`、Microsoft Word 自动化等：直接生成或编辑 Word 文档
- Pandoc：在需要 Markdown-first 工作流时将 Markdown 转换为 DOCX

详细降级和工具选择规则见 `references/tool-integration.md`。

## 内网 / 离线环境检查

可以运行：

```bash
python3 scripts/check_environment.py
```

这个脚本只检查可选的本地增强工具。核心的需求驱动概要设计流程不依赖 CodeGraph、PlantUML、Pandoc 或互联网连接。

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
│   └── example-request.md
├── scripts/
│   ├── preview_docx.py
│   ├── validate_docx.py
│   └── check_environment.py
└── tests/
    ├── test_diagrams.py
    ├── test_reference.py
    └── test_skill.py
```

## 设计原则

概要设计文档应该描述“已经确认的事实”和“明确提出的设计”，而不是把模型猜测包装成事实。

分析过程中会区分：

- `[REQ]`：来自需求的已确认事实
- `[CODE]`：来自代码、配置或构建文件的已确认事实
- `[DOC]`：来自已有项目文档的事实
- `[DESIGN]`：概要设计阶段提出的方案
- `[ASSUMPTION]`：为了继续设计而引入、但仍需确认的假设
- `[TODO]`：尚未解决或需要人工决策的问题

对于 Greenfield 新项目，需求是事实基线，而软件架构和模块方案都应被明确视为“拟设计方案”，直到代码真正实现。

Skill 默认强调：高内聚、低耦合、依赖关系清晰、模块职责明确、接口简单稳定，并尽量让文档反映真实项目，而不是套用教科书模板。

## 评审与交付行为

- 先区分需求驱动、代码驱动或混合输入，再选择生成、增量更新或仅评审。
- 仅评审输出按影响排序的问题，包含位置、证据、影响、修正建议及覆盖范围；不强制生成 Word。
- 工具检查按交付物选择范围，脚本路径相对于 Skill 安装位置，不依赖当前项目目录。
- 看模块依赖和判断分支时先用 Mermaid。评审组件接口、部署边界、跨角色交接或并行汇合时先用 PlantUML。先遵循用户指定的工具和交付要求，图太挤时先精简，再考虑换工具。
- 所有概要设计图先按 [图表规范](references/diagram-standards.md) 确定视图类型、抽象层级、元素、边界、关系语义、图例和版式，并通过审查门禁；渲染成功不代表架构表达规范。
- `.puml` / `.mmd` 是权威可编辑源；统一优先生成 SVG，Markdown 使用相对路径引用 SVG，DOCX 在验证兼容后插入 SVG，否则使用高分辨率 PNG。Word 中的 SVG 只提供矢量缩放和有限图形编辑，不等于可以编辑 PlantUML/Mermaid 语义。
- 版本检查成功不代表实际渲染成功。Linux 无法渲染 Mermaid 时保留 `.mmd` 和 Windows 命令；缺少图的 Word 标为待补图草稿。
- 交付前对照样稿检查文件内容、图表和实际页面排版。

可按范围检查环境（脚本需要 Python 3.9+，只使用标准库）：

```bash
python3 scripts/check_environment.py --scope diagrams --plantuml-jar "/path/to/plantuml.jar"
python3 scripts/check_environment.py --scope docx --scope diagrams --json
python3 -m unittest discover -s tests -v
```

交付前逐页检查 Word 排版，修正后重新渲染。使用 LibreOffice 时，可运行 `python3 scripts/preview_docx.py design.docx --out previews`。安装 pdftoppm 后还会生成逐页 PNG。无法查看页面时，交付说明会标记为待检查草稿。

安装了 `mmdc` 时，测试会实际渲染两张示例图并检查 SVG 中的标签。可用环境变量 `MMDC_PUPPETEER_CONFIG` 指定本地浏览器配置文件。有 `plantuml` 命令或设置了 `PLANTUML_JAR` 时另行渲染组件图和泳道图。缺少某个工具时仅跳过对应渲染测试。图中文字是否重叠仍需查看渲染结果。

检测到 LibreOffice 时会测试旧版 Word 文档转换。其余测试只依赖标准库。测试覆盖命令缺失、失败、超时、JAR 路径、DOCX 完整性、本地引用和旧版 Word 转换。

## 当前状态

欢迎使用真实项目验证，尤其欢迎以下场景的反馈：

- 只有需求、没有代码的从 0 概要设计
- 公司软件概要设计 Word 模板适配
- Embedded Linux / RTOS / MCU 项目
- 后端、Web、桌面软件
- 现有代码架构逆向
- Word / DOCX 自动生成流程
