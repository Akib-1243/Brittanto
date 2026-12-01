# Brittanto — Publication Site (`site/`)

Bilingual (Bangla & English) static archive built with [Astro 4](https://astro.build) and [Pagefind](https://pagefind.app). Zero cookies, zero third-party requests, and strict Content Security Policy (`script-src 'self'`).

## Local Development (Windows PowerShell)

```powershell
cd site
npm install

# Development server (hot reload; Pagefind search index requires a production build)
npm run dev

# Clean production build (recommended on Windows to avoid Pagefind file-lock errors)
if (Test-Path dist) { Remove-Item -Recurse -Force dist }
$env:ASTRO_TELEMETRY_DISABLED="1"
npm run build

# Preview production build with Pagefind search at http://localhost:4321
npm run preview
```

## Architecture Notes

- **Bilingual routes**: `/en/` and `/bn/` generated via `src/pages/[lang]/` and `src/i18n/{en,bn}.json`.
- **Strict CSP (`script-src 'self'`)**: Client-side scripts live in external files ([public/js/pagefind-init.js](public/js/pagefind-init.js) and [public/js/hash-verifier.js](public/js/hash-verifier.js)) instead of inline `<script>` blocks.
- **Client-side verification**: [HashVerifier.astro](src/components/HashVerifier.astro) computes SHA-256 hashes locally in the browser using `crypto.subtle.digest` with no network calls.

## Deployment

### Vercel
Configured via [vercel.json](vercel.json) (strict security headers + `/` → `/en` redirect):
- **Root Directory**: `site`
- **Framework Preset**: `Astro`
- **Build Command**: `npm run build`
- **Output Directory**: `dist`

### Cloudflare Pages
Configured via [public/_headers](public/_headers) and [public/_redirects](public/_redirects):
- **Root Directory**: `site`
- **Build Command**: `npm run build`
- **Build Output Directory**: `dist`

## Adding a Document

1. Run the offline pipeline (`sanitize.py` → `ocr.py` → `redact.py` → `integrity.py`).
2. Copy the clean PDF to `public/docs/` and updated `manifest.json` + `manifest.json.asc` to `public/`.
3. Add a `.md` file in `src/content/documents/` matching the schema in [src/content/config.ts](src/content/config.ts).
4. Commit and push to `main` to trigger automatic static rebuild.

## Pre-Launch Checklist (Real Production)

- [ ] Verify the `.onion` address in [src/pages/[lang]/submit.astro](src/pages/[lang]/submit.astro).
- [ ] Replace GPG fingerprint and public key block in [src/pages/[lang]/about.astro](src/pages/[lang]/about.astro), [src/i18n/en.json](src/i18n/en.json), and [src/i18n/bn.json](src/i18n/bn.json).
- [ ] Update `site` URL in [astro.config.mjs](astro.config.mjs) with your production domain.
- [ ] Remove [src/content/documents/example-01.md](src/content/documents/example-01.md) and [public/docs/example-placeholder.pdf](public/docs/example-placeholder.pdf).
- [ ] Replace placeholder [public/manifest.json.asc](public/manifest.json.asc) with a real GPG-signed manifest.
- [ ] Confirm zero third-party requests and active CSP headers in Browser DevTools.
