# Brittanto — Standard Operating Procedure: Sanitization

*Run every file through this pipeline before it goes anywhere near the public site. Run it twice: once after intake, once just before publishing.*

---

## Environment Requirements

- **Isolated VM** with **no network connection** (Qubes OS disposable VM, or a Tails session with network disabled).
- Python 3.11+, MAT2, exiftool, Tesseract (ben + eng), Poppler (`pdftoppm`), Ghostscript all installed.
- Input files come from the reviewed, approved editorial copy — not the raw download.
- Output files go to a separate `clean/` directory; never overwrite the input.

> ⚠️ Confirm network is disabled before starting: `ping -c 1 8.8.8.8` should fail.

---

## Step 1: Inspect Incoming Files

Before stripping, record what metadata is present:

```bash
exiftool -json ./raw/ > pre-strip-report.json
```

Review `pre-strip-report.json`. Note:
- Author, Creator, LastModifiedBy
- GPS coordinates
- Software versions
- Printer serial numbers / device identifiers
- Edit history timestamps
- Comments or annotations

---

## Step 2: Run the Sanitization Script

```bash
python pipeline/sanitize.py --input ./raw/ --output ./clean/
```

The script will:
1. Run MAT2 on each file.
2. Run exiftool on the output and report remaining fields.
3. Fail (exit non-zero) if any dangerous fields remain.
4. Write a `sanitization-report-{timestamp}.json`.

If the script exits with an error, **do not proceed** until the failing file is handled.

---

## Step 3: Handle PDFs — Flatten and OCR

PDF files must be flattened to remove hidden layers, embedded objects, tracked changes, and embedded scripts:

```bash
python pipeline/ocr.py --input ./clean/ --output ./ocr/
```

This will:
1. Convert each PDF page to a lossless image using `pdftoppm`.
2. Run Tesseract OCR (Bangla + English) on the images.
3. Produce a new flat PDF with an OCR text layer only.
4. Run MAT2 on the output PDF again.

---

## Step 4: Verify the Clean Output

Run exiftool on the final output and review every field:

```bash
exiftool -json ./ocr/ > post-strip-report.json
```

**Acceptable remaining fields:**
- `FileType`, `FileTypeExtension`, `MIMEType`
- `FileSize`, `PageCount`
- `PDFVersion` (the value itself is not identifying)
- `Linearized` (yes/no)

**Reject if any of these remain:**
- `Author`, `Creator`, `Producer`, `LastModifiedBy`
- `CreateDate`, `ModifyDate` (these can narrow down who made the document)
- `Software` or `Application` (reveals the tool used)
- `GPS*` (any GPS field)
- `SerialNumber`, `UniqueDocumentID`
- Any field containing a person's name, email, username, or hostname

If a dangerous field remains after two strip passes, do not publish the document until it is manually removed using a hex editor or by re-creating the document from scratch.

---

## Step 5: Manual Content Review

Automated tools strip technical metadata. Human review catches content-level identifiers:

- [ ] **Small distribution list**: Was this document sent to only a few people? Could your source be identified by elimination?
- [ ] **Internal reference numbers**: Unique IDs, ticket numbers, or case numbers that point to a specific person or department.
- [ ] **Unique phrasing**: A distinctive phrase, spelling error, or formatting habit that only one person uses.
- [ ] **Printer tracking dots**: Yellow dot patterns encoding printer serial number and date. Use a blue LED or UV light to check on printed originals before scanning.
- [ ] **Watermarks**: Visible or invisible watermarks embedded by some document management systems.
- [ ] **Redaction check**: If redacting content, confirm the underlying text is removed (not just covered). Open the PDF in a text editor and search for the redacted content.

---

## Step 6: True Redaction of Personal Data

If a document contains personal data of private individuals that must be redacted:

1. Use `pikepdf` (Python) or `qpdf` to remove the underlying text at the PDF layer.
2. **Do not** use image overlays or black rectangles drawn on top — these can be removed.
3. After redaction, flatten the page again (convert to image, re-OCR) to confirm the text is gone.
4. Verify: open the PDF, select all text (Ctrl+A), copy to a text editor — the redacted text must not appear.

```bash
# Verify redaction worked:
pdftotext ./ocr/redacted-document.pdf - | grep "REDACTED_TERM"
# Should return nothing
```

---

## Step 7: Final Checklist Before Handing Off

- [ ] `sanitize.py` completed with exit code 0
- [ ] `ocr.py` completed with exit code 0
- [ ] Post-strip exiftool report reviewed — no dangerous fields
- [ ] Manual content review complete — no unique identifiers
- [ ] Redaction verified (if applicable)
- [ ] Clean files are in `./ocr/` output folder
- [ ] Input raw files have NOT been modified

The `./ocr/` folder contents are ready for the integrity step.

---

## Common Failure Cases

| Problem | Solution |
|---|---|
| MAT2 fails on a file type | Convert the file to a supported format first (e.g., DOCX → PDF via LibreOffice headless), then strip |
| `Author` field survives after two strips | Manually remove using `exiftool -Author= file.pdf -overwrite_original` and re-verify |
| Tesseract produces garbage Bangla text | Ensure `tesseract-ocr-ben` language pack is installed; check image DPI (needs ≥ 300 DPI for good results) |
| PDF has embedded JavaScript | Reject the original PDF; ask source to resend as a scanned image |
| Document has invisible watermark | Note in case file; consider whether publishing the document exposes the source regardless |

