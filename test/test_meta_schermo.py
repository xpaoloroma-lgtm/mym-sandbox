"""A METÀ MONITOR (9/12/2026): la Sandbox si usa con due finestre affiancate su un monitor Full HD.

Una finestra è larga 960 e alta circa 900 (1080 meno barra di Windows e barra del browser).
Si prova anche un po' più stretta e più bassa (940 × 860).

In ogni momento, in ogni pagina e finestra aperta, test/schermo.js controlla cosa si vede:
  - niente scorre di lato e niente esce di lato a metà;
  - nessun testo tagliato senza puntini, nascosto in parte, sovrapposto a un altro o troppo piccolo (sotto 8px);
  - ogni tasto si vede tutto, si prende (nessuno gli sta sopra) e non è troppo piccolo per il mouse (sotto 18px).
In più le cose che servono subito si vedono senza scorrere, e la barra in alto non si accavalla mai.
I limiti (8px, 18px) sono scelte, non misure."""
import json
import os
import pytest
from test_percorsi import _demo
from test_crescita import _pesante

FINESTRE = [(960, 900), (940, 860)]
CONTROLLO = open(os.path.join(os.path.dirname(__file__), 'schermo.js')).read()


def _guarda(pg, dove):
    """controlla lo schermo così com'è adesso; i problemi trovati fanno fallire la prova, con il momento in cui sono comparsi"""
    pg.aspetta(350)
    pg.js(CONTROLLO)
    pb = pg.js("__controllaSchermo()")
    assert pb == [], '%s: %s' % (dove, '\n'.join('%s | %s | %s' % (x['tipo'], x['dove'], x['cosa']) for x in pb[:15]))


def _barra_libera(pg, dove):
    """il percorso a sinistra e i tasti a destra non si toccano, e stanno su una riga dentro la finestra"""
    r = pg.js("""(function(){var b=document.getElementById('breadcrumb'),d=document.querySelector('#main-header .hdr-right, #nv-destra, .nv-destra');
      var pezzi=[].filter.call(b.querySelectorAll('.bc-item,.bc-sep'),function(e){return e.offsetParent&&getComputedStyle(e).display!=='none'});
      var destra=[].filter.call(document.querySelectorAll('#main-header .nv-sempre, #nv-cli > *'),function(e){return e.offsetParent});
      var fine=Math.max.apply(null,[0].concat(pezzi.map(function(e){return e.getBoundingClientRect().right})));
      var inizio=Math.min.apply(null,[innerWidth].concat(destra.map(function(e){return e.getBoundingClientRect().left})));
      var righe={}; pezzi.forEach(function(e){var q=e.getBoundingClientRect();righe[Math.round((q.top+q.bottom)/2/14)]=1});
      var tagliati=pezzi.filter(function(e){return e.scrollWidth>e.clientWidth+1||e.getBoundingClientRect().right>b.getBoundingClientRect().right+1}).map(function(e){return e.textContent});
      return [fine, inizio, Object.keys(righe).length, Math.max.apply(null,[0].concat(destra.map(function(e){return e.getBoundingClientRect().right}))), innerWidth, tagliati]})()""")
    assert r[5] == [], '%s: nel percorso ci sono pezzi tagliati: %s' % (dove, r[5])
    assert r[0] <= r[1] - 8, '%s: il percorso (fino a %d) tocca i tasti a destra (da %d)' % (dove, r[0], r[1])
    assert r[2] <= 1, '%s: il percorso va a capo' % dove
    assert r[3] <= r[4], '%s: i tasti a destra escono dalla finestra' % dove


def _nel_campo(pg, sel, dove):
    """un elemento importante si vede tutto senza scorrere"""
    r = pg.js("(function(){var e=document.querySelector(%s); if(!e||!e.offsetParent) return null; var r=e.getBoundingClientRect(); return [r.left,r.top,r.right,r.bottom,innerWidth,innerHeight]})()" % json.dumps(sel))
    assert r, '%s: %s non si vede' % (dove, sel)
    assert r[0] >= 0 and r[1] >= 0 and r[2] <= r[4] and r[3] <= r[5], '%s: %s esce dalla finestra %s' % (dove, sel, r)


def _quadro(pg, cid):
    pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna()" % (json.dumps(cid), json.dumps(cid)))


