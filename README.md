# alnainvest.no — ny nettside

Ny nettside for **Alna Invest AS** (org.nr. 954 976 262), laget av Ubicu AS.

**Forhåndsvisning:** https://alnainvest.ubicu.cloud/ (GitHub Pages, deploy fra `main`)
**Kundens side i drift:** https://www.alnainvest.no/ — **ikke rørt.**

Siden er ren, statisk HTML. Ingen rammeverk, ingen byggeverktøykjede å holde i
live, ingen `node_modules`. Det eneste byggesteget er `bygg.py`, og det er der
fordi ni sider deler samme topp- og bunnfelt — se «Hvorfor et byggesteg» under.

---

## ⚠️ Forhåndsvisning kontra drift — én bryter

`alnainvest.ubicu.cloud` er en **forhåndsvisning for kundegodkjenning**, ikke
kundens side i drift. Innholdet er nesten identisk med dagens `alnainvest.no`,
og to like sider konkurrerer om de samme søkeordene — til skade for kundens
egen synlighet.

Alt dette styres av **`FORHANDSVISNING`** øverst i `bygg.py`. Den slår av og på
fire ting samtidig:

| # | Sperre | Hvor det havner |
|---|--------|-----------------|
| 1 | `noindex, nofollow, noarchive` | `<head>` på hver side |
| 2 | `Disallow: /`, ingen sitemap-henvisning | `robots.txt` |
| 3 | Synlig stripe nederst på hver side | `.forhandsvisning` i `css/stil.css` |
| 4 | Skjemaet forklarer at det ikke sender ennå | `js/side.js` |

I tillegg bytter den **domenet** som brukes i `canonical`, `og:url`,
`og:image`, sitemap og alle JSON-LD-blokker.

### Den dagen kunden godkjenner

1. `FORHANDSVISNING = False` i `bygg.py`
2. `python3 bygg.py`
3. Legg filene ut på `alnainvest.no` — se «Utlegging på kundens domene»
4. Fjern DNS-oppføringen for `alnainvest.ubicu.cloud`, så forhåndsvisningen
   ikke blir liggende åpen etter lansering

---

## Bygge

```bash
python3 bygg.py
```

Skriver `index.html`, de åtte undersidene, `404.html`, `sitemap.xml`,
`robots.txt` og `site.webmanifest`. Tar under ett sekund. Krever Python 3 og
Pillow (`pip install pillow`) — Pillow brukes til å lese bildemål så `srcset`
og `width`/`height` blir riktige.

### Hvorfor et byggesteg

Ni sider deler samme toppfelt, mobilmeny og bunnfelt. Håndskrevet ville det
betydd ni kopier av ~120 linjer som driver fra hverandre ved første endring.
`bygg.py` holder dem identiske, og **all tekst på nettstedet ligger i den ene
fila** — det er lettere å redigere enn å lete gjennom ni HTML-filer.

Resultatet er ren statisk HTML. Ingenting av dette trengs for å *vise* siden;
et webhotell med bare filservering holder.

## Lokal visning

**Serveren leser aldri fra delingen.** Den serverer en lokal kopi. Se
`.claude/preview/README.md` for hele årsakskjeden — kort fortalt holder en
server med `--directory` inn på `Z:` åpne filhåndtak mot en ustabil SMB-deling,
og det er dét som har ødelagt Claude-installasjonen på PC-en gjentatte ganger.

**På PC:** start `alnainvest` fra `.claude/launch.json` (port 8743).
`preview.py` kopierer til `C:\Ubicu\preview\alnainvest` og serverer derfra.
Kopieringen skjer automatisk ved oppstart.

**På Mac:** oppdater kopien først, og start så `alnainvest-mac` (samme port):

```bash
rsync -a --delete --exclude='.git' --exclude='._*' --exclude='.DS_Store' \
  /Volumes/claude/nettside-Roar/alnainvest.no/ "$HOME/Ubicu/preview/alnainvest/"
```

