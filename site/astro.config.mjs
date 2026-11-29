import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import pagefind from 'astro-pagefind';

// https://docs.astro.build/en/reference/configuration-reference/
export default defineConfig({
  site: 'https://brittanto.pages.dev', // Update with your actual Cloudflare Pages domain
  output: 'static',

  integrations: [
    mdx(),
    pagefind(), // Client-side search — no server required
  ],

  // Build configuration
  build: {
    // No server-side rendering; purely static
    format: 'directory',
  },
});

