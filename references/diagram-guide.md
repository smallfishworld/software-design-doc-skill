# Rendering and delivery

Select the view using the [diagram standard](diagram-standards.md). Keep rendering local unless the user authorizes sending project material elsewhere.

## Choose per figure

Honor an explicit tool, required notation and delivery constraints. Preserve a working source format on edits unless it prevents the requested change.

| View / need | Recommended default | When to switch |
| --- | --- | --- |
| Logical architecture, layered subsystems, external boundaries | **`scripts/render_diagram.py`** (`type: "architecture"` JSON → crisp grid-aligned SVG) | Use PlantUML with generated theme when formal UML component ports/interfaces or deployment nodes carry meaning. |
| Flowcharts, decision paths, swimlanes | **`scripts/render_diagram.py`** (`type: "flowchart"` JSON → clean orthogonal SVG) | Use Mermaid with generated theme for lightweight Markdown-only inline fences. |
| Sequence, state, class/ER | Mermaid (`-c themes/mermaid-theme.json`) or PlantUML (`!include themes/plantuml-theme.puml`) | Pick Mermaid for concise Markdown reviews, PlantUML for detailed interaction fragments or composite states. |

**Why `render_diagram.py` is preferred for Word HLDs:** Graphviz-based PlantUML and default Mermaid layouts frequently produce curved arrows, awkward spacing, huge empty margins and inconsistent box proportions. `render_diagram.py` uses zero external dependencies (Python 3.9+ stdlib), enforces a strict alignment grid, orthogonal connectors, white-halo edge labels, rounded corners and automatically inherits the reference DOCX palette, CJK font fallback chain and printable width from `style-profile.json`.

## Print-size typography scaling table

When inserting an SVG/PNG into an A4 Word document (typical usable width **15–16 cm**), verify that labels stay legible at final printed size:

| Target Word width | SVG canvas width | Recommended node `font_size` | Printed label size |
| --- | --- | --- | --- |
| 15.5 cm (~439 pt) | 680 px | 14 px | ~9.0 pt |
| 15.5 cm (~439 pt) | 820 px | 17 px | ~9.1 pt |
| 15.5 cm (~439 pt) | 1000 px | 21 px | ~9.2 pt |
| 14.0 cm (~397 pt) | 700 px | 16 px | ~9.1 pt |

Avoid drawing overly wide diagrams (1200–1600 px) with tiny 12 px labels: scaling them down to 15 cm shrinks text to 5–6 pt. Split dense views instead.

## CJK fonts (never hardcode a missing font)

Always run `python3 scripts/check_environment.py --scope diagrams` first to check detected local CJK fonts (`cjk-fonts`). Use a fallback font chain instead of hardcoding `Noto Sans CJK SC`:

```text
PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans CJK SC, sans-serif
```

`extract_ref_style.py --emit-theme-dir <dir>` automatically puts the reference document's East Asian font first in the chain and writes both `mermaid-theme.json` and `plantuml-theme.puml`.

## Author and render

### Option A — Grid-aligned SVG (`render_diagram.py`, zero external dependencies)

```bash
python3 scripts/render_diagram.py "examples/diagrams/components.json" \
  -o "diagrams/components.svg" \
  --style-profile "work/style-profile.json"
```

Keep the `.json` spec alongside the rendered `.svg`. See `examples/diagrams/components.json` and `examples/diagrams/activity.json` for working templates.

### Option B — Mermaid / PlantUML with reference theme

```bash
mmdc -i "flow.mmd" -o "flow.svg" -c "work/themes/mermaid-theme.json"
mmdc -i "flow.mmd" -o "flow.png" -s 2 -c "work/themes/mermaid-theme.json"
plantuml -charset UTF-8 -tsvg "sequence.puml"
java -jar "/path/to/plantuml.jar" -charset UTF-8 -tsvg "sequence.puml"
```

Check exit status, freshness, nonempty output and absence of error images. Inspect the result at target width using [visual checks](diagram-standards.md#inspect-the-rendered-figure).

## Place the figure

- **Markdown files** — use a relative link such as `diagrams/flow.svg`. If the viewer cannot display SVG, reference the high-resolution PNG. Keep matching sources alongside the assets.
- **Word** — insert SVG only after checking the target Word/LibreOffice workflow renders it correctly. Otherwise insert a high-resolution PNG (≥ 2× scale / ≥ 192 DPI). Retain the editable `.json`/`.puml`/`.mmd` source and SVG separately.

## Recover from failure

1. If Mermaid or PlantUML is unavailable or produces broken Chinese glyphs/messy routing, switch to `scripts/render_diagram.py` (`type: "architecture"` or `"flowchart"`).
2. For Mermaid browser errors, pass `-p puppeteer-config.json` with the verified local `executablePath`.
3. Skip unsolicited installations and public render services. If rendering remains unavailable for a specialized UML view, preserve the source, note the failed capability, and label any Word file awaiting figures as a draft.