Kopieringen ligger utenfor serveren på Mac fordi den startede prosessen ikke får
lese `/Volumes/claude` i det hele tatt. Det betyr også at den strukturelt ikke
*kan* røre delingen.

Kopien er statisk. Har du kjørt `bygg.py`, må du kjøre `rsync` på nytt (eller
`preview.py alnainvest --bare-kopier` på PC) før du ser endringen.

---

## Filer

```
bygg.py                     all tekst, metabeskrivelser og strukturerte data
css/stil.css                hele stilarket, med designtokens øverst
js/side.js                  meny, innsig ved rulling, telleverk, skjema
skjema.php                  kontaktskjemaet (PHP, kjører ikke på GitHub Pages)
skjema-config.eksempel.php  mal for konfigurasjonen som ligger utenfor webroten
fonter/                     Fraunces + Schibsted Grotesk, selvhostet
merkevare/                  logo, favicon, delebilde
bilder/                     foto, med webp-varianter i tre bredder
CNAME                       holder på alnainvest.ubicu.cloud
.nojekyll                   slår av Jekyll-behandling på GitHub Pages
```

**`CNAME` og `.nojekyll` er lette å slette i vanvare.** Forsvinner `CNAME`,
faller siden tilbake til `ubicuas.github.io`. Forsvinner `.nojekyll`, kan
GitHub droppe mapper og filer som begynner med understrek.

---

## Merkevare

**Fargen er hentet fra den gamle logoen** — `#0066CB`, målt ut av
`logo.jpg` fra 2020. Kunden ba om å beholde den, og hele paletten er bygget
rundt den.

### Mørkt tema

Siden er mørk fordi kunden ba om det, men flatelogikken er ikke bare et
omvendt lyst tema. To ting er verdt å vite før noen «rydder opp» i dem:

| Rolle | Verdi | Merk |
|---|---|---|
| Sidebunn | `#080C14` | ikke `#000` — svart gir ingen vei videre nedover |
| Flate 1 | `#0E1826` | hentet fra logoens egen mørke tone |
| Flate 2 | `#141F30` | brukes sparsomt: hover og innfelte felt |
| Hårstrek | `rgba(255,255,255,.09)` | **det er denne som skiller flater** |
| Tekst | `#E4E8EF` | aldri rent hvitt — det stråler mot mørk bunn |
| Bein | `#EDE7DA` | varm off-white, kun til displaytypen |

**Flate 2 er nesten ikke lysere enn flate 1, og det er med vilje.** Bygger man
dybde med stadig lysere kort, ender en mørk nettside opp med å ligne et
kontrollpanel. Separasjonen skal komme fra hårstreker.

**Brødteksten står i vekt 380, ikke 400.** Lys tekst på mørk bunn stråler ut
og leser tyngre enn den er. Går man opp i vekt — som er den vanlige refleksen
— blir det verre, ikke bedre.

### Fargebruk

| Rolle | Verdi | Hvor |
|---|---|---|
| Merkevareblå | `#0066CB` | **kun som flate og i logoen** |
| Blå tekst | `#5AA9FF` | lenker og blå tekst på mørk bunn |
| Messing | `#C9A227` | stikkord, indeksnumre, haker, én knapp |
| Messing lys | `#D8B54A` | hover og fokusring |

⚠️ **`#0066CB` kan ikke bære tekst på mørk bunn.** Målt: 3,2:1 mot flate 1 —
under kravet i WCAG AA. Derfor er den delt i to variabler. Bruker du `--blaa`
som tekstfarge, ryker tilgjengeligheten.

**Messing er komplementærfargen til blåen**, dempet nok til å lese som
materiale framfor farge. Den er også den eneste av fargene som er lys nok til
å fungere som fokusring mot nesten svart (9,9:1) — derfor er fokusringen
messing og ikke blå. Det er en tilgjengelighetsavgjørelse, ikke en estetisk.

