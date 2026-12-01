# Brittanto (বৃত্তান্ত)

**A privacy-first platform for safely receiving, verifying, sanitizing, and publishing public-interest evidence in Bangladesh.**

Brittanto separates **anonymous intake** from **public distribution** so that a compromise on the public website can never expose sources or raw submissions.

> ⚠️ **Local Demo Notice:** The current configuration includes placeholder files and a local `.onion` example for demonstration and testing. Before any real public deployment, review [docs/threat-model.md](docs/threat-model.md), complete legal review under Bangladesh law, generate air-gapped PGP keys, and host intake on an independent privacy-friendly Linux VPS.

---

## 1. Architecture Overview

Brittanto has **three decoupled layers** — data flows **one way only** (`Intake → Pipeline → Publication Site`):

```text
[ Source (Tor Browser) ]
         │
         ▼
1. INTAKE BACKEND (GlobaLeaks + Tor Onion Service)
   - Runs on an isolated Ubuntu VM (infra/ or Multipass for local demo)
   - Stores encrypted submissions only; never logs source IPs
         │
         ▼ (Editor downloads & decrypts offline)
2. SANITIZATION & INTEGRITY PIPELINE (pipeline/)
   - sanitize.py  : Strips metadata with MAT2 + verifies with exiftool
   - ocr.py       : Flattens PDFs via pdftoppm + runs Bangla/English Tesseract OCR
   - redact.py    : Verifies sensitive terms & hidden annotations are removed
   - integrity.py : Generates SHA-256 manifest.json + GPG-signs manifest.json.asc
   - verify.py    : Reader tool to verify GPG signatures & SHA-256 hashes
         │
         ▼ (One-way copy of clean PDFs + .md metadata + signed manifest)
3. PUBLIC ARCHIVE FRONTEND (site/)
   - Astro 4 static site (bilingual /en/ and /bn/)
   - Client-side search via Pagefind (zero backend / zero database)
   - Browser-side SHA-256 file verifier (SubtleCrypto)
   - Strict CSP headers (_headers for Cloudflare Pages, vercel.json for Vercel)
```

---

## 2. Repository Structure

```text
Brittanto/
├── site/                    # Public static Astro site + Pagefind search (see site/README.md)
│   ├── public/
│   │   ├── docs/            # Published sanitized PDFs
│   │   ├── js/              # External client JS (strict CSP: script-src 'self')
│   │   ├── manifest.json    # SHA-256 release manifest
│   │   ├── manifest.json.asc# GPG clearsigned manifest
│   │   ├── _headers         # Cloudflare Pages security headers
│   │   └── _redirects       # Cloudflare Pages root redirect (/ -> /en)
│   ├── src/
│   │   ├── components/      # Header, Footer, DocumentCard, FilterPanel, HashVerifier
│   │   ├── content/         # Astro content collection schema + document entries (.md)
│   │   ├── i18n/            # English (en.json) & Bangla (bn.json) UI strings
│   │   ├── layouts/         # BaseLayout.astro
│   │   ├── pages/           # /[lang]/index, archive, submit, about, document/[slug]
│   │   └── styles/          # Cyber-minimalist dark theme CSS
│   ├── astro.config.mjs
│   └── vercel.json          # Vercel security headers + root redirect
├── pipeline/                # Offline Python pipeline scripts & tests (see pipeline/README.md)
│   ├── tests/               # Unit tests (test_pipeline.py)
│   ├── sanitize.py
│   ├── ocr.py
│   ├── redact.py
│   ├── integrity.py
│   ├── verify.py
│   └── requirements.txt
├── infra/                   # Ansible playbooks & UFW rules for intake VPS (see infra/README.md)
│   ├── playbooks/
│   │   ├── harden.yml
│   │   ├── install-globaleaks.yml
│   │   └── tor-onion.yml
│   ├── inventory.ini
│   └── firewall-rules.sh
├── docs/                    # Threat model, editorial policy, SOPs & safety guide
│   ├── threat-model.md
│   ├── editorial-policy.md
│   ├── source-safety-guide.md
│   ├── sop-intake.md
│   ├── sop-sanitization.md
│   └── incident-response.md
└── test-data/               # FAKE test files only (never commit real evidence)
```

---

## 3. How to Run Everything Locally

Brittanto does **not** use a traditional Node/Django/PHP API server on the public side. Instead, you run the **three components** below:

### A. Public Website (`site/` — Windows PowerShell)

```powershell
cd site
npm install

# Clean build (generates static HTML + Pagefind search index)
if (Test-Path dist) { Remove-Item -Recurse -Force dist }
$env:ASTRO_TELEMETRY_DISABLED="1"
npm run build

# Start local preview server
npm run preview
```

Open **`http://localhost:4321`**:
- Switch between English (`/en/`) and Bangla (`/bn/`).
- Test **Archive** (`/en/archive`) filters and Pagefind full-text search.
- Open `/en/document/example-01`, download `example-placeholder.pdf`, and verify it in the browser SHA-256 verifier.

---

### B. Sanitization, OCR & Signing Pipeline (`pipeline/` — WSL Ubuntu / Linux)

