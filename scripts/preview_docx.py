"""Render a DOCX into a fresh directory for page-by-page visual review."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile


def render(source: Path, output: Path) -> list[Path]:
    if source.suffix.lower() != ".docx" or not source.is_file():
        raise ValueError(f"Expected an existing .docx file: {source}")
    with zipfile.ZipFile(source) as package:
        if "word/document.xml" not in package.namelist():
            raise ValueError("Missing Word document body")

    office = shutil.which("soffice") or shutil.which("libreoffice")
    if not office:
        raise RuntimeError("LibreOffice unavailable. Use Word or another local preview tool.")
    rasterizer = shutil.which("pdftoppm")
    output.mkdir(parents=True, exist_ok=True)
    preview = Path(tempfile.mkdtemp(prefix="preview-", dir=str(output.resolve())))
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([
            office, f"-env:UserInstallation={Path(profile).resolve().as_uri()}",
            "--headless", "--convert-to", "pdf", "--outdir", str(preview),
            str(source.resolve()),
        ], check=True, timeout=180)
    pdf = preview / (source.stem + ".pdf")
    if not pdf.is_file() or not pdf.stat().st_size:
        raise RuntimeError(f"Conversion produced no PDF for {source}")
    print(f"Preview PDF: {pdf}")
    if not rasterizer:
        print("Open the PDF to inspect every page. pdftoppm unavailable.")
        return []
    subprocess.run([rasterizer, "-r", "140", "-png", str(pdf), str(preview / "page")],
                   check=True, timeout=180)
    pages = sorted(preview.glob("page-*.png"), key=lambda p: int(p.stem.split("-")[-1]))
    if not pages or any(not page.stat().st_size for page in pages):
        raise RuntimeError(f"Incomplete page images in {preview}")
    return pages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="Parent directory for previews")
    args = parser.parse_args()
    try:
        pages = render(args.docx, args.out)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Preview failed: {exc}\n")
    if pages:
        print(f"Inspect all {len(pages)} pages before delivery:")
        for page in pages:
            print(page)


if __name__ == "__main__":
    main()
