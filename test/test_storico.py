"""Lo storico (7/12/2026): uno solo per tutta la Sandbox (storico.js).
Stesso pannello a destra in Open, Self, Load, Move e Grid; la pagina Dettagli è lo stesso storico con tutti i protocolli."""
import json
import os
import re

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _demo(pg):
    pg.js("window.MYM_DEMO=true; _csList=demoGenera(); ingressoClose(); csOpen()"); pg.aspetta(800)


def _entra(pg, proto):
    cid = pg.js("(_csList.filter(function(c){return c.state&&csCurrentProto(c)===%s&&!c.state.uscito&&clSedute(c).length})[0]||{}).id" % json.dumps(proto))
    assert cid, proto
    pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna();clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid)))
    pg.aspetta(3000)
    return cid


def _cornice(pg):
    for fr in pg.p.frames:
        try:
            if fr.evaluate("!!document.querySelector('#tl-content .sto-num')"):
                return fr
        except Exception:
            pass
    return None


def _sedute(pg, cid, proto):
    return pg.js("clSedute(_csList.filter(function(c){return c.id===%s})[0]).filter(function(s){return s.proto===%s}).length" % (json.dumps(cid), json.dumps(proto)))


def test_open_usa_lo_storico_comune(open_cliente):
    pg = open_cliente(960)
    assert pg.js("!!document.querySelector('#tl-content .sto-num')")
    assert pg.js("document.querySelectorAll('#tl-content .sto-mese').length") >= 1
    pg.nessun_errore()


def test_self_load_move_mostrano_lo_storico_del_cliente(sandbox):
    for proto in ('self', 'load', 'move'):
        pg = sandbox(960)
        _demo(pg)
        cid = _entra(pg, proto)
        fr = _cornice(pg)
        assert fr, 'nessuno storico in %s' % proto
        n = fr.evaluate("document.querySelector('#tl-content .sto-num b').textContent")
        assert int(n) == _sedute(pg, cid, proto), (proto, n)
        assert 'Nessun cliente' not in fr.evaluate("document.getElementById('tl-content').textContent")
        pg.nessun_errore()


def test_mesi_vecchi_chiusi_e_si_aprono(open_cliente):
    pg = open_cliente(960)
    mesi = pg.js("document.querySelectorAll('#tl-content .sto-mese').length")
    if mesi > 2:
        assert pg.js("document.querySelectorAll('#tl-content .sto-mese.aperto').length") == 2
        pg.js("document.querySelectorAll('#tl-content .sto-mese:not(.aperto) .sto-mt')[0].click()"); pg.aspetta(200)
        assert pg.js("document.querySelectorAll('#tl-content .sto-mese.aperto').length") == 3


def test_dettagli_finestra_con_timeline_e_percorso(sandbox):
    """8/12: Dettagli è una finestra sopra la pagina. Stessa timeline del quadro (tutta la storia) e sotto il percorso:
    un periodo per tratto, con sedute e trainer, e dentro i fatti. Nessuna seduta elencata una per una."""
    pg = sandbox(1920)
    _demo(pg)
    cid = 'Pietro Rinaldi'
    c = "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)
    pg.js("cdOpen(%s)" % json.dumps(cid)); pg.aspetta(800)
    assert pg.js("!!document.querySelector('#cd-tl .cl-tl')")
    per = pg.js("document.querySelectorAll('#cd-per .cd3-p').length")
    assert per == pg.js("clTratti(%s).length" % c) and per >= 6
    assert pg.js("document.querySelectorAll('#cd-per .cd3-p.aperto').length") == 1
    assert pg.js("document.querySelector('#cd-per .cd3-p').classList.contains('ora')"), 'il periodo di adesso è il primo, aperto'
    # tutte le sedute e tutti i fatti stanno in un periodo, nessuno si perde
    assert pg.js("cdPeriodi(%s).reduce(function(n,p){return n+p.sedute},0)" % c) == pg.js("clSedute(%s).length" % c)
    assert pg.js("cdPeriodi(%s).reduce(function(n,p){return n+p.fatti.length},0)" % c) == pg.js("Storico.voci(%s).filter(function(v){return /^(passaggio|progressione|redflag|uscito)$/.test(v.tipo)}).length" % c)
    assert pg.js("!!document.querySelector('#cd-screen .sto-mese')") is False, 'niente elenco seduta per seduta'
    # un clic apre un periodo; passandoci sopra si accende il suo tratto
    pg.js("document.querySelectorAll('#cd-per .cd3-ph')[1].click()"); pg.aspetta(200)
    assert pg.js("document.querySelectorAll('#cd-per .cd3-p.aperto').length") == 2
    pg.p.hover('#cd-per .cd3-p:nth-child(2) .cd3-ph'); pg.aspetta(200)
    assert pg.js("document.querySelectorAll('#cd-tl .cl-tl-linea.spenta').length") >= 3
    # le schede per modificare le red flag stanno dietro "modifica"
    assert pg.js("!!document.getElementById('cd-rf-carte')") is False
    pg.js("document.querySelector('[data-cd-mod]').click()"); pg.aspetta(300)
    assert pg.js("document.querySelectorAll('#cd-rf-carte .rf-card').length") >= 7
    # si chiude con Esc e con un clic fuori
    pg.p.keyboard.press('Escape'); pg.aspetta(200)
    assert pg.js("document.getElementById('cd-screen').classList.contains('off')")
    pg.js("cdOpen(%s)" % json.dumps(cid)); pg.aspetta(400)
    pg.p.mouse.click(15, 500); pg.aspetta(200)
    assert pg.js("document.getElementById('cd-screen').classList.contains('off')")
    pg.nessun_errore()


