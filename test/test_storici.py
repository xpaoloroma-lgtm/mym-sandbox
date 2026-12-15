"""GLI STORICI (8/12/2026): una logica sola in Open, Self, Load, Move, Grid e nei Dettagli.

- Stesso disegno: il PERIODO (protocollo · dal → al · durata · sedute · con chi, un clic lo apre) e il FATTO (Storico.riga).
- Stesso comportamento: colonna a scomparsa a destra, sotto la barra in alto; il periodo di adesso aperto, gli altri chiusi.
- In cima il nome del cliente: apre i Dettagli. La barra in alto non ha più il tasto Dettagli.
- Cosa va dove: Dettagli = tutti i periodi con i fatti del percorso; storico di un protocollo = i periodi in quel protocollo,
  con i fatti del percorso e quelli del lavoro di quel protocollo (Open: avanzamenti e variazioni). Le sedute non si elencano."""
import json
import pytest
from test_percorsi import _demo, _cli

PROTO = ('open', 'self', 'load', 'move', 'grid')


def _entra(pg, proto, cid=None):
    cid = cid or pg.js("(_csList.filter(function(c){return c.state&&csCurrentProto(c)===%s&&clStato(c).k==='attivo'})[0]||{}).id" % json.dumps(proto))
    assert cid, proto
    pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna();clEntra(%s)" % ((json.dumps(cid),) * 3))
    pg.aspetta(4000)
    return cid


def _storico(pg, proto):
    """la pagina (o la cornice) con lo storico del protocollo, già aperto; e dove sta dentro"""
    if proto == 'grid':
        # in Grid la domanda sulla seduta arriva 5 secondi dopo l'ingresso: si aspetta e si risponde "Solo consultazione"
        for _ in range(16):
            if pg.js("document.getElementById('session-auto-splash').classList.contains('open')"): break
            pg.aspetta(500)
        pg.js("(function(){var s=document.getElementById('session-auto-splash'); if(s&&s.classList.contains('open')&&window.sessionAutoSkip) sessionAutoSkip();})()"); pg.aspetta(300)
        pg.js("(function(){var b=[].filter.call(document.querySelectorAll('button'),function(x){return /consultazione/i.test(x.textContent)&&x.offsetParent})[0]; if(b) b.click(); document.getElementById('grid-tl-panel').classList.add('sto-aperto')})()")
        pg.aspetta(400)
        return pg.p.main_frame, '#grid-tl-content'
    for fr in pg.p.frames:
        try:
            if fr.evaluate("!!document.querySelector('#tl-content .sto-box')"):
                fr.evaluate("(function(){var b=[].filter.call(document.querySelectorAll('button'),function(x){return /consultazione/i.test(x.textContent)&&x.offsetParent})[0]; if(b) b.click(); if(window.stoImponi) stoImponi(true); else document.getElementById('tl-panel').classList.add('sto-aperto')})()")
                pg.aspetta(400)
                return fr, '#tl-content'
        except Exception:
            pass
    raise AssertionError('nessuno storico in ' + proto)


@pytest.mark.parametrize('proto', PROTO)
def test_ogni_protocollo_ha_lo_stesso_storico(sandbox, proto):
    pg = sandbox(960)
    _demo(pg)
    cid = _entra(pg, proto)
    fr, dove = _storico(pg, proto)
    q = lambda js: fr.evaluate(js.replace('ROOT', dove))
    assert q("document.querySelector('ROOT .sto-cli b').textContent") == cid, 'in cima il cliente'
    per = pg.js("Storico.periodi(%s).filter(function(p){return p.proto===%s})" % (_cli(pg, cid), json.dumps(proto)))
    assert q("document.querySelectorAll('ROOT .cd3-p').length") == len(per), 'un periodo per tratto in questo protocollo'
    assert q("[].every.call(document.querySelectorAll('ROOT .cd3-ph b'),function(b){return b.textContent===%s})" % json.dumps(pg.js("CL_NOME[%s]" % json.dumps(proto))))
    assert q("document.querySelector('ROOT .cd3-p').classList.contains('ora') && document.querySelector('ROOT .cd3-p').classList.contains('aperto')")
    assert q("document.querySelectorAll('ROOT .cd3-p.aperto').length") == 1, 'il periodo di adesso aperto, gli altri chiusi'
    assert q("parseInt(document.querySelector('ROOT .cd3-p.ora .cd3-s').textContent)||0") == per[0]['sedute']
    assert q("document.querySelectorAll('ROOT .sto-seduta, ROOT .sto-num, ROOT .sto-mese').length") == 0, 'niente sedute una per una, niente numeri a parte'
    # la colonna parte sotto la barra in alto, a destra, come negli altri protocolli
    pos = q("(function(){var p=document.querySelector('ROOT').closest('#tl-panel, #grid-tl-panel').getBoundingClientRect();return [Math.round(p.right), Math.round(p.width)]})()")
    if proto == 'move':   # 15/12: in Move lo storico è la quarta colonna della pagina, non una colonna a scomparsa
        assert q("document.querySelector('ROOT').closest('#tl-panel').parentNode.tagName") == 'MAIN'
    else:
        assert pos[1] in range(280, 320), pos
    if proto in ('grid',):
        assert pg.js("document.getElementById('grid-tl-panel').getBoundingClientRect().top") == 57
    pg.nessun_errore()


