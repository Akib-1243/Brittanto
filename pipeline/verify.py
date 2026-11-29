#!/usr/bin/env python3
"""
Brittanto Verification Script — verify.py

For use by READERS to verify that a document they downloaded from the
Brittanto archive has not been tampered with.

Usage:
    # Verify a local file against the published manifest:
    python verify.py --manifest manifest.json.asc --file downloaded-document.pdf

    # Or download and verify in one step:
    python verify.py --manifest https://brittanto.pages.dev/manifest.json.asc --file document.pdf

Requirements:
    - gpg (GnuPG, with the Brittanto public key imported)
    - Python 3.11+

To import the Brittanto public signing key:
    gpg --import brittanto-public-key.asc
    (The public key is available on the About page of the site)
"""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path


BRITTANTO_KEY_FINGERPRINT = "REPLACE_WITH_ACTUAL_GPG_FINGERPRINT"


def check_dependencies():
    if shutil.which("gpg") is None:
        print("[ERROR] gpg not found. Install GnuPG.")
        sys.exit(1)


def sha256_file(path: Path) -> str:
    """Compute SHA-256 of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def download_manifest(url: str, dest: Path) -> None:
    """Download manifest from URL."""
    print(f"Downloading manifest from: {url}")
    with urllib.request.urlopen(url) as response:  # noqa: S310
        dest.write_bytes(response.read())


def verify_gpg_signature(asc_path: Path) -> tuple[bool, str]:
    """Verify GPG signature. Returns (ok, message)."""
    result = subprocess.run(
        ["gpg", "--verify", "--status-fd=1", str(asc_path)],
        capture_output=True, text=True
    )
    output = result.stdout + result.stderr

    if result.returncode == 0:
        # Try to extract signer info
        for line in output.splitlines():
            if "GOODSIG" in line or "VALIDSIG" in line:
                return True, f"GPG signature VALID\n  {line.strip()}"
        return True, "GPG signature VALID"
    else:
        for line in output.splitlines():
            if "BADSIG" in line or "NO_PUBKEY" in line or "ERRSIG" in line:
                return False, f"GPG signature INVALID: {line.strip()}"
        return False, f"GPG verification failed:\n{output[:300]}"


def extract_manifest_json(asc_path: Path) -> dict:
    """Extract the JSON content from a clearsigned .asc file."""
    content = asc_path.read_text(encoding="utf-8")

    # Clearsign format: -----BEGIN PGP SIGNED MESSAGE----- ... JSON ... -----BEGIN PGP SIGNATURE-----
    in_body = False
    json_lines = []
    for line in content.splitlines():
        if line.startswith("-----BEGIN PGP SIGNED MESSAGE-----"):
            in_body = True
            continue
        if line.startswith("Hash:") and in_body:
            continue
        if line == "" and in_body and not json_lines:
            # Blank line separating header from body
            continue
        if line.startswith("-----BEGIN PGP SIGNATURE-----"):
            break
        if in_body:
            json_lines.append(line)

    return json.loads("\n".join(json_lines))


def find_in_manifest(manifest: dict, filename: str) -> dict | None:
    """Find a file entry in the manifest by filename (basename match)."""
    for entry in manifest.get("files", []):
        if Path(entry["path"]).name == Path(filename).name:
            return entry
        if entry["path"] == filename:
            return entry
    return None


def main():
    parser = argparse.ArgumentParser(
        description="Verify a Brittanto document against the published signed manifest."
    )
    parser.add_argument("--manifest", required=True,
                        help="Path or URL to manifest.json.asc")
    parser.add_argument("--file", required=True,
                        help="Path to the downloaded document to verify")
    parser.add_argument("--skip-gpg", action="store_true",
                        help="Skip GPG signature check (not recommended)")
    args = parser.parse_args()

    file_path = Path(args.file)
    if not file_path.exists():
        print(f"[ERROR] File not found: {file_path}")
        sys.exit(1)

    check_dependencies()

    print(f"\n{'='*60}")
    print(f"Brittanto Document Verification")
    print(f"File:     {file_path}")
    print(f"Manifest: {args.manifest}")
    print(f"{'='*60}\n")

    with tempfile.TemporaryDirectory() as tmpdir:
        asc_path = Path(tmpdir) / "manifest.json.asc"

        # Step 1: Get the manifest
        if args.manifest.startswith("http://") or args.manifest.startswith("https://"):
            try:
                download_manifest(args.manifest, asc_path)
            except Exception as e:
                print(f"[ERROR] Failed to download manifest: {e}")
                sys.exit(1)
        else:
            asc_path = Path(args.manifest).resolve()
            if not asc_path.exists():
                print(f"[ERROR] Manifest file not found: {asc_path}")
                sys.exit(1)

        # Step 2: Verify GPG signature
        if not args.skip_gpg:
            print("Step 1/2: Verifying GPG signature...")
            gpg_ok, gpg_msg = verify_gpg_signature(asc_path)
            if gpg_ok:
                print(f"  ✓ {gpg_msg}")
            else:
                print(f"  ✗ {gpg_msg}")
                print("\n[FAIL] GPG signature verification failed.")
                print("       The manifest may have been tampered with.")
                print(f"       Ensure you have imported the Brittanto public key.")
                sys.exit(1)
        else:
            print("Step 1/2: Skipping GPG verification (--skip-gpg set)")

        # Step 3: Parse manifest and check SHA-256
        print("\nStep 2/2: Verifying SHA-256 hash...")
        try:
            manifest = extract_manifest_json(asc_path)
        except Exception as e:
            print(f"[ERROR] Failed to parse manifest: {e}")
            sys.exit(1)

        entry = find_in_manifest(manifest, args.file)
        if entry is None:
            print(f"  ✗ File '{file_path.name}' not found in manifest.")
            print("    Files in manifest:")
            for f in manifest.get("files", []):
                print(f"      {f['path']}")
            sys.exit(1)

        expected_hash = entry["sha256"]
        actual_hash = sha256_file(file_path)

        print(f"  Expected: {expected_hash}")
        print(f"  Actual:   {actual_hash}")

        hash_ok = expected_hash == actual_hash

    # Final verdict
    print(f"\n{'='*60}")
    if hash_ok and (args.skip_gpg or gpg_ok):
        print("✓ PASS — Document is authentic and unmodified.")
        print(f"  File:   {file_path.name}")
        print(f"  SHA-256: {actual_hash}")
        print(f"  Manifest generated: {manifest.get('generated_at', 'unknown')}")
    else:
        if not hash_ok:
            print("✗ FAIL — SHA-256 hash does not match.")
            print("  The file may have been modified or corrupted.")
        print("\n  Do NOT trust this document.")
    print(f"{'='*60}\n")

    sys.exit(0 if hash_ok else 1)


if __name__ == "__main__":
    main()

