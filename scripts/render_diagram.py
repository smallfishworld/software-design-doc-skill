#!/usr/bin/env python3
"""Render clean, grid-aligned SVG architecture diagrams and flowcharts from JSON specs.

Standard library only (Python 3.9+). Zero Graphviz / Mermaid / PlantUML dependencies.
Automatically applies the reference DOCX theme when --style-profile is supplied and
sizes text relative to the target Word placement width so printed labels stay readable.

Examples:
  python3 scripts/render_diagram.py examples/diagrams/components.json -o out/components.svg
  python3 scripts/render_diagram.py flow.json -o out/flow.svg --style-profile work/style-profile.json
"""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
from typing import Any

DEFAULT_THEME: dict[str, Any] = {
    "primary": "#1E4E79",
    "primary_dark": "#163A59",
    "primary_text": "#FFFFFF",
    "surface": "#EEF5FC",
    "surface_alt": "#F8FAFC",
    "border": "#7A99B8",
    "arrow": "#2C4C6B",
    "text": "#1E293B",
    "muted": "#475569",
    "accent": "#D97706",
    "warning_bg": "#FFF7E6",
    "warning_border": "#C28B37",
    "font_family": "PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans CJK SC, sans-serif",
    "target_width_cm": 15.5,
    "min_print_font_pt": 9.0,
}


def load_theme(style_profile: Path | None) -> dict[str, Any]:
    theme = dict(DEFAULT_THEME)
    if style_profile is None:
        return theme
    data = json.loads(style_profile.read_text(encoding="utf-8"))
    dt = data.get("diagram_theme", data)
    for k in DEFAULT_THEME:
        if k in dt and dt[k] is not None:
            theme[k] = dt[k]
    return theme


def text_width_em(text: str) -> float:
    """Estimate rendered string width in em units (CJK chars ~1.05em, ASCII ~0.6em)."""
    total = 0.0
    for ch in text:
        if ord(ch) > 127:
            total += 1.05
        elif ch.isupper():
            total += 0.68
        elif ch.isspace():
            total += 0.3
        else:
            total += 0.56
    return total


def svg_header(width: float, height: float, theme: dict[str, Any], title: str | None = None) -> list[str]:
    w = int(round(width))
    h = int(round(height))
    font = escape(theme["font_family"])
    arrow = escape(theme["arrow"])
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" font-family="{font}">',
    ]
    if title:
        lines.append(f"  <title>{escape(title)}</title>")
    lines.extend([
        "  <defs>",
        f'    <marker id="arrow" viewBox="0 0 10 8" refX="9" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">',
        f'      <path d="M 0 0.8 L 9 4 L 0 7.2 z" fill="{arrow}"/>',
        "    </marker>",
        f'    <marker id="arrow-muted" viewBox="0 0 10 8" refX="9" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">',
        f'      <path d="M 0 0.8 L 9 4 L 0 7.2 z" fill="{escape(theme["muted"])}"/>',
        "    </marker>",
        "    <filter id=\"node-shadow\" x=\"-4%\" y=\"-6%\" width=\"108%\" height=\"118%\">",
        '      <feDropShadow dx="0" dy="1.5" stdDeviation="2" flood-color="#0F172A" flood-opacity="0.06"/>',
        "    </filter>",
        "  </defs>",
        f'  <rect x="0" y="0" width="{w}" height="{h}" rx="10" fill="#FFFFFF"/>',
    ])
    return lines


def draw_edge_label(cx: float, cy: float, label: str, font_size: float, theme: dict[str, Any]) -> str:
    pad_x = 6
    lw = text_width_em(label) * font_size + pad_x * 2
    lh = font_size + 7
    rx = cx - lw / 2
    ry = cy - lh / 2
    return (
        f'  <g>\n'
        f'    <rect x="{rx:.1f}" y="{ry:.1f}" width="{lw:.1f}" height="{lh:.1f}" rx="4" '
        f'fill="#FFFFFF" fill-opacity="0.96" stroke="#E2E8F0" stroke-width="0.8"/>\n'
        f'    <text x="{cx:.1f}" y="{cy + font_size * 0.35:.1f}" text-anchor="middle" '
        f'font-size="{font_size:.1f}" fill="{escape(theme["muted"])}">{escape(label)}</text>\n'
        f'  </g>'
    )


