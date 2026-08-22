#!/usr/bin/env python3
"""
Bygger nettsiden til Alna Invest AS.

All tekst, alle metabeskrivelser og all strukturerte data ligger i denne fila.
Skriptet skriver ferdige, statiske HTML-filer ut i prosjektmappa — det trengs
ingen server eller rammeverk for å vise dem.

    python3 bygg.py

Se README.md for hvorfor det er et byggesteg her i det hele tatt.
"""

import hashlib
import html
import os
import re
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # bildemål slås opp for srcset; uten Pillow faller vi tilbake
    Image = None

ROT = Path(__file__).resolve().parent

# --- Faste opplysninger om selskapet ---------------------------------------
# Verifisert mot Enhetsregisteret (org.nr. 954 976 262) 21. august 2026.
FIRMA = "Alna Invest AS"
ORGNR = "954 976 262"
ADRESSE = "Venåsvegen 26A"
POSTNR = "0672"
POSTSTED = "Oslo"
TLF_VIS = "93 84 86 99"
TLF_URI = "+4793848699"
EPOST = "eiendom@alnainvest.no"
STIFTET = 1989

# --- Forhåndsvisning kontra drift -------------------------------------------
# alnainvest.ubicu.cloud er en forhåndsvisning for kundegodkjenning, ikke
# kundens side i drift. Innholdet er nesten identisk med den gamle
# alnainvest.no, og to like sider konkurrerer om de samme søkeordene — til
# skade for kundens egen synlighet. Derfor slår denne ene bryteren av og på
# fire ting samtidig:
#
#   1. noindex, nofollow, noarchive i <head>
#   2. Disallow: / i robots.txt, og ingen sitemap-henvisning
#   3. Synlig stripe nederst på hver side
#   4. Kontaktskjemaet forklarer at det først sender når siden er i drift
#      (GitHub Pages kan ikke kjøre skjema.php)
#
# Den dagen kunden godkjenner: sett denne til False, kjør bygg.py, og legg
# filene ut på alnainvest.no. Alt annet følger etter av seg selv.
FORHANDSVISNING = True

DOMENE = (
    "https://alnainvest.ubicu.cloud" if FORHANDSVISNING else "https://www.alnainvest.no"
)

ROBOTS_META = (
    '<meta name="robots" content="noindex, nofollow, noarchive">'
    if FORHANDSVISNING
    else '<meta name="robots" content="index, follow, max-image-preview:large, '
    'max-snippet:-1, max-video-preview:-1">'
)

STRIPE = (
    '''<div class="forhandsvisning" role="note">
<strong>Forhåndsvisning</strong>
<span>Forslag til ny nettside for Alna Invest AS. Ikke den offentlige siden — den ligger fortsatt på <a href="https://www.alnainvest.no" rel="noopener">alnainvest.no</a>.</span>
<span class="forhandsvisning__av">Ubicu AS</span>
</div>'''
    if FORHANDSVISNING
    else ""
)
BREDDEGRAD = "59.9601"     # Venåsvegen 26A, Oslo — omtrentlig
LENGDEGRAD = "10.8318"

# --- Navigasjon -------------------------------------------------------------
NAV = [
    ("/eiendomsutleie/", "Eiendomsutleie"),
    ("/malerarbeid/", "Malerarbeid"),
    ("/tomrerarbeid/", "Tømrerarbeid"),
    ("/prosjekter/", "Prosjekter"),
    ("/om-oss/", "Om oss"),
]

# --- Logo -------------------------------------------------------------------
A_UT = "M32 5 L60 61 L47.5 61 L32 30.5 L16.5 61 L4 61 Z"
A_HOYRE = "M32 5 L60 61 L47.5 61 L32 30.5 Z"
ORD_D = None  # fylles fra merkevare/logo.svg ved bygging


def innholdsmerke(rel):
    """Kort hash av en fils innhold, til bruk som versjon i URL-en.

    Uten dette lenkes `/css/stil.css` uendret ved hver utgivelse, og GitHub
    Pages sender `cache-control: max-age=600`. Nettleseren viser da en gammel
    kopi etter en endring — det rammet en gjennomgang med Marius 22. aug, der
    en utlagt endring så ut som om den ikke hadde skjedd.

    Hashen endrer seg kun når fila endrer seg, så bufferet gjenbrukes så lenge
    innholdet er likt.
    """
    data = (ROT / rel).read_bytes()
    return hashlib.sha256(data).hexdigest()[:10]


def les_ordmerke():
    """Henter banene for ordmerket ut av den ferdige logofila."""
    svg = (ROT / "merkevare" / "logo.svg").read_text()
    g = re.search(r'(<g transform="translate\(83\.00.*?)</svg>', svg, re.S)
    if not g:
        raise SystemExit("Fant ikke ordmerket i merkevare/logo.svg — kjør lag_logo.py")
    stykke = g.group(1).rstrip()
    stykke = stykke.replace('fill="#0E1826"', 'fill="var(--logo-tekst)"')
    return stykke


def logo(klasse="logo", href="/", etikett="Alna Invest AS — til forsiden"):
    return f'''<a class="{klasse}" href="{href}" aria-label="{etikett}">
<svg viewBox="0 0 381.41 64" width="381" height="64" role="img" aria-label="{FIRMA}" focusable="false">
<path d="{A_UT}" fill="var(--logo-merke)"/>
<path d="{A_HOYRE}" fill="var(--logo-plan)" opacity="var(--logo-plan-op)"/>
<rect x="19.4" y="45.2" width="25.2" height="6.6" fill="var(--logo-merke)"/>
<rect x="32" y="45.2" width="12.6" height="6.6" fill="var(--logo-plan)" opacity="var(--logo-plan-op)"/>
{ORD_D}
</svg></a>'''


