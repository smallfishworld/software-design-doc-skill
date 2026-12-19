#!/usr/bin/env python3
"""Validate DOCX package integrity, table layout, and style fidelity.

Examples:
  python3 scripts/validate_docx.py design.docx --strict-tables
  python3 scripts/validate_docx.py design.docx --reference-style work/style-profile.json
  python3 scripts/validate_docx.py design.docx --expect-text "ACOUSTIC_DETECT_MODE mode_id" --scan-code
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import sys
from typing import Any, Iterable
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}
W = f"{{{W_NS}}}"
TWIPS_PER_CM = 566.929133858
PLACEHOLDER_RE = re.compile(r"\[(?:TBD|TODO|INSERT|待填|待补充|此处插入[^\]]*)\]", re.IGNORECASE)


@dataclass
class Finding:
    severity: str
    code: str
    location: str
    message: str


def attr(element, local: str, default=None):
    if element is None:
        return default
    return element.get(f"{W}{local}", default)


def xml_text(root: ET.Element) -> str:
    paragraphs = []
    for p in root.findall(".//w:p", NS):
        parts = []
        for node in p.iter():
            if node.tag == f"{W}t":
                parts.append(node.text or "")
            elif node.tag in (f"{W}br", f"{W}cr"):
                parts.append("\n")
            elif node.tag == f"{W}tab":
                parts.append("\t")
        paragraphs.append("".join(parts))
    return "\n".join(paragraphs)


def has_cjk(text: str) -> bool:
    return any("\u4e00" <= ch <= "\u9fff" for ch in text)


def load_expected(values: Iterable[str], files: Iterable[Path]) -> list[str]:
    expected = [v for v in values if v]
    for path in files:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.lstrip().startswith("#"):
                expected.append(line)
    return expected


def validate_tables(document: ET.Element, strict_tables: bool) -> list[Finding]:
    findings: list[Finding] = []
    severity = "error" if strict_tables else "warning"

    for ti, table in enumerate(document.findall(".//w:tbl", NS), start=1):
        grid = []
        for col in table.findall("w:tblGrid/w:gridCol", NS):
            value = attr(col, "w")
            if value and value.isdigit():
                grid.append(int(value))

        for ri, row in enumerate(table.findall("w:tr", NS), start=1):
            grid_before = row.find("w:trPr/w:gridBefore", NS)
            col_index = int(attr(grid_before, "val", "0") or "0")
            for ci, cell in enumerate(row.findall("w:tc", NS), start=1):
                for pi, p in enumerate(cell.findall("w:p", NS), start=1):
                    ind = p.find("w:pPr/w:ind", NS)
                    first = attr(ind, "firstLine")
                    first_chars = attr(ind, "firstLineChars")
                    if first not in (None, "0") or first_chars not in (None, "0"):
                        findings.append(Finding(
                            "error", "TABLE_FIRST_LINE_INDENT",
                            f"table {ti} row {ri} cell {ci} paragraph {pi}",
                            f"table-cell paragraph inherits first-line indent: firstLine={first!r}, firstLineChars={first_chars!r}",
                        ))

                tc_pr = cell.find("w:tcPr", NS)
                span_el = tc_pr.find("w:gridSpan", NS) if tc_pr is not None else None
                span = int(attr(span_el, "val", "1") or "1")
                tc_w = tc_pr.find("w:tcW", NS) if tc_pr is not None else None
                width_type = attr(tc_w, "type", "dxa")
                width_value = attr(tc_w, "w")

                if grid and width_type == "dxa" and width_value and width_value.isdigit():
                    expected_slice = grid[col_index:col_index + span]
                    if len(expected_slice) == span:
                        expected_width = sum(expected_slice)
                        actual_width = int(width_value)
                        if actual_width != expected_width:
                            findings.append(Finding(
                                severity, "TABLE_GRID_WIDTH_MISMATCH",
                                f"table {ti} row {ri} cell {ci}",
                                f"tcW={actual_width} but tblGrid span width={expected_width}",
                            ))
                col_index += span
    return findings


def validate_cjk_run_formatting(document: ET.Element) -> list[Finding]:
    """Catch missing w:eastAsia font slots and mismatched w:sz / w:szCs on CJK runs."""
    findings: list[Finding] = []
    missing_ea_count = 0
    sz_mismatch_count = 0

    for r in document.findall(".//w:r", NS):
        text = "".join(t.text or "" for t in r.findall("w:t", NS))
        if not text.strip() or not has_cjk(text):
            continue
        rpr = r.find("w:rPr", NS)
        if rpr is None:
            continue
        rfonts = rpr.find("w:rFonts", NS)
        if rfonts is not None:
            has_latin = bool(attr(rfonts, "ascii") or attr(rfonts, "hAnsi"))
            has_ea = bool(attr(rfonts, "eastAsia"))
            if has_latin and not has_ea:
                missing_ea_count += 1
        sz = attr(rpr.find("w:sz", NS), "val")
        sz_cs = attr(rpr.find("w:szCs", NS), "val")
        if sz and sz_cs and sz != sz_cs:
            sz_mismatch_count += 1

    if missing_ea_count:
        findings.append(Finding(
            "warning", "MISSING_EAST_ASIA_FONT", "word/document.xml",
            f"{missing_ea_count} CJK run(s) set ascii/hAnsi font without w:eastAsia (Chinese text may fall back to default font)",
        ))
    if sz_mismatch_count:
        findings.append(Finding(
            "warning", "FONT_SIZE_SLOT_MISMATCH", "word/document.xml",
            f"{sz_mismatch_count} CJK run(s) have mismatched w:sz and w:szCs values",
        ))
    return findings


def validate_against_reference(
    document: ET.Element,
    styles_root: ET.Element | None,
    ref_profile: dict[str, Any],
    *,
    size_tol_pt: float = 1.0,
    margin_tol_cm: float = 0.2,
) -> list[Finding]:
    """Compare key page-setup and typography settings against a style-profile.json baseline."""
    findings: list[Finding] = []
    ref_page = ref_profile.get("page_setup") or {}
    sects = document.findall(".//w:sectPr", NS)
    if sects and ref_page:
        sp = sects[-1]
        pg_sz = sp.find("w:pgSz", NS)
        pg_mar = sp.find("w:pgMar", NS)
        for label, actual_raw, ref_cm in (
            ("page width", attr(pg_sz, "w"), ref_page.get("width_cm")),
            ("page height", attr(pg_sz, "h"), ref_page.get("height_cm")),
        ):
            if actual_raw and actual_raw.isdigit() and ref_cm is not None:
                actual_cm = int(actual_raw) / TWIPS_PER_CM
                if abs(actual_cm - ref_cm) > margin_tol_cm:
                    findings.append(Finding(
                        "warning", "REFERENCE_PAGE_SIZE_DRIFT", "word/document.xml",
                        f"{label} is {actual_cm:.2f} cm vs reference {ref_cm:.2f} cm",
                    ))
        ref_margins = ref_page.get("margins_cm") or {}
        for side in ("top", "bottom", "left", "right"):
            actual_raw = attr(pg_mar, side)
            ref_cm = ref_margins.get(side)
            if actual_raw and actual_raw.isdigit() and ref_cm is not None:
                actual_cm = int(actual_raw) / TWIPS_PER_CM
                if abs(actual_cm - ref_cm) > margin_tol_cm:
                    findings.append(Finding(
                        "warning", "REFERENCE_MARGIN_DRIFT", "word/document.xml",
                        f"margin {side} is {actual_cm:.2f} cm vs reference {ref_cm:.2f} cm",
                    ))

    # Compare declared Normal/Heading EastAsia font and size when styles.xml is present
    ref_typo = ref_profile.get("typography") or {}
    if styles_root is not None and ref_typo:
        for st in styles_root.findall("w:style", NS):
            if attr(st, "type") != "paragraph":
                continue
            sid = (attr(st, "styleId") or "").lower()
            name = (attr(st.find("w:name", NS), "val") or "").lower()
            role = None
            if sid == "normal" or name == "normal":
                role = "normal"
            else:
                for lvl in ("1", "2", "3", "4"):
                    if f"heading {lvl}" == name or f"heading{lvl}" == sid or f"标题 {lvl}" in name:
                        role = f"heading{lvl}"
                        break
            if not role or role not in ref_typo:
                continue
            expected = ref_typo[role]
            rpr = st.find("w:rPr", NS)
            if rpr is None:
                continue
            exp_ea = expected.get("east_asia_font")
            act_ea = attr(rpr.find("w:rFonts", NS), "eastAsia")
            if exp_ea and act_ea and act_ea != exp_ea:
                findings.append(Finding(
                    "warning", "REFERENCE_FONT_DRIFT", f"style:{role}",
                    f"eastAsia font is {act_ea!r} vs reference {exp_ea!r}",
                ))
            exp_sz = expected.get("size_pt")
            act_sz_raw = attr(rpr.find("w:sz", NS), "val")
            if exp_sz is not None and act_sz_raw and act_sz_raw.isdigit():
                act_sz = int(act_sz_raw) / 2.0
                if abs(act_sz - exp_sz) > size_tol_pt:
                    findings.append(Finding(
                        "warning", "REFERENCE_FONT_SIZE_DRIFT", f"style:{role}",
                        f"font size is {act_sz:.1f} pt vs reference {exp_sz:.1f} pt",
                    ))
    return findings


def validate_docx(
    path: Path,
    expected: Iterable[str] = (),
    *,
    strict_tables: bool = False,
    scan_code: bool = False,
    reference_style: dict[str, Any] | None = None,
    check_cjk_fonts: bool = True,
    scan_placeholders: bool = False,
) -> list[Finding]:
    findings: list[Finding] = []
    if not path.exists():
        return [Finding("error", "FILE_NOT_FOUND", str(path), "DOCX file does not exist")]

    try:
        with ZipFile(path) as zf:
            corrupt = zf.testzip()
            if corrupt:
                findings.append(Finding("error", "ZIP_CRC", corrupt, "ZIP member failed CRC validation"))

            xml_roots: dict[str, ET.Element] = {}
            for name in zf.namelist():
                if name.endswith(".xml") or name.endswith(".rels"):
                    try:
                        xml_roots[name] = ET.fromstring(zf.read(name))
                    except ET.ParseError as exc:
                        findings.append(Finding("error", "XML_PARSE", name, str(exc)))

            document = xml_roots.get("word/document.xml")
            if document is None:
                findings.append(Finding("error", "DOCUMENT_XML_MISSING", "word/document.xml",
                                        "main Word document part is missing or unreadable"))
                return findings

            findings.extend(validate_tables(document, strict_tables))
            if check_cjk_fonts:
                findings.extend(validate_cjk_run_formatting(document))
            if reference_style is not None:
                findings.extend(validate_against_reference(
                    document, xml_roots.get("word/styles.xml"), reference_style
                ))

            searchable = []
            for name, root in xml_roots.items():
                if name.startswith("word/") and name.endswith(".xml"):
                    searchable.append(xml_text(root))
            full_text = "\n".join(searchable)

            for item in expected:
                if item not in full_text:
                    findings.append(Finding(
                        "error", "EXPECTED_TEXT_MISSING", str(path),
                        f"expected text/identifier not found exactly: {item!r}",
                    ))

            if scan_placeholders:
                hits = sorted({m.group(0) for m in PLACEHOLDER_RE.finditer(full_text)})
                for hit in hits:
                    findings.append(Finding(
                        "warning", "PLACEHOLDER_REMAINING", str(path),
                        f"unreplaced placeholder found: {hit!r}",
                    ))

            if scan_code:
                suspicious_case = re.compile(
                    r"\b(?:Int|Void|Vaid|Bool|Boal|Const|Static|Struct|Enum|Typedef|Unsigned|Signed)\b"
                )
                for match in suspicious_case.finditer(full_text):
                    findings.append(Finding(
                        "warning", "SUSPICIOUS_CODE_TOKEN", str(path),
                        f"review possible code-token case/spelling corruption near {match.group(0)!r}",
                    ))
    except BadZipFile as exc:
        findings.append(Finding("error", "BAD_ZIP", str(path), str(exc)))

    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path)
    parser.add_argument("--expect-text", action="append", default=[],
                        help="exact text/identifier that must survive in the DOCX; repeatable")
    parser.add_argument("--expect-file", action="append", type=Path, default=[],
                        help="UTF-8 file containing one exact required text/identifier per line")
    parser.add_argument("--reference-style", type=Path,
                        help="style-profile.json generated by extract_ref_style.py for drift checks")
    parser.add_argument("--strict-tables", action="store_true",
                        help="treat tblGrid/tcW mismatches as errors instead of warnings")
    parser.add_argument("--scan-code", action="store_true",
                        help="warn on suspicious C/C++ keyword case/spelling mutations")
    parser.add_argument("--scan-placeholders", action="store_true",
                        help="warn on unreplaced placeholders like [TBD] or [待填]")
    parser.add_argument("--fail-on-warning", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    ref_style = None
    if args.reference_style:
        ref_style = json.loads(args.reference_style.read_text(encoding="utf-8"))

    expected = load_expected(args.expect_text, args.expect_file)
    findings = validate_docx(
        args.docx,
        expected,
        strict_tables=args.strict_tables,
        scan_code=args.scan_code,
        reference_style=ref_style,
        scan_placeholders=args.scan_placeholders,
    )

    if args.json:
        print(json.dumps({"file": str(args.docx), "findings": [asdict(f) for f in findings]},
                         ensure_ascii=False, indent=2))
    else:
        if not findings:
            print(f"OK: {args.docx}")
        for f in findings:
            print(f"{f.severity.upper()} {f.code} [{f.location}]: {f.message}")

    has_error = any(f.severity == "error" for f in findings)
    has_warning = any(f.severity == "warning" for f in findings)
    if has_error or (args.fail_on_warning and has_warning):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
