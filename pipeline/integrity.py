#!/usr/bin/env python3
"""
Brittanto Integrity Pipeline — integrity.py

Computes SHA-256 hashes for every file in a release folder,
writes a JSON manifest, and signs it with GPG using a specified key.

Usage:
    python integrity.py --folder ./release/ --key-id YOUR_GPG_KEY_ID

Output:
    ./release/manifest.json        — machine-readable hash manifest
    ./release/manifest.json.asc   — GPG clearsigned manifest

Requirements:
    - gpg (GnuPG, with the signing key loaded on a hardware token)
    - Python 3.11+
"""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


# Files to exclude from the manifest
EXCLUDE_FILES = {
    "manifest.json",
    "manifest.json.asc",
    ".gitkeep",
    ".DS_Store",
    "Thumbs.db",
}


def check_dependencies():
    if shutil.which("gpg") is None:
        print("[ERROR] gpg not found. Install GnuPG.")
        sys.exit(1)


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hash of a file, reading in chunks."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_manifest(folder: Path) -> dict:
    """Build the hash manifest for all files in folder."""
    files = []
    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        if path.name in EXCLUDE_FILES:
            continue
        rel_path = path.relative_to(folder)
        sha256 = sha256_file(path)
        stat = path.stat()
        files.append({
            "path": str(rel_path).replace("\\", "/"),
            "sha256": sha256,
            "size_bytes": stat.st_size,
        })
        print(f"  {sha256[:16]}...  {rel_path}")

    return {
        "platform": "Brittanto",
        "manifest_version": "1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "file_count": len(files),
        "files": files,
    }


def sign_manifest(manifest_path: Path, key_id: str) -> Path:
    """GPG clearsign the manifest file. Returns path to .asc file."""
    asc_path = manifest_path.with_suffix(".json.asc")

    env = dict(**__import__("os").environ)
    if sys.stdin.isatty() and "GPG_TTY" not in env:
        try:
            tty = subprocess.run(["tty"], capture_output=True, text=True)
            if tty.returncode == 0 and tty.stdout.strip():
                env["GPG_TTY"] = tty.stdout.strip()
        except FileNotFoundError:
            pass

    # Allow interactive pinentry prompt for passphrase-protected keys / YubiKeys
    result = subprocess.run(
        [
            "gpg",
            "--yes",
            "--local-user", key_id,
            "--clearsign",
            "--output", str(asc_path),
            str(manifest_path),
        ],
        env=env,
        text=True,
    )

    if result.returncode != 0:
        print("[ERROR] GPG signing failed.")
        sys.exit(1)

    return asc_path


def verify_signature(asc_path: Path) -> bool:
    """Verify the GPG signature immediately after signing (sanity check)."""
    result = subprocess.run(
        ["gpg", "--verify", str(asc_path)],
        capture_output=True, text=True
    )
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(
        description="Brittanto integrity step — hash and sign a release folder."
    )
    parser.add_argument("--folder", required=True, help="Release folder containing files to sign")
    parser.add_argument("--key-id", required=True, help="GPG key ID or fingerprint to sign with")
    parser.add_argument("--no-sign", action="store_true", help="Only generate manifest, skip GPG signing")
    args = parser.parse_args()

    folder = Path(args.folder).resolve()
    if not folder.exists():
        print(f"[ERROR] Folder does not exist: {folder}")
        sys.exit(1)

    if not args.no_sign:
        check_dependencies()

    print(f"\n{'='*60}")
    print(f"Brittanto Integrity Pipeline")
    print(f"Folder:  {folder}")
    print(f"Key ID:  {args.key_id if not args.no_sign else '(no signing)'}")
    print(f"{'='*60}\n")

    print("Computing SHA-256 hashes...")
    manifest = build_manifest(folder)

    manifest_path = folder / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    print(f"\n[OK] Manifest written: {manifest_path}")
    print(f"     {manifest['file_count']} files indexed")

    if not args.no_sign:
        print("\nSigning manifest with GPG...")
        asc_path = sign_manifest(manifest_path, args.key_id)

        print(f"[OK] Signed manifest: {asc_path}")

        # Immediate verification
        if verify_signature(asc_path):
            print("[OK] Signature verified successfully.")
        else:
            print("[WARN] Signature verification failed immediately after signing.")
            print("       Check your GPG key configuration.")

    print(f"\n{'='*60}")
    print("NEXT STEPS:")
    print(f"  1. Copy these files to site/public/docs/ (one-way):")
    print(f"       {folder}/*")
    print(f"  2. Commit and push to GitHub to trigger Cloudflare Pages rebuild")
    print(f"  3. Verify the live hash from a clean machine:")
    print(f"       python pipeline/verify.py --manifest https://SITE/manifest.json.asc --file DOWNLOADED_FILE")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()