def test_storico_comprende_passaggi_e_red_flag(sandbox):
    pg = sandbox(960)
    _demo(pg)
    pg.js("var c=_csList.filter(function(c){return c.id==='Nadia Conti'})[0]; c.state.redFlags={flags:{asma:{attivo:true,dal:Date.now()}}}")
    pg.js("_clAperto='Nadia Conti'; _clPtScelto={id:'Nadia Conti',pt:'PR'}; clDisegna()"); pg.aspetta(300)
    pg.p.click('#cl-scheda [data-primo="open"]'); pg.aspetta(200)
    pg.js("_csList.filter(function(c){return c.id==='Nadia Conti'})[0]; _pasApre={id:'Nadia Conti',a:'open',motivo:'primo',nota:''}; pasManda(_csList.filter(function(c){return c.id==='Nadia Conti'})[0],'PR')")
    tipi = pg.js("Storico.voci(_csList.filter(function(c){return c.id==='Nadia Conti'})[0]).map(function(v){return v.tipo})")
    assert 'passaggio' in tipi and 'redflag' in tipi


def test_una_sola_copia_delle_schede_red_flag():
    """Le schede delle red flag stanno solo in rf-dati.js: nessun protocollo ne tiene una copia sua."""
    for nome in os.listdir(QUI):
        if nome.endswith(('.html', '.js')) and nome != 'rf-dati.js':
            testo = open(os.path.join(QUI, nome), encoding='utf-8').read()
            assert not re.search(r'RF_DATA\s*=\s*\[', testo), nome
    for nome in ('index.html', 'load.html', 'move-seduta-prova.html'):
        assert 'rf-dati.js' in open(os.path.join(QUI, nome), encoding='utf-8').read(), nome
    for nome in ('index.html', 'self.html', 'load.html', 'move-seduta-prova.html'):
        assert 'storico.js' in open(os.path.join(QUI, nome), encoding='utf-8').read(), nome


def test_chiudere_una_progressione_chiede_il_perche_e_lo_si_ritrova(open_cliente):
    """✕: si segna solo chiudendo una progressione non finita (Reset in Open), con il motivo.
    La stessa voce si ritrova nello storico, nel quadro (segno + riga) e in Dettagli."""
    pg = open_cliente(960)
    if pg.js("!!(state && state.type && (state.current||0) < SEQUENCES[state.type].steps.length)") is False:
        return
    pg.js("resetSplashOpen()"); pg.aspetta(300)
    assert pg.js("document.getElementById('reset-ok').disabled"), 'senza motivo non si chiude'
    pg.p.click('#reset-motivi [data-rm="infortunio"]'); pg.aspetta(200)
    assert not pg.js("document.getElementById('reset-ok').disabled")
    pg.js("_currentPT='PR'; resetSplashConfirm()"); pg.aspetta(800)
    arc = pg.js("(function(){var c=_csList.filter(function(x){return x.id===_csId})[0]; var a=(c.state.openArchive||[]); return a[a.length-1]})()")
    assert arc['esito'] == 'interrotta' and arc['motivo'] == 'Infortunio o dolore'
    v = pg.js("Storico.voci(_csList.filter(function(x){return x.id===_csId})[0]).filter(function(v){return v.segno==='✕'})[0]")
    assert v and 'Infortunio o dolore' in v['dett2']
    # nel quadro: il segno sulla timeline con il perché, e la riga sotto
    pg.js("var id=_csId; document.getElementById('proto-select').classList.remove('off'); csOpen(); _clAperto=id; clDisegna()"); pg.aspetta(500)
    t = pg.js("[].map.call(document.querySelectorAll('#cl-scheda .cl-tl-segno'),function(e){return e.title}).join('|')")
    assert 'Infortunio o dolore' in t
    assert 'Infortunio o dolore' in pg.js("document.querySelector('#cl-scheda .cl-eventi').textContent")
    pg.nessun_errore()
