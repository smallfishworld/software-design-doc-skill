"""Render the worked examples when Mermaid CLI is available."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree as ET

STANDARD = Path(__file__).resolve().parents[1] / "references" / "diagram-standards.md"


class DiagramExamples(unittest.TestCase):
    @unittest.skipUnless(shutil.which("mmdc"), "Mermaid CLI unavailable")
    def test_render_examples(self):
        examples = re.findall(r"^```mermaid\n(.*?)^```", STANDARD.read_text(encoding="utf-8"), re.M | re.S)
        self.assertGreaterEqual(len(examples), 2)
        with tempfile.TemporaryDirectory() as tmp:
            for i, example in enumerate(examples):
                with self.subTest(figure=i + 1):
                    source = Path(tmp) / f"figure-{i}.mmd"
                    source.write_text(example, encoding="utf-8")
                    image = source.with_suffix(".svg")
                    command = ["mmdc", "-i", str(source), "-o", str(image)]
                    if config := os.environ.get("MMDC_PUPPETEER_CONFIG"):
                        command.extend(["-p", config])
                    subprocess.run(command, check=True, timeout=60)
                    svg = ET.parse(image).getroot()
                    self.assertEqual(svg.tag, "{http://www.w3.org/2000/svg}svg")
                    self.assertIsNotNone(svg.find(".//{*}path"))
                    for label in re.findall(r'"([^"\n]+)"', example):
                        self.assertIn(label, "".join(svg.itertext()))