# --- Ikoner -----------------------------------------------------------------
PIL_IKON = (
    '<svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true" '
    'focusable="false"><path d="M2 8h11m-4.5-4.5L13 8l-4.5 4.5" stroke="currentColor" '
    'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
TLF_IKON = (
    '<svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true" '
    'focusable="false"><path d="M14.5 11.4v2a1.3 1.3 0 0 1-1.5 1.3 13 13 0 0 1-5.6-2 12.8 12.8 0 0 1-4-4 13 13 0 0 1-2-5.7A1.3 1.3 0 0 1 2.7 1.5h2a1.3 1.3 0 0 1 1.3 1.2c.1.6.2 1.3.5 1.9a1.3 1.3 0 0 1-.3 1.4l-.9.8a10.7 10.7 0 0 0 4 4l.8-.9a1.3 1.3 0 0 1 1.4-.3c.6.3 1.2.4 1.9.5a1.3 1.3 0 0 1 1.1 1.3Z" '
    'stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)


# --- Bilder -----------------------------------------------------------------
_maal = {}


def dims(sti):
    if sti not in _maal:
        if Image is None:
            _maal[sti] = (1200, 800)
        else:
            with Image.open(ROT / sti) as im:
                _maal[sti] = im.size
    return _maal[sti]


def bilde(navn, alt, sizes, klasse="", lazy=True, prioritet=False):
    """Bygger et <img> med srcset over de webp-variantene som finnes."""
    kilder = []
    for merkelapp in (480, 800, 1200):
        rel = f"bilder/{navn}-{merkelapp}.webp"
        if (ROT / rel).exists():
            b, _h = dims(rel)
            kilder.append((b, f"/{rel}"))
    if not kilder:
        raise SystemExit(f"Mangler bildevarianter for {navn}")

    # samme bredde kan forekomme to ganger når kilden er mindre enn merkelappen
    sett, rene = set(), []
    for b, u in sorted(kilder):
        if b not in sett:
            sett.add(b)
            rene.append((b, u))

    srcset = ", ".join(f"{u} {b}w" for b, u in rene)
    stor_b, stor_u = rene[-1]
    _b, stor_h = dims(stor_u.lstrip("/"))

    attr = [
        f'src="{stor_u}"',
        f'srcset="{srcset}"',
        f'sizes="{sizes}"',
        f'width="{stor_b}"',
        f'height="{stor_h}"',
        f'alt="{html.escape(alt, quote=True)}"',
    ]
    if klasse:
        attr.insert(0, f'class="{klasse}"')
    if prioritet:
        attr.append('fetchpriority="high"')
        attr.append('decoding="async"')
    elif lazy:
        attr.append('loading="lazy"')
        attr.append('decoding="async"')
    return "<img " + " ".join(attr) + ">"


# --- Prosjekter -------------------------------------------------------------
PROSJEKTER = [
    {
        "id": "tuengen-alle-18",
        "navn": "Tuengen Allé 18",
        "sted": "Vinderen, Oslo",
        "merke": "Rehabilitering",
        "bilder": ["tuengen-alle1", "tuengen-alle2"],
        "alt": [
            "Hvitmalt bygård i to etasjer med sveitserdetaljer og nye takarker i Tuengen Allé 18 i Oslo",
            "Tuengen Allé 18 sett fra gårdssiden, med hvitt stakittgjerde og opparbeidet hage",
        ],
        "tekst": (
            "En eldre trevilla på Vinderen der detaljene er tatt vare på framfor å bli "
            "forenklet bort. Panel, listverk og vinduer er satt i stand og malt om, og "
            "takarkene er kledd i mørk plate som holder mot vær fra vest."
        ),
    },
    {
        "id": "liljeveien-17",
        "navn": "Liljeveien 17",
        "sted": "Oslo",
        "merke": "Fasade og maling",
        "bilder": ["liljeveien-17a", "liljeveien-17b"],
        "alt": [
            "Hvitmalt tomannsbolig i tre etasjer i Liljeveien 17 i Oslo, med to inngangsdører i rødbrun farge",
            "Liljeveien 17 sett fra hagesiden, med innglasset balkong og pergola over terrassen",
        ],
        "tekst": (
            "Tomannsbolig med to innganger og balkong mot hagen. Fasaden er skrapt, "
            "grunnet og malt, og de rødbrune dørene er beholdt som byggets eneste "
            "fargeinnslag mot alt det hvite."
        ),
    },
    {
        "id": "venasvegen-26a",
        "navn": "Venåsvegen 26A",
        "sted": "Oslo",
        "merke": "Utleiebygg",
        "bilder": ["venasveien26a-1", "venasveien26a-2"],
        "alt": [
            "Grått og hvitt leilighetsbygg i tre etasjer med gjennomgående svalganger i Venåsvegen 26A i Oslo",
            "Venåsvegen 26A sett fra baksiden, med utvendig trapp opp til inngangene i andre etasje",
        ],
        "tekst": (
            "Byggets egen adresse er også selskapets. Her ligger flere av utleieboligene "
            "våre, med svalganger mot sør og egne innganger til hver enhet — enkelt å "
            "holde ved like, og enkelt å bo i."
        ),
    },
    {
        "id": "liljeveien-19",
        "navn": "Liljeveien 19",
        "sted": "Oslo",
        "merke": "Puss og maling",
        "bilder": ["liljeveien-19", "liljeveien-19-del2"],
        "alt": [
            "Hvit pusset enebolig i to etasjer med mørkt tegltak og smijernsrekkverk i Liljeveien 19 i Oslo",
            "Liljeveien 19 sett fra terrassesiden, med overbygget uteplass i andre etasje",
        ],
        "tekst": (
            "Pusset bolig der overflaten er hovedsaken. Sprekker er reparert før maling, "
            "slik at det hvite blir liggende jevnt — også der veggen møter grunnmuren."
        ),
    },
    {
        "id": "liljeveien-1-bc",
        "navn": "Liljeveien 1 B–C",
        "sted": "Oslo",
        "merke": "Rekkehus",
        "bilder": ["liljeveien-1bc1", "liljeveien-1bc2", "liljeveien-1bc3", "liljeveien-1bc4"],
        "alt": [
            "Rekkehus i to etasjer med grå liggende kledning og teglforblendede felt i Liljeveien 1 B–C i Oslo",
            "Liljeveien 1 B–C sett langs rekka, med gjennomgående vindusbånd i begge etasjer",
            "Fasadedetalj fra Liljeveien 1 B–C med stående kledning og inngangsparti",
            "Liljeveien 1 B–C med hageside og terrasse foran stuevinduene",
        ],
        "tekst": (
            "Rekkehus fra en tid da vindusbånd og kledning ble tegnet som ett. Arbeidet "
            "her handler om å holde uttrykket samlet over flere enheter — samme farge, "
            "samme detalj, hele rekka gjennom."
        ),
    },
]


# --- Maler ------------------------------------------------------------------
def json_ld(*blokker):
    ut = []
    for b in blokker:
        ut.append(
            '<script type="application/ld+json">'
            + b.strip().replace("\n", "").replace("  ", "")
            + "</script>"
        )
    return "\n".join(ut)


ORGANISASJON = f"""{{
"@context":"https://schema.org",
"@type":["Organization","HomeAndConstructionBusiness","RealEstateAgent"],
"@id":"{DOMENE}/#organisasjon",
"name":"{FIRMA}",
"alternateName":"Alna Invest",
"legalName":"{FIRMA}",
"url":"{DOMENE}/",
"logo":{{"@type":"ImageObject","url":"{DOMENE}/merkevare/logo.svg","width":381,"height":64}},
"image":"{DOMENE}/merkevare/delebilde.jpg",
"description":"Alna Invest AS er et eiendomsselskap i Oslo som eier og leier ut egne eiendommer, og som utfører maler- og tømrerarbeid med egne håndverkere.",
"foundingDate":"{STIFTET}",
"vatID":"NO{ORGNR.replace(' ', '')}MVA",
"taxID":"{ORGNR.replace(' ', '')}",
"identifier":{{"@type":"PropertyValue","name":"Organisasjonsnummer","value":"{ORGNR}"}},
"telephone":"{TLF_URI}",
"email":"{EPOST}",
"address":{{"@type":"PostalAddress","streetAddress":"{ADRESSE}","postalCode":"{POSTNR}","addressLocality":"{POSTSTED}","addressRegion":"Oslo","addressCountry":"NO"}},
"geo":{{"@type":"GeoCoordinates","latitude":{BREDDEGRAD},"longitude":{LENGDEGRAD}}},
"areaServed":[{{"@type":"City","name":"Oslo"}},{{"@type":"AdministrativeArea","name":"Viken"}}],
"knowsLanguage":["nb-NO"],
"currenciesAccepted":"NOK",
"priceRange":"$$",
"openingHoursSpecification":[{{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"07:00","closes":"16:00"}}],
"makesOffer":[
{{"@type":"Offer","itemOffered":{{"@type":"Service","name":"Eiendomsutleie","url":"{DOMENE}/eiendomsutleie/"}}}},
{{"@type":"Offer","itemOffered":{{"@type":"Service","name":"Malerarbeid","url":"{DOMENE}/malerarbeid/"}}}},
{{"@type":"Offer","itemOffered":{{"@type":"Service","name":"Tømrerarbeid","url":"{DOMENE}/tomrerarbeid/"}}}}
]
}}"""

NETTSTED = f"""{{
"@context":"https://schema.org",
"@type":"WebSite",
"@id":"{DOMENE}/#nettsted",
"url":"{DOMENE}/",
"name":"{FIRMA}",
"inLanguage":"nb-NO",
"publisher":{{"@id":"{DOMENE}/#organisasjon"}}
}}"""


def brodsmuler_ld(smuler):
    ledd = []
    for i, (url, navn) in enumerate(smuler, start=1):
        ledd.append(
            f'{{"@type":"ListItem","position":{i},"name":"{navn}","item":"{DOMENE}{url}"}}'
        )
    return (
        '{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":['
        + ",".join(ledd)
        + "]}"
    )


def faq_ld(par):
    ledd = []
    for sp, sv in par:
        ren = re.sub(r"<[^>]+>", "", sv).replace('"', "'").strip()
        ledd.append(
            f'{{"@type":"Question","name":"{sp}","acceptedAnswer":'
            f'{{"@type":"Answer","text":"{ren}"}}}}'
        )
    return (
        '{"@context":"https://schema.org","@type":"FAQPage","mainEntity":['
        + ",".join(ledd)
        + "]}"
    )


def sporsmaal_blokk(par):
    rader = []
    for sp, sv in par:
        rader.append(
            f"<details><summary>{sp}</summary>"
            f'<div class="sporsmaal__svar">{sv}</div></details>'
        )
    return '<div class="sporsmaal">' + "".join(rader) + "</div>"


def linjer(tekst):
    """Deler en overskrift i linjer som sklir opp én etter én.

    Linjeskift skrives med `|`. Delingen gjøres her, ikke i JavaScript, slik
    at teksten står ferdig brutt selv om skriptet aldri kjører — og slik at
    skjermlesere leser én sammenhengende overskrift.
    """
    biter = [b.strip() for b in tekst.split("|")]
    # Mellomrommet mellom linjene er ikke pynt: uten det leser skjermlesere
    # og utklippstavla «hatt» + «hendene» som «hatthendene».
    return " ".join(
        f'<span class="linje"><span style="--i:{i}">{b}</span></span>'
        for i, b in enumerate(biter)
    )


def indeks_rad(url, nr, navn, type_, sted, bildenavn, alt, mini=True):
    """Én rad i den redaksjonelle indeksen — nummer, navn, type, sted."""
    miniatyr = ""
    if mini:
        miniatyr = (
            f'<span class="indeks__miniatyr">'
            f'{bilde(bildenavn, alt, "92vw")}</span>'
        )
    return f'''<a class="indeks__rad" href="{url}">
<span class="indeks__nr">{nr}</span>
<span class="indeks__navn">{navn}</span>
<span class="indeks__type">{type_}</span>
<span class="indeks__sted">{sted}</span>
<span class="indeks__pil">{PIL_IKON}</span>
{miniatyr}
</a>'''


def brodsmuler(smuler):
    ledd = []
    for i, (url, navn) in enumerate(smuler):
        sist = i == len(smuler) - 1
        if sist:
            ledd.append(f'<li><span aria-current="page">{navn}</span></li>')
        else:
            ledd.append(f'<li><a href="{url}">{navn}</a></li>')
    return (
        '<nav class="smuler" aria-label="Du er her"><ol>' + "".join(ledd) + "</ol></nav>"
    )


def topp(aktiv, paa_bilde):
    lenker = []
    for url, navn in NAV:
        naa = ' aria-current="page"' if url == aktiv else ""
        lenker.append(f'<a href="{url}"{naa}>{navn}</a>')
    mobil = "".join(f'<a href="{u}">{n}</a>' for u, n in NAV)
    klasse = "topp topp--paa-bilde" if paa_bilde else "topp"
    return f'''<header class="{klasse}">
<div class="ramme topp__inner">
{logo()}
<nav class="meny" aria-label="Hovedmeny">{''.join(lenker)}</nav>
<div class="topp__hoyre">
<a class="telefonlenke" href="tel:{TLF_URI}" aria-label="Ring oss på {TLF_VIS}">{TLF_IKON}<span>{TLF_VIS}</span></a>
<a class="knapp knapp--tom" href="/kontakt/">Gratis befaring</a>
<button class="luke" type="button" aria-expanded="false" aria-controls="mobilmeny" aria-label="Åpne menyen"><span></span></button>
</div>
</div>
</header>
<div class="mobilmeny" id="mobilmeny">
<a href="/">Forside</a>{mobil}<a href="/kontakt/">Kontakt</a>
<a class="knapp" href="tel:{TLF_URI}">{TLF_IKON}Ring {TLF_VIS}</a>
<p class="mobilmeny__kontakt">{ADRESSE}, {POSTNR} {POSTSTED}<br><a href="mailto:{EPOST}">{EPOST}</a></p>
</div>'''


def oppfordring(
    tittel="Kom og se på jobben — det koster ingenting.",
    tekst="Vi tar befaringen der jobben skal gjøres, og gir deg et skriftlig tilbud du kan regne på i fred.",
):
    return f'''<section class="oppfordring seksjon">
<div class="ramme">
<div class="delt delt--midt">
<div class="sig"><h2>{tittel}</h2></div>
<div class="sig sig-1">
<p>{tekst}</p>
<div class="knapperad">
<a class="knapp" href="/kontakt/">Be om befaring {PIL_IKON}</a>
<a class="knapp knapp--tom" href="tel:{TLF_URI}">{TLF_IKON}{TLF_VIS}</a>
</div>
</div>
</div>
</div>
</section>'''


def bunn():
    tjenester = "".join(
        f'<li><a href="{u}">{n}</a></li>' for u, n in NAV[:4]
    )
    return f'''<footer class="bunn">
<div class="ramme">
<div class="bunn__topp">
<div>
{logo("logo", "/", "Alna Invest AS")}
<p class="bunn__om">Eiendomsselskap i Oslo siden {STIFTET}. Vi eier og leier ut egne eiendommer, og tar maler- og tømreroppdrag med egne håndverkere.</p>
</div>
<div>
<h2>Dette gjør vi</h2>
<ul>{tjenester}<li><a href="/om-oss/">Om oss</a></li></ul>
</div>
<div>
<h2>Kontakt</h2>
<ul>
<li><a href="tel:{TLF_URI}">{TLF_VIS}</a></li>
<li><a href="mailto:{EPOST}">{EPOST}</a></li>
<li>{ADRESSE}<br>{POSTNR} {POSTSTED}</li>
<li>Org.nr. {ORGNR}</li>
</ul>
</div>
</div>
<div class="bunn__strek">
<p>© <span id="aarstall">2026</span> {FIRMA}</p>
<ul><li><a href="/personvern/">Personvern</a></li><li><a href="/kontakt/">Kontakt</a></li></ul>
</div>
</div>
</footer>
{STRIPE}
<script src="/js/side.js?v={innholdsmerke('js/side.js')}" defer></script>'''


def side(
    filsti,
    tittel,
    beskrivelse,
    kanonisk,
    innhold,
    aktiv="",
    paa_bilde=False,
    ld=(),
    delebilde="/merkevare/delebilde.jpg",
    ekstra_hode="",
):
    strukturert = json_ld(ORGANISASJON, NETTSTED, *ld)
    dok = f'''<!DOCTYPE html>
<html lang="nb-NO">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{tittel}</title>
<meta name="description" content="{html.escape(beskrivelse, quote=True)}">
<link rel="canonical" href="{DOMENE}{kanonisk}">
{ROBOTS_META}
<meta name="author" content="{FIRMA}">
<meta name="theme-color" content="#0d1420">
<meta name="format-detection" content="telephone=no">

<meta property="og:type" content="website">
<meta property="og:site_name" content="{FIRMA}">
<meta property="og:locale" content="nb_NO">
<meta property="og:title" content="{html.escape(tittel, quote=True)}">
<meta property="og:description" content="{html.escape(beskrivelse, quote=True)}">
<meta property="og:url" content="{DOMENE}{kanonisk}">
<meta property="og:image" content="{DOMENE}{delebilde}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{FIRMA} — eiendomsutleie, malerarbeid og tømrerarbeid i Oslo">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(tittel, quote=True)}">
<meta name="twitter:description" content="{html.escape(beskrivelse, quote=True)}">
<meta name="twitter:image" content="{DOMENE}{delebilde}">

<link rel="icon" href="/merkevare/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/merkevare/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/merkevare/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">

<link rel="preload" href="/fonter/schibsted-grotesk-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonter/fraunces-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/stil.css?v={innholdsmerke('css/stil.css')}">
{ekstra_hode}
{strukturert}
</head>
<body>
<a class="hopplenke" href="#innhold">Hopp til innholdet</a>
{topp(aktiv, paa_bilde)}
<main id="innhold">
{innhold}
</main>
{bunn()}
</body>
</html>
'''
    ut = ROT / filsti
    ut.parent.mkdir(parents=True, exist_ok=True)
    ut.write_text(dok, encoding="utf-8")
    return dok


# --- Gjenbrukbare biter -----------------------------------------------------
def prosjektkort(p, i, full=False):
    b = p["bilder"][0]
    sizes = (
        "(min-width: 1040px) 1160px, 100vw"
        if i == 0
        else "(min-width: 1040px) 380px, (min-width: 700px) 46vw, 92vw"
    )
    return f'''<a class="prosjekt sig sig-{min(i, 4)}" href="/prosjekter/#{p['id']}">
<div class="prosjekt__bilde">
<span class="prosjekt__merke">{p['merke']}</span>
{bilde(b, p['alt'][0], sizes)}
</div>
<div class="prosjekt__tekst">
<h3>{p['navn']}</h3>
<span class="prosjekt__sted">{p['sted']}</span>
</div>
</a>'''


def tjenestekort(url, tittel, tekst, bildenavn, alt, i):
    return f'''<article class="kort sig sig-{i}">
<div class="kort__bilde">{bilde(bildenavn, alt, "(min-width: 720px) 33vw, 92vw")}</div>
<div class="kort__tekst">
<h3><a class="kort__lenke" href="{url}">{tittel}</a></h3>
<p>{tekst}</p>
<span class="pil">Les mer {PIL_IKON}</span>
</div>
</article>'''


# ===========================================================================
#  FORSIDE
# ===========================================================================
def bygg_forside():
    # --- Tjenestene som redaksjonell indeks --------------------------------
    tjenester = [
        (
            "/eiendomsutleie/",
            "01",
            "Eiendomsutleie",
            "Boliger vi eier selv",
            "Oslo",
            "venasveien26a-1",
            "Leilighetsbygg i Venåsvegen 26A i Oslo, en av utleieeiendommene til Alna Invest",
        ),
        (
            "/malerarbeid/",
            "02",
            "Malerarbeid",
            "Ute og inne, alle flater",
            "Oslo og omegn",
            "liljeveien-17b",
            "Nymalt hvit trefasade med balkong og pergola i Liljeveien 17 i Oslo",
        ),
        (
            "/tomrerarbeid/",
            "03",
            "Tømrerarbeid",
            "Nybygg og renovering",
            "Oslo og omegn",
            "tuengen-alle2",
            "Trevilla i Tuengen Allé 18 i Oslo med nye takarker og istandsatt panel",
        ),
    ]
    tjenesteindeks = "".join(indeks_rad(*t) for t in tjenester)

    # --- Prosjektene, både som indeks og som vannrett galleri --------------
    prosjektindeks = "".join(
        indeks_rad(
            f"/prosjekter/#{p['id']}",
            f"{i + 1:02d}",
            p["navn"],
            p["merke"],
            p["sted"],
            p["bilder"][0],
            p["alt"][0],
            mini=False,
        )
        for i, p in enumerate(PROSJEKTER)
    )

    galleri = "".join(
        f'''<a class="prosjekt" href="/prosjekter/#{p['id']}">
<div class="prosjekt__bilde">
<span class="prosjekt__merke">{p['merke']}</span>
{bilde(p['bilder'][0], p['alt'][0], "(min-width: 720px) 560px, 78vw")}
</div>
<div class="prosjekt__tekst"><h3>{p['navn']}</h3><span class="prosjekt__sted">{p['sted']}</span></div>
</a>'''
        for p in PROSJEKTER
    )

    # --- Slik jobber vi ----------------------------------------------------
    trinn = [
        ("01", "Befaring", "Vi kommer ut, ser på jobben og hører hva du ønsker "
                           "deg. Befaringen er gratis og forplikter deg ikke til noe."),
        ("02", "Tilbud", "Du får et skriftlig tilbud med tydelig omfang, så du "
                         "vet hva som er med i prisen og hva som ikke er det."),
        ("03", "Utførelse", "Våre egne malere og tømrere gjør jobben. Du har én "
                            "kontaktperson fra første dag til siste."),
        ("04", "Overlevering", "Vi går over arbeidet sammen med deg, retter opp "
                               "det som skal rettes, og rydder etter oss før vi drar."),
    ]
    trinnhtml = "".join(
        f'<div class="trinn sig sig-{min(i, 4)}"><span class="trinn__nr">{nr}</span>'
        f"<h3>{t}</h3><p>{b}</p></div>"
        for i, (nr, t, b) in enumerate(trinn)
    )

    faq = [
        ("Hvilke områder jobber dere i?",
         "Vi holder til i Oslo og tar oppdrag i Oslo og områdene rundt. Er du i tvil "
         "om vi kommer til deg, ring "
         f"<a href=\"tel:{TLF_URI}\">{TLF_VIS}</a> — så sier vi det med én gang."),
        ("Koster befaringen noe?",
         "Nei. Befaring og veiledning er gratis og uforpliktende. Vi kommer ut, ser på "
         "jobben og gir deg råd om hvordan den bør løses — også når rådet er å vente."),
        ("Tar dere små oppdrag, eller bare hele bygg?",
         "Begge deler. Vi maler ett rom like gjerne som en hel fasade, og tar både "
         "reparasjoner og full rehabilitering."),
        ("Kan dere ta både maler- og tømrerarbeid på samme jobb?",
         "Ja. Det er ofte hele poenget: tømrerne gjør det som må gjøres med "
         "konstruksjonen, og malerne følger etter. Du slipper å koordinere to firmaer "
         "som venter på hverandre."),
        ("Har dere ledige utleieboliger?",
         "Det varierer. Ta kontakt på "
         f"<a href=\"mailto:{EPOST}\">{EPOST}</a>, så sier vi fra om vi har noe ledig "
         "eller noe på vei ut."),
        ("Hvor lenge har dere holdt på?",
         f"Alna Invest AS ble stiftet i {STIFTET} og har vært registrert i "
         "Foretaksregisteret siden 1990. Det er over 35 år med eiendom og håndverk i Oslo."),
    ]

    innhold = f'''<section class="fast">
<div class="fast__media">{bilde("tuengen-alle1", "Hvitmalt trevilla i Tuengen Allé 18 i Oslo, rehabilitert av Alna Invest AS", "100vw", lazy=False, prioritet=True)}</div>
<div class="fast__innhold hero">
<div class="ramme">
<p class="stikkord">Oslo &middot; siden {STIFTET}</p>
<h1 class="sig linjer">{linjer("Vi eier og|vedlikeholder|eiendom i Oslo.")}</h1>
<div class="hero__bunn">
<div class="sig sig-2">
<p class="hero__ingress">Alna Invest er et lite eiendomsselskap med egne malere og tømrere. Det vi eier, holder vi i stand selv — og den samme kompetansen tar vi med ut på oppdrag for andre.</p>
<div class="knapperad">
<a class="knapp knapp--messing" href="/kontakt/">Be om gratis befaring {PIL_IKON}</a>
<a class="knapp knapp--tom" href="/prosjekter/">Se prosjektene</a>
</div>
</div>
<a class="hero__rull" href="#tjenester">Bla ned <i></i></a>
</div>
</div>
</div>
</section>

<section class="overlapp boble-vert">
<div class="ramme seksjon--tett">
<div class="tallrad">
<div class="tall sig"><span class="tall__verdi">{STIFTET}</span><span class="tall__tekst">Året selskapet ble stiftet, her i Oslo</span></div>
<div class="tall sig sig-1"><span class="tall__verdi" data-tell="35" data-bak="+">35+</span><span class="tall__tekst">År med eiendom og håndverk bak oss</span></div>
<div class="tall sig sig-2"><span class="tall__verdi">2</span><span class="tall__tekst">Egne fag i huset: maler og tømrer</span></div>
<div class="tall sig sig-3"><span class="tall__verdi">0,–</span><span class="tall__tekst">Befaring og veiledning koster ingenting</span></div>
</div>
</div>
<span class="boble-maal" aria-hidden="true"></span>
</section>

<section class="seksjon" id="tjenester">
<div class="ramme">
<div class="delt seksjonshode" style="max-width:none">
<div class="sig">
<p class="stikkord">Dette gjør vi</p>
<h2 class="sig linjer">{linjer("Tre fag,|ett nummer.")}</h2>
</div>
<div class="sig sig-1">
<p class="ingress">De fleste eiendomsselskaper leier inn håndverkere. Vi har dem. Det gjør at vi kan si ja til en jobb uten mellomledd, og at vi svarer for resultatet selv.</p>
</div>
</div>
<div class="indeks">{tjenesteindeks}
</div>
</div>
</section>

<section class="fast">
<div class="fast__media">{bilde("liljeveien-17b", "Hvitmalt trefasade i Liljeveien 17 i Oslo etter maling", "100vw")}</div>
<div class="fast__innhold seksjon">
<div class="ramme">
<div class="delt delt--midt">
<figure class="sitat sig">
<blockquote>Det billigste vedlikeholdet er det som blir gjort i tide.</blockquote>
<figcaption>Arbeidsregelen vår, etter 35 år med egne bygg</figcaption>
</figure>
<div class="sig sig-1">
<p class="ingress">Når du både eier huset og betaler folkene som maler det, er det ingen som tjener på å gjøre forarbeidet raskt.</p>
<p style="margin-top:1.3rem;max-width:48ch;color:var(--dempet)">Den vanen tar vi med oss ut. Kunder som hyrer oss får den samme målestokken som vi bruker på våre egne vegger.</p>
<div class="knapperad"><a class="pil" href="/om-oss/">Mer om oss {PIL_IKON}</a></div>
</div>
</div>
</div>
</div>
</section>

<section class="seksjon flate-1">
<div class="ramme">
<div class="delt seksjonshode" style="max-width:none">
<div class="sig">
<p class="stikkord">Prosjekter</p>
<h2 class="sig linjer">{linjer("Bygg vi har|hatt hendene i.")}</h2>
</div>
<div class="sig sig-1">
<p class="ingress">Noen eier vi selv, noen har vi satt i stand for andre. Felles for dem alle er at de skal se bra ut lenge etter at stillaset er tatt ned.</p>
</div>
</div>
<div class="indeks">{prosjektindeks}
</div>
</div>
</section>

<section class="seksjon--tett flate-1" style="padding-top:0">
<div class="galleri" data-galleri tabindex="0" role="region" aria-label="Bilder fra prosjektene">{galleri}</div>
<div class="ramme">
<div class="galleristyring">
<button type="button" data-rull="-1" aria-label="Forrige bilde"><svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M14 8H3m4.5-4.5L3 8l4.5 4.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
<button type="button" data-rull="1" aria-label="Neste bilde"><svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2 8h11m-4.5-4.5L13 8l-4.5 4.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
<a class="knapp knapp--tom" href="/prosjekter/" style="margin-left:.6rem">Alle prosjektene {PIL_IKON}</a>
</div>
</div>
</section>

<section class="seksjon">
<div class="ramme">
<div class="seksjonshode sig">
<p class="stikkord">Slik jobber vi</p>
<h2 class="sig linjer">{linjer("Fra første telefon|til ferdig jobb.")}</h2>
</div>
<div class="trinnrad">{trinnhtml}</div>
</div>
</section>

<section class="seksjon flate-1">
<div class="ramme">
<div class="delt">
<div class="klebrig sig">
<p class="stikkord">Spørsmål og svar</p>
<h2>Det folk pleier å lure på.</h2>
<p style="margin-top:1.5rem;color:var(--dempet);max-width:34ch">Finner du ikke svaret, ring <a href="tel:{TLF_URI}" style="color:var(--messing-lys);font-weight:550">{TLF_VIS}</a>.</p>
</div>
<div class="sig sig-1">{sporsmaal_blokk(faq)}</div>
</div>
</div>
</section>

{oppfordring()}'''

    side(
        "index.html",
        f"{FIRMA} — eiendomsutleie, malere og tømrere i Oslo",
        "Eiendomsselskap i Oslo siden 1989, med egne malere og tømrere. Vi tar "
        "oppdrag for private, sameier og næringsbygg. "
        f"Gratis befaring — ring {TLF_VIS}.",
        "/",
        innhold,
        aktiv="/",
        paa_bilde=True,
        ld=(faq_ld(faq),),
    )


# ===========================================================================
#  TJENESTESIDER
# ===========================================================================
def tjenesteside(
    mappe,
    tittel,
    h1,
    beskrivelse,
    stikk,
    banner_bilde,
    banner_alt,
    ingress,
    brodtekst,
    listetittel,
    punkter,
    figurbilde,
    figuralt,
    figurtekst,
    faq,
    tjenestenavn,
    tjenestetype,
    ekstra="",
):
    url = f"/{mappe}/"
    smuler = [("/", "Forside"), (url, h1)]

    punkthtml = "".join(f"<li>{p}</li>" for p in punkter)
    tekst = "".join(f"<p>{a}</p>" for a in brodtekst)

    tjeneste_ld = f"""{{
"@context":"https://schema.org",
"@type":"Service",
"@id":"{DOMENE}{url}#tjeneste",
"name":"{tjenestenavn}",
"serviceType":"{tjenestetype}",
"description":"{html.escape(beskrivelse, quote=True)}",
"url":"{DOMENE}{url}",
"provider":{{"@id":"{DOMENE}/#organisasjon"}},
"areaServed":[{{"@type":"City","name":"Oslo"}}],
"availableChannel":{{"@type":"ServiceChannel","serviceUrl":"{DOMENE}/kontakt/","servicePhone":{{"@type":"ContactPoint","telephone":"{TLF_URI}"}}}},
"hasOfferCatalog":{{"@type":"OfferCatalog","name":"{tjenestenavn}","itemListElement":[
{",".join(f'{{"@type":"Offer","itemOffered":{{"@type":"Service","name":"{html.escape(re.sub(chr(60) + "[^" + chr(62) + "]*" + chr(62), "", p), quote=True)}"}}}}' for p in punkter)}
]}}
}}"""

    innhold = f'''<section class="fast">
<div class="fast__media">{bilde(banner_bilde, banner_alt, "100vw", lazy=False, prioritet=True)}</div>
<div class="fast__innhold banner">
<div class="ramme">
{brodsmuler(smuler)}
<p class="stikkord">{stikk}</p>
<h1 class="sig linjer">{linjer(h1)}</h1>
<p class="banner__ingress">{ingress}</p>
<div class="knapperad">
<a class="knapp knapp--messing" href="/kontakt/">Be om gratis befaring {PIL_IKON}</a>
<a class="knapp knapp--tom" href="tel:{TLF_URI}">{TLF_IKON}{TLF_VIS}</a>
</div>
</div>
</div>
</section>

<section class="seksjon">
<div class="ramme">
<div class="delt">
<div class="sig">
<h2>{listetittel}</h2>
</div>
<div class="sig sig-1">
<div style="max-width:60ch;color:var(--dempet);font-size:1.0625rem">{tekst}</div>
<ul class="hakeliste hakeliste--2" style="margin-top:2.25rem">{punkthtml}</ul>
</div>
</div>
</div>
</section>

{ekstra}

<section class="seksjon flate-1">
<div class="ramme">
<div class="delt delt--midt">
<figure class="figur sig">
{bilde(figurbilde, figuralt, "(min-width: 900px) 620px, 92vw")}
<figcaption>{figurtekst}</figcaption>
</figure>
<div class="sig sig-1">
<p class="stikkord">Spørsmål og svar</p>
<h2>Godt å vite.</h2>
<div style="margin-top:2rem">{sporsmaal_blokk(faq)}</div>
</div>
</div>
</div>
</section>

{oppfordring()}'''

    side(
        f"{mappe}/index.html",
        tittel,
        beskrivelse,
        url,
        innhold,
        aktiv=url,
        paa_bilde=True,
        ld=(brodsmuler_ld(smuler), tjeneste_ld, faq_ld(faq)),
    )


def bygg_eiendomsutleie():
    tjenesteside(
        mappe="eiendomsutleie",
        tittel=f"Eiendomsutleie i Oslo | {FIRMA}",
        h1="Eiendomsutleie i Oslo",
        beskrivelse=(
            "Vi eier og forvalter egne utleieboliger i Oslo. Ryddige leieforhold, "
            "rask respons og vedlikehold utført av egne håndverkere. "
            "Ta kontakt om ledige boliger."
        ),
        stikk="Vår hovedvirksomhet",
        banner_bilde="venasveien26a-1",
        banner_alt="Leilighetsbygg med svalganger i Venåsvegen 26A i Oslo, eid og driftet av Alna Invest AS",
        ingress=(
            "Vi eier boligene vi leier ut, og vi vedlikeholder dem selv. Det gir "
            "leietakerne våre det de fleste savner hos en utleier: én å ringe, og "
            "noen som faktisk kommer."
        ),
        listetittel="En huseier som har håndverkerne sine på laget.",
        brodtekst=[
            "Utleie av egen eiendom er kjernen i Alna Invest, og har vært det siden "
            f"selskapet ble stiftet i {STIFTET}. Vi kjøper bygg vi tror på, setter dem i "
            "stand, og beholder dem.",
            "Forskjellen på oss og en ren utleier er at vi ikke må ut i markedet for å "
            "få gjort noe. Malerne og tømrerne er våre egne. Når et vindu må skiftes "
            "eller en vegg må males, settes det opp — det havner ikke i kø bak et "
            "innhentet tilbud.",
            "Det gjør også at byggene våre eldes langsommere. Små ting blir tatt mens de "
            "er små, og det er billigere for alle.",
        ],
        punkter=[
            "Boliger vi eier selv, ikke formidler",
            "Vedlikehold utført av egne håndverkere",
            "Én fast kontaktperson gjennom leieforholdet",
            "Skriftlige leiekontrakter etter husleieloven",
            "Rask respons når noe må utbedres",
            "Løpende oppgradering av bygg og fellesarealer",
        ],
        figurbilde="venasveien26a-2",
        figuralt="Baksiden av Venåsvegen 26A i Oslo, med utvendige trapper opp til inngangene",
        figurtekst="Venåsvegen 26A &middot; utleiebygg i egen portefølje",
        faq=[
            ("Har dere ledige leiligheter nå?",
             "Det varierer gjennom året. Send en e-post til "
             f"<a href=\"mailto:{EPOST}\">{EPOST}</a> med litt om hva du ser etter, så "
             "sier vi fra om vi har noe ledig eller noe på vei ut."),
            ("Hvor ligger boligene deres?",
             "I Oslo. Flere av dem ligger i Venåsvegen og Liljeveien — se "
             "<a href=\"/prosjekter/\">prosjektsiden</a> for bilder av byggene."),
            ("Hvem tar seg av vedlikeholdet?",
             "Det gjør vi, med egne malere og tømrere. Du melder fra til oss, og vi "
             "ordner det — du skal ikke måtte finne håndverker selv."),
            ("Leier dere ut næringslokaler også?",
             "Selskapets formål omfatter utleie av både boliger og lokaler. Ta kontakt "
             "og fortell hva du trenger, så sier vi ærlig fra om vi har noe som passer."),
        ],
        tjenestenavn="Eiendomsutleie",
        tjenestetype="Utleie av bolig og lokaler",
    )


def bygg_malerarbeid():
    ekstra = f'''<section class="seksjon">
<div class="ramme">
<div class="delt delt--midt">
<div class="sig">
<p class="stikkord">Utvendig maling</p>
<h2>Forarbeidet er jobben. Malingen er bare siste strøk.</h2>
</div>
<div class="sig sig-1">
<p class="ingress">En fasade som flasser to år etter at den ble malt, ble som regel ikke malt feil — den ble forberedt for dårlig. Vi skraper, vasker, reparerer og grunner før vi i det hele tatt åpner en boks toppstrøk.</p>
<p style="margin-top:1.2rem;color:rgba(255,255,255,.66);max-width:52ch">Er det råte i panelet, sier vi fra og bytter det. Vi har tømrere i samme hus, så det trenger ikke bli en egen sak.</p>
</div>
</div>
</div>
</section>'''

    tjenesteside(
        mappe="malerarbeid",
        tittel=f"Maler i Oslo — malerarbeid ute og inne | {FIRMA}",
        h1="Malerarbeid i Oslo",
        beskrivelse=(
            "Erfarne malere i Oslo. Vi tar utvendig og innvendig maling, "
            "tapetsering og rehabilitering for boliger, sameier og næringsbygg. "
            "Gratis befaring."
        ),
        stikk="Malertjenester",
        banner_bilde="liljeveien-17b",
        banner_alt="Nymalt hvit trefasade med balkong og pergola i Liljeveien 17 i Oslo, malt av Alna Invest AS",
        ingress=(
            "Vi tar alt av maleroppdrag — fra ett rom til hele fasaden, for private, "
            "sameier og næringsbygg. Kom med jobben, så kommer vi på befaring."
        ),
        listetittel="Fra ett rom til hele fasaden.",
        brodtekst=[
            "Malerteamet vårt er lite og fast. Det betyr at det er de samme folkene som "
            "kommer tilbake dag to, og at du slipper å forklare jobben på nytt hver "
            "morgen.",
            "Vi jobber mye på eldre bygg, og har lært hvor de ryker: overganger, "
            "vannbrett, vindusomramminger og alt som står mot vær fra vest. Der bruker "
            "vi tiden.",
            "Du får et skriftlig tilbud med tydelig omfang før vi setter i gang, og vi "
            "går over arbeidet sammen med deg før vi rydder opp og drar.",
        ],
        punkter=[
            "Utvendig og innvendig malerarbeid",
            "Privatboliger",
            "Nybygg og rehabilitering",
            "Tapetsering",
            "Næringsbygg og boligsameier",
            "Reparasjoner og punktutbedring",
        ],
        figurbilde="liljeveien-19-del2",
        figuralt="Pusset og hvitmalt fasade på Liljeveien 19 i Oslo, sett fra terrassesiden",
        figurtekst="Liljeveien 19 &middot; puss reparert før maling",
        faq=[
            ("Hva koster det å male huset?",
             "Det avhenger av flate, tilstand og hvor mye forarbeid som må til. Derfor "
             "gjetter vi ikke over telefon — vi kommer på gratis befaring og gir deg et "
             "skriftlig tilbud du kan regne på."),
            ("Kan dere male om vinteren?",
             "Innvendig, ja, hele året. Utvendig maling er væravhengig, og vi maler ikke "
             "når underlaget er for kaldt eller fuktig til at malingen fester. Da sier "
             "vi heller fra og setter jobben til våren."),
            ("Tapetserer dere også?",
             "Ja. Tapetsering er en del av det vi gjør, både i private boliger og i "
             "fellesarealer."),
            ("Tar dere oppdrag for boligsameier?",
             "Ja, både trappeoppganger, fellesarealer og hele fasader. Vi er vant til å "
             "forholde oss til styrer og til å levere tilbud som kan legges fram på et "
             "årsmøte."),
            ("Hva om det er råte under malingen?",
             "Da sier vi fra før vi maler over det. Vi har egne tømrere, så utbedringen "
             "kan tas i samme runde uten at du må hente inn noen andre."),
        ],
        tjenestenavn="Malerarbeid",
        tjenestetype="Malerarbeid, tapetsering og fasaderehabilitering",
        ekstra=ekstra,
    )


def bygg_tomrerarbeid():
    tjenesteside(
        mappe="tomrerarbeid",
        tittel=f"Tømrer i Oslo — nybygg og renovering | {FIRMA}",
        h1="Tømrerarbeid i Oslo",
        beskrivelse=(
            "Tømrere i Oslo for nybygg, tilbygg og renovering. Vi tar hele "
            "jobben, fra befaring og skriftlig tilbud til ferdig overlevert. "
            "Gratis befaring."
        ),
        stikk="Tømrertjenester",
        banner_bilde="tuengen-alle2",
        banner_alt="Trevilla i Tuengen Allé 18 i Oslo med nye takarker og istandsatt panel",
        ingress=(
            "Å bygge nytt er én ting. Å bygge videre på noe som allerede står, er "
            "en annen — der må man lese bygget først. Vi gjør begge deler."
        ),
        listetittel="Nybygg og renovering, med respekt for det som står.",
        brodtekst=[
            "Vi har gjort begge deler i mange år, på alt fra eneboliger til "
            "leilighetsbygg — og på våre egne bygg, der vi selv får regningen "
            "hvis noe gjøres for raskt.",
            "I eldre hus er sjelden noe helt i lodd og vater. Vi tilpasser oss huset i "
            "stedet for å tvinge huset inn i standardmål, og det er som regel det som "
            "gjør at resultatet ser riktig ut når det er ferdig.",
            "Skal det males etterpå, tar vi det også. Malerne og tømrerne våre jobber i "
            "samme selskap, og det sparer deg for både ventetid og koordinering.",
        ],
        punkter=[
            "Nybygg",
            "Tilbygg og påbygg",
            "Renovering av eksisterende bygg",
            "Fasade, kledning og vinduer",
            "Terrasser, trapper og rekkverk",
            "Utbedring av råte og fuktskader",
        ],
        figurbilde="tuengen-alle1",
        figuralt="Tuengen Allé 18 i Oslo, hvitmalt trevilla med nye takarker sett fra veien",
        figurtekst="Tuengen Allé 18 &middot; rehabilitering",
        faq=[
            ("Tar dere hele jobben, eller bare tømrerdelen?",
             "Vi tar gjerne hele. Tømrerarbeidet er kjernen, og malingen kan følge rett "
             "etter med våre egne malere. Trengs det andre fag, sier vi fra om det i "
             "tilbudet."),
            ("Hvor store jobber tar dere?",
             "Vi er et lite selskap og tar oppdrag deretter — fra enkeltstående "
             "utbedringer til full renovering av en bolig. Ring og beskriv jobben, så "
             "sier vi ærlig fra om den passer for oss."),
            ("Kan dere hjelpe med å finne ut hva som må gjøres?",
             "Ja. Det er ofte det befaringen handler om. Vi ser på bygget, sier hva vi "
             "mener bør prioriteres, og hva som godt kan vente et år eller to."),
            ("Trenger jeg å søke kommunen?",
             "Det kommer an på tiltaket. Vi sier fra hva vi ser av søknadsplikt på "
             "befaringen, men selve søknadsbehandlingen må du avklare med Plan- og "
             "bygningsetaten i Oslo kommune."),
        ],
        tjenestenavn="Tømrerarbeid",
        tjenestetype="Tømrerarbeid, nybygg og renovering",
    )


# ===========================================================================
#  PROSJEKTER
# ===========================================================================
def bygg_prosjekter():
    smuler = [("/", "Forside"), ("/prosjekter/", "Prosjekter")]

    blokker = []
    for i, p in enumerate(PROSJEKTER):
        vend = i % 2 == 1
        bilder = []
        for j, b in enumerate(p["bilder"][:2]):
            bilder.append(
                f'<figure class="figur">{bilde(b, p["alt"][j], "(min-width: 900px) 620px, 92vw")}</figure>'
            )
        galleri = f'<div class="bildepar">{"".join(bilder)}</div>'

        tekstdel = f'''<div class="sig">
<p class="stikkord">{p['merke']}</p>
<h2>{p['navn']}</h2>
<p class="ingress" style="margin-top:1.4rem">{p['tekst']}</p>
<p class="liten" style="margin-top:1.6rem">{p['sted']}</p>
</div>'''

        bildedel = f'<div class="sig sig-1">{galleri}</div>'
        rekkefolge = (bildedel, tekstdel) if vend else (tekstdel, bildedel)
        bakgrunn = " flate-1" if i % 2 else ""

        blokker.append(
            f'<section class="seksjon{bakgrunn}" id="{p["id"]}">'
            f'<div class="ramme"><div class="delt delt--midt">'
            f"{rekkefolge[0]}{rekkefolge[1]}</div></div></section>"
        )

    liste_ld = (
        '{"@context":"https://schema.org","@type":"ItemList","name":"Prosjekter — '
        f'{FIRMA}","itemListElement":['
        + ",".join(
            f'{{"@type":"ListItem","position":{i+1},"name":"{p["navn"]}",'
            f'"url":"{DOMENE}/prosjekter/#{p["id"]}"}}'
            for i, p in enumerate(PROSJEKTER)
        )
        + "]}"
    )

    innhold = f'''<section class="fast">
<div class="fast__media">{bilde("liljeveien-1bc1", "Rekkehusene i Liljeveien 1 B–C i Oslo", "100vw", lazy=False, prioritet=True)}</div>
<div class="fast__innhold banner">
<div class="ramme">
{brodsmuler(smuler)}
<p class="stikkord">Utvalgte prosjekter</p>
<h1 class="sig linjer">{linjer("Bygg vi har hatt|hendene i.")}</h1>
<p class="banner__ingress">Noen eier og drifter vi selv, andre har vi satt i stand for andre. Her er fem av dem, med bilder av hvordan de står i dag.</p>
</div>
</div>
</section>

<section class="seksjon--tett">
<div class="ramme">
<div class="prosjektrutenett prosjektrutenett--full">
{"".join(prosjektkort(p, i) for i, p in enumerate(PROSJEKTER))}
</div>
</div>
</section>

{"".join(blokker)}

{oppfordring("Har du et bygg som trenger et løft?", "Vi kommer på befaring, ser på det med deg og sier ærlig hva vi mener bør gjøres — og hva som godt kan vente.")}'''

    side(
        "prosjekter/index.html",
        "Prosjekter i Oslo — bygg vi har satt i stand | Alna Invest",
        "Se prosjekter Alna Invest AS har utført og forvalter i Oslo: Tuengen Allé 18, "
        "Liljeveien 17, Venåsvegen 26A, Liljeveien 19 og Liljeveien 1 B–C.",
        "/prosjekter/",
        innhold,
        aktiv="/prosjekter/",
        paa_bilde=True,
        ld=(brodsmuler_ld(smuler), liste_ld),
    )


# ===========================================================================
#  OM OSS
# ===========================================================================
def bygg_om_oss():
    smuler = [("/", "Forside"), ("/om-oss/", "Om oss")]

    fakta = [
        ("Foretaksnavn", FIRMA),
        ("Organisasjonsnummer", ORGNR),
        ("Stiftet", f"20. desember {STIFTET}"),
        ("Registrert i Foretaksregisteret", "22. februar 1990"),
        ("Forretningsadresse", f"{ADRESSE}, {POSTNR} {POSTSTED}"),
        ("Bransje", "Utleie av egen eller leid fast eiendom"),
    ]
    faktahtml = "".join(
        f'<div><dt class="kontaktliste__merkelapp">{k}</dt>'
        f'<dd style="margin:0;font-size:1.0625rem;font-weight:500">{v}</dd></div>'
        for k, v in fakta
    )

    innhold = f'''<section class="fast">
<div class="fast__media">{bilde("tuengen-alle1", "Hvitmalt trevilla i Tuengen Allé 18 i Oslo", "100vw", lazy=False, prioritet=True)}</div>
<div class="fast__innhold banner">
<div class="ramme">
{brodsmuler(smuler)}
<p class="stikkord">Om oss</p>
<h1 class="sig linjer">{linjer("Et lite selskap|med lang hukommelse.")}</h1>
<p class="banner__ingress">Alna Invest AS ble stiftet i {STIFTET} og holder til i Venåsvegen på Oslo øst. Siden den gang har vi kjøpt, satt i stand og leid ut eiendom i byen.</p>
</div>
</div>
</section>

<section class="seksjon">
<div class="ramme">
<div class="delt">
<div class="sig">
<h2>Vi eier det vi steller med.</h2>
</div>
<div class="sig sig-1" style="max-width:62ch;color:var(--dempet)">
<p>De fleste eiendomsselskaper kjøper håndverkertjenester i markedet. Vi har dem i huset. Malerne og tømrerne våre bruker mesteparten av tiden på våre egne bygg — og resten på oppdrag for andre.</p>
<p>Det høres ut som en detalj, men det forandrer hvordan et bygg blir behandlet. Når du både eier huset og betaler folkene som maler det, er det ingen som tjener på å gjøre forarbeidet raskt. Da blir det gjort ordentlig, fordi det er du selv som får regningen om fem år.</p>
<p>Den vanen tar vi med oss ut. Kunder som hyrer oss får den samme målestokken som vi bruker på våre egne vegger.</p>
</div>
</div>
</div>
</section>

<section class="seksjon">
<div class="ramme">
<div class="delt delt--midt">
<figure class="sitat sig">
<blockquote>Det billigste vedlikeholdet er det som blir gjort i tide.</blockquote>
<figcaption>Arbeidsregelen vår, etter 35 år med egne bygg</figcaption>
</figure>
<div class="sig sig-1">
<p class="ingress">Vi er små nok til at du snakker med den samme personen hele veien, og har holdt på lenge nok til å ha sett hva som skjer med et bygg når noen lar være å ta det i tide.</p>
<ul class="hakeliste" style="margin-top:2rem">
<li>Egne malere og tømrere — ingen mellomledd</li>
<li>Én fast kontaktperson gjennom hele jobben</li>
<li>Skriftlige tilbud med tydelig omfang</li>
<li>Gratis befaring, også når svaret vårt er «vent»</li>
</ul>
</div>
</div>
</div>
</section>

<section class="seksjon flate-1">
<div class="ramme">
<div class="delt">
<div class="sig">
<p class="stikkord">Selskapet</p>
<h2>Tørre fakta.</h2>
<p style="margin-top:1.4rem;color:var(--dempet);max-width:38ch">Opplysningene under kan du kontrollere selv i <a href="https://virksomhet.brreg.no/nb/oppslag/enheter/{ORGNR.replace(' ', '')}" rel="noopener" style="color:var(--blaa-lys);font-weight:550">Enhetsregisteret</a>.</p>
</div>
<dl class="kontaktliste sig sig-1" style="gap:1.6rem">{faktahtml}</dl>
</div>
</div>
</section>

{oppfordring()}'''

    side(
        "om-oss/index.html",
        f"Om {FIRMA} — eiendomsselskap i Oslo siden {STIFTET}",
        "Alna Invest AS er et lite eiendomsselskap i Oslo, stiftet i 1989. Vi eier og "
        "leier ut egne eiendommer, og har egne malere og tømrere som holder byggene i "
        "stand.",
        "/om-oss/",
        innhold,
        aktiv="/om-oss/",
        paa_bilde=True,
        ld=(brodsmuler_ld(smuler),),
    )


# ===========================================================================
#  KONTAKT
# ===========================================================================
def bygg_kontakt():
    smuler = [("/", "Forside"), ("/kontakt/", "Kontakt")]

    kontakt_ld = f"""{{
"@context":"https://schema.org",
"@type":"ContactPage",
"@id":"{DOMENE}/kontakt/#side",
"url":"{DOMENE}/kontakt/",
"name":"Kontakt {FIRMA}",
"about":{{"@id":"{DOMENE}/#organisasjon"}},
"mainEntity":{{"@id":"{DOMENE}/#organisasjon"}}
}}"""

    emner = [
        "Malerarbeid",
        "Tømrerarbeid",
        "Eiendomsutleie — ledige boliger",
        "Annet",
    ]
    emnevalg = "".join(f'<option>{e}</option>' for e in emner)

    innhold = f'''<section class="fast">
<div class="fast__media">{bilde("liljeveien-17a", "Tomannsbolig i Liljeveien 17 i Oslo", "100vw", lazy=False, prioritet=True)}</div>
<div class="fast__innhold banner">
<div class="ramme">
{brodsmuler(smuler)}
<p class="stikkord">Kontakt</p>
<h1 class="sig linjer">{linjer("Ta kontakt for|gratis befaring.")}</h1>
<p class="banner__ingress">Fortell oss kort hva det gjelder, så kommer vi ut og ser på jobben. Befaring og veiledning koster ingenting og forplikter deg ikke til noe.</p>
</div>
</div>
</section>

<section class="seksjon">
<div class="ramme">
<div class="delt">
<div class="sig">
<h2>Snakk med oss.</h2>
<dl class="kontaktliste" style="margin-top:2.5rem">
<div>
<dt class="kontaktliste__merkelapp">Telefon</dt>
<dd style="margin:0"><a class="kontaktliste__verdi" href="tel:{TLF_URI}">{TLF_VIS}</a></dd>
</div>
<div>
<dt class="kontaktliste__merkelapp">E-post</dt>
<dd style="margin:0"><a class="kontaktliste__verdi" href="mailto:{EPOST}">{EPOST}</a></dd>
</div>
<div>
<dt class="kontaktliste__merkelapp">Besøks- og postadresse</dt>
<dd style="margin:0"><span class="kontaktliste__verdi">{ADRESSE}<br>{POSTNR} {POSTSTED}</span></dd>
</div>
<div>
<dt class="kontaktliste__merkelapp">Organisasjonsnummer</dt>
<dd style="margin:0;font-size:1.0625rem;font-weight:500;padding-top:.3rem">{ORGNR}</dd>
</div>
</dl>
<p class="liten" style="margin-top:2.5rem;max-width:34ch">Vi svarer normalt innen én virkedag. Haster det, er telefonen raskeste vei.</p>
</div>

<div class="sig sig-1">
<h2 style="font-family:var(--sans);font-size:1.3125rem;font-weight:600">Send oss en melding</h2>
<form class="skjema" id="kontaktskjema" action="/skjema.php" method="post" style="margin-top:1.75rem"{' data-forhandsvisning="1"' if FORHANDSVISNING else ''}>
<div class="skjema__par">
<div class="felt">
<label for="navn">Navn</label>
<input type="text" id="navn" name="navn" autocomplete="name" required maxlength="100">
</div>
<div class="felt">
<label for="telefon">Telefon</label>
<input type="tel" id="telefon" name="telefon" autocomplete="tel" maxlength="25">
</div>
</div>
<div class="felt">
<label for="epost">E-post</label>
<input type="email" id="epost" name="epost" autocomplete="email" required maxlength="190">
</div>
<div class="felt">
<label for="emne">Hva gjelder det?</label>
<select id="emne" name="emne">{emnevalg}</select>
</div>
<div class="felt">
<label for="melding">Melding</label>
<textarea id="melding" name="melding" required minlength="10" maxlength="5000" placeholder="Fortell kort om jobben — hva slags bygg, omtrent hvor stort, og når du ser for deg at det skal gjøres."></textarea>
</div>
<div class="honning" aria-hidden="true">
<label for="firma">Firma (la stå tom)</label>
<input type="text" id="firma" name="firma" tabindex="-1" autocomplete="off">
</div>
{'' if FORHANDSVISNING else '<div class="cf-turnstile" data-sitekey="TURNSTILE_SITEKEY" data-theme="light" data-language="nb"></div>'}
<p class="samtykke">Vi bruker opplysningene bare til å svare deg. Les mer i <a href="/personvern/">personvernerklæringen</a>.</p>
<div class="skjema__svar" aria-live="polite"></div>
<button class="knapp" type="submit" style="justify-self:start">Send melding {PIL_IKON}</button>
</form>
<noscript><p class="liten" style="margin-top:1rem">Skjemaet krever JavaScript. Ring oss gjerne på {TLF_VIS} eller send e-post til {EPOST}.</p></noscript>
</div>
</div>
</div>
</section>

{oppfordring("Vi kommer gjerne ut og ser på det.", "Befaringen er gratis, og du får et skriftlig tilbud du kan tenke på i fred.")}'''

    side(
        "kontakt/index.html",
        f"Kontakt {FIRMA} — gratis befaring i Oslo",
        f"Ring {TLF_VIS} eller send oss en melding. Vi kommer på gratis befaring og "
        "gir deg et uforpliktende tilbud på maler- eller tømrerarbeid i Oslo-området.",
        "/kontakt/",
        innhold,
        aktiv="/kontakt/",
        paa_bilde=True,
        ld=(brodsmuler_ld(smuler), kontakt_ld),
        ekstra_hode=(
            ""
            if FORHANDSVISNING
            else '<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>'
        ),
    )


# ===========================================================================
#  PERSONVERN OG 404
# ===========================================================================
def bygg_personvern():
    smuler = [("/", "Forside"), ("/personvern/", "Personvern")]

    avsnitt = [
        ("Hvem er behandlingsansvarlig?",
         f"<p>{FIRMA}, org.nr. {ORGNR}, {ADRESSE}, {POSTNR} {POSTSTED}, er ansvarlig "
         "for behandlingen av personopplysninger på dette nettstedet. "
         f'Du når oss på <a href="mailto:{EPOST}">{EPOST}</a> eller '
         f'<a href="tel:{TLF_URI}">{TLF_VIS}</a>.</p>'),
        ("Hvilke opplysninger samler vi inn?",
         "<p>Sender du inn kontaktskjemaet, lagrer og videresender vi navn, e-post, "
         "eventuelt telefonnummer og innholdet i meldingen din. Vi ber ikke om andre "
         "opplysninger, og du skal ikke sende oss sensitive personopplysninger via "
         "skjemaet.</p><p>Nettstedet bruker ingen analyseverktøy, ingen "
         "markedsføringsskript og ingen informasjonskapsler for sporing. Fontene er "
         "lagret på vår egen server, slik at nettleseren din ikke kontakter noen "
         "tredjepart når du leser sidene.</p>"),
        ("Hvorfor behandler vi dem?",
         "<p>Vi bruker opplysningene utelukkende til å svare på henvendelsen din og "
         "eventuelt følge den opp med et tilbud. Behandlingsgrunnlaget er "
         "personvernforordningen artikkel 6 nr. 1 bokstav b — tiltak før en avtale "
         "inngås — og bokstav f, vår berettigede interesse i å besvare henvendelser.</p>"),
        ("Bot-beskyttelse",
         "<p>For å hindre at skjemaet misbrukes av roboter, bruker vi Cloudflare "
         "Turnstile. Tjenesten mottar IP-adressen din og tekniske opplysninger om "
         "nettleseren for å avgjøre om innsendingen er reell. Turnstile bruker ikke "
         "opplysningene til å profilere deg eller vise deg reklame.</p>"),
        ("Hvor lenge lagrer vi dem?",
         "<p>Henvendelser som ikke fører til et oppdrag, sletter vi normalt innen tolv "
         "måneder. Blir det et oppdrag, oppbevarer vi det som følger av "
         "bokføringsloven.</p>"),
        ("Deler vi opplysninger med andre?",
         "<p>Nei, ut over det som er teknisk nødvendig for å drifte nettstedet og "
         "e-posten vår. Vi selger ikke opplysninger, og vi bruker dem ikke til "
         "markedsføring.</p>"),
        ("Rettighetene dine",
         "<p>Du har rett til innsyn i opplysningene vi har om deg, til å få dem rettet "
         "eller slettet, og til å protestere mot behandlingen. Ta kontakt på "
         f'<a href="mailto:{EPOST}">{EPOST}</a>, så ordner vi det.</p>'
         '<p>Mener du at vi behandler opplysninger i strid med regelverket, kan du '
         'klage til <a href="https://www.datatilsynet.no" rel="noopener">Datatilsynet</a>.</p>'),
    ]

    blokker = "".join(
        f'<div class="sig" style="margin-bottom:2.75rem"><h2 style="font-family:var(--sans);'
        f'font-size:1.3125rem;font-weight:600;margin-bottom:.9rem">{t}</h2>'
        f'<div style="color:var(--dempet);max-width:68ch">{b}</div></div>'
        for t, b in avsnitt
    )

    innhold = f'''<section class="fast"><div class="fast__innhold banner" style="padding-bottom:clamp(2.5rem,5vw,4rem)">
<div class="ramme">
{brodsmuler(smuler)}
<p class="stikkord">Personvern</p>
<h1>Personvernerklæring</h1>
<p class="banner__ingress">Kort fortalt: vi samler inn så lite som mulig, bruker det bare til å svare deg, og sporer deg ikke.</p>
</div>
</div>
</section>

<section class="seksjon">
<div class="ramme" style="max-width:900px">
{blokker}
<p class="liten">Sist oppdatert 21. august 2026.</p>
</div>
</section>'''

    side(
        "personvern/index.html",
        f"Personvernerklæring | {FIRMA}",
        "Slik behandler Alna Invest AS personopplysninger fra kontaktskjemaet. "
        "Ingen sporing, ingen analyseverktøy, ingen deling med tredjeparter.",
        "/personvern/",
        innhold,
        ld=(brodsmuler_ld(smuler),),
    )


def bygg_404():
    innhold = f'''<section class="fast"><div class="fast__innhold banner" style="padding-bottom:clamp(3rem,7vw,6rem)">
<div class="ramme">
<p class="stikkord">Feil 404</p>
<h1>Denne siden finnes ikke.</h1>
<p>Lenken kan være gammel, eller så har vi flyttet på noe. Prøv en av veiene under — eller ring oss, det går som regel raskest.</p>
<div class="knapperad">
<a class="knapp knapp--messing" href="/">Til forsiden {PIL_IKON}</a>
<a class="knapp knapp--tom" href="tel:{TLF_URI}">{TLF_IKON}{TLF_VIS}</a>
</div>
</div>
</div>
</section>

<section class="seksjon">
<div class="ramme">
<div class="kortrad kortrad--3">
{tjenestekort("/eiendomsutleie/", "Eiendomsutleie", "Boliger vi eier og leier ut i Oslo.", "venasveien26a-1", "Utleiebygg i Venåsvegen 26A i Oslo", 1)}
{tjenestekort("/malerarbeid/", "Malerarbeid", "Utvendig og innvendig maling, tapetsering og rehabilitering.", "liljeveien-17b", "Nymalt hvit trefasade i Liljeveien 17 i Oslo", 2)}
{tjenestekort("/tomrerarbeid/", "Tømrerarbeid", "Nybygg, tilbygg og renovering av eksisterende bygg.", "tuengen-alle2", "Trevilla i Tuengen Allé 18 i Oslo", 3)}
</div>
</div>
</section>'''

    side(
        "404.html",
        f"Siden finnes ikke | {FIRMA}",
        "Siden du leter etter finnes ikke. Gå til forsiden for å se hva "
        f"{FIRMA} gjør av maler-, tømrer- og utleiearbeid i Oslo — "
        f"eller ring {TLF_VIS}.",
        "/404.html",
        innhold,
    )


# ===========================================================================
#  SITEMAP, ROBOTS OG MANIFEST
# ===========================================================================
SIDER_FOR_SITEMAP = [
    ("/", "1.0", "monthly"),
    ("/eiendomsutleie/", "0.9", "monthly"),
    ("/malerarbeid/", "0.9", "monthly"),
    ("/tomrerarbeid/", "0.9", "monthly"),
    ("/prosjekter/", "0.8", "monthly"),
    ("/om-oss/", "0.6", "yearly"),
    ("/kontakt/", "0.8", "yearly"),
    ("/personvern/", "0.2", "yearly"),
]


def bygg_sitemap(dato="2026-08-21"):
    ledd = "".join(
        f"<url><loc>{DOMENE}{u}</loc><lastmod>{dato}</lastmod>"
        f"<changefreq>{f}</changefreq><priority>{p}</priority></url>\n"
        for u, p, f in SIDER_FOR_SITEMAP
    )
    (ROT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{ledd}</urlset>\n",
        encoding="utf-8",
    )


def bygg_robots():
    if FORHANDSVISNING:
        # Forhåndsvisningen skal ikke kunne finnes i søk. Den er nesten
        # identisk med kundens egen side, og ville stjålet treff fra den.
        (ROT / "robots.txt").write_text(
            "# Forhåndsvisning for kundegodkjenning — skal ikke indekseres.\n"
            "# Den offentlige siden er https://www.alnainvest.no\n"
            "User-agent: *\n"
            "Disallow: /\n",
            encoding="utf-8",
        )
        return

    (ROT / "robots.txt").write_text(
        "# Alna Invest AS\n"
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /skjema.php\n"
        "\n"
        "# Vi ønsker å bli funnet også av KI-assistenter.\n"
        "User-agent: GPTBot\n"
        "Allow: /\n"
        "\n"
        "User-agent: OAI-SearchBot\n"
        "Allow: /\n"
        "\n"
        "User-agent: ChatGPT-User\n"
        "Allow: /\n"
        "\n"
        "User-agent: ClaudeBot\n"
        "Allow: /\n"
        "\n"
        "User-agent: Claude-SearchBot\n"
        "Allow: /\n"
        "\n"
        "User-agent: PerplexityBot\n"
        "Allow: /\n"
        "\n"
        "User-agent: Google-Extended\n"
        "Allow: /\n"
        "\n"
        "User-agent: Applebot-Extended\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {DOMENE}/sitemap.xml\n",
        encoding="utf-8",
    )


def bygg_manifest():
    (ROT / "site.webmanifest").write_text(
        '{\n'
        f'  "name": "{FIRMA}",\n'
        '  "short_name": "Alna Invest",\n'
        '  "lang": "nb-NO",\n'
        '  "start_url": "/",\n'
        '  "display": "browser",\n'
        '  "background_color": "#fbfaf8",\n'
        '  "theme_color": "#0d1420",\n'
        '  "icons": [\n'
        '    { "src": "/merkevare/favicon.svg", "sizes": "any", "type": "image/svg+xml" },\n'
        '    { "src": "/merkevare/favicon-192.png", "sizes": "192x192", "type": "image/png" },\n'
        '    { "src": "/merkevare/favicon-512.png", "sizes": "512x512", "type": "image/png" }\n'
        '  ]\n'
        '}\n',
        encoding="utf-8",
    )


# ===========================================================================
def main():
    global ORD_D
    ORD_D = les_ordmerke()

    bygg_forside()
    bygg_eiendomsutleie()
    bygg_malerarbeid()
    bygg_tomrerarbeid()
    bygg_prosjekter()
    bygg_om_oss()
    bygg_kontakt()
    bygg_personvern()
    bygg_404()
    bygg_sitemap()
    bygg_robots()
    bygg_manifest()

    print("Ferdig. Sider skrevet:")
    for u, _p, _f in SIDER_FOR_SITEMAP:
        print("  ", u)
    print("   /404.html")


if __name__ == "__main__":
    main()
