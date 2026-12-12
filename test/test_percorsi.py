"""I percorsi del trainer (7/12/2026): si clicca come in sala e si controlla che ogni gesto arrivi dove deve.
Quadro = decisioni sul percorso · Protocollo = lavoro della seduta · Dettagli = tutto lo storico e le red flag · Admin = approvazioni."""
import json


def _demo(pg):
    pg.js("window.MYM_DEMO=true; _csList=demoGenera(); ingressoClose(); csOpen()"); pg.aspetta(800)


def _cli(pg, cid):
    return "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)


def _oggi(pg):
    return pg.js("(function(){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)})()")


def _entra(pg, cid):
    pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna();clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid)))


def _cornice(pg, pezzo):
    for fr in pg.p.frames:
        if pezzo in fr.url:
            return fr
    return None


def test_seduta_confermata_in_open_si_vede_subito_nel_quadro(sandbox):
    """Open lavora in una cornice: quello che salva deve arrivare subito alla Sandbox (quadro, elenco, storico)."""
    pg = sandbox(960)
    _demo(pg)
    _entra(pg, 'Giulia Santoro'); pg.aspetta(8000)
    pg.js("duoConferma()"); pg.aspetta(2500)
    ultima = pg.js("(function(){var s=clSedute(%s);return s[s.length-1].date})()" % _cli(pg, 'Giulia Santoro'))
    assert ultima == _oggi(pg)
    pg.nessun_errore()


def test_self_load_move_segnano_la_seduta(sandbox):
    for proto, file in (('self', 'self.html'), ('load', 'load.html'), ('move', 'move-seduta')):
        pg = sandbox(960)
        _demo(pg)
        cid = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)===%s&&!c.state.uscito})[0].id" % json.dumps(proto))
        _entra(pg, cid); pg.aspetta(3000)
        fr = _cornice(pg, file)
        assert fr, proto
        assert fr.evaluate("Storico.seduta(%s,'PR')" % json.dumps(proto)) is True
        assert fr.evaluate("Storico.seduta(%s,'PR')" % json.dumps(proto)) is False, 'una per giorno'
        sedute = pg.js("clSedute(%s).filter(function(s){return s.proto===%s}).map(function(s){return s.date})" % (_cli(pg, cid), json.dumps(proto)))
        assert _oggi(pg) in sedute, proto


def test_load_conferma_sessione_segna_la_seduta(sandbox):
    pg = sandbox(960)
    _demo(pg)
    cid = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)==='load'&&!c.state.uscito})[0].id")
    _entra(pg, cid); pg.aspetta(3000)
    fr = _cornice(pg, 'load.html')
    fr.locator('#ss-pt button', has_text='PR').first.click() if fr.locator('#ss-pt button').count() else None
    fr.evaluate("ptCorrente = ptCorrente || 'PR'; document.getElementById('ss-ok').disabled=false")
    fr.locator('#ss-ok').click(); pg.aspetta(500)
    sedute = pg.js("clSedute(%s).filter(function(s){return s.proto==='load'}).map(function(s){return s.date})" % _cli(pg, cid))
    assert _oggi(pg) in sedute
    # e lo storico del protocollo la mostra
    per = pg.js("Storico.periodi(%s)[0]" % _cli(pg, cid))
    assert fr.evaluate("parseInt(document.querySelector('#tl-content .cd3-p.ora .cd3-s').textContent)") == per['sedute']


def test_red_flag_in_load_chiede_la_password_della_sandbox(sandbox):
    pg = sandbox(960)
    _demo(pg)
    cid = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)==='load'&&!c.state.uscito})[0].id")
    _entra(pg, cid); pg.aspetta(3000)
    fr = _cornice(pg, 'load.html')
    fr.get_by_text('Solo consultazione').click(); pg.aspetta(400)
    fr.evaluate("rfApri()"); pg.aspetta(300)
    fr.locator('[data-rfo="diabete"]').first.click(); pg.aspetta(400)
    assert pg.js("getComputedStyle(document.getElementById('admin-pw-modal')).display !== 'none'"), 'la password la chiede la Sandbox'
    assert not fr.evaluate("RF.diabete && RF.diabete.attivo"), 'senza password non si accende'


def test_lift_non_si_sceglie_finche_non_ha_una_pagina(sandbox):
    pg = sandbox(960)
    _demo(pg)
    cid = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)==='load'&&!c.state.uscito&&!pasInAttesa(c)})[0].id")
    assert pg.js("pasRegola(%s,'load','lift')" % _cli(pg, cid)) == 'no'
    assert 'pagina' in pg.js("rfPerche(%s,'lift')" % _cli(pg, cid))


def test_nota_del_cliente_si_modifica_in_dettagli(sandbox):
    pg = sandbox(960)
    _demo(pg)
    pg.js("cdOpen('Giulia Santoro')"); pg.aspetta(600)
    pg.p.fill('#cd-nota', 'Ginocchio dx operato 2024'); pg.aspetta(900)
    assert pg.js("%s.state.notaCliente" % _cli(pg, 'Giulia Santoro')) == 'Ginocchio dx operato 2024'
    pg.js("cdClose(); _clAperto='Giulia Santoro'; clDisegna()"); pg.aspetta(400)
    assert 'Ginocchio dx operato 2024' in pg.js("document.getElementById('cl-scheda').textContent")


