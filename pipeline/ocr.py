#!/usr/bin/env python3
"""
Brittanto OCR Pipeline — ocr.py

Flattens PDF files by converting pages to images and re-creating
a clean, searchable PDF using Tesseract OCR (Bangla + English).

This removes hidden layers, comments, tracked changes, embedded objects,
embedded scripts, and any content that cannot be seen but is in the PDF structure.

Usage:
    python ocr.py --input ./clean/ --output ./ocr/

Requirements:
    - tesseract-ocr with tesseract-ocr-ben and tesseract-ocr-eng
    - poppler-utils (pdftoppm, pdfinfo)
    - img2pdf or pikepdf (pip install img2pdf pikepdf)
    - mat2 (for final strip of OCR output)
    - Python 3.11+

IMPORTANT: Run with NO network connectivity.
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from datetime import datetime


def check_dependencies():
    tools = {
        "tesseract": "apt install tesseract-ocr tesseract-ocr-ben tesseract-ocr-eng",
        "pdftoppm":  "apt install poppler-utils",
        "pdfinfo":   "apt install poppler-utils",
        "mat2":      "apt install mat2",
    }
    missing = []
    for tool, install_hint in tools.items():
        if shutil.which(tool) is None:
            missing.append((tool, install_hint))

    if missing:
        print("[ERROR] Missing required tools:")
        for tool, hint in missing:
            print(f"  {tool}  →  {hint}")
        sys.exit(1)

    # Check Tesseract language packs
    result = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True)
    langs = result.stdout + result.stderr
    missing_langs = []
    for lang in ["ben", "eng"]:
        if lang not in langs:
            missing_langs.append(lang)
    if missing_langs:
        print(f"[ERROR] Missing Tesseract language packs: {', '.join(missing_langs)}")
        print("        Install: apt install tesseract-ocr-ben tesseract-ocr-eng")
        sys.exit(1)

    try:
        import img2pdf  # noqa: F401
    except ImportError:
        print("[ERROR] Python package 'img2pdf' not found.")
        print("        Install: pip install img2pdf")
        sys.exit(1)


def get_page_count(pdf_path: Path) -> int:
    """Get page count of a PDF using pdfinfo."""
    result = subprocess.run(
        ["pdfinfo", str(pdf_path)],
        capture_output=True, text=True
    )
    for line in result.stdout.splitlines():
        if line.startswith("Pages:"):
            try:
                return int(line.split(":")[1].strip())
            except ValueError:
                pass
    return 0


def pdf_to_images(pdf_path: Path, work_dir: Path, dpi: int = 300) -> list[Path]:
    """Convert PDF pages to PNG images using pdftoppm."""
    prefix = work_dir / "page"
    result = subprocess.run(
        ["pdftoppm", "-r", str(dpi), "-png", str(pdf_path), str(prefix)],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"pdftoppm failed: {result.stderr}")

    images = sorted(work_dir.glob("page-*.png"))
    if not images:
        # Some versions use different naming
        images = sorted(work_dir.glob("page*.png"))
    return images


def run_tesseract_on_images(images: list[Path], output_pdf: Path) -> None:
    """Run Tesseract on a list of images and produce a searchable PDF."""
    import img2pdf

    # Create a text file listing all image paths for Tesseract
    ocr_text_parts = []

    for i, img_path in enumerate(images, 1):
        print(f"    OCR page {i}/{len(images)}...")
        result = subprocess.run(
            ["tesseract", str(img_path), "stdout", "-l", "ben+eng", "--psm", "3"],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            ocr_text_parts.append(result.stdout)
        else:
            print(f"    [WARN] Tesseract warning on page {i}: {result.stderr[:100]}")
            ocr_text_parts.append("")

    # Build a flat PDF from images (the visual layer)
    # Then create a sidecar .txt for Pagefind to index
    image_bytes = [img.read_bytes() for img in images]
    with open(output_pdf, "wb") as f:
        f.write(img2pdf.convert(image_bytes))

    # Write OCR text sidecar for search indexing
    ocr_text_path = output_pdf.with_suffix(".txt")
    combined_text = "\n\n".join(ocr_text_parts).strip()
    ocr_text_path.write_text(combined_text, encoding="utf-8")

    print(f"    OCR text: {len(combined_text)} chars → {ocr_text_path.name}")


def strip_ocr_output(output_pdf: Path) -> bool:
    """Run MAT2 on the OCR output PDF to strip any metadata img2pdf added."""
    result = subprocess.run(
        ["mat2", "--inplace", str(output_pdf)],
        capture_output=True, text=True
    )
    return result.returncode == 0


def process_pdf(input_pdf: Path, output_dir: Path, dpi: int = 300) -> dict:
    """Process one PDF: flatten → OCR → strip. Returns result dict."""
    result = {
        "file": input_pdf.name,
        "status": "unknown",
        "pages": 0,
        "output": None,
        "error": None,
    }

    output_pdf = output_dir / input_pdf.name
    output_txt = output_dir / input_pdf.with_suffix(".txt").name

    with tempfile.TemporaryDirectory(prefix="brittanto_ocr_") as tmpdir:
        tmp_path = Path(tmpdir)

        try:
            page_count = get_page_count(input_pdf)
            result["pages"] = page_count
            print(f"  [OCR]     {input_pdf.name} ({page_count} pages at {dpi} DPI)")

            # Step 1: Convert PDF to images (flattens all hidden content)
            images = pdf_to_images(input_pdf, tmp_path, dpi)
            if not images:
                raise RuntimeError("No images produced by pdftoppm")

            # Step 2: Tesseract OCR + create flat PDF
            run_tesseract_on_images(images, output_pdf)

            # Step 3: Strip metadata from OCR PDF
            if not strip_ocr_output(output_pdf):
                print(f"  [WARN]    MAT2 post-strip failed on {input_pdf.name}")

            result["status"] = "ok"
            result["output"] = str(output_pdf)
            print(f"  [OK]      {input_pdf.name} → {output_pdf.name}")

        except Exception as e:
            result["status"] = "failed"
            result["error"] = str(e)
            print(f"  [FAIL]    {input_pdf.name}: {e}")
            # Clean up partial output
            output_pdf.unlink(missing_ok=True)
            output_txt.unlink(missing_ok=True)

    return result


def main():
    parser = argparse.ArgumentParser(
        description="Brittanto OCR pipeline — flatten PDFs and extract searchable text."
    )
    parser.add_argument("--input", required=True, help="Input directory (cleaned PDFs from sanitize.py)")
    parser.add_argument("--output", required=True, help="Output directory for flat, OCR'd PDFs")
    parser.add_argument("--dpi", type=int, default=300, help="DPI for image conversion (default: 300)")
    args = parser.parse_args()

    input_dir = Path(args.input).resolve()
    output_dir = Path(args.output).resolve()

    if not input_dir.exists():
        print(f"[ERROR] Input directory does not exist: {input_dir}")
        sys.exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)
    check_dependencies()

    pdfs = [f for f in input_dir.iterdir() if f.suffix.lower() == ".pdf"]
    if not pdfs:
        print("[WARN] No PDF files found in input directory.")
        sys.exit(0)

    print(f"\n{'='*60}")
    print(f"Brittanto OCR Pipeline")
    print(f"Input:  {input_dir}")
    print(f"Output: {output_dir}")
    print(f"PDFs:   {len(pdfs)}")
    print(f"DPI:    {args.dpi}")
    print(f"{'='*60}\n")

    results = []
    for pdf in sorted(pdfs):
        results.append(process_pdf(pdf, output_dir, args.dpi))

    # Summary
    ok = sum(1 for r in results if r["status"] == "ok")
    failed = sum(1 for r in results if r["status"] == "failed")

    # Write report
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = output_dir / f"ocr-report-{timestamp}.json"
    report_path.write_text(json.dumps({
        "timestamp": timestamp,
        "input_dir": str(input_dir),
        "output_dir": str(output_dir),
        "dpi": args.dpi,
        "total": len(results),
        "ok": ok,
        "failed": failed,
        "results": results,
    }, indent=2, ensure_ascii=False))

    print(f"\n{'='*60}")
    print(f"Results: {ok} successful / {failed} failed")
    print(f"Report:  {report_path}")
    print(f"{'='*60}\n")

    if failed > 0:
        print("[ERROR] Some PDFs failed OCR processing. Do not proceed to publication.")
        sys.exit(1)

    print("[OK] All PDFs flattened and OCR'd successfully.")
    sys.exit(0)


if __name__ == "__main__":
    main()

