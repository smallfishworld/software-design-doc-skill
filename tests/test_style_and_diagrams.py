"""Tests for reference style extraction, SVG diagram rendering, and style drift validation."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"


def load_module(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


extract_mod = load_module("extract_ref_style", "scripts/extract_ref_style.py")
render_mod = load_module("render_diagram", "scripts/render_diagram.py")
validate_mod = load_module("validate_docx_v2", "scripts/validate_docx.py")
env_mod = load_module("check_environment_v2", "scripts/check_environment.py")


def build_sample_docx(
    path: Path,
    *,
    ea_font: str = "Microsoft YaHei",
    ascii_font: str = "Calibri",
    body_sz_half_pt: int = 21,
    body_sz_cs_half_pt: int = 21,
    margin_left_twips: int = 1440,
    include_placeholder: bool = False,
    omit_ea_on_run: bool = False,
) -> Path:
    theme_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
    <a:theme xmlns:a="{A}" name="TestTheme">
      <a:themeElements>
        <a:clrScheme name="Corporate">
          <a:accent1><a:srgbClr val="2B579A"/></a:accent1>
          <a:accent2><a:srgbClr val="D97706"/></a:accent2>
        </a:clrScheme>
        <a:fontScheme name="CorporateFonts">
          <a:majorFont><a:latin typeface="{ascii_font}"/><a:ea typeface="{ea_font}"/></a:majorFont>
          <a:minorFont><a:latin typeface="{ascii_font}"/><a:ea typeface="{ea_font}"/></a:minorFont>
        </a:fontScheme>
      </a:themeElements>
    </a:theme>"""

    styles_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
    <w:styles xmlns:w="{W}">
      <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
        <w:name w:val="Normal"/>
        <w:rPr>
          <w:rFonts w:ascii="{ascii_font}" w:hAnsi="{ascii_font}" w:eastAsia="{ea_font}"/>
          <w:sz w:val="{body_sz_half_pt}"/>
          <w:szCs w:val="{body_sz_cs_half_pt}"/>
        </w:rPr>
      </w:style>
      <w:style w:type="paragraph" w:styleId="Heading1">
        <w:name w:val="heading 1"/>
        <w:rPr>
          <w:rFonts w:ascii="{ascii_font}" w:hAnsi="{ascii_font}" w:eastAsia="{ea_font}"/>
          <w:sz w:val="32"/>
          <w:szCs w:val="32"/>
          <w:b/>
          <w:color w:val="2B579A"/>
        </w:rPr>
      </w:style>
    </w:styles>"""

    rfonts_run = (
        f'<w:rFonts w:ascii="{ascii_font}" w:hAnsi="{ascii_font}"/>'
        if omit_ea_on_run
        else f'<w:rFonts w:ascii="{ascii_font}" w:hAnsi="{ascii_font}" w:eastAsia="{ea_font}"/>'
    )
    extra_text = " [待填]" if include_placeholder else ""
    document_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
    <w:document xmlns:w="{W}">
      <w:body>
        <w:p>
          <w:pPr><w:pStyle w:val="Heading1"/></w:pPr>
          <w:r><w:t>1 总体设计</w:t></w:r>
        </w:p>
        <w:p>
          <w:pPr><w:spacing w:line="300" w:lineRule="auto"/></w:pPr>
          <w:r>
            <w:rPr>
              {rfonts_run}
              <w:sz w:val="{body_sz_half_pt}"/>
              <w:szCs w:val="{body_sz_cs_half_pt}"/>
            </w:rPr>
            <w:t>配置服务负责写入新版本。{extra_text}</w:t>
          </w:r>
        </w:p>
        <w:tbl>
          <w:tblGrid><w:gridCol w:w="4000"/><w:gridCol w:w="4000"/></w:tblGrid>
          <w:tr>
            <w:tc><w:tcPr><w:tcW w:w="4000" w:type="dxa"/><w:shd w:fill="2B579A"/></w:tcPr><w:p><w:r><w:t>模块</w:t></w:r></w:p></w:tc>
            <w:tc><w:tcPr><w:tcW w:w="4000" w:type="dxa"/><w:shd w:fill="2B579A"/></w:tcPr><w:p><w:r><w:t>职责</w:t></w:r></w:p></w:tc>
          </w:tr>
        </w:tbl>
        <w:sectPr>
          <w:pgSz w:w="11906" w:h="16838"/>
          <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="{margin_left_twips}" w:header="851" w:footer="992"/>
        </w:sectPr>
      </w:body>
    </w:document>"""

    with ZipFile(path, "w") as zf:
        zf.writestr("word/theme/theme1.xml", theme_xml)
        zf.writestr("word/styles.xml", styles_xml)
        zf.writestr("word/document.xml", document_xml)
    return path


