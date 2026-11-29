"""
Unit tests for the Brittanto pipeline scripts.

Run with:
    cd pipeline
    pytest
"""

import json
import sys
from pathlib import Path

# Allow importing pipeline modules directly
PIPELINE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PIPELINE_DIR))

import integrity
import redact
import sanitize
import verify


def test_sha256_and_manifest(tmp_path: Path):
    sample = tmp_path / "doc.pdf"
    sample.write_bytes(b"%PDF-1.4\n%fake-test-content\n")

    digest = integrity.sha256_file(sample)
    assert len(digest) == 64

    manifest = integrity.build_manifest(tmp_path)
    assert manifest["platform"] == "Brittanto"
    assert manifest["file_count"] == 1
    assert manifest["files"][0]["path"] == "doc.pdf"
    assert manifest["files"][0]["sha256"] == digest


def test_verify_extract_and_lookup(tmp_path: Path):
    manifest_data = {
        "platform": "Brittanto",
        "manifest_version": "1",
        "generated_at": "2026-01-01T00:00:00+00:00",
        "file_count": 1,
        "files": [{"path": "docs/test.pdf", "sha256": "a" * 64, "size_bytes": 123}],
    }
    clearsigned = (
        "-----BEGIN PGP SIGNED MESSAGE-----\n"
        "Hash: SHA256\n\n"
        f"{json.dumps(manifest_data, indent=2)}\n"
        "-----BEGIN PGP SIGNATURE-----\n"
        "FAKE_SIGNATURE_BLOCK\n"
        "-----END PGP SIGNATURE-----\n"
    )
    asc_path = tmp_path / "manifest.json.asc"
    asc_path.write_text(clearsigned, encoding="utf-8")

    parsed = verify.extract_manifest_json(asc_path)
    assert parsed["file_count"] == 1

    entry = verify.find_in_manifest(parsed, "test.pdf")
    assert entry is not None
    assert entry["sha256"] == "a" * 64


def test_sanitize_dangerous_field_detection():
    clean_meta = {
        "File:FileName": "clean.pdf",
        "File:FileType": "PDF",
        "PDF:PDFVersion": "1.4",
    }
    assert sanitize.find_dangerous_fields(clean_meta) == []

    dirty_meta = {
        "File:FileName": "dirty.pdf",
        "PDF:Author": "Leaky Author",
        "EXIF:GPSLatitude": "23.8103",
    }
    dangerous = sanitize.find_dangerous_fields(dirty_meta)
    fields = [f for f, _ in dangerous]
    assert "PDF:Author" in fields
    assert "EXIF:GPSLatitude" in fields


def _make_valid_pdf(text: str) -> bytes:
    """Create a minimal valid single-page PDF 1.4 containing text."""
    stream = f"BT /F1 12 Tf 50 740 Td ({text}) Tj ET".encode("latin-1")
    objs = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        b"4 0 obj\n<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objs:
        offsets.append(len(out))
        out.extend(obj)
    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode())
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode())
    out.extend(
        b"trailer\n<< /Size " + str(len(objs) + 1).encode() + b" /Root 1 0 R >>\n"
        b"startxref\n" + str(xref_pos).encode() + b"\n%%EOF\n"
    )
    return bytes(out)


def test_redact_verify_catches_leaked_term(tmp_path: Path):
    fake_pdf = tmp_path / "leaked.pdf"
    fake_pdf.write_bytes(_make_valid_pdf("Confidential: NID99887766"))

    passed, details = redact.verify_redaction(fake_pdf, ["NID99887766"])
    assert passed is False
    assert "NID99887766" in details["leaked_terms"]

    passed_clean, _ = redact.verify_redaction(fake_pdf, ["NONEXISTENT_TERM"])
    assert passed_clean is True