**Dukker messing opp mer enn fire ganger på ett skjermbilde, har den sluttet
å være en aksent.** Én messingknapp per skjermbilde.

### Ny logo

Merket er en **«A» delt i to plan** — den leser både som forbokstaven i Alna og
som en gavl med lys på den ene siden. Den erstatter den gamle blå boksen med
hammer og skiftenøkkel.

| Fil | Bruk |
|---|---|
| `merkevare/logo.svg` | vannrett logo, mørk tekst |
| `merkevare/logo-hvit.svg` | vannrett logo, hvit tekst |
| `merkevare/merke.svg` | merket alene |
| `merkevare/favicon.svg` | hvitt merke på blå flate |

I HTML-en er logoen **lagt inn direkte** (ikke som `<img>`), slik at fargene
kan styres med CSS-variabler: `--logo-tekst`, `--logo-merke`, `--logo-plan` og
`--logo-plan-op`.

Ordmerket er **konvertert til baner**. Det er ikke levende tekst, så det ser
likt ut uansett om fonten lastes eller ikke.

### Typografi

- **Fraunces** — overskrifter og display. Variabel, med aksene låst til
  `SOFT 0` (skarpe hjørner) og `WONK 1` (de skrå terminalene som skiller den
  fra en klassisk serif). Vekt og optisk størrelse er fortsatt variable, og
  settes per størrelse med `--var-display` og `--var-display-liten`.
- **Schibsted Grotesk** — brødtekst og grensesnitt. Norsk, ren, variabel.

Begge er **selvhostet** i `fonter/`, subsatt og med bredde-/formaksene låst.
Ingen kall til Google Fonts: raskere, og ingen tredjepart som får IP-adressen
til besøkende. Til sammen 216 kB for fire filer.

**Displaytypen har linjeavstand under 1** (0,90 for h1, 0,94 for h2) og negativ
sporing. Det ene tallet gjør mest for at siden føles dyr framfor kompetent.

**Norske sammensatte ord er lange.** «Eiendomsutleie» og «Tømrerarbeid» sprekker
ut av mobilskjermen ved disse displaystørrelsene, så `hyphens: auto` og
`overflow-wrap: break-word` står på h1 og h2. Skriver du nye overskrifter, hold
dem korte — det er derfor heltetittelen er delt i tre linjer og ikke én lang.

### Premiumgrepene, og hvorfor de er der

| Grep | Hvor | Hvorfor akkurat slik |
|---|---|---|
| **Boble** | `.boble` | En kuppel i seksjonens egen bakgrunnsfarge, plassert rett over den, som vokser med scrollen og dekker seksjonen foran. Drevet av `animation-timeline: view()` — ingen JavaScript. |
| **Fastlåst bakgrunnsbilde** | `.fast` | `clip-path: inset(0)` på forelderen gjør at `position: fixed`-barn fester seg til den. `background-attachment: fixed` er ødelagt på iOS. |
| **Overlappende panel** | `.overlapp` | Negativ toppmarg + `z-index`. Panelet sklir opp over det fastlåste bildet — det er dét som gir dybde. |
| **Redaksjonell indeks** | `.indeks` | Nummerert tabell med hårstreker, og et bilde som følger musa. Informasjonsbærende, ikke dekor — derfor eldes den ikke som en effekt. |
| **Linjevis avdekking** | `.linje` | 110 %, ikke 100 % — 100 % etterlater en hårfin flis av underlengdene som leser som en feil. Linjedelingen skjer i `bygg.py`, ikke i JavaScript, så teksten står ferdig brutt uten skript. |
| **Kornstruktur** | `body::after` | Statisk SVG-støy på 4 %, `soft-light`. Animert korn ville malt om hele skjermen 60 ganger i sekundet uten at noen ser det. |
| **Vannrett galleri** | `.galleri` | `scroll-snap`, ikke «pin and pan». Scroll-kapring ødelegger søk-i-side og tastaturnavigasjon. |
| **Sideoverganger** | `@view-transition` | Rent additivt. Nettlesere uten støtte navigerer som før. |

