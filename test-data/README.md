# test-data/

This directory contains **FAKE test documents only**.

**Rules:**
- Never commit real leaked documents, real source information, or anything from an actual submission.
- Files here exist solely to test the sanitization pipeline, the OCR pipeline, and the integrity scripts.
- File names should make clear they are fake: `fake-contract.pdf`, `sample-with-gps.jpg`, etc.

## Creating test files with known metadata

To test the sanitization pipeline, create files that have known metadata fields you can verify are removed:

```bash
# Create a PDF with Author metadata (requires exiftool):
exiftool -Author="Test Author Name" -overwrite_original sample.pdf

# Verify the metadata is there:
exiftool sample.pdf | grep Author

# Then run sanitize.py and confirm it's gone:
python ../pipeline/sanitize.py --input ./ --output ../tmp-clean/
exiftool ../tmp-clean/sample.pdf | grep Author
# Should return nothing.
```

## Files in this directory

- `README.md` — this file (safe to commit)
- Add fake test PDFs, images, and documents as needed for testing

