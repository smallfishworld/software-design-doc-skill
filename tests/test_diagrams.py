"""Check the diagram examples and render each format when available."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
STANDARD = ROOT / "references" / "diagram-standards.md"
EXAMPLES = ROOT / "examples" / "diagrams"
LABELS = {
    "components": ("配置子系统", "配置服务", "检查格式", "读取当前版本", "提交变更", "保存版本"),
    "activity": ("配置服务", "格式校验器", "外部存储", "返回格式错误", "保留旧版并报错", "启用新版并返回成功"),
}


class DiagramExamples(unittest.TestCase):
    @unittest.skipUnless(shutil.which("mmdc"), "Mermaid CLI unavailable")
    def test_render_mermaid(self):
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

    def check_labels(self, image, labels):
        svg = ET.parse(image).getroot()
        self.assertEqual(svg.tag, "{http://www.w3.org/2000/svg}svg")
        text = "".join(svg.itertext())
        for label in labels:
            self.assertIn(label, text)

    def test_plantuml_previews(self):
        for name, labels in LABELS.items():
            with self.subTest(figure=name):
                self.check_labels(EXAMPLES / f"{name}.svg", labels)

    def test_render_plantuml(self):
        jar = os.environ.get("PLANTUML_JAR")
        if jar:
            command = ["java", "-jar", str(Path(jar).expanduser().resolve())]
        elif shutil.which("plantuml"):
            command = ["plantuml"]
        else:
            self.skipTest("PlantUML unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            for name, labels in LABELS.items():
                with self.subTest(figure=name):
                    source = Path(shutil.copy(EXAMPLES / f"{name}.puml", tmp))
                    subprocess.run([*command, "-charset", "UTF-8", "-tsvg", str(source)],
                                   check=True, timeout=60)
                    self.check_labels(source.with_suffix(".svg"), labels)
