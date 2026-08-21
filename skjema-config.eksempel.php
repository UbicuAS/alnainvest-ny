<?php
/**
 * Eksempel på konfigurasjon for kontaktskjemaet på alnainvest.no.
 *
 * SLIK BRUKES DEN
 *   1. Kopier fila til webhotellet som  skjema-config.php
 *   2. Legg den ETT NIVÅ OVER webroten — altså utenfor /www (eller /public_html).
 *      Da kan den aldri serveres ut, uansett hvordan webserveren er satt opp.
 *   3. Fyll inn de ekte verdiene under.
 *
 * Denne eksempelfila skal ALDRI inneholde ekte nøkler.
 */

declare(strict_types=1);

return [
    // Hvem henvendelsene skal sendes til.
    'mottaker' => 'eiendom@alnainvest.no',

    // Avsenderadresse. Må ligge på alnainvest.no for å passere SPF/DKIM,
    // ellers havner meldingene i søppelpost. Opprett gjerne en egen postkasse
    // eller alias, f.eks. nettside@alnainvest.no.
    'avsender' => 'nettside@alnainvest.no',

    // Hemmelig nøkkel fra Cloudflare Turnstile (dash.cloudflare.com → Turnstile).
    // Nettstedsnøkkelen (site key) hører hjemme i HTML-en, på kontaktsiden —
    // se data-sitekey i kontakt/index.html og i bygg.py.
    'turnstile_secret' => 'BYTT_MEG',

    // Hvor rate-limiting-tellerne lagres. Må ligge utenfor webroten.
    'loggmappe' => __DIR__ . '/skjema-logg',

    // Hvor mange innsendinger samme IP-adresse får gjøre per time.
    'maks_per_time' => 5,
];
