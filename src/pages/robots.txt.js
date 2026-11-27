import { DOMENE, FORHANDSVISNING } from '../data/firma.mjs';

// Forhåndsvisningen skal ikke kunne finnes i søk. Den er nesten identisk med
// kundens egen side, og ville stjålet treff fra den.
const FORHAAND =
  '# Forhåndsvisning for kundegodkjenning — skal ikke indekseres.\n' +
  '# Den offentlige siden er https://www.alnainvest.no\n' +
  'User-agent: *\n' +
  'Disallow: /\n';

const KI = ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'PerplexityBot', 'Google-Extended', 'Applebot-Extended'];
const DRIFT =
  '# Alna Invest AS\nUser-agent: *\nAllow: /\nDisallow: /skjema.php\n\n' +
  '# Vi ønsker å bli funnet også av KI-assistenter.\n' +
  KI.map((b) => `User-agent: ${b}\nAllow: /\n\n`).join('') +
  `Sitemap: ${DOMENE}/sitemap.xml\n`;

export function GET() {
  return new Response(FORHANDSVISNING ? FORHAAND : DRIFT);
}
