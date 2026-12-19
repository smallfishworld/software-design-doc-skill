# Software Design Document Skill

**English | [简体中文](README.zh-CN.md)**

Write, update or review high-level designs (HLDs) in English or Chinese. Start with requirements alone, recover architecture from code, or compare the two. New HLDs default to Word (.docx). Request Markdown only or both formats as needed.

See [editing examples](references/document-rules.md#editing-pass), a [logical architecture diagram](references/diagram-standards.md#logical-architecture) and a [flowchart](references/diagram-standards.md#flowchart).

## Specify a Word reference path

```text
/software-design-doc
Use "docs/Project A/reference.docx" as the model for the logging module in this repository.
```

Provide a readable absolute path or a path relative to the invocation directory. Both .doc and .docx are supported. The [reference workflow](references/reference-design.md) matches sections, tables, architecture diagrams and flowcharts by default. Optionally name specific figures, such as Figure 3-1 for architecture and Figure 4-2 for a workflow. The skill redraws the target design and checks the new document against the sample.

## Working modes

- **Requirements-first / Greenfield** — generate a proposed HLD directly from requirements before a code project exists. No source tree or project skeleton is required.
- **Code-first / Brownfield** — recover the current architecture from an existing codebase.
- **Hybrid** — combine requirements and source code, checking for gaps and architectural drift.
- **Review-only** — review an existing architecture/design without generating a full replacement.

Group requirements by user workflow before mapping them to modules. Recover the overall system before drilling into a subsystem. The scope ends at high-level design and review.

## Claude Code installation

### Personal skill

```bash
git clone https://github.com/smallfishworld/software-design-doc-skill.git
mkdir -p ~/.claude/skills/software-design-doc
cp -r software-design-doc-skill/* ~/.claude/skills/software-design-doc/
```

Then start Claude Code and invoke:

```text
/software-design-doc
```

Claude Code can also discover the skill automatically when a request matches its description.

### Project-level skill

```bash
mkdir -p .claude/skills/software-design-doc
cp -r /path/to/software-design-doc-skill/* .claude/skills/software-design-doc/
```

Project-level installation is useful when a project needs its own template or design conventions.

> For a brand-new project, installation does **not** mean you need to create the target software project first. The skill can run from any working directory and consume an external requirement document to design the system from zero.

## Example requests

### New project, no code and no project directory yet

```text
/software-design-doc
This is a brand-new project. No source code or project skeleton exists yet.
Read requirements.docx and generate a software high-level design in Chinese.
Treat architecture/module/interface choices as proposed design decisions and list assumptions explicitly.
```

Typical flow:

```text
Requirements
    ↓
System scope and boundaries
    ↓
Architecture proposal
    ↓
Module decomposition
    ↓
Interfaces and data design
    ↓
Fault/logging/security/testability analysis
    ↓
Risks and open decisions
    ↓
Software HLD document
```

### Existing codebase

```text
/software-design-doc
Analyze the current project and generate a software high-level design document describing the existing implementation.
```

### Requirements + code

```text
/software-design-doc
Analyze the current codebase and existing requirements. Generate the design in Chinese, identify major requirement/implementation gaps, and use docs/company-template.docx if possible.
```

### New feature with a finished reference

```text
/software-design-doc
Follow docs/reference.docx for a new local log export feature.
Users select a time range, download a compressed archive and see the reason for a failure.
```

### Architecture review only

```text
/software-design-doc
Review the current software architecture only. Do not generate the final document yet.
```

More examples are in `examples/example-request.md`.

## Document format

Follow the supplied reference and explicit company requirements for structure, typography, tables and diagrams. Preserve the accepted original for updates. Resume interrupted Word generation from an existing Markdown draft when needed.

## Optional integrations

The core skill does not depend on any MCP server. When available, it can make use of:

- CodeGraph or equivalent code intelligence tools for dependency/call-graph analysis
- Mermaid and PlantUML, [selected per figure](references/diagram-guide.md#choose-per-figure)
- DOCX MCP, `python-docx`, Microsoft Word automation, or equivalent tools for direct Word output
- Pandoc for Markdown-to-DOCX conversion when a Markdown-first workflow is preferable

See `references/tool-integration.md` for behavior and fallback rules.

## Offline / intranet check

Run:

```bash
python3 scripts/check_environment.py
```

This only checks optional local integrations. The core requirements-first and design workflow does not depend on CodeGraph, PlantUML, Pandoc, or an Internet connection.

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

## Design philosophy

The document must describe what is known and what is designed, not what the model merely assumes. Requirement facts, source-code facts, existing-document facts, design proposals, assumptions, and unresolved questions are tracked separately during analysis. Unsupported implementation details must never be presented as confirmed facts.

For greenfield work, the requirements are the factual baseline and the architecture is explicitly treated as a proposed design until implemented.

The skill favors high cohesion, low coupling, explicit dependencies, clear ownership, simple interfaces, and architecture that reflects the actual project rather than a textbook template.

## Review and delivery behavior

- Select requirements-first, code-first, or hybrid inputs independently of creation, incremental updates, or review-only output.
- Reviews report impact-ordered findings with locations, evidence, consequences, corrections, and coverage; they do not force Word generation.
- Probe only relevant capabilities using paths relative to the installed skill, not the current project directory.
- Use Mermaid for simple dependency maps and decision paths. Prefer PlantUML for [component boundaries](examples/diagrams/components.svg), deployment, [swimlanes](examples/diagrams/activity.svg) or parallel joins. Follow requested formats and check readability at final size.
- Apply the [Diagram Standard](references/diagram-standards.md) before rendering: declare the view and abstraction level, define elements/boundaries/relationships, use explicit legends and labels, follow type-specific semantics, and pass the review gate. A successful render is not a valid architecture review.
- Treat `.puml`/`.mmd` as the authoritative editable source. Prefer SVG for relative Markdown references and verified DOCX insertion; use high-resolution PNG as the compatibility fallback. SVG in Word offers vector scaling and limited graphic editing, not PlantUML/Mermaid semantic editing.
- Version checks do not prove rendering works. If Mermaid cannot render on Linux, retain `.mmd` and Windows commands; label a Word file missing figures as a draft.
- Compare the finished pages, tables and diagrams against the reference before delivery.

Scoped diagnostics (Python 3.9+, standard library only):

```bash
python3 scripts/check_environment.py --scope diagrams --plantuml-jar "/path/to/plantuml.jar"
python3 scripts/check_environment.py --scope docx --scope diagrams --json
python3 -m unittest discover -s tests -v
```

Review every Word page and render again after fixes. With LibreOffice, run `python3 scripts/preview_docx.py design.docx --out previews` for a fresh PDF. With pdftoppm it also produces a PNG per page. Mark the document as a draft if visual review is pending.

With `mmdc` installed, the tests render both worked examples and check their SVG labels. Set `MMDC_PUPPETEER_CONFIG` to a browser configuration file if needed. With `plantuml` or `PLANTUML_JAR`, a separate test renders the component and activity views. Each render test skips independently if its tool is absent. Inspect the rendered figures separately for overlaps.

The legacy Word preview test runs when LibreOffice is available. The remaining tests use the Python standard library. Tests cover missing/failing/timed-out tools, JAR paths, DOCX integrity, legacy conversion and local links.

## Status

Real-project feedback is welcome, especially for requirements-first design, company HLD templates, embedded/RTOS projects, backend services, desktop software, and Word document workflows.