@pytest.mark.parametrize('w,h', FINESTRE)
def test_protocolli_in_ogni_momento(sandbox, w, h):
    pg = sandbox(w, altezza=h)
    _demo(pg)
    _guarda(pg, 'Protocolli senza cliente')
    _barra_libera(pg, 'Protocolli')
    for cid in ('Laura Moretti', 'Pietro Rinaldi', 'Ilaria Conte', 'Emma Valli', 'Ivo Mancini', 'Giorgia Ferrara', 'Marco Pellegrini'):
        _quadro(pg, cid)
        _guarda(pg, 'quadro di ' + cid)
        for sel in ('#cl-scheda [data-entra]', '#cl-scheda [data-cambia]', '#cl-scheda [data-dettagli]'):
            if pg.js("!!document.querySelector(%s)" % json.dumps(sel)):
                _nel_campo(pg, sel, 'quadro di ' + cid)
    _quadro(pg, 'Laura Moretti')
    pg.p.click('#cl-scheda [data-cambia]')
    _guarda(pg, 'cambio di protocollo aperto')
    pg.p.click('#cl-scheda [data-pas-a="move"]')
    _guarda(pg, 'cambio con la destinazione scelta')
    _nel_campo(pg, '#cl-scheda [data-pas-manda]', 'cambio')
    pg.js("_pasApre=null;clDisegna()")
    pg.p.click('#pr-barra .proto-card-grid-rifare .rifare-header')
    _guarda(pg, 'schede da rifare aperte')
    pg.js("gridRifareToggle && document.getElementById('proto-grid-rifare').classList.remove('expanded')")
    for tab in ('grafico', 'regole'):
        pg.js("pasSchemaApri(%s)" % json.dumps(tab))
        _guarda(pg, 'finestra ' + tab); _barra_libera(pg, tab)
        _nel_campo(pg, '#ps-box .ps-x', tab)
    pg.js("pasSchemaChiudi(); ncApri()")
    _guarda(pg, 'nuovo cliente')
    pg.js("ncChiudi()")
    pg.nessun_errore()


@pytest.mark.parametrize('w,h', FINESTRE)
def test_dettagli_red_flag_esercizi_admin(sandbox, w, h):
    pg = sandbox(w, altezza=h)
    _demo(pg)
    _quadro(pg, 'Pietro Rinaldi')
    pg.p.click('#cl-scheda [data-dettagli]')
    _guarda(pg, 'Dettagli'); _barra_libera(pg, 'Dettagli')
    _nel_campo(pg, '#cd-testa .cd3-x', 'Dettagli')
    pg.js("[].forEach.call(document.querySelectorAll('#cd-per .cd3-p:not(.aperto) .cd3-ph'),function(b){b.click()})")
    _guarda(pg, 'Dettagli con tutti i periodi aperti')
    pg.js("document.querySelector('[data-cd-mod]').click()")
    _guarda(pg, 'Dettagli con le schede delle red flag')
    pg.p.click('.cd-rf-elenco')
    _guarda(pg, 'Red Flags sopra i Dettagli'); _barra_libera(pg, 'Red Flags sopra i Dettagli')
    pg.p.keyboard.press('Escape'); pg.p.keyboard.press('Escape')
    pg.p.click('#nv-ese')
    _guarda(pg, 'Esercizi')
    pg.p.click('#nv-ese')
    pg.js("adminOpen()")
    _guarda(pg, 'Admin')
    pg.js("adminOpenClient('Laura Moretti')")
    _guarda(pg, 'Admin, scheda del cliente')
    pg.nessun_errore()


@pytest.mark.parametrize('w,h', FINESTRE)
def test_tanta_storia_a_meta_monitor(sandbox, w, h):
    """Il cliente con tre anni di storia e otto red flag: quadro, Dettagli e Admin restano leggibili."""
    pg = sandbox(w, altezza=h)
    _pesante(pg)
    _quadro(pg, 'Giulia Santoro')
    _guarda(pg, 'quadro con tanta storia')
    _nel_campo(pg, '#cl-scheda [data-entra]', 'quadro con tanta storia')
    pg.js("cdOpen('Giulia Santoro')")
    _guarda(pg, 'Dettagli con tanta storia')
    pg.js("cdClose(); adminOpen()")
    _guarda(pg, 'Admin con tanti clienti')
    pg.nessun_errore()


PROTO = ('open', 'self', 'load', 'move', 'grid')


@pytest.mark.parametrize('proto', PROTO)
@pytest.mark.parametrize('w,h', FINESTRE)
def test_dentro_ogni_protocollo(sandbox, w, h, proto):
    """Dentro il protocollo, con lo storico aperto e con i Dettagli aperti dallo storico."""
    from test_storici import _entra, _storico
    pg = sandbox(w, altezza=h)
    _demo(pg)
    cid = _entra(pg, proto)
    _guarda(pg, proto)
    _barra_libera(pg, proto)
    fr, dove = _storico(pg, proto)
    _guarda(pg, proto + ' con lo storico aperto')
    fr.click(dove + ' .sto-cli'); pg.aspetta(500)
    _guarda(pg, proto + ', Dettagli dallo storico'); _barra_libera(pg, proto + ', Dettagli')
    pg.nessun_errore()


