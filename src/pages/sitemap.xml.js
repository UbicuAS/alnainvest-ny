import { DOMENE } from '../data/firma.mjs';

// Fast dato, som i bygg.py. Endre den når innholdet faktisk er endret.
const DATO = '2026-08-21';
const SIDER = [
  ['/', '1.0', 'monthly'],
  ['/eiendomsutleie/', '0.9', 'monthly'],
  ['/malerarbeid/', '0.9', 'monthly'],
  ['/tomrerarbeid/', '0.9', 'monthly'],
  ['/prosjekter/', '0.8', 'monthly'],
  ['/om-oss/', '0.6', 'yearly'],
  ['/kontakt/', '0.8', 'yearly'],
  ['/personvern/', '0.2', 'yearly'],
];

export function GET() {
  const ledd = SIDER.map(([u, p, f]) =>
    `<url><loc>${DOMENE}${u}</loc><lastmod>${DATO}</lastmod><changefreq>${f}</changefreq><priority>${p}</priority></url>\n`).join('');
  return new Response(
    '<?xml version="1.0" encoding="UTF-8"?>\n' +
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    `${ledd}</urlset>\n`,
  );
}