class StyleExtractionTests(unittest.TestCase):
    def test_extract_profile_and_emit_themes(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref = build_sample_docx(Path(tmp) / "ref.docx")
            profile = extract_mod.extract_profile(ref)
            self.assertEqual(profile["typography"]["normal"]["east_asia_font"], "Microsoft YaHei")
            self.assertEqual(profile["typography"]["normal"]["size_pt"], 10.5)
            self.assertEqual(profile["table_style"]["header_fill"], "#2B579A")
            self.assertEqual(profile["diagram_theme"]["primary"], "#2B579A")
            self.assertIn("Microsoft YaHei", profile["diagram_theme"]["font_family"])

            theme_dir = Path(tmp) / "themes"
            written = extract_mod.emit_themes(profile, theme_dir)
            self.assertEqual(len(written), 2)
            mcfg = json.loads((theme_dir / "mermaid-theme.json").read_text(encoding="utf-8"))
            self.assertEqual(mcfg["flowchart"]["curve"], "linear")
            puml = (theme_dir / "plantuml-theme.puml").read_text(encoding="utf-8")
            self.assertIn("skinparam linetype ortho", puml)
            self.assertIn("skinparam shadowing false", puml)


class DiagramRendererTests(unittest.TestCase):
    def test_render_example_architecture_and_flowchart(self):
        for name, expected_labels in (
            ("components.json", ("接口层", "配置服务", "外部存储", "提交变更")),
            ("activity.json", ("格式校验器", "配置服务", "外部存储", "格式正确？", "启用新版并返回成功")),
        ):
            spec = json.loads((ROOT / "examples/diagrams" / name).read_text(encoding="utf-8"))
            svg_text = render_mod.render_spec(spec, dict(render_mod.DEFAULT_THEME))
            root = ET.fromstring(svg_text)
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
            text = "".join(root.itertext())
            for lbl in expected_labels:
                self.assertIn(lbl, text)

    def test_custom_style_profile_applies_color_and_font(self):
        theme = dict(render_mod.DEFAULT_THEME, primary="#2B579A", font_family="CustomCJK, sans-serif")
        spec = {
            "type": "architecture",
            "layers": [{"id": "l1", "label": "核心层", "nodes": [{"id": "a", "label": "网关服务", "role": "primary"}]}],
            "edges": [],
        }
        svg_text = render_mod.render_spec(spec, theme)
        self.assertIn("#2B579A", svg_text)
        self.assertIn("CustomCJK, sans-serif", svg_text)


class ValidationDriftTests(unittest.TestCase):
    def test_detects_cjk_font_slot_and_reference_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref = build_sample_docx(Path(tmp) / "ref.docx")
            profile = extract_mod.extract_profile(ref)
            out = build_sample_docx(
                Path(tmp) / "out.docx",
                ea_font="SimSun",
                body_sz_half_pt=24,
                body_sz_cs_half_pt=20,
                margin_left_twips=2000,
                include_placeholder=True,
                omit_ea_on_run=True,
            )
            findings = validate_mod.validate_docx(
                out,
                reference_style=profile,
                scan_placeholders=True,
            )
            codes = {f.code for f in findings}
            self.assertIn("MISSING_EAST_ASIA_FONT", codes)
            self.assertIn("FONT_SIZE_SLOT_MISMATCH", codes)
            self.assertIn("PLACEHOLDER_REMAINING", codes)
            self.assertIn("REFERENCE_MARGIN_DRIFT", codes)
            self.assertIn("REFERENCE_FONT_DRIFT", codes)
            self.assertIn("REFERENCE_FONT_SIZE_DRIFT", codes)


class CjkFontProbeTests(unittest.TestCase):
    def test_diagrams_scope_includes_cjk_fonts_check(self):
        checks = env_mod.collect_checks({"diagrams"})
        names = {c.name for c in checks}
        self.assertIn("cjk-fonts", names)


if __name__ == "__main__":
    unittest.main()
