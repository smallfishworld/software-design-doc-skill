# Word editing and validation

For a finished example, use the [reference design workflow](reference-design.md). Always run `scripts/extract_ref_style.py` first to capture an authoritative `style-profile.json` instead of relying on memory.

## Safe editing of an existing DOCX

When modifying an existing Word file, preservation is more important than convenience.

- If the user has edited the DOCX directly, treat that DOCX as the source of truth; do not rebuild unaffected chapters from Markdown.
- Never edit in place first. Write to a new output path, reopen and validate it, then replace/copy over the intended destination only after checks pass. Keep a backup of the accepted input.
- Do **not** parse `word/document.xml` (or another complex Word XML part) with ElementTree/lxml and serialize the entire part merely to make a local edit. Whole-part reserialization can rewrite namespace prefixes and extension markup (`mc:Ignorable`). Use `python-docx` for structures it safely supports, or exact raw-XML block replacement for preservation-sensitive edits.
- For raw XML work, isolate exact `<w:tbl>...</w:tbl>`, `<w:tr>...</w:tr>`, `<w:tc>...</w:tc>`, `<w:p>...</w:p>`, or `<w:r>...</w:r>` blocks and edit only the required block before concatenating the untouched XML back around it.
- Do not use `re.S` / DOTALL expressions that can cross Word run or paragraph boundaries. Every replacement MUST report the number of matches.

## Chinese typography pitfalls (`w:rFonts` & `w:szCs`)

The #1 cause of mismatched fonts and sizes in Chinese `.docx` files built with `python-docx` is that high-level APIs only touch the Latin slots:

1. **Always set all four `w:rFonts` attributes** (`ascii`, `hAnsi`, `eastAsia`, `cs`). Setting `run.font.name = "微软雅黑"` alone leaves `w:eastAsia` unset, so Chinese glyphs silently fall back to SimSun / Songti!
2. **Always set both `w:sz` and `w:szCs`** (in half-points, e.g., `10.5 pt` = `21`). Otherwise Word and LibreOffice may disagree on CJK vs Latin/complex-script sizing.
3. **Inspect direct formatting in the reference**, not just `styles.xml`. Corporate HLD samples frequently override font/size/spacing directly on `<w:pPr>`/`<w:rPr>`. `scripts/extract_ref_style.py` samples both declared styles and dominant body/table overrides.
4. **Helper snippet for `python-docx`:**

```python
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

def set_run_font(run, east_asia: str, ascii_font: str | None = None, size_pt: float | None = None, bold: bool | None = None):
    latin = ascii_font or east_asia
    run.font.name = latin
    rpr = run._r.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(attr), latin)
    rfonts.set(qn("w:eastAsia"), east_asia)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
        half_pt = str(int(round(size_pt * 2)))
        for tag in ("w:sz", "w:szCs"):
            el = rpr.find(qn(tag))
            if el is None:
                el = OxmlElement(tag)
                rpr.append(el)
            el.set(qn("w:val"), half_pt)
    if bold is not None:
        run.bold = bold
```

## Table layout requirements

For a supplied model, preserve its intentional table styles, indentation and widths. Apply the defaults below only where the model leaves a choice.

- Cover/metadata tables SHOULD be narrower and centered. Body data tables MAY use the full text width when that improves readability.
- Paragraphs inside table cells MUST NOT inherit the body first-line indent. Set `w:ind w:firstLine="0"` (or the equivalent paragraph API) for cell paragraphs while preserving the normal body first-line indent outside tables.
- `w:tblGrid/w:gridCol@w:w` and each corresponding cell `w:tcW@w:w` MUST agree.
- Preserve code and identifiers exactly. For code-like cells, use a monospaced font such as Consolas around 9 pt when compatible with the template.

## Post-generation machine validation

Before visual delivery, run `scripts/validate_docx.py`:

```bash
python3 scripts/validate_docx.py output.docx \
  --strict-tables --scan-placeholders \
  --reference-style work/style-profile.json \
  --expect-text "OperationMode mode_id" --scan-code
```

The validator checks:
1. ZIP/CRC integrity and XML parseability for all XML parts.
2. Table-cell `firstLine` indentation and `tblGrid`/`tcW` width consistency.
3. Missing `w:eastAsia` font slots (`MISSING_EAST_ASIA_FONT`) and mismatched `w:sz`/`w:szCs` (`FONT_SIZE_SLOT_MISMATCH`) on CJK runs.
4. Drift vs. `style-profile.json` for page size, margins, Normal/Heading `eastAsia` font and font size (`REFERENCE_*_DRIFT`).
5. Exact expected-text round-trip (`--expect-text` / `--expect-file`), unreplaced placeholders (`--scan-placeholders`), and suspicious C/C++ keyword casing (`--scan-code`).

## Table of contents and fields

Preserve existing Word fields for the table of contents and page numbers. Prefer updating fields with Microsoft Word automation when available; otherwise leave fields intact rather than fabricating page numbers.

## Output naming

`<project>-software-high-level-design-v1.0.docx` or `<项目名称>软件概要设计说明书_V1.0.docx`.

## Page layout pass

Run this pass for every Word delivery, including resumed drafts and incremental edits:

1. Render the current DOCX using Word or `python3 <skill-root>/scripts/preview_docx.py "<output.docx>" --out "<working-directory>"`.
2. Open **every page** in the preview, including cover, contents and final page. Check Chinese glyphs, margins, headers, footers, numbering, blank pages, stranded headings, table wrapping, repeated header rows, clipped cells, image legibility and caption placement.
3. Fix the DOCX source (keep headings with next paragraph, figures with captions, rebalance table widths, resize figures proportionally). Never shrink the whole document to solve one overflow.
4. Re-run `validate_docx.py --reference-style ...`, regenerate the preview and inspect the final pages. Report renderer, page count, fixes and any unresolved issues.