def render_node_box(
    x: float,
    y: float,
    w: float,
    h: float,
    node: dict[str, Any],
    theme: dict[str, Any],
    font_size: float,
) -> list[str]:
    role = node.get("role", "peer")
    shape = node.get("shape", "rect")
    label = str(node.get("label", node.get("id", "")))
    sublabel = node.get("sublabel")

    if role == "primary":
        fill, stroke, text_color = theme["primary"], theme["primary_dark"], theme["primary_text"]
        sub_color = "#DCE8F5"
        sw = 1.6
    elif role == "external":
        fill, stroke, text_color = "#F1F5F9", "#94A3B8", theme["text"]
        sub_color = theme["muted"]
        sw = 1.3
    elif role == "decision":
        fill, stroke, text_color = theme["warning_bg"], theme["warning_border"], theme["text"]
        sub_color = theme["muted"]
        sw = 1.4
    else:
        fill, stroke, text_color = theme["surface"], theme["border"], theme["text"]
        sub_color = theme["muted"]
        sw = 1.3

    lines: list[str] = ['  <g filter="url(#node-shadow)">']
    if shape == "database":
        ry = 8.0
        body_path = (
            f"M {x:.1f} {y + ry:.1f} "
            f"A {w / 2:.1f} {ry:.1f} 0 0 1 {x + w:.1f} {y + ry:.1f} "
            f"L {x + w:.1f} {y + h - ry:.1f} "
            f"A {w / 2:.1f} {ry:.1f} 0 0 1 {x:.1f} {y + h - ry:.1f} Z"
        )
        lines.append(f'    <path d="{body_path}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        lines.append(
            f'    <ellipse cx="{x + w / 2:.1f}" cy="{y + ry:.1f}" rx="{w / 2:.1f}" ry="{ry:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        text_y = y + h / 2 + (ry * 0.35)
    elif shape == "pill":
        r = h / 2
        lines.append(
            f'    <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        text_y = y + h / 2
    elif shape == "diamond":
        cx, cy = x + w / 2, y + h / 2
        pts = f"{cx:.1f},{y:.1f} {x + w:.1f},{cy:.1f} {cx:.1f},{y + h:.1f} {x:.1f},{cy:.1f}"
        lines.append(f'    <polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')
        text_y = cy
    else:
        dash = ' stroke-dasharray="5,3"' if role == "external" else ""
        lines.append(
            f'    <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>'
        )
        text_y = y + h / 2

    if sublabel:
        lines.append(
            f'    <text x="{x + w / 2:.1f}" y="{text_y - 3:.1f}" text-anchor="middle" '
            f'font-size="{font_size:.1f}" font-weight="600" fill="{text_color}">{escape(label)}</text>'
        )
        lines.append(
            f'    <text x="{x + w / 2:.1f}" y="{text_y + font_size * 0.95:.1f}" text-anchor="middle" '
            f'font-size="{max(font_size - 2.2, 10.0):.1f}" fill="{sub_color}">{escape(str(sublabel))}</text>'
        )
    else:
        weight = "600" if role == "primary" else "500"
        lines.append(
            f'    <text x="{x + w / 2:.1f}" y="{text_y + font_size * 0.35:.1f}" text-anchor="middle" '
            f'font-size="{font_size:.1f}" font-weight="{weight}" fill="{text_color}">{escape(label)}</text>'
        )
    lines.append("  </g>")
    return lines


def compute_node_size(node: dict[str, Any], font_size: float, min_w: float = 136.0, base_h: float = 48.0) -> tuple[float, float]:
    label = str(node.get("label", node.get("id", "")))
    sub = str(node.get("sublabel", "") or "")
    shape = node.get("shape", "rect")
    lw = text_width_em(label) * font_size
    sw = text_width_em(sub) * max(font_size - 2.2, 10.0) if sub else 0.0
    w = max(min_w, max(lw, sw) + 38.0)
    h = base_h + (14.0 if sub else 0.0)
    if shape == "diamond":
        w = max(148.0, lw + 58.0)
        h = max(62.0, font_size * 3.8)
    elif shape == "database":
        h = max(56.0, h + 6.0)
    elif shape == "pill":
        h = max(40.0, base_h - 6.0)
    return w, h


def route_orthogonal(
    src: tuple[float, float, float, float],
    dst: tuple[float, float, float, float],
) -> tuple[str, float, float]:
    """Return an SVG orthogonal path string and midpoint (lx, ly) for the edge label."""
    sx, sy, sw, sh = src
    dx, dy, dw, dh = dst
    scx, scy = sx + sw / 2, sy + sh / 2
    dcx, dcy = dx + dw / 2, dy + dh / 2

    # Same row (horizontal connection)
    if abs(scy - dcy) < 12:
        if dcx >= scx:
            x1, y1 = sx + sw, scy
            x2, y2 = dx, dcy
        else:
            x1, y1 = sx, scy
            x2, y2 = dx + dw, dcy
        return f"M {x1:.1f} {y1:.1f} L {x2:.1f} {y2:.1f}", (x1 + x2) / 2, y1 - 12

    # Downward connection
    if dcy > scy:
        x1, y1 = scx, sy + sh
        x2, y2 = dcx, dy
        if abs(x1 - x2) < 4:
            return f"M {x1:.1f} {y1:.1f} L {x2:.1f} {y2:.1f}", x1, (y1 + y2) / 2
        mid_y = y1 + (y2 - y1) * 0.5
        path = f"M {x1:.1f} {y1:.1f} L {x1:.1f} {mid_y:.1f} L {x2:.1f} {mid_y:.1f} L {x2:.1f} {y2:.1f}"
        return path, (x1 + x2) / 2, mid_y

    # Upward / return connection
    x1, y1 = scx, sy
    x2, y2 = dcx, dy + dh
    mid_y = y1 + (y2 - y1) * 0.5
    path = f"M {x1:.1f} {y1:.1f} L {x1:.1f} {mid_y:.1f} L {x2:.1f} {mid_y:.1f} L {x2:.1f} {y2:.1f}"
    return path, (x1 + x2) / 2, mid_y


def render_architecture(spec: dict[str, Any], theme: dict[str, Any]) -> str:
    layers: list[dict[str, Any]] = spec.get("layers", [])
    edges: list[dict[str, Any]] = spec.get("edges", [])
    title = spec.get("title")

    font_size = float(spec.get("font_size", 14.0))
    label_font_size = max(font_size - 2.0, 11.5)
    pad_x = 34.0
    pad_y = 26.0
    layer_pad_x = 24.0
    layer_pad_top = 34.0
    layer_pad_bottom = 20.0
    node_gap_x = 84.0
    layer_gap_y = 48.0

    # Compute sizes for all layers
    layer_metrics: list[tuple[float, float, list[tuple[dict[str, Any], float, float]]]] = []
    max_inner_w = 460.0
    for layer in layers:
        nodes = layer.get("nodes", [])
        sized = [(n, *compute_node_size(n, font_size)) for n in nodes]
        inner_w = sum(w for _, w, _ in sized) + node_gap_x * max(len(sized) - 1, 0)
        max_h = max((h for _, _, h in sized), default=48.0)
        max_inner_w = max(max_inner_w, inner_w)
        layer_metrics.append((inner_w, max_h, sized))

    band_w = max_inner_w + layer_pad_x * 2
    total_w = band_w + pad_x * 2
    cur_y = pad_y
    if title:
        cur_y += 32.0

    boxes: dict[str, tuple[float, float, float, float]] = {}
    band_rects: list[tuple[float, float, float, float, dict[str, Any]]] = []
    node_items: list[tuple[float, float, float, float, dict[str, Any]]] = []

    for layer, (inner_w, max_h, sized) in zip(layers, layer_metrics):
        has_label = bool(layer.get("label"))
        top_pad = layer_pad_top if has_label else 18.0
        band_h = max_h + top_pad + layer_pad_bottom
        bx = pad_x
        by = cur_y
        band_rects.append((bx, by, band_w, band_h, layer))

        start_x = bx + (band_w - inner_w) / 2.0
        nx = start_x
        for node, nw, nh in sized:
            ny = by + top_pad + (max_h - nh) / 2.0
            boxes[node["id"]] = (nx, ny, nw, nh)
            node_items.append((nx, ny, nw, nh, node))
            nx += nw + node_gap_x
        cur_y += band_h + layer_gap_y

    total_h = cur_y - layer_gap_y + pad_y
    out = svg_header(total_w, total_h, theme, title=title)
    if title:
        out.append(
            f'  <text x="{total_w / 2:.1f}" y="{pad_y + 18:.1f}" text-anchor="middle" '
            f'font-size="{font_size + 2.5:.1f}" font-weight="700" fill="{escape(theme["primary_dark"])}">{escape(title)}</text>'
        )

    # Layer bands
    for bx, by, bw, bh, layer in band_rects:
        lstyle = layer.get("style", "group")
        fill = "#F8FAFC" if lstyle != "external" else "#FFFFFF"
        stroke = theme["border"] if lstyle != "external" else "#CBD5E1"
        dash = ' stroke-dasharray="6,4"' if lstyle == "external" else ""
        out.append(
            f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="10" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.2"{dash}/>'
        )
        if layer.get("label"):
            out.append(
                f'  <text x="{bx + 14:.1f}" y="{by + 20:.1f}" font-size="{font_size - 1.5:.1f}" '
                f'font-weight="600" fill="{escape(theme["primary_dark"])}">{escape(layer["label"])}</text>'
            )

    # Edges (behind nodes/labels, labels drawn on top after nodes)
    edge_labels: list[tuple[float, float, str]] = []
    for edge in edges:
        src_id, dst_id = edge["from"], edge["to"]
        if src_id not in boxes or dst_id not in boxes:
            continue
        path, lx, ly = route_orthogonal(boxes[src_id], boxes[dst_id])
        dashed = edge.get("style") == "dashed"
        color = theme["muted"] if dashed else theme["arrow"]
        marker = "url(#arrow-muted)" if dashed else "url(#arrow)"
        dash_attr = ' stroke-dasharray="5,4"' if dashed else ""
        out.append(
            f'  <path d="{path}" fill="none" stroke="{color}" stroke-width="1.5"{dash_attr} marker-end="{marker}"/>'
        )
        if edge.get("label"):
            edge_labels.append((lx, ly, str(edge["label"])))

    # Nodes
    for nx, ny, nw, nh, node in node_items:
        out.extend(render_node_box(nx, ny, nw, nh, node, theme, font_size))

    # Edge labels on top so they are never occluded
    for lx, ly, label in edge_labels:
        out.append(draw_edge_label(lx, ly, label, label_font_size, theme))

    out.append("</svg>\n")
    return "\n".join(out)


def render_flowchart(spec: dict[str, Any], theme: dict[str, Any]) -> str:
    nodes: list[dict[str, Any]] = spec.get("nodes", [])
    edges: list[dict[str, Any]] = spec.get("edges", [])
    lanes: list[dict[str, Any]] = spec.get("lanes", [])
    title = spec.get("title")

    font_size = float(spec.get("font_size", 13.5))
    label_font_size = max(font_size - 2.0, 11.0)
    pad_x = 34.0
    pad_y = 26.0
    lane_header_h = 34.0 if lanes else 0.0
    col_gap = 46.0
    row_gap = 42.0

    # Determine grid coordinates (row, col)
    lane_index = {lane["id"]: i for i, lane in enumerate(lanes)}
    node_pos: dict[str, tuple[int, int]] = {}
    max_col = 0
    max_row = 0
    for idx, node in enumerate(nodes):
        row = int(node.get("row", idx))
        if "col" in node:
            col = int(node["col"])
        elif node.get("lane") in lane_index:
            col = lane_index[node["lane"]]
        else:
            col = 0
        node_pos[node["id"]] = (row, col)
        max_row = max(max_row, row)
        max_col = max(max_col, col)

    num_cols = max(len(lanes), max_col + 1)
    num_rows = max_row + 1

    # Column widths and row heights
    sized_nodes: dict[str, tuple[float, float]] = {
        n["id"]: compute_node_size(n, font_size, min_w=132.0, base_h=44.0) for n in nodes
    }
    col_widths = [180.0] * num_cols
    row_heights = [52.0] * num_rows
    for n in nodes:
        r, c = node_pos[n["id"]]
        nw, nh = sized_nodes[n["id"]]
        col_widths[c] = max(col_widths[c], nw + 42.0)
        row_heights[r] = max(row_heights[r], nh)

    # Compute pixel origins
    col_x: list[float] = []
    cx = pad_x
    for cw in col_widths:
        col_x.append(cx)
        cx += cw + (0.0 if lanes else col_gap)
    content_w = cx - pad_x - (0.0 if lanes else col_gap)
    total_w = content_w + pad_x * 2

    top_y = pad_y + (32.0 if title else 0.0)
    row_y: list[float] = []
    cy = top_y + lane_header_h + 24.0
    for rh in row_heights:
        row_y.append(cy)
        cy += rh + row_gap
    total_h = cy - row_gap + 24.0 + pad_y

    boxes: dict[str, tuple[float, float, float, float]] = {}
    for n in nodes:
        r, c = node_pos[n["id"]]
        nw, nh = sized_nodes[n["id"]]
        x = col_x[c] + (col_widths[c] - nw) / 2.0
        y = row_y[r] + (row_heights[r] - nh) / 2.0
        boxes[n["id"]] = (x, y, nw, nh)

    out = svg_header(total_w, total_h, theme, title=title)
    if title:
        out.append(
            f'  <text x="{total_w / 2:.1f}" y="{pad_y + 18:.1f}" text-anchor="middle" '
            f'font-size="{font_size + 2.5:.1f}" font-weight="700" fill="{escape(theme["primary_dark"])}">{escape(title)}</text>'
        )

    # Optional swimlanes
    if lanes:
        lane_h = total_h - top_y - pad_y
        for i, lane in enumerate(lanes):
            lx = col_x[i]
            lw = col_widths[i]
            bg = "#FFFFFF" if i % 2 == 0 else "#F8FAFC"
            out.append(
                f'  <rect x="{lx:.1f}" y="{top_y:.1f}" width="{lw:.1f}" height="{lane_h:.1f}" '
                f'fill="{bg}" stroke="#CBD5E1" stroke-width="1"/>'
            )
            out.append(
                f'  <rect x="{lx:.1f}" y="{top_y:.1f}" width="{lw:.1f}" height="{lane_header_h:.1f}" '
                f'fill="{theme["surface"]}" stroke="#CBD5E1" stroke-width="1"/>'
            )
            out.append(
                f'  <text x="{lx + lw / 2:.1f}" y="{top_y + lane_header_h / 2 + font_size * 0.35:.1f}" '
                f'text-anchor="middle" font-size="{font_size - 0.5:.1f}" font-weight="600" '
                f'fill="{escape(theme["primary_dark"])}">{escape(lane["label"])}</text>'
            )

    # Edges
    edge_labels: list[tuple[float, float, str]] = []
    for edge in edges:
        src_id, dst_id = edge["from"], edge["to"]
        if src_id not in boxes or dst_id not in boxes:
            continue
        path, lx, ly = route_orthogonal(boxes[src_id], boxes[dst_id])
        dashed = edge.get("style") == "dashed"
        color = theme["muted"] if dashed else theme["arrow"]
        marker = "url(#arrow-muted)" if dashed else "url(#arrow)"
        dash_attr = ' stroke-dasharray="5,4"' if dashed else ""
        out.append(
            f'  <path d="{path}" fill="none" stroke="{color}" stroke-width="1.5"{dash_attr} marker-end="{marker}"/>'
        )
        if edge.get("label"):
            edge_labels.append((lx, ly, str(edge["label"])))

    # Nodes
    for n in nodes:
        x, y, w, h = boxes[n["id"]]
        out.extend(render_node_box(x, y, w, h, n, theme, font_size))

    # Labels on top
    for lx, ly, label in edge_labels:
        out.append(draw_edge_label(lx, ly, label, label_font_size, theme))

    out.append("</svg>\n")
    return "\n".join(out)


def render_spec(spec: dict[str, Any], theme: dict[str, Any]) -> str:
    dtype = spec.get("type", "architecture").lower()
    if dtype == "architecture":
        return render_architecture(spec, theme)
    if dtype == "flowchart":
        return render_flowchart(spec, theme)
    raise ValueError(f"Unsupported diagram type: {dtype!r} (expected 'architecture' or 'flowchart')")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path, help="Diagram JSON spec")
    parser.add_argument("-o", "--out", type=Path, required=True, help="Output SVG path")
    parser.add_argument("--style-profile", type=Path,
                        help="Optional style-profile.json produced by extract_ref_style.py")
    args = parser.parse_args(argv)

    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    theme = load_theme(args.style_profile)
    svg = render_spec(spec, theme)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(svg, encoding="utf-8")
    print(f"Rendered: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
