import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const OFFENTLIG = resolve(process.cwd(), 'public');

// Kort hash av en fils innhold, brukt som versjon i URL-en. GitHub Pages sender
// `cache-control: max-age=600`, og uten versjon viser nettleseren en gammel kopi.
export function versjonert(rel) {
  const hash = createHash('sha256').update(readFileSync(resolve(OFFENTLIG, rel))).digest('hex');
  return `/${rel}?v=${hash.slice(0, 10)}`;
}

// Banene for ordmerket, hentet ut av den ferdige logofila.
export function ordmerke() {
  const svg = readFileSync(resolve(OFFENTLIG, 'merkevare', 'logo.svg'), 'utf-8');
  const g = svg.match(/(<g transform="translate\(83\.00[\s\S]*?)<\/svg>/);
  if (!g) throw new Error('Fant ikke ordmerket i public/merkevare/logo.svg');
  return g[1].trimEnd().replaceAll('fill="#0E1826"', 'fill="var(--logo-tekst)"');
}

// Bredde og høyde fra webp-hodet, så srcset, width og height blir riktige.
function webpMaal(fil) {
  const b = readFileSync(fil);
  if (b.length < 30 || b.toString('ascii', 0, 4) !== 'RIFF' || b.toString('ascii', 8, 12) !== 'WEBP') {
    throw new Error(`Ikke en webp-fil: ${fil}`);
  }
  const type = b.toString('ascii', 12, 16);
  if (type === 'VP8 ') return [b.readUInt16LE(26) & 0x3fff, b.readUInt16LE(28) & 0x3fff];
  if (type === 'VP8L') {
    const [b0, b1, b2, b3] = [b[21], b[22], b[23], b[24]];
    return [1 + (((b1 & 0x3f) << 8) | b0), 1 + (((b3 & 0x0f) << 10) | (b2 << 2) | ((b1 & 0xc0) >> 6))];
  }
  if (type === 'VP8X') return [1 + b.readUIntLE(24, 3), 1 + b.readUIntLE(27, 3)];
  throw new Error(`Ukjent webp-variant i ${fil}`);
}

// Variantene 480, 800 og 1200 som finnes. Samme bredde kan forekomme to ganger
// når kilden er mindre enn merkelappen; da beholdes den første.
// Gir [[bredde, url, høyde]] sortert på bredde.
export function varianter(navn) {
  const kilder = [];
  for (const merkelapp of [480, 800, 1200]) {
    const rel = `bilder/${navn}-${merkelapp}.webp`;
    const fil = resolve(OFFENTLIG, rel);
    if (existsSync(fil)) {
      const [b, h] = webpMaal(fil);
      kilder.push([b, `/${rel}`, h]);
    }
  }
  if (!kilder.length) throw new Error(`Mangler bildevarianter for ${navn}`);
  kilder.sort((x, y) => x[0] - y[0] || (x[1] < y[1] ? -1 : 1));
  return kilder.filter((k, i) => i === 0 || k[0] !== kilder[i - 1][0]);
}
