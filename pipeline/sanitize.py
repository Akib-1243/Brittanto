#!/usr/bin/env python3
"""
Brittanto Sanitization Pipeline — sanitize.py

Strips all identifying metadata from files using MAT2, then verifies
with exiftool that no dangerous fields remain. Writes clean copies to
an output directory.

Usage:
    python sanitize.py --input ./raw/ --output ./clean/

Requirements:
    - mat2 (apt install mat2)
    - exiftool (apt install exiftool)
    - Python 3.11+

IMPORTANT: Run this script with NO network connectivity.
"""

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Fields considered dangerous if present after stripping.
# Any match (case-insensitive substring) causes a failure.
DANGEROUS_FIELD_PATTERNS = [
    "author",
    "creator",
    "producer",
    "lastmodifiedby",
    "last modified by",
    "modifydate",
    "createdate",
    "metadatadate",
    "software",
    "application",
    "gps",
    "location",
    "serialnumber",
    "deviceid",
    "hostname",
    "username",
    "computer",
    "owner",
    "company",
    "manager",
    "subject",  # Only dangerous in Office doc metadata context
    "uniquedocumentid",
    "documentid",
    "instanceid",
]

# Fields that are safe to remain after stripping.
SAFE_FIELD_PREFIXES = [
    "ExifToolVersion",
    "FileName",
    "Directory",
    "FileSize",
    "FileModifyDate",
    "FileAccessDate",
    "FileInodeChangeDate",
    "FilePermissions",
    "FileType",
    "FileTypeExtension",
    "MIMEType",
    "PDFVersion",
    "Linearized",
    "PageCount",
    "PageMode",
    "PageLayout",
    "XMPToolkit",
    "SourceFile",
]

SUPPORTED_EXTENSIONS = {
    ".pdf", ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff",
    ".docx", ".odt", ".ods", ".odp", ".xlsx", ".pptx",
    ".mp3", ".mp4", ".flac", ".ogg", ".wav", ".avi", ".mkv",
    ".svg", ".epub", ".zip",
}


def check_dependencies():
    """Ensure mat2 and exiftool are available."""
    for tool in ["mat2", "exiftool"]:
        if shutil.which(tool) is None:
            print(f"[ERROR] Required tool not found: {tool}")
            print(f"        Install with: apt install {tool}")
            sys.exit(1)


