# Reproduce a completed design's presentation

Apply this workflow when a finished design is supplied as a model, including “参考这份概要设计”, “按样稿输出” or “格式与原文档一致”. Use it for existing-module analysis and new features. Follow explicit scope and mandatory company rules first. Let the reference govern the remaining presentation decisions, ahead of generic project defaults.

## Establish the baseline before drafting

1. Identify the reference, the target requirements/code and any accepted document being updated. Keep originals read-only. If an expected reference is inaccessible, identify the missing file and continue independent analysis. Mark any interim output as awaiting reference comparison.
2. Render the **original** locally. For example, run `python3 <skill-root>/scripts/preview_docx.py "sample.doc" --out work`. For legacy `.doc`, use the separately converted DOCX for structural inspection. Compare its rendering to the original for conversion drift in fields, drawings, fonts and pagination. Prefer native Word when conversion loses fidelity. Default to DOCX for new work unless another format is required.
3. Inspect the rendered pages and Word structure together. Read style inheritance, theme and direct formatting. Record a short internal checklist keyed by reference section, page, table or figure. Include only patterns that occur.

| Sample | Capture and reuse |
| --- | --- |
| Cover, revision history, contents | Alignment, logos approved for reuse, metadata layout, section breaks, page numbering, fields and heading levels |
| Body and lists | Chapter order, depth, numbering, typical paragraph length, East Asian and Latin fonts, size, emphasis, indentation, line and paragraph spacing |
| Page furniture | Paper size, orientation, margins, header/footer distances, first/odd/even variants, page breaks and column layout |
| Each table family | Column roles and proportions, borders, fill, padding, merged cells, alignment, repeating headers, captions and split rules |
| Each figure family | View and scope, level of detail, groups, shape vocabulary, arrows, line routing, colors, labels, legends, relative width, caption convention and placement |

## Build the target

- Map the target's capabilities and decisions into the reference outline. Retain required headings and numbering conventions. Adapt project-specific names and optional content. Match the reference's explanatory depth and the balance of prose, figures and tables. Let the target determine module count and page count.
- For new work use a clean working copy of the reference when safe, or import its styles and reconstruct representative blocks in a clean document. When a separate mandatory template applies, use it as the base. For edits, apply the model only to the requested range of the accepted document.
- Populate real Word paragraphs, tables, captions, fields and cross-references. Preserve section breaks, style links and page settings. Replace all sample rows and figures. Trace technical claims to the target. Use confirmed metadata or pending values for names, dates and approval fields.
- Recreate diagrams from target relationships. For each applicable view, choose a representative reference figure and reproduce its visual hierarchy and notation with the most suitable local tool. Keep editable sources. Where the reference uses native editable shapes and these are required, preserve that capability or report the limitation. For charts, match axes, units, legend, type and labeling using target data only.
- Inspect a representative body page with a table and a figure early. Adjust shared styles and drawing settings before repeating the pattern across the document.

## Compare and repair

Render the output using the same renderer and fonts as the baseline. Compare like pages at the same physical scale, even when page numbers differ. Check the cover, contents, each section type and **every** figure and table against its closest example. Check that arrows still express the correct dependency, all decision paths are legible and label size, spacing and line crossings hold up at printed size.

Preserve the sample’s conventions while correcting defects such as overlapping arrows, clipped text or a table touching a figure. Fix differences in the Word or diagram source, refresh affected assets and fields, then rerun the full page layout pass. Check for residual sample text, identifiers, headers, tracked changes, comments, document properties, links, alt text, old media and embedded objects in the new file. Preserve user-owned review history on scoped updates.

Report which reference was used, the comparison performed and remaining differences. If the reference could not be rendered, key formatting could not be reproduced, or the visual comparison is pending, label the result a draft and identify the affected pages or elements. Keep working previews and checklists internal unless requested.
