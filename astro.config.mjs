// @ts-check
import { cpSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'astro/config';

const repo = new URL('./', import.meta.url);

// language/ and models/ are still written by Python (scripts/build_language_pages.py) and stay at the repo root until
// Phase 4 of docs/astro-migration.md. They are copied into the build as they are; language/_src/ holds the builder's
// sources and is not served. language/data/ is served: the pages fetch it at run time.
const generatedPages = {
  name: 'generated-pages',
  hooks: {
    /** @param {{ dir: URL }} options */
    'astro:build:done': ({ dir }) => {
      const sources = fileURLToPath(new URL('language/_src', repo));
      // /language/<slug>/ and its ai-agent and speech-to-text pages are built by Astro (src/pages/language/[slug]/); an
      // older Python copy merged in from master must not overwrite them.
      const languageHub = /\/language\/[^/]+\/(ai-agent\/|speech-to-text\/)?index\.html$/;
      const skip = (src) => src === sources || languageHub.test(src);
      for (const folder of ['language', 'models']) {
        cpSync(new URL(folder, repo), new URL(folder, dir), { recursive: true, filter: (src) => !skip(src) });
      }
    },
  },
};

export default defineConfig({
  output: 'static',
  trailingSlash: 'always',
  // Each page carries its own CSS, as the hand-written pages always have: no /_astro/*.css to fetch through the proxy.
  build: { format: 'directory', inlineStylesheets: 'always' },
  // Ported pages keep their markup as written; collapsing whitespace can move inline elements.
  compressHTML: false,
  integrations: [generatedPages],
});