### Om boblen

Det er en **sirkel plassert ut mot venstre**, ikke en bue over hele bredden.
Forskjellen er ikke kosmetisk: en kuppel som spenner hele skjermen leser som en
horisont, mens en sirkel ute på siden leser som en form som stiger opp bak
innholdet. Målt mot referansen ligger apeks 24–29 % inn fra venstre, og buen
dekker 50–67 % av skjermen.

Fire ting er lette å rote til hvis noen justerer den senere:

1. **Grunntilstanden er ferdig vokst.** Animasjonen ligger bak `@supports
   (animation-timeline: view())`. Firefox støtter det ikke ennå, og der får
   man en pen statisk form framfor et hull i designet. Snur du dette — skjuler
   som utgangspunkt og viser ved scroll — forsvinner overgangen helt i Firefox.

2. **Begge pseudoelementene klippes til bare det som stikker opp.**
   `::before` er fyllet, `::after` er hårstreken. Uten `clip-path` ville
   hårstreken tegnet en hel sirkel, også nede inni seksjonen der den ikke skal
   synes.

3. **Origo for skaleringen ligger PÅ klippelinja**, ikke i formens midte. Da
   kollapser `scaleY(0)` ned i seksjonskanten framfor å krympe mot sitt eget
   sentrum.

4. **Hårstreken er ikke pynt.** Paletten er gjennomgående mørk, så to flater
   som møtes har for lav kontrast til at kurven synes av seg selv.

**Målene henger sammen.** `--boble-d` (diameter), `--boble-h` (hvor høyt den
stikker opp) og `--boble-x` (hvor langt til venstre). `--boble-h` brukes både
av boblen og av klaringen i seksjonen foran (`.har-boble-under`) — boblen
stiger opp *i* seksjonen over, så uten klaring legger buen seg over teksten.
Målt til 54 px klaring mot 86 px boble før dette ble rettet.

**Stigningen er bundet til både skjermhøyden og diameteren:**
`min(46vh, calc(var(--boble-d) * 0.9))`. En sirkel kan ikke stikke høyere opp
enn sin egen diameter, og skal den fortsatt lese som en form ute på siden, kan
den ikke være bredere enn skjermen. Målt på 1440×900: stiger 46 % av
skjermhøyden og dekker 64 % av bredden, med apeks 24 % inn fra venstre.

⚠️ **Boblen vises kun fra 1080 px og opp** — altså ikke på mobil og ikke på
nettbrett. På en smal skjerm kan den ikke være både «halve skjermen» og «ute
på siden»; den ender som en bue over hele bredden, altså ikke formen vi er ute
etter. Der er en ren kant bedre enn en halvgod form.

**1080 px, ikke 1000 px som resten av bruddene.** Et nettbrett i høydeformat er
inntil 1024 px bredt, så med 1000 ville iPad Pro fått boblen likevel.

**Klaringen (`.har-boble-under`) nullstilles i samme mediespørring** — den
finnes utelukkende for å gi boblen plass, og uten boble ville den stått igjen
som et tomrom på et par hundre piksler.

**Strekningen avgjør om bevegelsen leses.** Målt scroll fra flat til ferdig:
25 % ≈ 110 px var over før man rakk å se den og føltes som om den stoppet.
55 % ≈ 205 px lar boblen stige gjennom hele det overgangen er synlig.

Boblen brukes **ett** sted: der den nesten svarte «Dette gjør vi»-seksjonen
stiger opp over det mørkeblå statistikkpanelet. Én boble er et grep. Flere blir
en manér.

**All bevegelse ligger inne i `@media (prefers-reduced-motion: no-preference)`.**
Grunntilstanden er ferdig og synlig. Det betyr at ingenting kan bli stående
usynlig hos noen som har slått av animasjoner — den vanligste måten slike
effekter ryker på.

