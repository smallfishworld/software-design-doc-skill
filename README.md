# Software Design Document Skill

**English | [简体中文](README.zh-CN.md)**

Write, update or review high-level designs (HLDs) in English or Chinese. Start with requirements alone, recover architecture from code, or compare the two. New HLDs default to Word (.docx). Request Markdown only or both formats as needed.

See [editing examples](references/document-rules.md#editing-pass), a [logical architecture diagram](references/diagram-standards.md#logical-architecture) and a [flowchart](references/diagram-standards.md#flowchart).

## Specify a Word reference path

```text
/software-design-doc
Use "docs/Project A/reference.docx" as the model for the logging module in this repository.
```

Provide a readable absolute path or a path relative to the invocation directory. Both .doc and .docx are supported. The skill runs `scripts/extract_ref_style.py` to capture exact page margins, CJK/Latin fonts, font sizes, theme colors and table styles (`style-profile.json` + diagram themes) before redrawing figures and comparing the finished document against the sample. See the [reference workflow](references/reference-design.md).

## Working modes

- **Requirements-first / Greenfield** — generate a proposed HLD directly from requirements before a code project exists.
- **Code-first / Brownfield** — recover the current architecture from an existing codebase.
- **Hybrid** — combine requirements and source code, checking for gaps and architectural drift.
- **Review-only** — review an existing architecture/design without generating a full replacement.

## Install the skill (Claude Code / Pi)

### Claude Code

Personal skill:

```bash
git clone https://github.com/smallfishworld/software-design-doc-skill.git
mkdir -p ~/.claude/skills/software-design-doc
cp -r software-design-doc-skill/* ~/.claude/skills/software-design-doc/
```

Project-level skill:

```bash
mkdir -p .claude/skills/software-design-doc
cp -r /path/to/software-design-doc-skill/* .claude/skills/software-design-doc/
```

Then start Claude Code and invoke `/software-design-doc`.

### Pi

Copy the repository directory into Pi's skills directory (for example `~/.pi/agent/skills/software-design-doc/` or project-level `.pi/skills/software-design-doc/`, depending on your Pi setup), or instruct Pi to read `SKILL.md` directly and follow the 4-stage pipeline.

## Diagram and document tool setup (Windows / Linux servers / macOS)

### What is actually required

| Tool | Required? | Purpose | Works with |
| --- | --- | --- | --- |
| **Python 3.9+** | Required | Runs `extract_ref_style.py`, `render_diagram.py`, `validate_docx.py`, `check_environment.py` | Claude Code / Pi |
| **`python-docx`** | Recommended for `.docx` | Builds/edits Word files with explicit `w:rFonts` (4 slots) and `w:sz`/`w:szCs` | Claude Code / Pi |
| **CJK fonts** | **Strongly recommended on Linux servers** | Prevents blank/tofu Chinese glyphs when rendering figures or PDFs (preinstalled on macOS/Windows) | Claude Code / Pi |
| **SVG → PNG converter** (`rsvg-convert` / `cairosvg`) | Optional (recommended) | Converts SVGs to high-res PNGs for legacy Word / LibreOffice compatibility | Claude Code / Pi |
| **LibreOffice + poppler (`pdftoppm` / `pdftotext`)** | Optional (recommended) | Enables page-by-page DOCX preview and caption indexing via `scripts/preview_docx.py` | Claude Code / Pi |
| **Mermaid CLI (`mmdc`)** | Optional | Only needed for `.mmd` sequence/state diagrams; `render_diagram.py` covers architecture/flowcharts with zero browser deps | Claude Code / Pi |
| **PlantUML + Java + Graphviz (`dot`)** | Optional | Only needed for `.puml` formal UML component/deployment/activity diagrams | Claude Code / Pi |

> **Recommended default:** For reliable, clean diagrams from Claude Code or Pi across all environments, prefer the bundled zero-dependency `scripts/render_diagram.py` (Python stdlib → grid-aligned SVG). Install Mermaid or PlantUML only when you need formal UML notation or existing `.mmd`/`.puml` sources.

### macOS (Homebrew)

```bash
# 1. Core DOCX & SVG->PNG helpers (recommended)
python3 -m pip install --user python-docx
brew install librsvg libreoffice poppler

# 2. Optional: Mermaid CLI (.mmd)
brew install node
npm install -g @mermaid-js/mermaid-cli

# 3. Optional: PlantUML + Graphviz (.puml)
brew install openjdk graphviz plantuml
```

macOS ships with `PingFang SC` and `Hiragino Sans GB` out of the box.

### Linux servers (Ubuntu / Debian headless)

```bash
# 1. Python, CJK fonts, SVG->PNG, and DOCX preview (strongly recommended)
sudo apt-get update
sudo apt-get install -y python3 python3-pip fontconfig fonts-noto-cjk \
  librsvg2-bin libreoffice poppler-utils
python3 -m pip install --user python-docx

# Rebuild font cache so SVG/PDF renderers detect Chinese glyphs
fc-cache -fv
fc-list :lang=zh | head

# 2. Optional: Mermaid CLI (headless Chromium flags)
npm install -g @mermaid-js/mermaid-cli
# Create puppeteer-config.json if Chromium sandbox fails on servers:
# { "executablePath": "/usr/bin/chromium", "args": ["--no-sandbox", "--disable-setuid-sandbox"] }
# Pass via mmdc -p puppeteer-config.json or export MMDC_PUPPETEER_CONFIG=...

# 3. Optional: PlantUML + Java + Graphviz
sudo apt-get install -y openjdk-17-jre-headless graphviz plantuml
# Or point to a standalone JAR:
# export PLANTUML_JAR=/opt/tools/plantuml.jar
```

On CentOS / Rocky / AlmaLinux, install the equivalents via `dnf install -y google-noto-sans-cjk-fonts librsvg2-tools libreoffice poppler-utils graphviz java-17-openjdk-headless`.

### Windows (PowerShell)

```powershell
# 1. Python and python-docx (recommended)
winget install -e --id Python.Python.3.12
python -m pip install --user python-docx

# 2. Optional: DOCX preview (skip if Microsoft Word is installed)
winget install -e --id TheDocumentFoundation.LibreOffice

# 3. Optional: Mermaid CLI (.mmd)
winget install -e --id OpenJS.NodeJS.LTS
npm install -g @mermaid-js/mermaid-cli

# 4. Optional: PlantUML + Java + Graphviz (.puml)
winget install -e --id EclipseAdoptium.Temurin.17.JDK
winget install -e --id Graphviz.Graphviz
setx PLANTUML_JAR "C:\tools\plantuml.jar"
```

Windows ships with `Microsoft YaHei`, `SimHei` and `SimSun`. If `librsvg` is not installed for SVG→PNG conversion, use `python -m pip install --user cairosvg` or headless Edge/Chrome.

### Verify your setup

```bash
python3 scripts/check_environment.py --scope diagrams --scope docx
python3 -m unittest discover -s tests -v
```

Once `[OK] cjk-fonts` and `[OK] python-docx` appear, you can produce styled Word documents and crisp SVGs via `render_diagram.py`. `plantuml`, `mmdc` and `soffice` remain optional.

## Repository layout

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

## 4-stage build and validation pipeline

1. **Extract baseline:** `python3 scripts/extract_ref_style.py "<ref.docx>" -o work/style-profile.json --emit-theme-dir work/themes`.
2. **Generate cohesive figures:** Prefer `python3 scripts/render_diagram.py fig.json -o out/fig.svg --style-profile work/style-profile.json`; pass generated themes when using Mermaid or PlantUML.
3. **Populate DOCX copy:** Set all four `w:rFonts` slots (including `eastAsia`) and both `w:sz`/`w:szCs` values when writing Chinese text.
4. **Validate & preview:** Run `python3 scripts/validate_docx.py out.docx --strict-tables --scan-placeholders --reference-style work/style-profile.json`, then inspect every rendered page with `scripts/preview_docx.py` or Word.

## Status

Real-project feedback is welcome, especially for requirements-first design, company HLD templates, embedded/RTOS projects, backend services, desktop software, and Word document workflows.
