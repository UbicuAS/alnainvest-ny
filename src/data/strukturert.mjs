// Strukturerte data (JSON-LD). Innholdet er det samme som bygg.py lagde.
import {
  ADRESSE, BREDDEGRAD, DOMENE, EPOST, FIRMA, LENGDEGRAD, ORGNR, POSTNR, POSTSTED, STIFTET, TLF_URI,
} from './firma.mjs';
import { esc } from '../lib/tekst.mjs';

const ORG = ORGNR.replaceAll(' ', '');
const tjeneste = (name, sti) => ({ '@type': 'Offer', itemOffered: { '@type': 'Service', name, url: `${DOMENE}${sti}` } });

export const ORGANISASJON = {
  '@context': 'https://schema.org',
  '@type': ['Organization', 'HomeAndConstructionBusiness', 'RealEstateAgent'],
  '@id': `${DOMENE}/#organisasjon`,
  name: FIRMA,
  alternateName: 'Alna Invest',
  legalName: FIRMA,
  url: `${DOMENE}/`,
  logo: { '@type': 'ImageObject', url: `${DOMENE}/merkevare/logo.svg`, width: 381, height: 64 },
  image: `${DOMENE}/merkevare/delebilde.jpg`,
  description: 'Alna Invest AS er et eiendomsselskap i Oslo som eier og leier ut egne eiendommer, og som utfører maler- og tømrerarbeid med egne håndverkere.',
  foundingDate: String(STIFTET),
  vatID: `NO${ORG}MVA`,
  taxID: ORG,
  identifier: { '@type': 'PropertyValue', name: 'Organisasjonsnummer', value: ORGNR },
  telephone: TLF_URI,
  email: EPOST,
  address: { '@type': 'PostalAddress', streetAddress: ADRESSE, postalCode: POSTNR, addressLocality: POSTSTED, addressRegion: 'Oslo', addressCountry: 'NO' },
  geo: { '@type': 'GeoCoordinates', latitude: Number(BREDDEGRAD), longitude: Number(LENGDEGRAD) },
  areaServed: [{ '@type': 'City', name: 'Oslo' }, { '@type': 'AdministrativeArea', name: 'Viken' }],
  knowsLanguage: ['nb-NO'],
  currenciesAccepted: 'NOK',
  priceRange: '$$',
  openingHoursSpecification: [{ '@type': 'OpeningHoursSpecification', dayOfWeek: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], opens: '07:00', closes: '16:00' }],
  makesOffer: [
    tjeneste('Eiendomsutleie', '/eiendomsutleie/'),
    tjeneste('Malerarbeid', '/malerarbeid/'),
    tjeneste('Tømrerarbeid', '/tomrerarbeid/'),
  ],
};

export const NETTSTED = {
  '@context': 'https://schema.org',
  '@type': 'WebSite',
  '@id': `${DOMENE}/#nettsted`,
  url: `${DOMENE}/`,
  name: FIRMA,
  inLanguage: 'nb-NO',
  publisher: { '@id': `${DOMENE}/#organisasjon` },
};

// smuler: [[url, navn]]
export const brodsmulerLd = (smuler) => ({
  '@context': 'https://schema.org',
  '@type': 'BreadcrumbList',
  itemListElement: smuler.map(([url, name], i) => ({ '@type': 'ListItem', position: i + 1, name, item: `${DOMENE}${url}` })),
});

// Svaret uten HTML-tagger, og med " byttet mot ' (slik bygg.py gjorde).
export const faqLd = (par) => ({
  '@context': 'https://schema.org',
  '@type': 'FAQPage',
  mainEntity: par.map(([sp, sv]) => ({
    '@type': 'Question',
    name: sp,
    acceptedAnswer: { '@type': 'Answer', text: sv.replace(/<[^>]+>/g, '').replaceAll('"', "'").trim() },
  })),
});

export function tjenesteLd(t) {
  const url = `/${t.mappe}/`;
  return {
    '@context': 'https://schema.org',
    '@type': 'Service',
    '@id': `${DOMENE}${url}#tjeneste`,
    name: t.tjenestenavn,
    serviceType: t.tjenestetype,
    description: esc(t.beskrivelse),
    url: `${DOMENE}${url}`,
    provider: { '@id': `${DOMENE}/#organisasjon` },
    areaServed: [{ '@type': 'City', name: 'Oslo' }],
    availableChannel: { '@type': 'ServiceChannel', serviceUrl: `${DOMENE}/kontakt/`, servicePhone: { '@type': 'ContactPoint', telephone: TLF_URI } },
    hasOfferCatalog: {
      '@type': 'OfferCatalog',
      name: t.tjenestenavn,
      itemListElement: t.punkter.map((p) => ({ '@type': 'Offer', itemOffered: { '@type': 'Service', name: esc(p.replace(/<[^>]*>/g, '')) } })),
    },
  };
}
