/* =========================================================================
   Alna Invest AS — sideskript
   Ingen rammeverk, ingen sporing. Alt er progressiv forbedring: siden
   fungerer fullt ut uten JavaScript.
   ========================================================================= */
(function () {
  'use strict';

  var rolig = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* --- Toppfelt: krymper og bytter farge når man ruller ------------------ */
  var topp = document.querySelector('.topp');
  if (topp) {
    var terskel = topp.classList.contains('topp--paa-bilde') ? 80 : 24;
    var ventende = false;

    var oppdaterTopp = function () {
      topp.classList.toggle('er-krympet', window.scrollY > terskel);
      ventende = false;
    };

    window.addEventListener(
      'scroll',
      function () {
        if (!ventende) {
          ventende = true;
          window.requestAnimationFrame(oppdaterTopp);
        }
      },
      { passive: true }
    );
    oppdaterTopp();
  }

  /* --- Mobilmeny -------------------------------------------------------- */
  var luke = document.querySelector('.luke');
  var mobilmeny = document.getElementById('mobilmeny');

  if (luke && mobilmeny) {
    var settMeny = function (apen) {
      luke.setAttribute('aria-expanded', String(apen));
      mobilmeny.classList.toggle('er-apen', apen);
      document.body.style.overflow = apen ? 'hidden' : '';
      luke.setAttribute('aria-label', apen ? 'Lukk menyen' : 'Åpne menyen');
    };

    luke.addEventListener('click', function () {
      settMeny(luke.getAttribute('aria-expanded') !== 'true');
    });

    mobilmeny.addEventListener('click', function (e) {
      if (e.target.closest('a')) {
        settMeny(false);
      }
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && luke.getAttribute('aria-expanded') === 'true') {
        settMeny(false);
        luke.focus();
      }
    });

    // Bredder over mobilbruddet skal aldri stå igjen med låst rulling
    window.matchMedia('(min-width: 1000px)').addEventListener('change', function (e) {
      if (e.matches) {
        settMeny(false);
      }
    });
  }

  /* --- Innsig ved rulling ----------------------------------------------- */
  var elementer = document.querySelectorAll('.sig');

  if (!elementer.length) {
    // ingenting å gjøre
  } else if (rolig || !('IntersectionObserver' in window)) {
    elementer.forEach(function (el) {
      el.classList.add('er-inne');
    });
  } else {
    var speider = new IntersectionObserver(
      function (poster) {
        poster.forEach(function (post) {
          if (post.isIntersecting) {
            post.target.classList.add('er-inne');
            speider.unobserve(post.target);
          }
        });
      },
      { rootMargin: '0px 0px -8% 0px', threshold: 0.08 }
    );
    elementer.forEach(function (el) {
      speider.observe(el);
    });
  }

  /* --- Bildeforhåndsvisning i den redaksjonelle indeksen ----------------
     Bildet følger musa over radene. Kun for ekte pekere — på berøring er
     raden nok, og der er bildet allerede skjult i CSS. */
  var finPeker = window.matchMedia('(hover: hover) and (pointer: fine)');

  if (!rolig && finPeker.matches) {
    document.querySelectorAll('[data-indeks]').forEach(function (indeks) {
      var rute = indeks.querySelector('.indeks__forhandsvis');
      var bilde = rute && rute.querySelector('img');
      if (!rute || !bilde) return;

      var x = 0;
      var y = 0;
      var tegner = false;

      var tegn = function () {
        rute.style.translate = x + 'px ' + y + 'px';
        tegner = false;
      };

      indeks.addEventListener('pointermove', function (e) {
        var rad = e.target.closest('.indeks__rad');
        if (!rad) return;

        var boks = indeks.getBoundingClientRect();
        x = e.clientX - boks.left;
        y = e.clientY - boks.top;

        if (!tegner) {
          tegner = true;
          window.requestAnimationFrame(tegn);
        }

        var kilde = rad.getAttribute('data-bilde');
        if (kilde && bilde.getAttribute('src') !== kilde) {
          bilde.setAttribute('src', kilde);
        }
        rute.classList.add('er-synlig');
      });

      indeks.addEventListener('pointerleave', function () {
        rute.classList.remove('er-synlig');
      });
    });
  }

  /* --- Vannrett galleri --------------------------------------------------- */
  document.querySelectorAll('[data-galleri]').forEach(function (galleri) {
    var styring = galleri.parentElement.querySelector('.galleristyring');
    if (!styring) return;

    var knapper = styring.querySelectorAll('[data-rull]');

    var steg = function () {
      var forste = galleri.firstElementChild;
      if (!forste) return galleri.clientWidth * 0.8;
      var gap = parseFloat(getComputedStyle(galleri).columnGap) || 0;
      return forste.getBoundingClientRect().width + gap;
    };

    knapper.forEach(function (knapp) {
      knapp.addEventListener('click', function () {
        galleri.scrollBy({
          left: steg() * parseInt(knapp.getAttribute('data-rull'), 10),
          behavior: rolig ? 'auto' : 'smooth'
        });
      });
    });

    // Gråt ut knappene når man står i hver ende
    var oppdater = function () {
      var maks = galleri.scrollWidth - galleri.clientWidth - 2;
      knapper[0].disabled = galleri.scrollLeft <= 2;
      knapper[1].disabled = galleri.scrollLeft >= maks;
    };

    galleri.addEventListener('scroll', oppdater, { passive: true });
    window.addEventListener('resize', oppdater, { passive: true });
    oppdater();
  });

  /* --- Nøkkeltall teller opp -------------------------------------------- */
  var tall = document.querySelectorAll('[data-tell]');

  if (tall.length && !rolig && 'IntersectionObserver' in window) {
    var tellSpeider = new IntersectionObserver(
      function (poster) {
        poster.forEach(function (post) {
          if (!post.isIntersecting) return;
          tellSpeider.unobserve(post.target);

          var el = post.target;
          var mal = parseInt(el.getAttribute('data-tell'), 10);
          var foran = el.getAttribute('data-foran') || '';
          var bak = el.getAttribute('data-bak') || '';
          if (isNaN(mal)) return;

          var start = null;
          var varighet = 1100;

          var steg = function (na) {
            if (start === null) start = na;
            var p = Math.min((na - start) / varighet, 1);
            var lettet = 1 - Math.pow(1 - p, 3);
            el.textContent = foran + Math.round(mal * lettet) + bak;
            if (p < 1) window.requestAnimationFrame(steg);
          };

          window.requestAnimationFrame(steg);
        });
      },
      { threshold: 0.5 }
    );

    tall.forEach(function (el) {
      tellSpeider.observe(el);
    });
  }

  /* --- Kontaktskjema ----------------------------------------------------- */
  var skjema = document.getElementById('kontaktskjema');

  if (skjema) {
    var lastet = Date.now();
    var svarfelt = skjema.querySelector('.skjema__svar');
    var sendknapp = skjema.querySelector('button[type="submit"]');
    var opprinneligTekst = sendknapp ? sendknapp.textContent : '';

    var visSvar = function (tekst, ok) {
      if (!svarfelt) return;
      svarfelt.textContent = tekst;
      svarfelt.className =
        'skjema__svar er-synlig ' + (ok ? 'er-ok' : 'er-feil');
      svarfelt.setAttribute('role', ok ? 'status' : 'alert');
    };

    skjema.addEventListener('submit', function (e) {
      e.preventDefault();

      // På forhåndsvisningen finnes ingen PHP-tolker, så skjemaet kan ikke
      // sende. Vi sier det rett ut i stedet for å late som det gikk bra.
      if (skjema.hasAttribute('data-forhandsvisning')) {
        visSvar(
          'Dette er en forhåndsvisning — skjemaet sender først når siden er ' +
            'lagt ut på alnainvest.no. Ring 93 84 86 99 eller send e-post til ' +
            'eiendom@alnainvest.no i mellomtiden.',
          false
        );
        return;
      }

      if (sendknapp) {
        sendknapp.disabled = true;
        sendknapp.textContent = 'Sender …';
      }

      var data = {};
      new FormData(skjema).forEach(function (verdi, navn) {
        data[navn] = verdi;
      });
      data.ms = Date.now() - lastet;

      var token = skjema.querySelector('[name="cf-turnstile-response"]');
      data.turnstile = token ? token.value : '';

      fetch(skjema.getAttribute('action'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
      })
        .then(function (r) {
          return r.json().then(function (j) {
            return { status: r.status, kropp: j };
          });
        })
        .then(function (res) {
          var ok = res.kropp && res.kropp.ok === true;
          visSvar(
            (res.kropp && res.kropp.melding) ||
              'Noe gikk galt. Ring oss gjerne på 93 84 86 99.',
            ok
          );
          if (ok) {
            skjema.reset();
            if (window.turnstile) window.turnstile.reset();
          }
        })
        .catch(function () {
          visSvar(
            'Vi fikk ikke kontakt med serveren. Send e-post til eiendom@alnainvest.no, eller ring 93 84 86 99.',
            false
          );
        })
        .finally(function () {
          if (sendknapp) {
            sendknapp.disabled = false;
            sendknapp.textContent = opprinneligTekst;
          }
        });
    });
  }

  /* --- Årstall i bunnfeltet --------------------------------------------- */
  var aar = document.getElementById('aarstall');
  if (aar) {
    aar.textContent = String(new Date().getFullYear());
  }
})();