def verify_no_network():
    """Warn if any network interface appears to be active (best-effort check)."""
    try:
        result = subprocess.run(
            ["ip", "route", "show", "default"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0 and result.stdout.strip():
            print("[WARNING] ⚠  A default network route is active.")
            print("          This script should be run with NO network connectivity.")
            print("          Proceeding in 5 seconds... Press Ctrl+C to abort.")
            import time
            time.sleep(5)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass  # ip command not available; skip check


def run_mat2(input_path: Path, output_path: Path) -> bool:
    """Run MAT2 on a file, writing a clean copy to output_path."""
    # MAT2 creates a cleaned copy with suffix '-cleaned' by default
    # We work in a temp copy to avoid modifying the original
    temp_path = output_path.parent / f"_tmp_{input_path.name}"
    shutil.copy2(input_path, temp_path)

    result = subprocess.run(
        ["mat2", "--inplace", str(temp_path)],
        capture_output=True, text=True
    )

    if result.returncode != 0:
        print(f"  [MAT2 ERROR] {input_path.name}: {result.stderr.strip()}")
        temp_path.unlink(missing_ok=True)
        return False

    temp_path.rename(output_path)
    return True


def run_exiftool(file_path: Path) -> dict:
    """Run exiftool and return parsed JSON metadata."""
    result = subprocess.run(
        ["exiftool", "-json", "-a", "-G1", str(file_path)],
        capture_output=True, text=True
    )
    if result.returncode != 0 or not result.stdout.strip():
        return {}
    try:
        data = json.loads(result.stdout)
        return data[0] if data else {}
    except json.JSONDecodeError:
        return {}


def find_dangerous_fields(metadata: dict) -> list[tuple[str, str]]:
    """Return list of (field_name, value) for any dangerous remaining fields."""
    dangerous = []
    for field, value in metadata.items():
        # Strip exiftool group prefix (e.g., "EXIF:Author" → "Author")
        clean_field = field.split(":")[-1].lower()
        for pattern in DANGEROUS_FIELD_PATTERNS:
            if pattern in clean_field:
                # Check if it's a known-safe field
                if not any(field.startswith(safe) for safe in SAFE_FIELD_PREFIXES):
                    dangerous.append((field, str(value)))
                    break
    return dangerous


def sanitize_file(input_path: Path, output_dir: Path) -> dict:
    """Sanitize one file. Returns a result dict."""
    output_path = output_dir / input_path.name
    result = {
        "file": input_path.name,
        "extension": input_path.suffix.lower(),
        "status": "unknown",
        "dangerous_fields": [],
        "error": None,
    }

    if input_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        result["status"] = "skipped"
        result["error"] = f"Unsupported extension: {input_path.suffix}"
        print(f"  [SKIP]    {input_path.name} — unsupported format")
        return result

    print(f"  [STRIP]   {input_path.name}")

    # Step 1: MAT2
    if not run_mat2(input_path, output_path):
        result["status"] = "failed"
        result["error"] = "MAT2 failed"
        return result

    # Step 2: exiftool verification
    metadata = run_exiftool(output_path)
    dangerous = find_dangerous_fields(metadata)

    if dangerous:
        result["status"] = "failed"
        result["dangerous_fields"] = dangerous
        print(f"  [FAIL]    {input_path.name} — {len(dangerous)} dangerous field(s) remain:")
        for field, value in dangerous:
            print(f"            {field}: {value[:80]}")
    else:
        result["status"] = "clean"
        print(f"  [OK]      {input_path.name}")

    return result


def main():
    parser = argparse.ArgumentParser(
        description="Brittanto sanitization pipeline — strips all file metadata."
    )
    parser.add_argument("--input", required=True, help="Input directory containing raw files")
    parser.add_argument("--output", required=True, help="Output directory for cleaned files")
    parser.add_argument("--report", default=None, help="Path for JSON report (default: auto-named)")
    args = parser.parse_args()

    input_dir = Path(args.input).resolve()
    output_dir = Path(args.output).resolve()

    if not input_dir.exists():
        print(f"[ERROR] Input directory does not exist: {input_dir}")
        sys.exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)

    check_dependencies()
    verify_no_network()

    files = [f for f in input_dir.iterdir() if f.is_file()]
    if not files:
        print("[ERROR] No files found in input directory.")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"Brittanto Sanitization Pipeline")
    print(f"Input:  {input_dir}")
    print(f"Output: {output_dir}")
    print(f"Files:  {len(files)}")
    print(f"{'='*60}\n")

    results = []
    for f in sorted(files):
        results.append(sanitize_file(f, output_dir))

    # Write report
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = Path(args.report) if args.report else output_dir / f"sanitization-report-{timestamp}.json"
    report = {
        "timestamp": timestamp,
        "input_dir": str(input_dir),
        "output_dir": str(output_dir),
        "total": len(results),
        "clean": sum(1 for r in results if r["status"] == "clean"),
        "failed": sum(1 for r in results if r["status"] == "failed"),
        "skipped": sum(1 for r in results if r["status"] == "skipped"),
        "results": results,
    }
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False))

    print(f"\n{'='*60}")
    print(f"Results: {report['clean']} clean / {report['failed']} failed / {report['skipped']} skipped")
    print(f"Report:  {report_path}")
    print(f"{'='*60}\n")

    if report["failed"] > 0:
        print("[ERROR] Some files have dangerous metadata remaining. Do NOT proceed to publication.")
        print("        Review the report and manually handle failing files.")
        sys.exit(1)

    print("[OK] All files sanitized successfully.")
    sys.exit(0)


if __name__ == "__main__":
    main()

