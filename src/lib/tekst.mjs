export const esc = (t) =>
  String(t).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;').replaceAll("'", '&#x27;');

export const nr = (i) => String(i).padStart(2, '0');

// Deler en overskrift i linjer som sklir opp én etter én. Linjeskift skrives
// med «|». Delingen gjøres i bygget, ikke i JavaScript, slik at teksten står
// ferdig brutt selv om skriptet aldri kjører.
export const linjer = (tekst) => tekst.split('|').map((b) => b.trim());