@pytest.mark.parametrize('proto', PROTO)
def test_dal_nome_nello_storico_ai_dettagli(sandbox, proto):
    pg = sandbox(960)
    _demo(pg)
    cid = _entra(pg, proto)
    fr, dove = _storico(pg, proto)
    fr.click(dove + ' .sto-cli'); pg.aspetta(700)
    assert pg.js("!document.getElementById('cd-screen').classList.contains('off')")
    assert pg.js("_cdCliente") == cid
    assert pg.js("document.querySelector('#breadcrumb .bc-active').textContent") == 'Dettagli'
    assert pg.js("document.elementFromPoint(480,500).closest('#cd-screen')!==null"), 'i Dettagli stanno sopra il protocollo'
    pg.p.keyboard.press('Escape'); pg.aspetta(400)
    assert pg.js("document.getElementById('cd-screen').classList.contains('off')")
    assert pg.js("document.querySelector('#breadcrumb .bc-active').textContent") == cid, 'chiusi i Dettagli si è di nuovo nel protocollo'
    pg.nessun_errore()


def test_storico_e_dettagli_dicono_la_stessa_cosa(sandbox):
    """Il periodo di adesso ha la stessa testa nello storico del protocollo e nei Dettagli;
    i fatti dello storico sono quelli dei Dettagli più, solo lì, quelli del lavoro del protocollo."""
    pg = sandbox(1920)
    _demo(pg)
    for proto in ('open', 'move'):
        pg = sandbox(1920)
        _demo(pg)
        cid = _entra(pg, proto)
        fr, dove = _storico(pg, proto)
        testa = fr.evaluate("document.querySelector('%s .cd3-p.ora .cd3-ph').textContent" % dove)
        fatti_s = fr.evaluate("[].map.call(document.querySelectorAll('%s .cd3-p.ora .sto-v'),function(e){var k=e.cloneNode(true),n=k.querySelector('.sto-n'); if(n) n.remove(); return k.textContent})" % dove)
        pg.js("cdOpen(%s)" % json.dumps(cid)); pg.aspetta(400)
        assert pg.js("document.querySelector('#cd-per .cd3-p.ora .cd3-ph').textContent") == testa, proto
        fatti_d = pg.js("[].map.call(document.querySelectorAll('#cd-per .cd3-p.ora .sto-v'),function(e){var k=e.cloneNode(true),n=k.querySelector('.sto-n'); if(n) n.remove(); return k.textContent})")
        assert all(f in fatti_s for f in fatti_d[:10]), (proto, 'ogni fatto del percorso sta anche nello storico del protocollo')
        extra = pg.js("Storico.periodi(%s,%s)[0].fatti.filter(function(v){return !Storico.PERCORSO[v.tipo]}).map(function(v){return v.tipo})" % (_cli(pg, cid), json.dumps(proto)))
        assert all(t in ('avanzamento', 'variazione') for t in extra)
        pg.nessun_errore()


