"""Check reference paths, caption indexing and conversion."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import preview_docx

OFFICE = shutil.which("soffice") or shutil.which("libreoffice")


class ReferencePreviewTests(unittest.TestCase):
    def test_candidate_captions_use_rendered_page_numbers(self):
        text = ("设计说明\n参见图 1\f 图 3-1　总体架构图\n表 3.2 接口定义\f\f"
                "图4－2处理流程\nFigure 5: Result\nTable A-1 Details")
        self.assertEqual(preview_docx.caption_candidates(text), [
            "2\t图 3-1 总体架构图", "2\t表 3.2 接口定义",
            "4\t图4－2处理流程", "4\tFigure 5: Result", "4\tTable A-1 Details",
        ])

    @unittest.skipUnless(OFFICE, "LibreOffice unavailable")
    def test_legacy_reference_preserves_original_and_separates_working_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            seed = work / "sample.rtf"
            seed.write_text(r"{\rtf1\ansi Figure 1 Reference design}", encoding="ascii")
            preview_docx.convert(OFFICE, seed, work, "doc")
            original = (work / "sample.doc").rename(work / "参考 设计.doc")
            contents = original.read_bytes()
            output = work / "previews"
            pages = preview_docx.render(original, output, include_captions=True)
            self.assertEqual(original.read_bytes(), contents)
            folder, = output.iterdir()
            self.assertTrue((folder / "参考 设计.pdf").read_bytes().startswith(b"%PDF"))
            with ZipFile(folder / "参考 设计.docx") as package:
                body = ET.fromstring(package.read("word/document.xml"))
                self.assertIn("Reference design", "".join(body.itertext()))
            if shutil.which("pdftotext"):
                index = (folder / "captions.tsv").read_text(encoding="utf-8")
                self.assertIn("1\tFigure 1 Reference design", index)
            if shutil.which("pdftoppm"):
                self.assertTrue(pages)
                self.assertTrue(all(page.parent == folder for page in pages))
