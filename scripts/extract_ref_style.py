#!/usr/bin/env python3
"""Extract an authoritative style profile and diagram theme from a reference DOCX.

Standard library only (Python 3.9+). Read-only: never modifies the reference file.

Examples:
  python3 scripts/extract_ref_style.py reference.docx -o work/style-profile.json
  python3 scripts/extract_ref_style.py reference.docx -o work/style-profile.json --emit-theme-dir work/themes
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from typing import Any
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS = {"w": W_NS, "a": A_NS}
W = f"{{{W_NS}}}"
A = f"{{{A_NS}}}"

TWIPS_PER_CM = 566.929133858
TWIPS_PER_PT = 20.0
DEFAULT_CJK_FONT_CHAIN = [
    "PingFang SC",
    "Hiragino Sans GB",
    "Microsoft YaHei",
    "Noto Sans CJK SC",
    "sans-serif",
]
HEADING_RE = re.compile(r"^(?:heading\s*([1-6])|标题\s*([1-6])|h([1-6]))$", re.IGNORECASE)
CAPTION_RE = re.compile(r"^(?:caption|题注|图表题|figure|table)", re.IGNORECASE)


def wattr(el: ET.Element | None, name: str, default: str | None = None) -> str | None:
    if el is None:
        return default
    return el.get(f"{W}{name}", default)


def normalize_hex(color: str | None) -> str | None:
    if not color:
        return None
    value = color.strip().lstrip("#").upper()
    if value in {"AUTO", "NONE", ""}:
        return None
    if re.fullmatch(r"[0-9A-F]{6}", value):
        return f"#{value}"
    return None


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    c = hex_color.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def mix_hex(a: str, b: str, ratio_b: float) -> str:
    ra, ga, ba = hex_to_rgb(a)
    rb, gb, bb = hex_to_rgb(b)
    r = round(ra * (1 - ratio_b) + rb * ratio_b)
    g = round(ga * (1 - ratio_b) + gb * ratio_b)
    bl = round(ba * (1 - ratio_b) + bb * ratio_b)
    return f"#{r:02X}{g:02X}{bl:02X}"


def is_neutral_dark(hex_color: str) -> bool:
    r, g, b = hex_to_rgb(hex_color)
    return max(r, g, b) < 85 and (max(r, g, b) - min(r, g, b)) < 25


def is_neutral_light(hex_color: str) -> bool:
    r, g, b = hex_to_rgb(hex_color)
    return min(r, g, b) > 220


def twips_to_cm(twips: int | None) -> float | None:
    if twips is None:
        return None
    return round(twips / TWIPS_PER_CM, 2)


def twips_to_pt(twips: int | None) -> float | None:
    if twips is None:
        return None
    return round(twips / TWIPS_PER_PT, 2)


def parse_int(val: str | None) -> int | None:
    if val is None:
        return None
    try:
        return int(val)
    except ValueError:
        return None


def extract_theme(zf: ZipFile) -> dict[str, Any]:
    theme: dict[str, Any] = {
        "colors": {},
        "major_font": {},
        "minor_font": {},
    }
    if "word/theme/theme1.xml" not in zf.namelist():
        return theme

    root = ET.fromstring(zf.read("word/theme/theme1.xml"))
    clr = root.find(".//a:clrScheme", NS)
    if clr is not None:
        for child in clr:
            tag = child.tag.split("}")[-1]
            srgb = child.find("a:srgbClr", NS)
            sys_clr = child.find("a:sysClr", NS)
            val = None
            if srgb is not None:
                val = normalize_hex(srgb.get("val"))
            elif sys_clr is not None:
                val = normalize_hex(sys_clr.get("lastClr") or sys_clr.get("val"))
            if val:
                theme["colors"][tag] = val

    font_scheme = root.find(".//a:fontScheme", NS)
    if font_scheme is not None:
        for key, tag in (("major_font", "majorFont"), ("minor_font", "minorFont")):
            node = font_scheme.find(f"a:{tag}", NS)
            if node is None:
                continue
            latin = node.find("a:latin", NS)
            ea = node.find("a:ea", NS)
            hans = node.find("a:font[@script='Hans']", NS)
            data: dict[str, str] = {}
            if latin is not None and latin.get("typeface"):
                data["latin"] = latin.get("typeface", "")
            ea_face = (ea.get("typeface") if ea is not None else "") or (
                hans.get("typeface") if hans is not None else ""
            )
            if ea_face:
                data["east_asia"] = ea_face
            theme[key] = data
    return theme


def extract_rpr(rpr: ET.Element | None) -> dict[str, Any]:
    if rpr is None:
        return {}
    out: dict[str, Any] = {}
    rfonts = rpr.find("w:rFonts", NS)
    if rfonts is not None:
        for attr_name, key in (
            ("ascii", "ascii_font"),
            ("hAnsi", "hansi_font"),
            ("eastAsia", "east_asia_font"),
            ("cs", "cs_font"),
        ):
            val = wattr(rfonts, attr_name)
            if val:
                out[key] = val
    sz = parse_int(wattr(rpr.find("w:sz", NS), "val"))
    if sz is not None:
        out["size_pt"] = round(sz / 2.0, 1)
    sz_cs = parse_int(wattr(rpr.find("w:szCs", NS), "val"))
    if sz_cs is not None:
        out["size_cs_pt"] = round(sz_cs / 2.0, 1)
    color = normalize_hex(wattr(rpr.find("w:color", NS), "val"))
    if color:
        out["color"] = color
    bold = rpr.find("w:b", NS)
    if bold is not None:
        val = wattr(bold, "val")
        out["bold"] = val not in {"0", "false", "False"}
    return out


def extract_ppr(ppr: ET.Element | None) -> dict[str, Any]:
    if ppr is None:
        return {}
    out: dict[str, Any] = {}
    jc = wattr(ppr.find("w:jc", NS), "val")
    if jc:
        out["alignment"] = jc
    spacing = ppr.find("w:spacing", NS)
    if spacing is not None:
        before = parse_int(wattr(spacing, "before"))
        after = parse_int(wattr(spacing, "after"))
        line = parse_int(wattr(spacing, "line"))
        line_rule = wattr(spacing, "lineRule")
        if before is not None:
            out["space_before_pt"] = twips_to_pt(before)
        if after is not None:
            out["space_after_pt"] = twips_to_pt(after)
        if line is not None:
            if line_rule in {None, "auto"}:
                out["line_spacing_ratio"] = round(line / 240.0, 2)
            else:
                out["line_spacing_pt"] = twips_to_pt(line)
                out["line_spacing_rule"] = line_rule
    ind = ppr.find("w:ind", NS)
    if ind is not None:
        fl = parse_int(wattr(ind, "firstLine"))
        flc = parse_int(wattr(ind, "firstLineChars"))
        left = parse_int(wattr(ind, "left"))
        if fl is not None:
            out["first_line_indent_pt"] = twips_to_pt(fl)
        if flc is not None:
            out["first_line_indent_chars"] = round(flc / 100.0, 2)
        if left is not None:
            out["left_indent_pt"] = twips_to_pt(left)
    return out


def merge_props(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for k, v in override.items():
        if v is not None and v != "":
            merged[k] = v
    return merged


def extract_styles(zf: ZipFile) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    doc_defaults: dict[str, Any] = {}
    styles: dict[str, dict[str, Any]] = {}
    if "word/styles.xml" not in zf.namelist():
        return doc_defaults, styles

    root = ET.fromstring(zf.read("word/styles.xml"))
    dd_rpr = extract_rpr(root.find("w:docDefaults/w:rPrDefault/w:rPr", NS))
    dd_ppr = extract_ppr(root.find("w:docDefaults/w:pPrDefault/w:pPr", NS))
    doc_defaults = merge_props(dd_rpr, dd_ppr)

    raw: dict[str, dict[str, Any]] = {}
    for st in root.findall("w:style", NS):
        sid = wattr(st, "styleId")
        stype = wattr(st, "type")
        if not sid or stype != "paragraph":
            continue
        name = wattr(st.find("w:name", NS), "val") or sid
        based_on = wattr(st.find("w:basedOn", NS), "val")
        is_default = wattr(st, "default") == "1"
        props = merge_props(
            extract_ppr(st.find("w:pPr", NS)),
            extract_rpr(st.find("w:rPr", NS)),
        )
        raw[sid] = {
            "style_id": sid,
            "name": name,
            "based_on": based_on,
            "default": is_default,
            "props": props,
        }

    def resolve(sid: str, seen: set[str]) -> dict[str, Any]:
        if sid in seen or sid not in raw:
            return dict(doc_defaults)
        seen.add(sid)
        info = raw[sid]
        base = resolve(info["based_on"], seen) if info["based_on"] else dict(doc_defaults)
        return merge_props(base, info["props"])

    for sid, info in raw.items():
        styles[sid] = {
            "style_id": sid,
            "name": info["name"],
            "default": info["default"],
            "props": resolve(sid, set()),
        }
    return doc_defaults, styles


def classify_style(style_id: str, name: str, is_default: bool) -> str | None:
    for candidate in (name.strip(), style_id.strip()):
        m = HEADING_RE.match(candidate)
        if m:
            level = next(g for g in m.groups() if g is not None)
            return f"heading{level}"
        if CAPTION_RE.match(candidate):
            return "caption"
        if candidate.lower() in {"normal", "正文"}:
            return "normal"
    if is_default:
        return "normal"
    return None


def dominant_values(samples: list[dict[str, Any]]) -> dict[str, Any]:
    if not samples:
        return {}
    out: dict[str, Any] = {}
    keys = {k for s in samples for k in s.keys()}
    for k in sorted(keys):
        vals = [s[k] for s in samples if k in s and s[k] is not None]
        if not vals:
            continue
        winner, _ = Counter(vals).most_common(1)[0]
        out[k] = winner
    return out


def extract_page_setup(doc_root: ET.Element) -> dict[str, Any]:
    sect = doc_root.findall(".//w:sectPr", NS)
    if not sect:
        return {}
    sp = sect[-1]
    pg_sz = sp.find("w:pgSz", NS)
    pg_mar = sp.find("w:pgMar", NS)
    w_twips = parse_int(wattr(pg_sz, "w"))
    h_twips = parse_int(wattr(pg_sz, "h"))
    orient = wattr(pg_sz, "orient", "portrait")
    left = parse_int(wattr(pg_mar, "left"))
    right = parse_int(wattr(pg_mar, "right"))
    top = parse_int(wattr(pg_mar, "top"))
    bottom = parse_int(wattr(pg_mar, "bottom"))
    header = parse_int(wattr(pg_mar, "header"))
    footer = parse_int(wattr(pg_mar, "footer"))
    content_w = (w_twips - left - right) if (w_twips and left is not None and right is not None) else None
    return {
        "orientation": orient,
        "width_twips": w_twips,
        "height_twips": h_twips,
        "width_cm": twips_to_cm(w_twips),
        "height_cm": twips_to_cm(h_twips),
        "margins_twips": {
            "top": top,
            "bottom": bottom,
            "left": left,
            "right": right,
            "header": header,
            "footer": footer,
        },
        "margins_cm": {
            "top": twips_to_cm(top),
            "bottom": twips_to_cm(bottom),
            "left": twips_to_cm(left),
            "right": twips_to_cm(right),
            "header": twips_to_cm(header),
            "footer": twips_to_cm(footer),
        },
        "content_width_cm": twips_to_cm(content_w),
    }


def extract_document_usage(
    doc_root: ET.Element,
    styles: dict[str, dict[str, Any]],
) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    role_samples: dict[str, list[dict[str, Any]]] = {}
    table_header_samples: list[dict[str, Any]] = []
    table_body_samples: list[dict[str, Any]] = []
    table_header_fills: Counter[str] = Counter()
    table_border_colors: Counter[str] = Counter()
    table_border_sizes: Counter[int] = Counter()

    def paragraph_effective(p: ET.Element) -> tuple[str | None, dict[str, Any]]:
        ppr = p.find("w:pPr", NS)
        pstyle_id = wattr(ppr.find("w:pStyle", NS), "val") if ppr is not None else None
        base = styles[pstyle_id]["props"] if pstyle_id and pstyle_id in styles else {}
        merged = merge_props(base, extract_ppr(ppr))
        # Take the most common run formatting among non-empty runs
        run_props: list[dict[str, Any]] = []
        for r in p.findall("w:r", NS):
            text = "".join(t.text or "" for t in r.findall("w:t", NS)).strip()
            if not text:
                continue
            rp = extract_rpr(r.find("w:rPr", NS))
            if rp:
                run_props.append(rp)
        if run_props:
            merged = merge_props(merged, dominant_values(run_props))
        return pstyle_id, merged

    body = doc_root.find("w:body", NS)
    if body is not None:
        for p in body.findall("w:p", NS):
            text = "".join(t.text or "" for t in p.findall(".//w:t", NS)).strip()
            if not text:
                continue
            pstyle_id, props = paragraph_effective(p)
            role = None
            if pstyle_id and pstyle_id in styles:
                s = styles[pstyle_id]
                role = classify_style(s["style_id"], s["name"], s["default"])
            if role is None:
                role = "normal"
            role_samples.setdefault(role, []).append(props)

        for tbl in body.findall("w:tbl", NS):
            tbl_pr = tbl.find("w:tblPr", NS)
            if tbl_pr is not None:
                borders = tbl_pr.find("w:tblBorders", NS)
                if borders is not None:
                    for bname in ("top", "bottom", "insideH", "left", "right", "insideV"):
                        b = borders.find(f"w:{bname}", NS)
                        c = normalize_hex(wattr(b, "color"))
                        sz = parse_int(wattr(b, "sz"))
                        if c:
                            table_border_colors[c] += 1
                        if sz and sz > 0:
                            table_border_sizes[sz] += 1
            for ri, row in enumerate(tbl.findall("w:tr", NS)):
                for tc in row.findall("w:tc", NS):
                    shd = tc.find("w:tcPr/w:shd", NS)
                    fill = normalize_hex(wattr(shd, "fill"))
                    if ri == 0 and fill and fill != "#FFFFFF":
                        table_header_fills[fill] += 1
                    for p in tc.findall("w:p", NS):
                        text = "".join(t.text or "" for t in p.findall(".//w:t", NS)).strip()
                        if not text:
                            continue
                        _, props = paragraph_effective(p)
                        if ri == 0:
                            table_header_samples.append(props)
                        else:
                            table_body_samples.append(props)

    effective_roles = {role: dominant_values(samples) for role, samples in role_samples.items()}
    table_style: dict[str, Any] = {
        "header_text": dominant_values(table_header_samples),
        "body_text": dominant_values(table_body_samples),
    }
    if table_header_fills:
        table_style["header_fill"] = table_header_fills.most_common(1)[0][0]
    if table_border_colors:
        table_style["border_color"] = table_border_colors.most_common(1)[0][0]
    if table_border_sizes:
        table_style["border_sz_eighths_pt"] = table_border_sizes.most_common(1)[0][0]
    return effective_roles, table_style


def build_diagram_theme(
    theme: dict[str, Any],
    roles: dict[str, dict[str, Any]],
    table_style: dict[str, Any],
    page_setup: dict[str, Any],
) -> dict[str, Any]:
    colors = theme.get("colors", {})
    primary = (
        colors.get("accent1")
        or table_style.get("header_fill")
        or roles.get("heading1", {}).get("color")
        or "#1E4E79"
    )
    if is_neutral_dark(primary) or is_neutral_light(primary):
        primary = table_style.get("header_fill") or "#1E4E79"
    if is_neutral_dark(primary) or is_neutral_light(primary):
        primary = "#1E4E79"

    primary_dark = mix_hex(primary, "#0F172A", 0.28)
    surface = mix_hex(primary, "#FFFFFF", 0.90)
    surface_alt = "#F8FAFC"
    border = mix_hex(primary, "#94A3B8", 0.45)
    text = "#1E293B"
    muted = "#475569"
    accent = colors.get("accent2") or "#D97706"
    if is_neutral_dark(accent) or is_neutral_light(accent):
        accent = "#D97706"
    warning_bg = mix_hex(accent, "#FFFFFF", 0.88)
    warning_border = mix_hex(accent, "#92400E", 0.25)

    ea_font = (
        roles.get("normal", {}).get("east_asia_font")
        or theme.get("minor_font", {}).get("east_asia")
        or DEFAULT_CJK_FONT_CHAIN[0]
    )
    font_chain = [ea_font] + [f for f in DEFAULT_CJK_FONT_CHAIN if f != ea_font]
    content_cm = page_setup.get("content_width_cm") or 15.5
    # Cap default figure width slightly below full printable width for visual breathing room
    target_width_cm = round(min(max(content_cm - 0.5, 12.0), 16.5), 2)

    return {
        "primary": primary,
        "primary_dark": primary_dark,
        "primary_text": "#FFFFFF",
        "surface": surface,
        "surface_alt": surface_alt,
        "border": border,
        "arrow": primary_dark,
        "text": text,
        "muted": muted,
        "accent": accent,
        "warning_bg": warning_bg,
        "warning_border": warning_border,
        "font_family": ", ".join(font_chain),
        "primary_font": ea_font,
        "target_width_cm": target_width_cm,
        "min_print_font_pt": 9.0,
    }


def extract_profile(docx_path: Path) -> dict[str, Any]:
    if not docx_path.is_file():
        raise FileNotFoundError(f"Reference DOCX not found: {docx_path}")
    with ZipFile(docx_path) as zf:
        if "word/document.xml" not in zf.namelist():
            raise ValueError("Missing word/document.xml in reference DOCX")
        doc_root = ET.fromstring(zf.read("word/document.xml"))
        theme = extract_theme(zf)
        doc_defaults, styles = extract_styles(zf)
        page_setup = extract_page_setup(doc_root)
        effective_roles, table_style = extract_document_usage(doc_root, styles)

    # Backfill declared styles if a role wasn't seen in body paragraphs
    for st in styles.values():
        role = classify_style(st["style_id"], st["name"], st["default"])
        if role and role not in effective_roles:
            effective_roles[role] = st["props"]

    media_count = 0
    with ZipFile(docx_path) as zf:
        media_count = sum(1 for name in zf.namelist() if name.startswith("word/media/"))

    return {
        "source_file": str(docx_path.name),
        "page_setup": page_setup,
        "theme": theme,
        "doc_defaults": doc_defaults,
        "typography": effective_roles,
        "table_style": table_style,
        "media_count": media_count,
        "diagram_theme": build_diagram_theme(theme, effective_roles, table_style, page_setup),
    }


def emit_themes(profile: dict[str, Any], theme_dir: Path) -> list[Path]:
    theme_dir.mkdir(parents=True, exist_ok=True)
    dt = profile["diagram_theme"]
    written: list[Path] = []

    mermaid_cfg = {
        "theme": "base",
        "themeVariables": {
            "fontFamily": dt["font_family"],
            "fontSize": "14px",
            "primaryColor": dt["surface"],
            "primaryTextColor": dt["text"],
            "primaryBorderColor": dt["border"],
            "lineColor": dt["arrow"],
            "secondaryColor": dt["surface_alt"],
            "tertiaryColor": dt["warning_bg"],
            "clusterBkg": dt["surface_alt"],
            "clusterBorder": dt["border"],
        },
        "flowchart": {
            "curve": "linear",
            "nodeSpacing": 40,
            "rankSpacing": 50,
            "padding": 16,
            "htmlLabels": True,
        },
    }
    m_path = theme_dir / "mermaid-theme.json"
    m_path.write_text(json.dumps(mermaid_cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    written.append(m_path)

    puml_lines = [
        "' Generated from reference DOCX style profile",
        f"skinparam defaultFontName \"{dt['primary_font']}\"",
        "skinparam defaultFontSize 12",
        "skinparam dpi 192",
        "skinparam shadowing false",
        "skinparam roundcorner 8",
        "skinparam linetype ortho",
        "skinparam nodesep 36",
        "skinparam ranksep 44",
        f"skinparam ArrowColor {dt['arrow']}",
        f"skinparam ArrowFontColor {dt['muted']}",
        "skinparam ArrowFontSize 10",
        f"skinparam ComponentBackgroundColor {dt['surface']}",
        f"skinparam ComponentBorderColor {dt['border']}",
        f"skinparam ComponentFontColor {dt['text']}",
        f"skinparam PackageBackgroundColor {dt['surface_alt']}",
        f"skinparam PackageBorderColor {dt['border']}",
        f"skinparam PackageFontColor {dt['primary_dark']}",
        f"skinparam DatabaseBackgroundColor {dt['surface']}",
        f"skinparam DatabaseBorderColor {dt['border']}",
        f"skinparam ActivityBackgroundColor {dt['surface']}",
        f"skinparam ActivityBorderColor {dt['border']}",
        f"skinparam ActivityFontColor {dt['text']}",
        f"skinparam ActivityDiamondBackgroundColor {dt['warning_bg']}",
        f"skinparam ActivityDiamondBorderColor {dt['warning_border']}",
        f"skinparam ActivityDiamondFontColor {dt['text']}",
        f"skinparam SwimlaneBorderColor {dt['border']}",
        f"skinparam SwimlaneTitleFontColor {dt['primary_dark']}",
    ]
    p_path = theme_dir / "plantuml-theme.puml"
    p_path.write_text("\n".join(puml_lines) + "\n", encoding="utf-8")
    written.append(p_path)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path, help="Reference .docx file (read-only)")
    parser.add_argument("-o", "--out", type=Path, help="Output JSON path (default: stdout)")
    parser.add_argument("--emit-theme-dir", type=Path,
                        help="Write mermaid-theme.json and plantuml-theme.puml derived from the reference")
    args = parser.parse_args(argv)

    try:
        profile = extract_profile(args.docx)
    except (OSError, ValueError, BadZipFile, ET.ParseError) as exc:
        parser.exit(1, f"Failed to extract reference style: {exc}\n")

    rendered = json.dumps(profile, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)

    if args.emit_theme_dir:
        emit_themes(profile, args.emit_theme_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
