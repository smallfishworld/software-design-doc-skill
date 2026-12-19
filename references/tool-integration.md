# Optional Tool Integration and Fallback Rules

The skill works with a capable coding agent and accessible requirements/project files. Optional integrations accelerate analysis or enable a requested file format; they are not prerequisites for a text review. No specific agent CLI is required.

## Startup capability discovery

Resolve the task first, then check only the capabilities it needs. Run the bundled script using its absolute path, regardless of the project working directory:

```bash
python3 /path/to/software-design-doc/scripts/check_environment.py --scope diagrams
python3 /path/to/software-design-doc/scripts/check_environment.py --scope docx --scope diagrams --json
python3 /path/to/software-design-doc/scripts/check_environment.py --scope diagrams --plantuml-jar "/path/to/plantuml.jar"
```

No arguments checks all optional local integrations. `PLANTUML_JAR` is also supported. The script requires Python 3.9+ and the standard library; it reports missing capabilities without failing the core workflow. Exit status zero means the diagnostic completed, not that all tools are installed. The `available` property means a command/import probe succeeded, not that a real render succeeded.

Do not generate test diagrams just for discovery. Verify actual outputs later. Inspect agent-exposed document and repository tools separately; the script cannot enumerate them. Before depending on a DOCX/Office MCP, perform one harmless capability probe (for example, open/read metadata on the target copy). A configured tool whose bridge/script path is missing is unavailable; fall back immediately instead of routing every edit through a broken integration. Text-only reviews need no renderer probes. Keep successful checks quiet and mention limitations only when they affect deliverables.

## Code intelligence / CodeGraph

When CodeGraph or an equivalent repository-aware tool is available and its index matches the selected repository/revision, use it for:

- module and dependency discovery;
- call relationships;
- entry-point analysis;
- cross-file symbol relationships;
- identifying cycles or unexpected coupling;
- validating architecture statements against code.

Do not require CodeGraph for requirements-first/greenfield design. When no code exists, it provides no value and should be skipped.

Validate important tool-derived claims against source locations. A stale or partial index does not establish that a feature is absent. If CodeGraph is unavailable or unsuitable, inspect repository files directly: build definitions, source directories, public headers/APIs, schemas, configuration, tests, and entry points.

## Diagram workflow

Apply [diagram-standards.md](diagram-standards.md) for diagram semantics and acceptance. Follow [diagram-guide.md](diagram-guide.md) for tool selection, actual rendering checks, fallback in either direction, source/SVG/PNG asset ownership, Markdown references, DOCX compatibility fallback, and Windows handoff. Keep these concerns in their respective references rather than duplicating them here.

## Word / DOCX output

For a new HLD with default output or any requested Word output, resolve the DOCX template first:

1. User/company template supplied for the task.
2. Project-specific HLD/DOCX template.
3. Built-in `templates/default-software-design-template.docx`.

Prefer direct local DOCX manipulation when a template must be preserved.

Possible local methods, chosen by edit type and fidelity:

1. A reliable DOCX/document MCP or document-editing tool **after an actual capability probe succeeds**.
2. `python-docx` or equivalent local library for structures it preserves reliably.
3. Exact raw-OOXML string/block replacement for narrow preservation-sensitive edits that high-level libraries cannot express safely; follow the no-whole-document-serialization and no-cross-run-regex rules in `docx-template.md`.
4. Microsoft Word COM automation on Windows when exact Word behaviors such as TOC refresh or advanced fields are required.
5. Pandoc only when the workflow is genuinely Markdown-first and exact template fidelity is not critical.

When a template is used, work on a copy and preserve its styles, headings, headers/footers, tables, and document conventions as far as the selected tool permits. If the user has already edited the Word document, prefer DOCX-first incremental editing over regenerating the file from Markdown.

When no company/project template exists, use the built-in standardized DOCX template rather than starting a blank Word document.

If one writer fails, try another compatible local method. A missing Office bridge, Pandoc, diagram renderer or page preview alone does not rule out writing a DOCX. If only a draft conversion is feasible, label any template or figure gaps. Fall back to a text draft only after exhausting available Word writers. Report the concrete blocker.

See `references/docx-template.md` for template placeholders and editing rules.

## Pandoc

Pandoc is optional, not required by the skill. It is useful for converting Markdown to DOCX in fully offline environments.

Example with a company template:

```bash
pandoc design.md --reference-doc=company-template.docx -o software-design.docx
```

Pandoc's `--reference-doc` primarily transfers styles; it is not equivalent to directly filling a complex Word template. Prefer direct DOCX editing when cover pages, document-control tables, precise layout, fields, or complex placement must be retained.

## Requirements documents

When requirements are supplied as DOCX/PDF/Markdown/text:

- use the available local document-reading mechanism;
- extract only information needed to design the architecture;
- preserve requirement identifiers when available for traceability;
- distinguish mandatory requirements from examples, commentary, or historical notes.

If a requirement document cannot be read in the current environment, do not invent its contents. Use any text provided by the user and mark missing source material as unresolved.

## Project-local build and workflow instructions

Before running project-specific build, generation, or validation commands, read local instructions such as `CLAUDE.md`, `AGENTS.md`, `BUILDING.md`, README build sections, or wrapper scripts. A repository-specific command such as a build launcher belongs in that project's instructions/memory, not as a hard-coded rule in this generic skill. The skill should enforce “discover and follow project-local build rules first”, not memorize one project's command.

## Intranet/offline operation

The skill itself requires no network calls. For intranet use:

- clone/download the repository outside the isolated network;
- copy the skill directory into `~/.claude/skills/software-design-doc/` or the project's `.claude/skills/software-design-doc/`;
- the built-in DOCX template is included in the repository and needs no online download;
- install optional PlantUML, Python libraries, Pandoc, Mermaid CLI, or MCP servers from approved offline packages if needed;
- configure Claude/model API base URL and key separately from this skill according to the organization's gateway/API setup.

Never store API keys, tokens, passwords, or company secrets in the skill repository.

## Delivery limitations

Continue useful analysis when an optional capability is unavailable. Distinguish a text review, a complete Markdown document, a Word draft awaiting figures, and a validated final DOCX. Record only relevant limitations and the concrete completion steps; never claim an unavailable conversion, render, or field refresh succeeded.
