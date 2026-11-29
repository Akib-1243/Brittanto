#!/usr/bin/env python3
"""
Brittanto Redaction Helper — redact.py

Verifies that redacted terms are completely removed from a PDF's underlying
text layer, annotations, form fields, and metadata (not merely covered with
a black box). Can also scrub annotations/form fields and flatten PDFs via
image rasterization so no hidden text survives.

Usage:
    # Verify that sensitive terms do not appear anywhere in a PDF:
    python redact.py --verify --input ./ocr/document.pdf --terms "John Doe,NID12345"

    # Verify using a file containing one sensitive term per line:
    python redact.py --verify --input ./ocr/document.pdf --terms-file ./redacted-terms.txt

    # Scrub annotations/form fields and flatten to image-only PDF:
    python redact.py --flatten --input ./clean/doc.pdf --output ./clean/doc-flat.pdf

Requirements:
    - pikepdf (pip install pikepdf)
    - poppler-utils (pdftoppm, pdftotext) — optional for --flatten / text extraction
    - img2pdf (pip install img2pdf) — for --flatten
    - Python 3.11+

IMPORTANT: Run with NO network connectivity.
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extract text using pdftotext if available, falling back to raw PDF stream scan."""
    if shutil.which("pdftotext"):
        result = subprocess.run(
            ["pdftotext", str(pdf_path), "-"],
            capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        if result.returncode == 0:
            return result.stdout

    # Fallback: read raw PDF bytes (catches uncompressed streams and metadata)
    return pdf_path.read_bytes().decode("latin-1", errors="replace")


def check_annotations_and_forms(pdf_path: Path) -> list[str]:
    """Check for annotations, comments, or AcroForm fields that can hide text."""
    findings = []
    try:
        import pikepdf
    except ImportError:
        return findings

    try:
        with pikepdf.open(pdf_path) as pdf:
            if "/AcroForm" in pdf.Root:
                findings.append("AcroForm (interactive form fields) present in PDF root")
            for idx, page in enumerate(pdf.pages, 1):
                if "/Annots" in page and len(page["/Annots"]) > 0:
                    findings.append(f"Page {idx} contains {len(page['/Annots'])} annotation(s)")
    except pikepdf.PdfError as exc:
        findings.append(f"Could not inspect PDF structure with pikepdf: {exc}")
    return findings


def verify_redaction(pdf_path: Path, terms: list[str]) -> tuple[bool, dict]:
    """
    Verify that none of the sensitive terms exist in the PDF text or raw streams,
    and check for hidden annotations/forms.

    Returns (passed, details_dict).
    """
    extracted_text = extract_text_from_pdf(pdf_path).lower()
    raw_text = pdf_path.read_bytes().decode("latin-1", errors="replace").lower()

    leaked_terms = []
    for term in terms:
        clean_term = term.strip()
        if not clean_term:
            continue
        needle = clean_term.lower()
        if needle in extracted_text or needle in raw_text:
            leaked_terms.append(clean_term)

    annotation_warnings = check_annotations_and_forms(pdf_path)

    passed = len(leaked_terms) == 0 and len(annotation_warnings) == 0
    return passed, {
        "file": str(pdf_path),
        "leaked_terms": leaked_terms,
        "annotation_warnings": annotation_warnings,
    }


def flatten_pdf(input_pdf: Path, output_pdf: Path, dpi: int = 300) -> None:
    """
    Flatten a PDF to pure images (removing all underlying text, annotations,
    form fields, and JavaScript). Run ocr.py afterward if searchable text is needed.
    """
    if shutil.which("pdftoppm") is None:
        print("[ERROR] pdftoppm not found. Install poppler-utils.")
        sys.exit(1)

    try:
        import img2pdf
    except ImportError:
        print("[ERROR] img2pdf not found. Install with: pip install img2pdf")
        sys.exit(1)

    with tempfile.TemporaryDirectory(prefix="brittanto_redact_") as tmpdir:
        tmp_path = Path(tmpdir)
        prefix = tmp_path / "page"
        result = subprocess.run(
            ["pdftoppm", "-r", str(dpi), "-png", str(input_pdf), str(prefix)],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            raise RuntimeError(f"pdftoppm failed: {result.stderr}")

        images = sorted(tmp_path.glob("page*.png"))
        if not images:
            raise RuntimeError("No images produced by pdftoppm")

        image_bytes = [img.read_bytes() for img in images]
        output_pdf.parent.mkdir(parents=True, exist_ok=True)
        with open(output_pdf, "wb") as f:
            f.write(img2pdf.convert(image_bytes))

    if shutil.which("mat2"):
        subprocess.run(["mat2", "--inplace", str(output_pdf)], capture_output=True, text=True)


def load_terms(terms_arg: str | None, terms_file: str | None) -> list[str]:
    """Parse comma-separated terms and/or a newline-separated terms file."""
    terms = []
    if terms_arg:
        terms.extend([t.strip() for t in terms_arg.split(",") if t.strip()])
    if terms_file:
        path = Path(terms_file)
        if not path.exists():
            print(f"[ERROR] Terms file not found: {path}")
            sys.exit(1)
        terms.extend([line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()])
    return terms


def main():
    parser = argparse.ArgumentParser(
        description="Brittanto redaction helper — verify true text removal or flatten PDFs."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify", action="store_true", help="Verify redacted terms are absent from PDF")
    mode.add_argument("--flatten", action="store_true", help="Flatten PDF to image-only PDF")

    parser.add_argument("--input", required=True, help="Input PDF file")
    parser.add_argument("--output", help="Output PDF file (required for --flatten)")
    parser.add_argument("--terms", help="Comma-separated sensitive terms to check (--verify)")
    parser.add_argument("--terms-file", help="File with one sensitive term per line (--verify)")
    parser.add_argument("--dpi", type=int, default=300, help="DPI for --flatten (default: 300)")
    args = parser.parse_args()

    input_pdf = Path(args.input).resolve()
    if not input_pdf.exists():
        print(f"[ERROR] Input file not found: {input_pdf}")
        sys.exit(1)

    if args.verify:
        terms = load_terms(args.terms, args.terms_file)
        if not terms:
            print("[ERROR] Provide --terms or --terms-file when using --verify")
            sys.exit(1)

        passed, details = verify_redaction(input_pdf, terms)
        if passed:
            print(f"[OK] PASS — No leaked terms or hidden annotations found in {input_pdf.name}")
            sys.exit(0)
        else:
            print(f"[FAIL] Redaction verification failed for {input_pdf.name}:")
            for term in details["leaked_terms"]:
                print(f"  - Term still present in PDF: {term}")
            for warn in details["annotation_warnings"]:
                print(f"  - {warn}")
            sys.exit(1)

    if args.flatten:
        if not args.output:
            print("[ERROR] --output is required when using --flatten")
            sys.exit(1)
        output_pdf = Path(args.output).resolve()
        flatten_pdf(input_pdf, output_pdf, dpi=args.dpi)
        print(f"[OK] Flattened PDF written to: {output_pdf}")
        sys.exit(0)


if __name__ == "__main__":
    main()
