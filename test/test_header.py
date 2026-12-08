"""LA BARRA IN ALTO (8/12/2026): dice sempre dove si è, comprese le finestre aperte sopra la pagina, e ogni pezzo porta dove dice.
Regole controllate in ogni stato:
  - il percorso è la pagina di sotto più le finestre aperte, nell'ordine di apertura;
  - le finestre nel percorso sono esattamente quelle aperte sullo schermo;
  - un solo pezzo attivo, l'ultimo; tutti gli altri si cliccano; niente pezzi vuoti né frecce doppie;
  - Esc e Indietro chiudono l'ultima finestra; un clic su un pezzo chiude quello che sta sopra;
  - i tasti della barra sono accesi quando la loro finestra è aperta."""
import json
from test_percorsi import _demo

FINESTRE = {'cd-screen': None, 'ps-velo': 'si', 'nc-velo': 'si', 'rfp-screen': None, 'ese-screen': None,
            'rf-modal': 'open', 'admin-modal': 'open', 'admin-client-detail': 'open'}


def _stato(pg):
    return pg.js("""(function(){
      var b=document.getElementById('breadcrumb');
      var vis=[].filter.call(b.querySelectorAll('.bc-item, .bc-sep'),function(e){return !e.classList.contains('nv-no')&&e.style.display!=='none'&&getComputedStyle(e).display!=='none'&&e.offsetParent});
      var pezzi=vis.filter(function(e){return e.classList.contains('bc-item')});
      var aperte=%s.filter(function(x){var e=document.getElementById(x[0]);return e&&(x[1]?e.classList.contains(x[1]):!e.classList.contains('off'))}).map(function(x){return x[0]});
      return {percorso:pezzi.map(function(e){return e.textContent.trim()}),
              seq:vis.map(function(e){return e.classList.contains('bc-sep')?'>':'p'}).join(''),
              attivi:pezzi.filter(function(e){return e.classList.contains('bc-active')}).map(function(e){return e.textContent.trim()}),
              link:pezzi.slice(0,-1).every(function(e){return e.classList.contains('bc-link')}),
              finestre:[].map.call(b.querySelectorAll('[data-sopra]'),function(e){return e.getAttribute('data-id')}),
              aperte:aperte, tuttiAttivi:b.querySelectorAll('.bc-active').length,
              adm:document.getElementById('nv-adm').classList.contains('acceso'),
              ese:document.getElementById('nv-ese').classList.contains('acceso'),
              cli:(document.getElementById('nv-cli').textContent||'').trim()};
    })()""" % json.dumps([[k, v] for k, v in FINESTRE.items()]))


def _regole(s, percorso):
    assert s['percorso'] == percorso, (s['percorso'], percorso)
    assert s['attivi'] == [percorso[-1]], s
    assert s['tuttiAttivi'] == 1, 'un solo pezzo acceso, anche tra quelli nascosti'
    assert s['link'], 'ogni pezzo prima dell\'ultimo si clicca'
    assert s['seq'] == '>'.join('p' * len(percorso)), ('niente pezzi vuoti o frecce doppie', s['seq'])
    assert sorted(s['finestre']) == sorted(s['aperte']), ('le finestre nel percorso sono quelle aperte', s['finestre'], s['aperte'])


def _va(pg, percorso, **altro):
    pg.aspetta(250)
    s = _stato(pg)
    _regole(s, percorso)
    for k, v in altro.items():
        assert (v in s[k]) if k == 'cli' else s[k] == v, (k, s[k], v)
    return s


P = ['Sandbox', 'Protocolli']


def test_barra_in_protocolli_con_le_finestre(sandbox):
    pg = sandbox(1920)
    _demo(pg)
    _va(pg, P, adm=False)
    pg.p.click('.cl-r[data-cl-id="Laura Moretti"] .cl-capo')
    _va(pg, P, cli='Laura Moretti')
    # Dettagli, poi Red Flags sopra: due finestre, nell'ordine
    pg.p.click('#cl-scheda [data-dettagli]')
    _va(pg, P + ['Dettagli'])
    assert pg.js("document.querySelector('.nv-cli-b').classList.contains('acceso')")
    pg.p.click('.cd-rf-elenco'); pg.aspetta(300)
    _va(pg, P + ['Dettagli', 'Red Flags'])
    # un clic su "Dettagli" nel percorso chiude Red Flags e resta sui Dettagli
    pg.p.click('#breadcrumb [data-sopra="0"]')
    _va(pg, P + ['Dettagli'])
    # Esc chiude l'ultima, una alla volta; il quadro resta aperto sotto
    pg.p.keyboard.press('Escape')
    _va(pg, P, cli='Laura Moretti')
    assert pg.js("_clAperto") == 'Laura Moretti'
    # grafico e regole: la stessa finestra, il nome cambia con la scheda
    pg.p.click('#pg-apri')
    _va(pg, P + ['Grafico dei protocolli'])
    pg.p.click('[data-ps-tab="regole"]')
    _va(pg, P + ['Regole dei passaggi'])
    pg.p.click('#breadcrumb #nv-l1')
    _va(pg, P)
    assert pg.js("_clAperto") == 'Laura Moretti', 'tornare su Protocolli chiude la finestra, non il quadro'
    # nuovo cliente
    pg.js("ncApri()")
    _va(pg, P + ['Nuovo cliente'])
    pg.p.keyboard.press('Escape')
    _va(pg, P)
    pg.nessun_errore()


