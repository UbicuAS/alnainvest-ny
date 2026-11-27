import { FIRMA } from '../data/firma.mjs';

export function GET() {
  return new Response(
    '{\n' +
    `  "name": "${FIRMA}",\n` +
    '  "short_name": "Alna Invest",\n' +
    '  "lang": "nb-NO",\n' +
    '  "start_url": "/",\n' +
    '  "display": "browser",\n' +
    '  "background_color": "#fbfaf8",\n' +
    '  "theme_color": "#0d1420",\n' +
    '  "icons": [\n' +
    '    { "src": "/merkevare/favicon.svg", "sizes": "any", "type": "image/svg+xml" },\n' +
    '    { "src": "/merkevare/favicon-192.png", "sizes": "192x192", "type": "image/png" },\n' +
    '    { "src": "/merkevare/favicon-512.png", "sizes": "512x512", "type": "image/png" }\n' +
    '  ]\n' +
    '}\n',
  );
}
