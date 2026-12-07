"""Cose che valgono in tutta la Sandbox."""
import pytest
from conftest import LARGHEZZE


@pytest.mark.parametrize('file', ['self.html', 'load.html', 'move.html', 'esercizi.html'])
@pytest.mark.parametrize('larghezza', LARGHEZZE)
def test_la_pagina_si_apre_senza_errori(apri, file, larghezza):
    pg = apri(file, larghezza)
    pg.nessun_errore()
    assert pg.js("document.documentElement.scrollWidth <= innerWidth + 1"), 'la pagina esce di lato'


@pytest.mark.parametrize('larghezza', LARGHEZZE)
def test_la_sandbox_si_apre_senza_errori(sandbox, larghezza):
    pg = sandbox(larghezza)
    pg.nessun_errore()


@pytest.mark.parametrize('file', ['self.html', 'load.html', 'index.html'])
def test_ombra_del_testo_luce_unica(apri, file):
    """5/12: luce in alto a sinistra; il nome sta alto (6 px), il resto basso (2 px); 40% più leggera (0,39)."""
    pg = apri(file, sessione=(file == 'index.html'))
    assert pg.js("ombraFissa(4.6)") == '6px 6px 2px rgba(0,0,0,0.39)'
    for h in (6.1, 3, 2.3):
        assert pg.js("ombraFissa(%s)" % h) == '2px 2px 0.7px rgba(0,0,0,0.39)'


def test_grana_ridotta(apri):
    pg = apri('self.html')
    assert pg.js("getComputedStyle(document.documentElement).getPropertyValue('--grana').trim()") == '0.042'


# ── BARRA IN ALTO, ZONA DI DESTRA (6/12) ──
import json


def _vis(pg):
    return pg.js("""[].filter.call(document.querySelectorAll('header .header-right > *'),function(e){var r=e.getBoundingClientRect();return r.width>0&&r.height>0}).map(function(e){return e.id})""")


def _demo(pg):
    pg.js("window.MYM_DEMO=true; _csList=demoGenera(); ingressoClose(); csOpen()"); pg.aspetta(800)
    return pg.js("_csList.filter(function(c){return rfActiveFlagsForClient(c.id).length && ((c.state&&csCurrentProto(c))||'open')==='open'})[0].id")


@pytest.mark.parametrize('larghezza', (1920, 960))
def test_barra_senza_cliente_solo_strumenti(sandbox, larghezza):
    """Senza un cliente in mano a destra ci sono solo Esercizi, Admin e l'etichetta demo: niente Red Flags fisso, niente + cliente."""
    pg = sandbox(larghezza)
    _demo(pg)
    assert _vis(pg) == ['nv-ese', 'nv-adm', 'demo-btn']
    for f in ("oreOpen()", "navVai('sandbox'); riuOpen()"):
        pg.js(f); pg.aspetta(900)
        assert _vis(pg) == ['nv-ese', 'nv-adm', 'demo-btn']
    assert pg.js("document.getElementById('demo-btn').textContent") == 'demo'
    pg.nessun_errore()


def test_barra_cliente_scelto_in_protocolli(sandbox):
    pg = sandbox(960)
    cid = _demo(pg)
    pg.js("_clAperto=%s; clDisegna()" % json.dumps(cid)); pg.aspetta(400)
    assert _vis(pg)[0] == 'nv-cli'
    t = pg.js("document.querySelector('.nv-cli-b').textContent")
    assert cid in t, 'in Protocolli la zona dice di quale cliente si tratta'


