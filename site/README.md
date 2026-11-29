# Brittanto — Publication Site

Built with [Astro](https://astro.build) · Deployed to [Cloudflare Pages](https://pages.cloudflare.com)

## Development

```bash
# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production (also runs Pagefind indexing)
npm run build

# Preview production build
npm run preview
```

## Deployment

This site auto-deploys to Cloudflare Pages on every push to `main`.

**Build settings in Cloudflare Pages:**
- Framework preset: Astro
- Build command: `npm run build`
- Build output directory: `dist`

## Before Launch Checklist

- [ ] Replace `REPLACE_WITH_YOUR_ONION_ADDRESS.onion` in `src/pages/[lang]/submit.astro`
- [ ] Replace GPG fingerprint and public key block in `src/pages/[lang]/about.astro`
- [ ] Replace `REPLACE_WITH_ACTUAL_GPG_FINGERPRINT` in `src/i18n/en.json` and `src/i18n/bn.json`
- [ ] Update `site` URL in `astro.config.mjs` with your actual Cloudflare Pages domain
- [ ] Remove the example document in `src/content/documents/example-01.md`
- [ ] Add `public/docs/` placeholder (or first real document)
- [ ] Add `public/manifest.json.asc` (signed manifest from `pipeline/integrity.py`)
- [ ] Test: no third-party requests in browser DevTools Network tab
- [ ] Test: Pagefind search returns results after `npm run build`
- [ ] Test: Language toggle works on all pages
- [ ] Test: Hash verifier correctly identifies a matching and non-matching file
- [ ] Test: CSP headers present (check Cloudflare Pages response headers)

## Content Structure

Add new documents by:
1. Running the full pipeline (`sanitize.py` → `ocr.py` → `integrity.py`)
2. Copying the clean PDF to `public/docs/`
3. Creating a `.md` file in `src/content/documents/` with all required frontmatter
4. Committing and pushing — Cloudflare Pages builds and deploys automatically

See `docs/sop-intake.md` and `docs/sop-sanitization.md` for the full editorial workflow.