def test_barra_tasti_esercizi_e_admin(sandbox):
    pg = sandbox(1920)
    _demo(pg)
    pg.p.click('#nv-ese')
    _va(pg, P + ['Esercizi'], ese=True)
    pg.p.click('#nv-ese')
    _va(pg, P, ese=False)
    pg.js("adminOpen()")
    _va(pg, P + ['Admin'], adm=True)
    pg.p.click('#nv-adm')
    _va(pg, P, adm=False)
    # dall'Admin la scheda di un cliente: un'altra finestra sopra
    pg.js("adminOpen(); adminOpenClient('Laura Moretti')")
    _va(pg, P + ['Admin', 'Laura Moretti'], adm=True)
    pg.p.keyboard.press('Escape')
    _va(pg, P + ['Admin'])
    pg.p.keyboard.press('Escape')
    _va(pg, P)
    pg.nessun_errore()


def test_barra_dentro_open_con_i_dettagli(sandbox):
    pg = sandbox(1920)
    _demo(pg)
    pg.p.click('.cl-r[data-cl-id="Sofia Neri"] .cl-capo')
    pg.p.click('#cl-scheda [data-pt="PR"]')
    pg.p.click('#cl-scheda [data-entra]'); pg.aspetta(2500)
    _va(pg, P + ['Open', 'Sofia Neri'])
    pg.p.click('.nv-cli-b')
    _va(pg, P + ['Open', 'Sofia Neri', 'Dettagli'])
    # clic sul cliente (l'ultimo pezzo della pagina): si chiudono le finestre e si resta in Open
    pg.p.click('#breadcrumb #nv-l3')
    _va(pg, P + ['Open', 'Sofia Neri'])
    assert pg.js("!document.getElementById('duo-screen').classList.contains('off')")
    # Indietro del browser: prima chiude la finestra, poi esce da Open
    pg.p.click('.nv-cli-b')
    _va(pg, P + ['Open', 'Sofia Neri', 'Dettagli'])
    pg.js("history.back()"); pg.aspetta(500)
    _va(pg, P + ['Open', 'Sofia Neri'])
    # "Protocolli" riporta alla pagina Protocolli
    pg.p.click('#breadcrumb #nv-l1'); pg.aspetta(400)
    _va(pg, P)
    assert pg.js("document.getElementById('duo-screen').classList.contains('off')")
    pg.nessun_errore()


def test_barra_ore_riunioni_sandbox(sandbox):
    pg = sandbox(1920)
    pg.js("ingressoOpen()")
    _va(pg, ['Sandbox'])
    pg.js("oreOpen()")
    _va(pg, ['Sandbox', 'Ore'])
    pg.p.click('#breadcrumb #nv-sb'); pg.aspetta(300)
    _va(pg, ['Sandbox'])
    pg.js("riuOpen()")
    _va(pg, ['Sandbox', 'Riunioni'])
    pg.nessun_errore()


def test_barra_coerente_in_ogni_stato(sandbox):
    """Giro lungo: si aprono e chiudono finestre in tanti ordini; a ogni passo valgono le regole della barra."""
    pg = sandbox(960)
    _demo(pg)
    passi = ["_clAperto='Simone Arena';_clPtScelto={id:'Simone Arena',pt:'PR'};clDisegna()", "cdOpen('Simone Arena')", "rfpOpen()",
             "navChiudiUltima()", "eseOpen()", "navChiudiUltima()", "navChiudiUltima()", "pasSchemaApri('grafico')", "adminOpen()",
             "adminOpenClient('Simone Arena')", "navChiudiUltima()", "navChiudiUltima()", "navChiudiUltima()", "ncApri()", "navChiudiUltima()"]
    for p in passi:
        pg.js(p); pg.aspetta(250)
        s = _stato(pg)
        _regole(s, P + [x for x in s['percorso'][2:]])
        assert s['percorso'][:2] == P, s
    assert _stato(pg)['percorso'] == P
    pg.nessun_errore()
