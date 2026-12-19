# Reproduce a completed design's presentation

Use this workflow for existing modules and new features. Follow explicit scope and mandatory company rules first. Let the reference govern the remaining presentation decisions, ahead of generic project defaults.

## Open the specified path

Treat “参考模板”, “按这份文档” or “以 … 为样稿” as a request to match both page layout and figures by default. Accept a complete design or a partially filled template. Respect narrower requests such as “只参考图 3-2” or “仅参考格式”. Distinguish the reference from a requirements file, a document being edited and an output path by their roles in the request.

- Keep the original working directory before invoking scripts. Use absolute paths as supplied. Resolve relative paths once against the stated base or original working directory. Preserve spaces, non-ASCII names, drive letters and UNC paths. Pass paths as literal arguments. Use the host or mounted workspace that can read that path.
- Check that the exact file opens. If the path points to a directory, multiple candidates exist, or the specified host is unavailable, report the unresolved path and ask only for the missing selection or accessible file. Avoid silently choosing a similarly named sample.
- Write the result to a separate target-specific path. Check for collisions with the original, including equivalent relative paths and links. Keep the reference read-only.

## Establish the baseline before drafting

1. Render the **original** locally. Use Word or run `python3 "<skill-root>/scripts/preview_docx.py" "<resolved-path>" --out "<work-dir>" --index-captions`. For legacy `.doc`, use the separately converted DOCX for structural inspection. Compare its rendering to the original for conversion drift in fields, drawings, fonts and pagination. Prefer native Word when conversion loses fidelity. Default to DOCX for new work unless another format is required.
2. Inspect the rendered pages and Word structure together. Read style inheritance, theme and direct formatting. Record a short internal checklist keyed by reference section, page, table or figure. Include only patterns that occur.

| Sample | Capture and reuse |
| --- | --- |
| Cover, revision history, contents | Alignment, logos approved for reuse, metadata layout, section breaks, page numbering, fields and heading levels |
| Body and lists | Chapter order, depth, numbering, typical paragraph length, East Asian and Latin fonts, size, emphasis, indentation, line and paragraph spacing |
| Page furniture | Paper size, orientation, margins, header/footer distances, first/odd/even variants, page breaks and column layout |
| Each table family | Column roles and proportions, borders, fill, padding, merged cells, alignment, repeating headers, captions and split rules |
| Each figure family | View and scope, level of detail, groups, shape vocabulary, arrows, line routing, colors, labels, legends, relative width, caption convention and placement |

## Select architecture and flow examples

Locate the requested figure numbers, titles or sections first. Otherwise select the closest figure of each relevant type by purpose and scale. If available, use `captions.tsv` for navigation. Its numbers count physical PDF pages, which can differ from printed page numbers. Verify each choice on the rendered page, including adjacent pages when a caption is split. Inspect uncaptioned drawings, grouped shapes, embedded Visio objects and screenshots visually. A media listing or text extraction can miss them.

| Target view | Match the reference | Derive from the target |
| --- | --- | --- |
| Overall or module architecture | Layer bands, boundary grouping, peer alignment, connector routing, arrow and legend conventions | Actual components, ownership, interfaces and dependency direction |
| Workflow or activity | Reading direction, start/end symbols, decisions, branch labels, swimlanes, merges and return routes | Trigger, actors, success, failure, retry limits and exit conditions |

For each target view, keep the selected page and caption with its visual cues in working notes. Redraw the target using those cues. Adapt spacing and grouping to fit the new content. If a view has no counterpart, carry over the document’s typography and palette and apply the [diagram guide](diagram-guide.md) for the missing notation. Verify facts before reusing any pictured relationship.

## Build the target

- Map the target's capabilities and decisions into the reference outline. Retain required headings and numbering conventions. Adapt project-specific names and optional content. Match the reference's explanatory depth and the balance of prose, figures and tables. Let the target determine module count and page count.
- For new work use a clean working copy of the reference when safe, or import its styles and reconstruct representative blocks in a clean document. When a separate mandatory template applies, use it as the base. For edits, apply the model only to the requested range of the accepted document.
- Populate real Word paragraphs, tables, captions, fields and cross-references. Preserve section breaks, style links and page settings. Replace all sample rows and figures. Trace technical claims to the target. Use confirmed metadata or pending values for names, dates and approval fields.
- Keep editable diagram sources. Where the reference uses native editable shapes and these are required, preserve that capability or report the limitation. For charts, match axes, units, legend, type and labeling using target data only.
- Inspect a representative body page with a table and a figure early. Adjust shared styles and drawing settings before repeating the pattern across the document.

## Compare and repair

Render the output using the same renderer and fonts as the baseline. Compare like pages at the same physical scale, even when page numbers differ. Check the cover, contents, each section type and **every** figure and table against its closest example. Check that arrows still express the correct dependency, all decision paths are legible and label size, spacing and line crossings hold up at printed size.

Preserve the sample’s conventions while correcting defects such as overlapping arrows, clipped text or a table touching a figure. Fix differences in the Word or diagram source, refresh affected assets and fields, then rerun the full page layout pass. Check for residual sample text, identifiers, headers, tracked changes, comments, document properties, links, alt text, old media and embedded objects in the new file. Preserve user-owned review history on scoped updates.

At handoff identify the reference filename, the architecture and flow examples used (caption or page where present), and material differences. If the reference could not be rendered, key formatting could not be reproduced, or the visual comparison is pending, label the result a draft and identify the affected pages or elements. Keep working previews and checklists internal unless requested.