## Mobile first

Siden er skrevet **mobilt først**: grunnreglene i stilarket er mobilreglene, og
`@media (min-width: …)` legger til på større skjermer. Det er ikke bare en
skrivemåte — det avgjør hva som skjer når en regel mangler. Faller en
mediespørring bort, står mobilvarianten igjen, og den fungerer alltid.

Faste krav som gjelder hele siden:

| Krav | Verdi | Hvorfor |
|---|---|---|
| Trykkflater | **minst 46–48 px** | knapper, ringeknapp, hamburger og galleripiler skal treffes med tommelen uten å sikte |
| Knapperad under 420 px | full bredde, stablet | en brutt knapperad ser tilfeldig ut og er vanskeligere å treffe |
| Displaytype | `clamp()` med gulv i `rem` | overskriftene krymper ikke under lesbar størrelse på små skjermer |
| Lange norske ord | `hyphens: auto` | «Eiendomsutleie» sprekker ellers ut av en 375 px skjerm |
| Indeksradene | egen mobiloppstilling | nummer og pil på én linje, navnet under, bilde til slutt |
| Bildeforhåndsvisning | skjult på berøring | den følger musa, og det finnes ingen mus |
| Vannrett galleri | `scroll-snap` | fungerer med sveip, og har piler for dem som ikke sveiper |

**Bildeforhåndsvisningen i indeksen er gated på `(hover: hover) and
(pointer: fine)`**, ikke på skjermbredde. En berøringsskjerm på 1400 px finnes,
og der skal effekten heller ikke kjøre.

## Glassflatene

Knapper, ringeknappen, galleripilene og merkelappene på prosjektbildene er
**glass**: gjennomskinnelig flate, uskarphet bak, lys hårkant og en indre glans
langs overkanten. Det er glansen — `inset 0 1px 0` — som gjør at flaten leser
som glass framfor som en halvgjennomsiktig boks.

⚠️ **`backdrop-filter` er dyrt å tegne.** Målinger på ekte enheter viser
15–30 % lavere bildefrekvens når det brukes over store flater. Derfor ligger
det kun på **små** flater: knapper, merkelapper og toppfeltet. Legg det aldri
på en seksjon eller et kort.

Lysstrøket som drar over knappen ved peking ligger inne i
`prefers-reduced-motion: no-preference`.

## Søkemotorer og KI

Dette er gjort på hver side:

- Unik `<title>` og `<meta name="description">`
- `canonical`, Open Graph og Twitter Card med delebilde i 1200×630
- Brødsmuler i grensesnittet **og** som `BreadcrumbList`
- `sitemap.xml` og `robots.txt`
- Semantisk oppmerking, ett `<h1>` per side, alt-tekst på alle bilder
- Bildene har `width`/`height` og `srcset`, så oppsettet ikke hopper under lasting

**Strukturerte data (JSON-LD)** ligger på hver side:

| Type | Hvor |
|---|---|
| `Organization` + `HomeAndConstructionBusiness` + `RealEstateAgent` | alle sider |
| `WebSite` | alle sider |
| `BreadcrumbList` | alle undersider |
| `Service` med `OfferCatalog` | de tre tjenestesidene |
| `FAQPage` | forsiden og tjenestesidene |
| `ItemList` | prosjektsiden |
| `ContactPage` | kontaktsiden |

**KI-søkeroboter er eksplisitt tillatt** i `robots.txt` når siden er i drift:
GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot,
PerplexityBot, Google-Extended og Applebot-Extended. Spørsmål-og-svar-seksjonene
er skrevet som hele setninger nettopp fordi det er den formen språkmodeller
siterer best.

### Opplysninger som er kontrollert, ikke antatt

Stiftelsesår, organisasjonsnummer og adresse er hentet fra **Enhetsregisteret**
21. august 2026, ikke fra den gamle nettsiden:

