// Faste opplysninger om selskapet.
// Verifisert mot Enhetsregisteret (org.nr. 954 976 262) 21. august 2026.
export const FIRMA = 'Alna Invest AS';
export const ORGNR = '954 976 262';
export const ADRESSE = 'Venåsvegen 26A';
export const POSTNR = '0672';
export const POSTSTED = 'Oslo';
export const TLF_VIS = '93 84 86 99';
export const TLF_URI = '+4793848699';
export const EPOST = 'eiendom@alnainvest.no';
export const STIFTET = 1989;
export const BREDDEGRAD = '59.9601'; // Venåsvegen 26A, Oslo — omtrentlig
export const LENGDEGRAD = '10.8318';

// --- Forhåndsvisning kontra drift -------------------------------------------
// alnainvest.ubicu.cloud er en forhåndsvisning for kundegodkjenning, ikke
// kundens side i drift. Innholdet er nesten identisk med den gamle
// alnainvest.no, og to like sider konkurrerer om de samme søkeordene. Denne
// ene bryteren slår av og på samtidig:
//
//   1. noindex, nofollow, noarchive i <head>
//   2. Disallow: / i robots.txt, og ingen sitemap-henvisning
//   3. Synlig stripe nederst på hver side
//   4. Kontaktskjemaet forklarer at det først sender når siden er i drift
//      (GitHub Pages kan ikke kjøre skjema.php)
//
// Den dagen kunden godkjenner: sett denne til false, bygg, og legg dist/ ut
// på alnainvest.no. Alt annet følger etter av seg selv.
export const FORHANDSVISNING = true;
export const DOMENE = FORHANDSVISNING ? 'https://alnainvest.ubicu.cloud' : 'https://www.alnainvest.no';

export const NAV = [
  ['/eiendomsutleie/', 'Eiendomsutleie'],
  ['/malerarbeid/', 'Malerarbeid'],
  ['/tomrerarbeid/', 'Tømrerarbeid'],
  ['/prosjekter/', 'Prosjekter'],
  ['/om-oss/', 'Om oss'],
];
