"""Render a Word document into a fresh directory for page-by-page visual review."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile


def convert(office: str, source: Path, preview: Path, target: str) -> None:
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([
            office, f"-env:UserInstallation={Path(profile).resolve().as_uri()}",
            "--headless", "--convert-to", target, "--outdir", str(preview),
            str(source.resolve()),
        ], check=True, timeout=180)


CAPTION = re.compile(
    r"^(?:附?[图表]|Fig(?:ure)?\.?|Table)\s*"
    r"(?:[A-Z][.\-])?[0-9一二三四五六七八九十]+"
    r"(?:\s*[.\-–—－．]\s*[0-9]+)*",
    re.IGNORECASE,
)


def caption_candidates(text: str) -> list[str]:
    entries = []
    for number, page in enumerate(text.split("\f"), start=1):
        for line in page.splitlines():
            label = " ".join(line.split())
            if CAPTION.match(label):
                entries.append(f"{number}\t{label}")
    return entries


def index_captions(pdf: Path) -> None:
    extractor = shutil.which("pdftotext")
    if not extractor:
        print("pdftotext unavailable. Locate diagrams in the rendered pages.")
        return
    try:
        result = subprocess.run(
            [extractor, "-layout", "-enc", "UTF-8", str(pdf), "-"],
            check=True, capture_output=True, encoding="utf-8", timeout=90,
        )
        entries = caption_candidates(result.stdout)
        if not entries:
            print("No numbered captions detected. Inspect the rendered pages.")
            return
        index = pdf.parent / "captions.tsv"
        index.write_text("PDF page\tCandidate caption\n" + "\n".join(entries) + "\n",
                         encoding="utf-8")
        print(f"Candidate captions: {index}")
    except (OSError, UnicodeError, subprocess.SubprocessError) as exc:
        print(f"Caption indexing failed. Inspect the rendered pages: {exc}")


def render(source: Path, output: Path, *, include_captions: bool = False) -> list[Path]:
    legacy = source.suffix.lower() == ".doc"
    if not source.is_file() or source.suffix.lower() not in {".doc", ".docx"}:
        raise ValueError(f"Expected an existing .doc or .docx file: {source}")
    if not legacy:
        with zipfile.ZipFile(source) as package:
            if "word/document.xml" not in package.namelist():
                raise ValueError("Missing Word document body")

    office = shutil.which("soffice") or shutil.which("libreoffice")
    if not office:
        raise RuntimeError("LibreOffice unavailable. Use Word or another local preview tool.")
    rasterizer = shutil.which("pdftoppm")
    output.mkdir(parents=True, exist_ok=True)
    preview = Path(tempfile.mkdtemp(prefix="preview-", dir=str(output.resolve())))
    convert(office, source, preview, "pdf")
    pdf = preview / (source.stem + ".pdf")
    if not pdf.is_file() or not pdf.stat().st_size:
        raise RuntimeError(f"Conversion produced no PDF for {source}")
    print(f"Preview PDF: {pdf}")
    if legacy:
        working = preview / (source.stem + ".docx")
        try:
            convert(office, source, preview, "docx")
            with zipfile.ZipFile(working) as package:
                if "word/document.xml" not in package.namelist():
                    raise ValueError("Missing Word document body")
            print(f"Working copy: {working}")
        except (OSError, ValueError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
            print(f"Working copy unavailable. Inspect the rendered PDF and try Word: {exc}")
    if include_captions:
        index_captions(pdf)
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
    parser.add_argument("document", type=Path, help="Reference .doc or Word .docx")
    parser.add_argument("--out", type=Path, required=True, help="Parent directory for previews")
    parser.add_argument("--index-captions", action="store_true",
                        help="Locate likely figure and table captions by PDF page using pdftotext")
    args = parser.parse_args()
    try:
        pages = render(args.document, args.out, include_captions=args.index_captions)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Preview failed: {exc}\n")
    if pages:
        print(f"Inspect all {len(pages)} pages before delivery:")
        for page in pages:
            print(page)


if __name__ == "__main__":
    main()
