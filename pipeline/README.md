# Brittanto — Offline Sanitization & Integrity Pipeline (`pipeline/`)

Python CLI tools for stripping file metadata, flattening PDFs, running Bangla + English OCR, verifying redactions, and signing release manifests.

> ⚠️ **OpSec Rule:** For real submissions, run these scripts **offline** inside an isolated VM (e.g., Tails OS with network disabled or a Qubes disposable VM). Never run real submissions through an AI tool or networked machine.

## Setup (WSL Ubuntu / Debian / Tails)

```bash
# 1. Install OS-level tools and prebuilt Python bindings
sudo apt update
sudo apt install -y \
  mat2 libimage-exiftool-perl \
  tesseract-ocr tesseract-ocr-ben tesseract-ocr-eng \
  poppler-utils gnupg \
  python3-venv python3-pikepdf python3-pytest python3-img2pdf

# 2. Create virtual environment inheriting apt-installed pikepdf/img2pdf
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
```

## Scripts

| Script | Purpose | Example |
|---|---|---|
| `sanitize.py` | Strip metadata with `mat2` and fail if dangerous `exiftool` fields remain | `python sanitize.py --input ./raw/ --output ./clean/` |
| `ocr.py` | Flatten PDFs to PNGs (`pdftoppm`), run Tesseract (`ben+eng`), rebuild flat PDF + `.txt` sidecar, re-strip | `python ocr.py --input ./clean/ --output ./ocr/` |
| `redact.py` | Verify sensitive terms & hidden annotations/forms are absent (`--verify`), or flatten PDFs (`--flatten`) | `python redact.py --verify --input ./ocr/doc.pdf --terms "Name,NID"` |
| `integrity.py` | Compute SHA-256 `manifest.json` and GPG clearsign `manifest.json.asc` | `python integrity.py --folder ./ocr/ --key-id "KEY_ID"` |
| `verify.py` | Public reader tool to verify GPG signature and SHA-256 hash | `python verify.py --manifest ./ocr/manifest.json.asc --file ./ocr/doc.pdf` |

## Unit Tests

```bash
pytest -v
```
