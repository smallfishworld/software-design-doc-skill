# Word editing and validation

For a finished example, use the [reference design workflow](reference-design.md). Apply supplied formatting requirements to a working copy. Keep unknown administrative values pending. Use the target project's content and follow its scope for new work. Preserve approved sections during updates.

## Safe editing of an existing DOCX

When modifying an existing Word file, preservation is more important than convenience.

- If the user has edited the DOCX directly, treat that DOCX as the source of truth; do not rebuild unaffected chapters from Markdown.
- Never edit in place first. Write to a new output path, reopen and validate it, then replace/copy over the intended destination only after checks pass. Keep a backup of the accepted input.
- Do **not** parse `word/document.xml` (or another complex Word XML part) with ElementTree/lxml and serialize the entire part merely to make a local edit. Whole-part reserialization can rewrite namespace prefixes and extension markup; Word compatibility metadata such as `mc:Ignorable` may refer to prefix names as literal attribute values, so a syntactically parseable rewrite can still become incompatible or invalid to Word. Use `python-docx` for structures it safely supports, or exact raw-XML block replacement for preservation-sensitive edits.
- For raw XML work, isolate exact `<w:tbl>...</w:tbl>`, `<w:tr>...</w:tr>`, `<w:tc>...</w:tc>`, `<w:p>...</w:p>`, or `<w:r>...</w:r>` blocks and edit only the required block before concatenating the untouched XML back around it.
- Do not use `re.S` / DOTALL expressions that can cross Word run or paragraph boundaries. A regex intended for one text node should use a bound such as `[^<]*` so it cannot consume adjacent runs.
- Distinguish “replace the complete run/text node” from “replace a substring inside one text node”. Every replacement MUST report the number of matches; zero matches or more matches than expected is an error, not a silent success.
- Avoid opening a DOCX ZIP for output at the same path while it is still the input source. Read from the accepted source and write a separate package.

## Table layout requirements

For a supplied model, preserve its intentional table styles, indentation and widths. Apply the defaults below only where the model leaves a choice. Word tables need explicit paragraph and width rules; visual alignment cannot be inferred from text alone.

- Cover/metadata tables SHOULD be narrower and centered. Do not default them to the full usable page width. Body data tables MAY use the full text width when that improves readability.
- Paragraphs inside table cells MUST NOT inherit the body first-line indent. Set `w:ind w:firstLine="0"` (or the equivalent paragraph API) for cell paragraphs while preserving the normal body first-line indent outside tables.
- `w:tblGrid/w:gridCol@w:w` and each corresponding cell `w:tcW@w:w` MUST agree. Updating only one representation is invalid because Word may render from the grid.
- Preserve code and identifiers exactly, including case and spaces. For code-like cells, use a monospaced font such as Consolas around 9 pt when compatible with the template. Insert explicit `<w:br/>` only at intentional logical breakpoints; do not rely on Word's arbitrary wrapping to separate tokens.

## Post-generation machine validation

Before visual delivery, run machine checks that can catch corruption early:

1. ZIP/CRC integrity and XML parseability for all changed XML parts.
2. Exact round-trip comparison for known code/identifier text after DOCX extraction; source snippets are the primary oracle.
3. Heuristic scans for suspicious token corruption, such as altered C/C++ keywords (`int`, `void`, `bool`, `const`) or accidental token concatenation/case changes.
4. Table-cell paragraph indentation: `firstLine` absent/zero inside cells, while ordinary body paragraph indentation remains untouched.
5. `tblGrid` and `tcW` width consistency for every non-merged table row that was edited.
6. Reopen the generated DOCX and inspect the affected tables/figures after rendering when a rendering tool is available.

Use the bundled validator for the mechanical checks:

```bash
python3 scripts/validate_docx.py output.docx --strict-tables
python3 scripts/validate_docx.py output.docx --strict-tables \
  --expect-text "OperationMode mode_id" --scan-code
```

For a document containing many critical identifiers, place one exact expected string per line in a UTF-8 file and pass `--expect-file expected-identifiers.txt`. Exact expected-text checks are stronger than heuristic keyword scans and should be preferred when source Markdown/code is available.

## Table of contents and fields

Preserve existing Word fields for the table of contents and page numbers.

Prefer updating fields with Microsoft Word/Word automation when available. If the current local tool cannot refresh fields reliably, preserve the fields unchanged. Microsoft Word can update the table of contents after opening the generated file.

Do not replace the TOC field with fabricated page numbers.

## Output naming

Use a meaningful output filename when the user does not specify one, for example:

`<project>-software-high-level-design-v1.0.docx`

or for Chinese projects:

`<项目名称>软件概要设计说明书_V1.0.docx`

## Validation before delivery

Reopen the edited DOCX with a document reader and verify that the ZIP package and XML parts are readable. Inspect body text, tables, headers, and footers for unreplaced instructional placeholders; unknown administrative metadata may remain explicitly pending. Preserve editable TOC/page fields rather than fabricating page numbers.

## Page layout pass

Run this pass for every Word delivery, including resumed drafts and incremental edits. Package validation checks file structure. Page layout needs a rendered view.

1. Render the current DOCX using Word or a local preview tool. For LibreOffice use `python3 <skill-root>/scripts/preview_docx.py "<output.docx>" --out "<working-directory>"`. It creates a fresh PDF and, with pdftoppm, numbered PNGs. If conversion fails, diagnose and try another available renderer.
2. Open **every page** in the new preview, including cover, contents and final page. Record the page count. Check Chinese glyphs, margins, headers, footers, numbering, excessive gaps, blank pages, stranded headings and short spillover lines. Check table wrapping, repeated header rows, clipped cells, image legibility and caption placement. Zoom into dense pages. Track issues by page.
3. Fix the DOCX source. Keep headings with the next paragraph and figures with their captions. Remove redundant breaks and adjust paragraph spacing locally. Rebalance table widths, repeat header rows and keep short rows together. Allow oversized rows to split. Resize figures proportionally or simplify dense diagrams. Preserve template styles and approved content. Avoid shrinking the whole document to solve one overflow.
4. After edits, refresh fields where supported, rerun structural validation, regenerate the preview and inspect the entire final page sequence for reflow. Repeat until resolved or a specific constraint prevents further repair. Report the renderer, final page count, fixes and any unresolved issues, including stale fields. If a render or visual check cannot run, deliver the DOCX as a draft and state exactly which checks remain.

Prefer SVG diagrams when the selected DOCX editor and target Word/LibreOffice workflow have been verified to insert and render them correctly. Otherwise insert a high-resolution PNG fallback. In both cases preserve the matching `.puml`/`.mmd` source and SVG outside the DOCX. Word's limited SVG editing does not replace source-level PlantUML/Mermaid editing. See [diagram-guide.md](diagram-guide.md).