#### 1. Install OS & Python dependencies
```bash
sudo apt update
sudo apt install -y mat2 libimage-exiftool-perl tesseract-ocr tesseract-ocr-ben tesseract-ocr-eng poppler-utils gnupg python3-venv python3-pikepdf python3-pytest python3-img2pdf

# Copy pipeline and test-data into your WSL home directory
cp -r /mnt/c/Users/User/Documents/Brittanto/pipeline ~/brittanto-pipeline
cp -r /mnt/c/Users/User/Documents/Brittanto/test-data ~/brittanto-test-data

cd ~/brittanto-pipeline
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
```

#### 2. Run unit tests
```bash
pytest -v
```

#### 3. Run the end-to-end document pipeline (on fake test data)
```bash
mkdir -p ~/tmp-clean ~/tmp-ocr

# 1. Strip metadata & verify with exiftool
python sanitize.py --input ~/brittanto-test-data --output ~/tmp-clean

# 2. Flatten PDF & run Bangla + English OCR
python ocr.py --input ~/tmp-clean --output ~/tmp-ocr

# 3. Verify sensitive terms & hidden annotations are absent
python redact.py --verify --input ~/tmp-ocr/sample-corrupt.pdf --terms "Fake Source Name"

# 4. Generate a throwaway demo GPG key & sign the release manifest
gpg --quick-generate-key "Brittanto Demo <demo@example.invalid>" default default never
python integrity.py --folder ~/tmp-ocr --key-id "Brittanto Demo"

# 5. Verify as a public reader
python verify.py --manifest ~/tmp-ocr/manifest.json.asc --file ~/tmp-ocr/sample-corrupt.pdf
```

---

### C. Intake Backend (GlobaLeaks + Tor — Local Ubuntu VM via Multipass)

Because GlobaLeaks requires a full `systemd` Ubuntu/Debian environment, run it inside a local VM (never directly inside WSL):

```powershell
# 1. Install Multipass on Windows (one-time)
winget install Canonical.Multipass

# 2. Launch an Ubuntu 22.04 VM and open a shell
multipass launch 22.04 --name brittanto-intake --memory 2G --disk 15G
multipass shell brittanto-intake
```

Inside the VM shell:
```bash
curl -sL https://deb.globaleaks.org/install-globaleaks.sh -o /tmp/install-globaleaks.sh
sudo bash /tmp/install-globaleaks.sh
```

- **Local browser access:** `https://<VM-IP>` (check IP with `multipass list` in PowerShell; accept the self-signed cert for local testing).
- **Tor Browser access:** Open the `.onion` address printed at the end of the GlobaLeaks installation.
- **Stop/restart VM later:**
  ```powershell
  multipass stop brittanto-intake
  multipass start brittanto-intake
  ```
- **If `.onion` shows "Onion site not found" after rebooting the VM:** Sync the VM's clock and restart `tor` and `globaleaks` inside `multipass shell brittanto-intake` (Tor v3 descriptors fail if the VM clock drifts):
  ```bash
  sudo timedatectl set-ntp true
  sudo systemctl restart systemd-timesyncd tor globaleaks
  ```

*(For deploying intake to a real remote Ubuntu VPS later, use the Ansible playbooks in [infra/README.md](infra/README.md) from a Linux/WSL home directory.)*

---

## 4. Deploying the Public Site (`site/`)

### Vercel
1. Push your latest commits to GitHub (`git push`).
2. In Vercel → **Add New → Project** → import this repository.
3. Set **Root Directory** to **`site`**.
4. **Framework Preset**: `Astro`, **Build Command**: `npm run build`, **Output Directory**: `dist`.
5. [site/vercel.json](site/vercel.json) automatically configures strict CSP headers and `/` → `/en` redirection.

### Cloudflare Pages
- **Root Directory**: `site`
- **Build Command**: `npm run build`
- **Build Output Directory**: `dist`
- [site/public/_headers](site/public/_headers) and [site/public/_redirects](site/public/_redirects) are applied automatically.

---

## 5. Pre-Launch Checklist (If Ever Deploying for Real)

- [ ] Move intake off local/free-tier hardware onto a non-Bangladesh privacy-friendly VPS; restrict admin SSH via Tor.
- [ ] Generate real **decryption** and **signing** PGP keys on an air-gapped machine / hardware tokens (YubiKey).
- [ ] Update placeholders in [site/src/pages/[lang]/submit.astro](site/src/pages/%5Blang%5D/submit.astro), [site/src/pages/[lang]/about.astro](site/src/pages/%5Blang%5D/about.astro), [site/src/i18n/en.json](site/src/i18n/en.json), [site/src/i18n/bn.json](site/src/i18n/bn.json), [site/astro.config.mjs](site/astro.config.mjs), [pipeline/verify.py](pipeline/verify.py), and [docs/source-safety-guide.md](docs/source-safety-guide.md).
- [ ] Remove the example document ([example-01.md](site/src/content/documents/example-01.md) & [example-placeholder.pdf](site/public/docs/example-placeholder.pdf)) and regenerate a real GPG-signed `manifest.json.asc`.
- [ ] Obtain legal review and establish a journalism/digital-rights partner (see [docs/editorial-policy.md](docs/editorial-policy.md)).