@pytest.mark.parametrize('larghezza', (1920, 960))
def test_barra_dentro_open_cliente_con_red_flag(sandbox, larghezza):
    pg = sandbox(larghezza)
    cid = _demo(pg)
    nomi = pg.js("rfActiveFlagsForClient(%s).map(function(f){return f.name})" % json.dumps(cid))
    pg.js("_clAperto=%s; _clPtScelto={id:%s,pt:'PR'}; clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid))); pg.aspetta(3000)
    assert _vis(pg) == ['nv-cli', 'nv-ese', 'nv-adm', 'demo-btn']
    assert 'con PR' in pg.js("document.getElementById('nv-cli').textContent")
    b = pg.p.query_selector('.nv-cli-b'); assert 'rf' in b.get_attribute('class')
    assert all(n in b.get_attribute('title') for n in nomi)
    # tutto sta nella barra senza sovrapporsi
    sov = pg.js("""(function(){var a=document.getElementById('breadcrumb').getBoundingClientRect(), z=document.getElementById('nv-cli').getBoundingClientRect(); return a.right <= z.left + 1})()""")
    assert sov, 'il percorso finisce sotto la zona del cliente'
    pg.nessun_errore()


def test_dettagli_del_cliente_dalla_barra(sandbox):
    """Clic sulla zona del cliente: si aprono i suoi Dettagli sopra il protocollo; un altro clic richiude; da lì l'elenco delle red flag."""
    pg = sandbox(960)
    cid = _demo(pg)
    pg.js("_clAperto=%s; _clPtScelto={id:%s,pt:'PR'}; clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid))); pg.aspetta(3000)
    pg.p.click('.nv-cli-b'); pg.aspetta(600)
    assert pg.js("!document.getElementById('cd-screen').classList.contains('off')")
    assert pg.js("document.elementFromPoint(480,400).closest('#cd-screen')!==null"), 'i Dettagli devono stare sopra Open'
    assert pg.js("document.getElementById('nv-fine').textContent") == 'Dettagli'
    pg.p.click('.cd-rf-elenco'); pg.aspetta(500)
    assert pg.js("document.elementFromPoint(480,400).closest('#rfp-screen')!==null"), 'l\'elenco delle red flag si apre sopra i Dettagli'
    pg.js("rfpClose()"); pg.aspetta(200)
    pg.p.click('.nv-cli-b'); pg.aspetta(400)
    assert pg.js("document.getElementById('cd-screen').classList.contains('off')")
    pg.nessun_errore()


@pytest.mark.parametrize('proto,quale', [('self', 'Self'), ('load', 'Load'), ('move', 'Move')])
def test_barra_dentro_self_load_move(sandbox, proto, quale):
    pg = sandbox(960)
    _demo(pg)
    cid = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)===%s})[0].id" % json.dumps(proto))
    pg.js("_clPtScelto={id:%s,pt:'PR'}; _clAperto=%s; clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid))); pg.aspetta(2500)
    assert _vis(pg) == ['nv-cli', 'nv-ese', 'nv-adm', 'demo-btn']
    pg.p.click('.nv-cli-b'); pg.aspetta(600)
    assert pg.js("document.elementFromPoint(480,400).closest('#cd-screen')!==null"), 'i Dettagli devono stare sopra ' + quale
    pg.nessun_errore()


def test_due_clienti_una_zona_per_cliente(sandbox):
    pg = sandbox(960)
    cid = _demo(pg)
    pg.js("_clAperto=%s; _clPtScelto={id:%s,pt:'PR'}; clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid))); pg.aspetta(3000)
    pg.js("duoScegli(-1)"); pg.aspetta(1200)
    pg.js("(()=>{var b=[].slice.call(document.querySelectorAll('#duo-velo button, #duo-velo [onclick]')).filter(e=>/Davide Orlandi/.test(e.textContent))[0]; if(b) b.click();})()")
    pg.aspetta(3000)
    assert pg.js("document.querySelectorAll('.nv-cli-b').length") == 2
    for f in [x for x in pg.p.frames if 'pannello=' in x.url]:
        assert f.evaluate("[].every.call(document.querySelectorAll('.pan-rf'),function(e){return getComputedStyle(e).display==='none'})"), 'le red flag stanno solo nella barra'
    pg.nessun_errore()


@pytest.mark.parametrize('larghezza', (1920, 1600, 960))
def test_protocolli_scheda_cliente_sotto_la_griglia(sandbox, larghezza):
    """7/12: la scheda del cliente aperto sta sotto la griglia anche a schermo intero, mai da sola in una colonna a destra."""
    pg = sandbox(larghezza)
    cid = _demo(pg)
    pg.js("_clAperto=%s; clDisegna()" % json.dumps(cid)); pg.aspetta(800)
    m = pg.js("(function(){var r=document.getElementById('mappa').getBoundingClientRect();return [r.left,r.right,r.bottom]})()")
    c = pg.js("(function(){var r=document.getElementById('cl-scheda').getBoundingClientRect();return [r.left,r.right,r.top,r.bottom]})()")
    assert c[2] >= m[2], 'la scheda sta sotto la griglia'
    assert abs(c[0] - m[0]) < 2 and abs(c[1] - m[1]) < 2, 'larga quanto la griglia'
    if larghezza == 1920:
        assert c[3] <= 1000, 'a schermo intero ci sta tutta senza scorrere'
    pg.nessun_errore()