def test_red_flag_accesa_dentro_il_protocollo_si_vede_nel_quadro(sandbox):
    pg = sandbox(960)
    _demo(pg)
    cid = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)==='load'&&!rfAccese(c).length&&!c.state.uscito})[0].id")
    pg.js("var c=%s; c.state.redFlags={flags:{ipertensione:{attivo:true,dal:Date.now()}}}; _clAperto=%s; clDisegna()" % (_cli(pg, cid), json.dumps(cid))); pg.aspetta(400)
    riga = pg.js("(document.querySelector('#cl-scheda .cl-stato.st-rf')||{}).textContent")
    assert riga and 'Load va approvato' in riga
    pg.js("var c=%s; c.state.redFlags.flags.statine={attivo:true,dal:Date.now()}; c.state.redFlags.flags.diabete={attivo:true,dal:Date.now()}; clDisegna()" % _cli(pg, cid)); pg.aspetta(300)
    assert 'non è possibile' in pg.js("document.querySelector('#cl-scheda .cl-stato.st-rf').textContent")


def test_reset_sbagliato_si_riprende(open_cliente):
    pg = open_cliente(960)
    if not pg.js("!!(state && state.type && (state.current||0) < SEQUENCES[state.type].steps.length)"):
        return
    tipo = pg.js("state.type"); passo = pg.js("state.current"); n = pg.js("(%s.state.openArchive||[]).length" % _cli(pg, 'Giulia Santoro'))
    pg.js("resetSplashOpen()"); pg.p.click('#reset-motivi [data-rm="infortunio"]'); pg.js("_currentPT='PR'; resetSplashConfirm()"); pg.aspetta(600)
    assert pg.js("getComputedStyle(document.getElementById('chooser-riprendi')).display") != 'none'
    pg.p.click('#chooser-riprendi button'); pg.aspetta(600)
    assert pg.js("state.type") == tipo and pg.js("state.current") == passo
    assert pg.js("(%s.state.openArchive||[]).length" % _cli(pg, 'Giulia Santoro')) == n, 'la ✕ sparisce'
    assert not any(v.get('segno') == '✕' and 'Infortunio' in (v.get('dett2') or '') for v in pg.js("Storico.voci(%s)" % _cli(pg, 'Giulia Santoro')))
    pg.nessun_errore()


CASI = {
    'Ilaria Conte': 'Richiesta in attesa: Open → Load',
    'Giorgia Ferrara': 'Nessuna progressione in corso',
    'Simone Arena': 'Load va approvato',
    'Laura Moretti': 'Open non è possibile',
    'Ivo Mancini': 'Progressione finita, la prossima non è scelta',
}


def test_casi_demo_si_vedono_nel_quadro(sandbox):
    """I clienti finti coprono i casi da provare: ognuno deve dire la sua situazione nel quadro."""
    pg = sandbox(960)
    _demo(pg)
    for cid, atteso in CASI.items():
        pg.js("_clAperto=%s; clDisegna()" % json.dumps(cid)); pg.aspetta(250)
        testo = pg.js("[].map.call(document.querySelectorAll('#cl-scheda .cl-stato'),function(e){return e.textContent}).join(' | ')")
        assert atteso in testo, (cid, testo)
    st = pg.js("(function(){var c=%s; return [c.state.passaggi[0].stato, csCurrentProto(c)]})()" % _cli(pg, 'Mirko Bertoli'))
    assert st == ['rifiutato', 'open'], 'rifiutato: resta dov\'era'
    assert pg.js("pasClienti().some(function(c){return c.id==='Emma Valli' && pasLista(c).some(function(p){return p.stato==='libero' && !p.visto})})"), 'avviso da vedere in Admin'
    assert pg.js("Storico.voci(%s).filter(function(v){return v.tipo==='passaggio'}).length" % _cli(pg, 'Pietro Rinaldi')) >= 6
    pg.nessun_errore()


def test_caso_riprendi_in_open(sandbox):
    pg = sandbox(960)
    _demo(pg)
    # 12/12: il cliente di partenza può avere già, più indietro, un'altra progressione chiusa per lo stesso motivo: si conta prima e dopo
    prima = pg.js("(%s.state.openArchive||[]).filter(function(a){return a.motivo==='Infortunio o dolore'}).length" % _cli(pg, 'Giorgia Ferrara'))
    _entra(pg, 'Giorgia Ferrara'); pg.aspetta(8000)
    fr = _cornice(pg, 'pannello=')
    assert fr.evaluate("getComputedStyle(document.getElementById('chooser-riprendi')).display") != 'none'
    fr.locator('#chooser-riprendi button').click(); pg.aspetta(2500)
    assert fr.evaluate("!!(state && state.type)")
    assert pg.js("(%s.state.openArchive||[]).filter(function(a){return a.motivo==='Infortunio o dolore'}).length" % _cli(pg, 'Giorgia Ferrara')) == prima - 1
