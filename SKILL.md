---
name: software-design-doc
description: Write, revise or review software high-level design documents (HLD, 软件概要设计、概要设计说明书). Use for requirements-only design, recovering architecture from code, checking requirements against implementation, or improving the prose, architecture diagrams and flowcharts in an existing design. Use a supplied .doc or .docx path as a layout and diagram reference (参考模板、参考概要设计、按样稿排版). Default to Word (.docx) for new HLDs. Support Markdown and resuming a draft.
---

# Software High-Level Design (HLD)

Execute step by step. Do not skip verification gates. Keep every output grounded in the target project's code/requirements.

## Quick Rules (Read First)

- **Output format**: Default to `.docx` for a new HLD unless the user specifies Markdown-only or review-only. A Markdown draft is intermediate when `.docx` is requested—finish through figures, DOCX, and validation in the same run.
- **Lazy reference loading** (save context, read ONLY what applies):
  - Reference `.doc`/`.docx` supplied → [reference-design.md](references/reference-design.md)
  - Editing/generating `.docx` → [docx-template.md](references/docx-template.md)
  - Writing/revising architecture → [architecture-analysis.md](references/architecture-analysis.md)
  - Embedded/RTOS/Web/Backend specifics → [platform-profiles.md](references/platform-profiles.md)
  - Evidence conflicts or review-only → [document-rules.md](references/document-rules.md)
  - Choosing Mermaid/PlantUML instead of SVG JSON → [diagram-guide.md](references/diagram-guide.md)
- **Prose rule**: State the concrete behavior and reason, never filler.
  - Bad: `本模块通过完善的异常处理机制，有效提升了系统的可靠性。`
  - Good (fact confirmed): `写入失败时，配置服务继续使用上一次保存的配置。`
  - Good (fact missing): `写入失败后是否继续使用旧配置，需求里没有说明。`

## 4-Step Execution Checklist

Run environment check once (scoped):
```bash
python3 <skill-root>/scripts/check_environment.py --scope diagrams --scope docx
```

### Step 1 — Extract reference baseline (when a reference `.doc`/`.docx` is supplied)

```bash
python3 <skill-root>/scripts/extract_ref_style.py "<ref.docx>" \
  -o "<work-dir>/style-profile.json" \
  --emit-theme-dir "<work-dir>/themes"
```

- **Done when**: `<work-dir>/style-profile.json` exists and contains `page_setup`, `typography`, `table_style`, and `diagram_theme`.
- Also run `python3 <skill-root>/scripts/preview_docx.py "<ref.docx>" --out "<work-dir>" --index-captions` if LibreOffice is available.
- **Never** edit the original reference file; always work on a separate copy.

### Step 2 — Draw diagrams from JSON specs (preferred zero-dependency path)

Write one `.json` file per figure and render with `scripts/render_diagram.py`:

```bash
python3 <skill-root>/scripts/render_diagram.py "<work-dir>/fig-arch.json" \
  -o "<work-dir>/fig-arch.svg" --style-profile "<work-dir>/style-profile.json"
```

Minimal JSON skeletons (copy & replace labels only):

```json
{
  "type": "architecture",
  "title": "子系统逻辑架构",
  "layers": [
    { "id": "api", "label": "接口层", "nodes": [{ "id": "n1", "label": "入口接口", "sublabel": "接收请求" }] },
    { "id": "core", "label": "核心层", "nodes": [{ "id": "n2", "label": "核心服务", "role": "primary" }] },
    { "id": "ext", "label": "外部依赖", "style": "external", "nodes": [{ "id": "db", "label": "存储", "shape": "database", "role": "external" }] }
  ],
  "edges": [
    { "from": "n1", "to": "n2", "label": "调用" },
    { "from": "n2", "to": "db", "label": "持久化" }
  ]
}
```

```json
{
  "type": "flowchart",
  "title": "核心处理流程",
  "lanes": [{ "id": "svc", "label": "服务" }, { "id": "store", "label": "存储" }],
  "nodes": [
    { "id": "s", "label": "收到请求", "shape": "pill", "lane": "svc", "row": 0 },
    { "id": "d", "label": "校验通过？", "shape": "diamond", "role": "decision", "lane": "svc", "row": 1 },
    { "id": "w", "label": "写入数据", "lane": "store", "row": 2 },
    { "id": "err", "label": "返回错误", "shape": "pill", "lane": "svc", "row": 2 }
  ],
  "edges": [
    { "from": "s", "to": "d" },
    { "from": "d", "to": "w", "label": "是" },
    { "from": "d", "to": "err", "label": "否" }
  ]
}
```

- **Done when**: every required figure has a `.json` source and a nonempty `.svg` (or high-res `.png` via `rsvg-convert` / `cairosvg` if Word/LibreOffice cannot display SVG).
- Only use Mermaid/PlantUML when requested or for sequence/state/formal UML; pass `-c <work-dir>/themes/mermaid-theme.json` or `!include <work-dir>/themes/plantuml-theme.puml`.

### Step 3 — Build the DOCX on a copy of the reference

Use `python-docx` + the bundled helper (`<skill-root>/scripts/docx_style_helper.py`):

```python
import json, sys
from pathlib import Path
from docx import Document

sys.path.insert(0, "<skill-root>/scripts")
from docx_style_helper import apply_page_setup, apply_run_role, clear_cell_first_line_indent, set_cell_shading

profile = json.loads(Path("<work-dir>/style-profile.json").read_text(encoding="utf-8"))
doc = Document("<work-dir>/copy-of-ref.docx")
apply_page_setup(doc, profile)
```

- Use `apply_run_role(run, "heading1" | "heading2" | "normal" | "caption", profile)` so **all 4 `w:rFonts` slots** (`ascii`, `hAnsi`, `eastAsia`, `cs`) and **both `w:sz` / `w:szCs`** match the reference.
- Call `clear_cell_first_line_indent(cell)` on every table cell.
- **Done when**: output is saved to a **new** path (e.g. `<项目名称>软件概要设计说明书_V1.0.docx`) with all placeholder sample text replaced and all required figures embedded.

### Step 4 — Validate & visually review

```bash
python3 <skill-root>/scripts/validate_docx.py "<output.docx>" \
  --strict-tables --scan-placeholders \
  --reference-style "<work-dir>/style-profile.json" \
  --expect-text "<distinct identifier or module name>"
```

- **Done when**: exit code is `0` and there are no unresolved `MISSING_EAST_ASIA_FONT`, `FONT_SIZE_SLOT_MISMATCH`, `TABLE_FIRST_LINE_INDENT`, or `REFERENCE_*_DRIFT` issues.
- Run `python3 <skill-root>/scripts/preview_docx.py "<output.docx>" --out "<work-dir>"` (if LibreOffice is available) and inspect every page. Report output path, page count, fixes, and any check that could not run.

## Hard Guardrails (DO NOT)

- **DO NOT** guess reference fonts, sizes, or margins from memory — always read `style-profile.json`.
- **DO NOT** use `pandoc --reference-doc` when a corporate template has cover pages, headers/footers, section breaks, or direct formatting.
- **DO NOT** set only `run.font.name` in `python-docx` for Chinese text — always go through `docx_style_helper.set_run_font` / `apply_run_role`.
- **DO NOT** hand-code raw SVG coordinates or hardcode `Noto Sans CJK SC` without fallback — use `render_diagram.py`.
- **DO NOT** fabricate thresholds, protocols, dates, reviewer names, or code symbols not verified in the project.