def test_cosa_va_dove(sandbox):
    pg = sandbox(1920)
    _demo(pg)
    for cid in pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito}).map(function(c){return c.id})")[:25]:
        c = _cli(pg, cid)
        assert pg.js("Storico.periodi(%s).every(function(p){return p.fatti.every(function(v){return Storico.PERCORSO[v.tipo]})})" % c), (cid, 'nei Dettagli solo i fatti del percorso')
        # nello storico di Open il lavoro di Open, mai quello di altri protocolli
        assert pg.js("Storico.periodi(%s,'open').every(function(p){return p.fatti.every(function(v){return Storico.PERCORSO[v.tipo]||v.proto==='open'})})" % c), cid
    # un cliente di Open con avanzamenti: nello storico di Open ci sono, nei Dettagli no
    cid = pg.js("(_csList.filter(function(c){return c.state&&csCurrentProto(c)==='open'&&Storico.voci(c).some(function(v){return v.tipo==='avanzamento'})})[0]||{}).id")
    if cid:
        c = _cli(pg, cid)
        assert pg.js("Storico.periodi(%s,'open').some(function(p){return p.fatti.some(function(v){return v.tipo==='avanzamento'})})" % c)
        assert not pg.js("Storico.periodi(%s).some(function(p){return p.fatti.some(function(v){return v.tipo==='avanzamento'})})" % c)
    pg.nessun_errore()


def test_tanti_fatti_restano_corti(sandbox):
    """Un periodo con più di FATTI_MAX fatti ne mostra i più recenti; gli altri con un clic. Uguale in Dettagli e negli storici."""
    pg = sandbox(1920)
    _demo(pg)
    pg.js("""(function(){var c=_csList.filter(function(c){return c.id==='Ivo Mancini'})[0]; var t=Date.now();
      for(var i=1;i<=25;i++) c.state.journal.push({ts:new Date(t-i*36e5).toISOString(),kind:'progression_start',proto:'open',detail:'Prova '+i,pt:'PR'});})()""")
    pg.js("cdOpen('Ivo Mancini')"); pg.aspetta(400)
    m = pg.js("Storico.FATTI_MAX")
    assert pg.js("document.querySelectorAll('#cd-per .cd3-p.ora .sto-v').length") == m
    pg.js("document.querySelector('#cd-per [data-cd-tutti]').click()"); pg.aspetta(200)
    assert pg.js("document.querySelectorAll('#cd-per .cd3-p.ora .sto-v').length") > 25
    pg.js("cdClose()")
    _entra(pg, 'open', 'Ivo Mancini')
    fr, dove = _storico(pg, 'open')
    # dentro Open lo stato del cliente è quello della colonna: lì si scrive, lì si legge
    fr.evaluate("""(function(){var t=Date.now(); state.journal=state.journal||[];
      for(var i=1;i<=25;i++) state.journal.push({ts:new Date(t-i*36e5).toISOString(),kind:'progression_start',proto:'open',detail:'Prova '+i,pt:'PR'}); renderTimeline();})()""")
    pg.aspetta(200)
    assert fr.evaluate("document.querySelectorAll('#tl-content .cd3-p.ora .sto-v').length") == m
    fr.evaluate("document.querySelector('#tl-content [data-cd-tutti]').click()"); pg.aspetta(200)
    assert fr.evaluate("document.querySelectorAll('#tl-content .cd3-p.ora .sto-v').length") > 25
    pg.nessun_errore()


def test_barra_senza_tasto_dettagli(sandbox):
    """La barra in alto non apre più i Dettagli: dentro un protocollo mostra solo le red flag del cliente (se ce ne sono)."""
    pg = sandbox(960)
    _demo(pg)
    pg.js("_clAperto='Laura Moretti';_clPtScelto={id:'Laura Moretti',pt:'PR'};clDisegna()"); pg.aspetta(300)
    assert pg.js("document.querySelectorAll('#nv-cli .nv-cli-b').length") == 0, 'in Protocolli il quadro mostra già cliente e red flag'
    assert pg.js("document.querySelectorAll('#nv-cli button').length") == 0
    _entra(pg, 'open', 'Laura Moretti')
    assert pg.js("document.querySelectorAll('#nv-cli button').length") == 0
    assert 'Statine' in pg.js("document.querySelector('#nv-cli .nv-cli-b').getAttribute('title')")
    pg = sandbox(960)
    _demo(pg)
    _entra(pg, 'open', 'Ivo Mancini')
    assert pg.js("document.querySelectorAll('#nv-cli .nv-cli-b').length") == 0, 'senza red flag niente'
    pg.nessun_errore()