- Stiftet **20. desember 1989** (gamle siden sa «over 20 års erfaring» — det er
  underdrevet med femten år)
- Registrert i Foretaksregisteret 22. februar 1990
- Næringskode 68.200, utleie av egen eller leid fast eiendom

---

## Kontaktskjemaet

`skjema.php` tar imot innsendingen og sender den videre på e-post. Spamvernet
er lagdelt: honeypot, tidssperre, rate-limiting per IP, Cloudflare Turnstile
verifisert på serversiden, og til slutt innholdsvalidering.

**Før skjemaet virker i drift må tre ting på plass:**

1. `skjema-config.php` kopiert til **ett nivå over webroten** på webhotellet,
   med ekte verdier. Mal: `skjema-config.eksempel.php`.
2. Turnstile-nøkkelpar fra Cloudflare. Den hemmelige nøkkelen i konfigurasjonen,
   nettstedsnøkkelen inn der det står `TURNSTILE_SITEKEY` i `bygg.py`.
3. En avsenderadresse på `alnainvest.no` (f.eks. `nettside@alnainvest.no`), ellers
   ryker SPF og meldingene havner i søppelpost.

**På forhåndsvisningen sender skjemaet ikke.** GitHub Pages kjører ikke PHP.
Skjemaet sier fra om det selv i stedet for å late som innsendingen gikk bra.

---

## Hosting

Forhåndsvisningen ligger på **GitHub Pages**, samme oppsett som
`idebolig.ubicu.cloud` og `produce.ubicu.cloud`. Repoet er
`UbicuAS/alnainvest-ny`; `main` er både kilde og det som serveres.

**DNS ligger hos Domeneshop**, ikke hos GitHub — `ubicu.cloud` bruker
navnetjenerne `ns1-3.hyp.net`. Underdomenet trenger én oppføring:

```
alnainvest    CNAME    ubicuas.github.io.
```

Kun den ene oppføringen skal røres. `ubicu.cloud` sine MX-, SPF- og
DMARC-oppføringer er andre oppføringstyper og skal ikke endres.

**Sertifikatet måtte dyttes i gang.** GitHub bestilte det aldri av seg selv —
det sto som «ikke bestilt» i over tre timer etter at DNS slo gjennom, og
`https_enforced` svarte «The certificate does not exist yet». DNS var riktig og
ingen CAA-oppføring blokkerte. Det som løste det, var å **fjerne egendomenet og
sette det inn igjen**:

```bash
echo '{"cname":null}' | gh api -X PUT repos/UbicuAS/alnainvest-ny/pages --input -
echo '{"cname":"alnainvest.ubicu.cloud"}' | gh api -X PUT repos/UbicuAS/alnainvest-ny/pages --input -
gh api -X PUT repos/UbicuAS/alnainvest-ny/pages -F "https_enforced=true"
```

Sertifikatet ble godkjent i løpet av sekunder etterpå. Verdt å huske neste gang
et `ubicu.cloud`-underdomene settes opp.

**En begrensning verdt å kjenne til:** GitHub Pages kan ikke sette egne
HTTP-headere. Ingen CSP, ingen `X-Robots-Tag: noindex` på tjenernivå.
Skjulingen for søkemotorer hviler derfor på metataggen og `robots.txt`, som
begge følger `FORHANDSVISNING`-bryteren. Samme situasjon som de to andre
forhåndsvisningene står i.

## Utlegging på kundens domene

Når kunden har godkjent: se skillen `statisk-side-pa-webhotell` for
framgangsmåten — kartlegging av hostingen, generalprøve i undermappe, backup,
filbytte og rullback på under et minutt, uten å røre DNS eller e-post.

Det som skal legges ut er alt i denne mappa **unntatt** `bygg.py`, `README.md`,
`CNAME`, `.nojekyll`, `.gitignore` og `skjema-config.eksempel.php`.
