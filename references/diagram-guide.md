# Rendering and delivery

Select the view using the [diagram standard](diagram-standards.md). Keep rendering local unless the user authorizes sending project material elsewhere.

- Prefer Mermaid for logical architecture, block diagrams, ordinary flowcharts, trees, functional decomposition and data pipelines.
- Prefer PlantUML for formal UML component, class, sequence, state, activity and deployment views. Preserve required notation when falling back. Do not silently relabel a sketch as formal UML.

## Author and render

Keep one basename for the editable source (`.mmd` or `.puml`), SVG and optional PNG. For a source-only request or a single Markdown response in a compatible viewer, a fenced diagram can serve as the editable source.

Use stable ASCII IDs and quoted display labels for Mermaid. Prefer `flowchart TB` for branching flows and layered designs. Reserve `LR` for short paths that fit the page. Group related peers with a named `subgraph` only where the boundary matters. Cross-group edges can change the apparent layout. Check the result. In PlantUML use packages for real boundaries and hidden links only for layout.

Run the applicable command on the actual source in a fresh output location. Quote paths with spaces.

```bash
mmdc -i "flow.mmd" -o "flow.svg"
mmdc -i "flow.mmd" -o "flow.png" -s 2
plantuml -tsvg "sequence.puml"
java -jar "/path/to/plantuml.jar" -tsvg "sequence.puml"
```

Check exit status, freshness, nonempty output and absence of error images. Inspect the result at the target width using the [visual checks](diagram-standards.md#inspect-the-rendered-figure). Revise the source and regenerate affected assets after layout or content changes.

## Place the figure

- **Markdown files** — use a relative link such as `diagrams/flow.svg`. If the viewer cannot display SVG, reference the high-resolution PNG. Keep matching sources alongside the assets.
- **Word** — insert SVG only after checking the actual editor and target renderer. Otherwise insert a high-resolution PNG. Retain the source and SVG separately. Check the figure and caption on the rendered page. Editing an embedded image does not update its source.

## Recover from failure

1. Diagnose missing commands, fonts, JAR or layout dependencies. For a Mermaid browser error, check that an approved browser is installed and executable. If needed, pass `-p puppeteer-config.json` with the verified local `executablePath`. Retry after a specific fix.
2. When PlantUML fails, try an equivalent Mermaid view if the task permits it. Keep the original source when required. Skip unsolicited installations and public render services.
3. If Linux rendering remains unavailable, preserve the source, note the failed capability, target section, caption and expected output. Supply commands for a working environment. For Windows with Mermaid CLI installed:

```powershell
mmdc -i ".\flow.mmd" -o ".\flow.svg"
mmdc -i ".\flow.mmd" -o ".\flow.png" -s 2
```

Complete the text. Label a Word file awaiting figures as a draft until verified images are inserted. ASCII drawings and raw source are unsuitable substitutes. For unrendered Markdown, state the verification limit and avoid broken asset links.