@pytest.mark.parametrize('w,h', FINESTRE)
def test_open_con_due_clienti(sandbox, w, h):
    pg = sandbox(w, altezza=h)
    _demo(pg)
    pg.js("_clAperto='Laura Moretti'; _clPtScelto={id:'Laura Moretti',pt:'PR'}; clEntra('Laura Moretti')"); pg.aspetta(3500)
    pg.js("duoScegli(-1)"); pg.aspetta(1000)
    _guarda(pg, 'Open, scelta del secondo cliente')
    pg.js("(()=>{var b=[].slice.call(document.querySelectorAll('#duo-velo button, #duo-velo [onclick]')).filter(e=>/Davide Orlandi/.test(e.textContent))[0]; if(b) b.click();})()")
    pg.aspetta(3500)
    _guarda(pg, 'Open con due clienti')
    _barra_libera(pg, 'Open con due clienti')
    pg.nessun_errore()


@pytest.mark.parametrize('w,h', FINESTRE)
def test_sandbox_ore_riunioni(sandbox, w, h):
    pg = sandbox(w, altezza=h)
    pg.js("ingressoOpen()")
    _guarda(pg, 'Sandbox')
    for apri, chiudi, nome in (("oreOpen()", "oreClose()", 'Ore'), ("riuOpen()", "riuClose()", 'Riunioni')):
        pg.js(apri); _guarda(pg, nome); _barra_libera(pg, nome); pg.js(chiudi)
    pg.nessun_errore()


@pytest.mark.parametrize('w,h', FINESTRE)
def test_altri_momenti(sandbox, w, h):
    """Filtri, ricerca, cliente nuovo con la scelta del primo protocollo, password, red flag da accendere, elenco in fondo."""
    pg = sandbox(w, altezza=h)
    _demo(pg)
    for f in ('load', 'open', 'move', 'grid'):
        pg.js("(function(){var b=[].filter.call(document.querySelectorAll('.cl-f'),function(x){return x.textContent.trim().toLowerCase()===%s})[0]; if(b) b.click();})()" % json.dumps(f))
        _guarda(pg, 'filtro ' + f)
    pg.js("(function(){var b=[].filter.call(document.querySelectorAll('.cl-f'),function(x){return /tutti/i.test(x.textContent)})[0]; if(b) b.click();})()")
    pg.p.fill('#cl-cerca', 'ma')
    _guarda(pg, 'ricerca')
    pg.p.fill('#cl-cerca', '')
    pg.js("(function(){var l=document.querySelector('#cl-lista, .cl-lista'); if(l) l.scrollTop=l.scrollHeight;})()")
    _guarda(pg, 'elenco in fondo')
    _quadro(pg, 'Marco Pellegrini')
    _guarda(pg, 'cliente nuovo, scelta del primo protocollo')
    pg.js("adminPwOpen()")
    _guarda(pg, 'domanda della password Admin')
    pg.js("adminPwClose(); rfChiedi(true,function(){},'Diabete \\u00b7 Davide Orlandi')")
    _guarda(pg, 'accendere una red flag')
    pg.js("adminPwClose()")
    pg.nessun_errore()


def test_il_controllo_vede_i_problemi(sandbox):
    """Il controllo stesso va provato: con problemi messi apposta li deve trovare tutti."""
    pg = sandbox(960, altezza=900)
    _demo(pg)
    pg.js("""(function(){var z=document.createElement('div'); z.id='prova-rotta'; z.style.cssText='position:fixed;left:200px;top:300px;z-index:99999;background:#000;width:400px;height:200px';
      z.innerHTML='<span style="position:absolute;left:0;top:0;font-size:12px;color:#fff">testo sotto un altro</span>'
        +'<span style="position:absolute;left:4px;top:2px;font-size:12px;color:#fff">testo sopra un altro</span>'
        +'<button style="position:absolute;left:40px;top:60px;width:10px;height:10px;padding:0">x</button>'
        +'<span style="position:absolute;left:60px;top:90px;font-size:6px;color:#fff">piccolissimo</span>'
        +'<div style="position:absolute;left:100px;top:120px;width:40px;overflow:hidden;white-space:nowrap;font-size:12px;color:#fff">tagliato senza puntini</div>'
        +'<button style="position:absolute;left:380px;top:150px;width:120px;height:24px">esce di lato</button>';
      document.body.appendChild(z); document.body.style.minWidth='1200px';})()""")
    pg.js(CONTROLLO)
    tipi = set(x['tipo'] for x in pg.js("__controllaSchermo()"))
    for t in ('scorre di lato', 'testi sovrapposti', 'tasto piccolo', 'testo piccolo', 'testo tagliato'):
        assert t in tipi, (t, tipi)
