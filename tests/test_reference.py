"""Check the legacy Word reference path with a real local converter."""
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
    @unittest.skipUnless(OFFICE, "LibreOffice unavailable")
    def test_legacy_reference_preserves_original_and_separates_working_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            seed = work / "sample.rtf"
            seed.write_text(r"{\rtf1\ansi Reference design}", encoding="ascii")
            preview_docx.convert(OFFICE, seed, work, "doc")
            original = (work / "sample.doc").rename(work / "参考 设计.doc")
            contents = original.read_bytes()
            output = work / "previews"
            pages = preview_docx.render(original, output)
            self.assertEqual(original.read_bytes(), contents)
            folder, = output.iterdir()
            self.assertTrue((folder / "参考 设计.pdf").read_bytes().startswith(b"%PDF"))
            with ZipFile(folder / "参考 设计.docx") as package:
                body = ET.fromstring(package.read("word/document.xml"))
                self.assertIn("Reference design", "".join(body.itertext()))
            if shutil.which("pdftoppm"):
                self.assertTrue(pages)
                self.assertTrue(all(page.parent == folder for page in pages))
