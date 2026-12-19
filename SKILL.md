---
name: software-design-doc
description: Write, revise or review software high-level design documents (HLD, 软件概要设计、概要设计说明书). Use for requirements-only design, recovering architecture from code, checking requirements against implementation, or improving the prose, architecture diagrams and flowcharts in an existing design. Use a supplied .doc or .docx path as a layout and diagram reference (参考模板、参考概要设计、按样稿排版). Default to Word (.docx) for new HLDs. Support Markdown and resuming a draft.
---

# Software high-level design

Help an engineer decide whether the design works. Stay at system, module and contract level. Complete the selected deliverables in the same run.

## Set the scope

- Follow explicit language, format, template and stopping instructions. Resolve bundled resources relative to this file. Resolve the user’s reference path from the original project working directory or their stated base.
- **Choose the output before drafting.** For a new HLD without a specified format, deliver a Word document (`.docx`). A Markdown requirements file does not select the output format. For edits, keep the accepted document's format unless conversion is requested. For Markdown only, a review, an outline or figures alone, deliver just that scope.
- **Continue after Markdown.** When Word is due, a saved `.md` is an intermediate draft. Continue through figures, DOCX creation and validation without waiting for another prompt. If resuming an interrupted generation, reuse the latest draft and existing assets, respecting any newer user-edited Word file. When both formats are requested, check and deliver both.
- **Review only** — use the [review rules](references/document-rules.md#review-only). Lead with findings and skip document generation.
- **Update** — preserve approved wording, decisions and styles outside the change. Check affected figures, tables, terminology, numbering and cross-references. For a prose edit, preserve conditions, negation, quantities and uncertainty. Flag design gaps separately.
- **Reference path supplied** — open the exact `.doc` or `.docx` named by the user and apply the [reference workflow](references/reference-design.md) before drafting. Inspect the rendered document, including architecture diagrams and flowcharts, even when the request only says “参考模板”. Reuse its structure and visual conventions. Derive content from the target project.
- **New document** — follow the supplied design and any explicit company requirements. If the specified file is inaccessible, continue independent analysis and request an accessible copy or corrected path. Keep the reference selection explicit. Without a required model, organize the document around the target's decisions and project conventions.

## Ground the design

1. Start with what each actor needs to accomplish. Group requirements by capability or workflow before mapping them to modules. A source directory alone establishes neither a requirement nor a dependency.
2. Keep locators for consequential claims. With **requirements only**, propose responsibilities and explain significant tradeoffs. With **code**, check active targets, entry points, configuration and actual interface use at the selected revision. Verify index results in source. With **both**, compare intended and observed behavior and show where they diverge. Use the [evidence rules](references/document-rules.md) for conflicts and coverage.
3. For architecture work, use the relevant parts of [architecture analysis](references/architecture-analysis.md) and [platform profiles](references/platform-profiles.md). Cover the whole system in scope before a subsystem. Identify who owns each critical resource, which way dependencies run, and what happens when a boundary fails.
4. Trace each major capability to its owner and walk a critical path through success and failure. Keep assumptions visible. Ask only when a missing decision materially changes the design and cannot be left open. Never invent implementation details, thresholds or protocols.

## Write for the reviewer

Open with the decision or observable behavior that matters. Put the reason next to the choice it explains. Use the project's names and verbs. In Chinese, read the sentence as if explaining a change to a colleague.

> 空泛：本模块通过完善的异常处理机制，有效提升了系统的可靠性。
>
> 已知写入失败会保留旧值时：写入失败时，配置服务继续使用上一次保存的配置。
>
> 只知道写入可能失败时：写入失败后是否继续使用旧配置，需求里没有说明。

Use only the facts available in the current project. Mark a proposed section once where that suffices. Keep internal evidence tags and drafting instructions out of the prose. See [editing examples](references/document-rules.md#editing-pass) when revising prose.

- Explain the overall design and its rationale in paragraphs. Reserve tables for comparisons and lookups. Give each fact one home. Where a diagram shows the path, explain the consequence or tradeoff.
- Reread each section. Cut sentences that merely announce the topic, repeat a figure or still fit any other project. If removing a quality claim loses nothing, delete it. Preserve real constraints even when they complicate the narrative.

## Prepare and check the output

Check only tools needed for this delivery. See [tool integration](references/tool-integration.md) for repository analysis and offline use. For figures or Word, run `python3 <skill-root>/scripts/check_environment.py` with `--scope diagrams`, `--scope docx` or both, or check equivalents directly. Missing optional tools need not block writing.

- **Figures** — follow the [diagram standard and worked examples](references/diagram-standards.md). Draw stable responsibilities and dependencies in an architecture view. Draw actions, decisions and outcomes in a flowchart. Before rendering, shorten labels to one action and check for crossed dependencies or a flow longer than one page. Keep secondary paths in the prose when the main view would crowd them. Use the [selection guide](references/diagram-guide.md#choose-per-figure) for each figure. Match the selected reference figures first. Otherwise prefer Mermaid for simple maps and decisions, PlantUML for component interfaces, deployment, swimlanes or parallel joins. Check the rendered result and switch only if meaning and delivery constraints survive. Keep project material local unless explicitly authorized.
- **Word** — follow [DOCX editing and validation](references/docx-template.md). Work on a copy. Treat a manually edited, explicitly preserved or newer DOCX as authoritative over a stale Markdown mirror. For new work, use the reference workflow when applicable, write the target design and embed the available figures. For updates, preserve unaffected sections.
- **Word completion check** — reopen the output, verify project-specific text and required figures, and run `python3 <skill-root>/scripts/validate_docx.py "<output.docx>" --expect-text "<distinct text from the design>"` or equivalent. Fix failures and recheck. If a renderer fails, still create the Word draft and identify pending figures. If all usable Word writers fail, return the draft with the specific failure and remaining step.
- **Markdown delivery** — preview the finished Markdown when possible. Fix broken links, fences, table wrapping, heading levels and diagram placement.
- **Word layout pass** — use [preview_docx.py](scripts/preview_docx.py) or an equivalent viewer to [render, inspect and refine every page](references/docx-template.md#page-layout-pass). When a reference is supplied, compare like pages, tables and figures side by side at final size. Report any gaps. Repair pagination, tables and figures, render again and review the final pages. Return the actual DOCX path, page count, corrections and any remaining limits. If visual review is blocked, label the file a draft awaiting layout review.
- **All outputs** — check requirements, text, figures and interface contracts against each other. Distinguish proposals from current behavior. Report only material gaps, pending decisions and checks that affect delivery. Identify drafts awaiting figures or conversion.
