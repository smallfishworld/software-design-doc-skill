# Rendering and delivery

Select the view using the [diagram standard](diagram-standards.md). Keep rendering local unless the user authorizes sending project material elsewhere.

## Choose per figure

Honor an explicit tool, required notation and delivery constraints. Preserve a working source format on edits unless it prevents the requested change. Otherwise decide what the reviewer needs to see. One document may use both tools with consistent names, colors and captions.

| Question | Start with Mermaid when… | Start with PlantUML when… |
| --- | --- | --- |
| What depends on what? | A logical map, shallow layers, blocks or a pipeline convey the design. Use `flowchart` with labeled edges. | Component interfaces, ports, nested packages or deployment nodes carry meaning. Use component or deployment notation. |
| What happens next? | Actions, decisions and outcomes matter most. Use `flowchart`. | Handoffs between owners, parallel work with a join, or structured loops dominate. Use an activity diagram with lanes, forks or loops as needed. |
| Who exchanges messages? | A short request, response or event sequence fits a Markdown review. | Detailed interaction fragments, activations or formal UML conventions matter. |
| Which states or types matter? | Simple transitions or type relationships suffice. | Composite states, regions, stereotypes or precise UML relationships matter. |

For a supplied reference, choose the renderer that reproduces the sample’s notation, grouping, visual hierarchy and label density at page width. Compare the actual images before accepting the figure. If both fit, prefer the existing project convention, then native rendering in the target viewer. For GitHub Markdown, a supported Mermaid fence is convenient. Check viewer support before using newer syntax. For Word or static images, judge the rendered result at final size.

**Switch only for a concrete reason.** If the first render hides a boundary, crosses labels or obscures a branch, simplify the view first. If the problem persists and the other tool can preserve the meaning, render the same relationships with it. Compare correctness, readability at placement size and editability, in that order. Deliver one version per view unless comparison was requested. Do not draw every figure twice.

## Author and render

Keep one basename for the editable source (`.mmd` or `.puml`), SVG and optional PNG. For a source-only request or a single Markdown response in a compatible viewer, a fenced diagram can serve as the editable source.

Use stable ASCII IDs and quoted display labels for Mermaid. Follow the reference’s reading direction when legible. Without a model, prefer `flowchart TB` for branching flows and layered designs and `LR` for short paths that fit the page. Group related peers with a named `subgraph` only where the boundary matters. Cross-group edges can change the apparent layout. Check the result. In PlantUML use packages for real boundaries and hidden links only for layout.

Run the applicable command on the actual source in a fresh output location. Quote paths with spaces.

```bash
mmdc -i "flow.mmd" -o "flow.svg"
mmdc -i "flow.mmd" -o "flow.png" -s 2
plantuml -charset UTF-8 -tsvg "sequence.puml"
java -jar "/path/to/plantuml.jar" -charset UTF-8 -tsvg "sequence.puml"
```

Check exit status, freshness, nonempty output and absence of error images. Inspect the result at the target width using the [visual checks](diagram-standards.md#inspect-the-rendered-figure). Revise the source and regenerate affected assets after layout or content changes.

## Place the figure

- **Markdown files** — use a relative link such as `diagrams/flow.svg`. If the viewer cannot display SVG, reference the high-resolution PNG. Keep matching sources alongside the assets.
- **Word** — insert SVG only after checking the actual editor and target renderer. Otherwise insert a high-resolution PNG. Retain the source and SVG separately. Check the figure and caption on the rendered page. Editing an embedded image does not update its source.

## Recover from failure

1. Diagnose missing commands, fonts, JAR or layout dependencies. For a Mermaid browser error, check that an approved browser is installed and executable. If needed, pass `-p puppeteer-config.json` with the verified local `executablePath`. Retry after a specific fix.
2. If either renderer fails, use the other only when the required notation, ownership, directions and branch semantics survive. Otherwise preserve the requested source and flag the missing render. Skip unsolicited installations and public render services.
3. If rendering remains unavailable, preserve the source and note the failed capability, target section, caption and expected output. Supply commands for the actual source format. For Mermaid on Linux, include a Windows handoff when useful. With Mermaid CLI installed:

```powershell
mmdc -i ".\flow.mmd" -o ".\flow.svg"
mmdc -i ".\flow.mmd" -o ".\flow.png" -s 2
```

Complete the text. Label a Word file awaiting figures as a draft until verified images are inserted. ASCII drawings and raw source are unsuitable substitutes. For unrendered Markdown, state the verification limit and avoid broken asset links.
