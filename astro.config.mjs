import { defineConfig } from 'astro/config';
import { DOMENE } from './src/data/firma.mjs';

export default defineConfig({
  site: DOMENE,
  build: {
    format: 'directory',
    // Stilarket lenkes som fil med innholdshash (se src/lib/filer.mjs).
    inlineStylesheets: 'never',
  },
  compressHTML: true,
  devToolbar: { enabled: false },
});
