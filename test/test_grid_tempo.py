"""
GRID A TEMPO (12/12/2026, Paolo). Le regole sono in test_modello.py (concetto 10); qui i casi uno per uno.
- L'ingresso in Grid si approva scegliendo i mesi (1…5, dal 14/12). Senza mesi non si approva.
- 14/12: ogni 6 mesi in Grid serve la RICONFERMA dell'Admin (Sì / No), qualunque cosa succeda. Il conto dei 6 mesi non si azzera
  uscendo e rientrando: riparte solo dopo almeno un mese fuori da Grid. Senza riconferma (o con il No) dal giorno della riconferma
  Grid è in sola lettura. Il tempo che resta si vede sempre: nell'elenco ("· 40 gg") e nel quadro (le due date).
- Fino alla scadenza si scrive; dopo, Grid si vede ma non si scrive (le sedute sì).
- Il trainer chiede di restare negli ultimi 15 giorni (10 se il periodo è di 1 mese) o dopo la scadenza; una richiesta alla volta.
- Proroga: i mesi partono dalla scadenza. Riattivazione (era scaduto): partono da oggi. No: alla scadenza si blocca.
- I clienti in Grid senza scadenza (di prima) restano scrivibili e compaiono in Admin finché l'Admin non la imposta.
- Uscendo da Grid il periodo si chiude e la richiesta decade.
- La data è quella di Supabase (scarto salvato al rinnovo dell'accesso), non quella del computer.
Il tempo che passa si simula spostando l'ora "vera" della Sandbox (sb_ora_scarto).
"""
import json
import re
import pytest

DEMO = "window.MYM_DEMO=true; _csList=demoGenera(); ingressoClose(); csOpen()"


def _c(cid):
    return "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)


def _sposta(pg, giorni):
    pg.js("localStorage.setItem('sb_ora_scarto', String((Number(localStorage.getItem('sb_ora_scarto'))||0) + %d*86400000)); clDisegna()" % giorni)


@pytest.fixture
def g(sandbox):
    def _f(larghezza=1920):
        pg = sandbox(larghezza)
        pg.js("localStorage.removeItem('sb_ora_scarto')")
        pg.js(DEMO); pg.aspetta(600)
        return pg
    return _f


def _in_grid(pg, mesi=2):
    """un cliente in Self che chiede Grid e l'Admin approva per N mesi"""
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)==='self'&&!pasInAttesa(c)})[0].id")
    c = _c(cid)
    pg.js("delete %s.state.demoProto; %s.state.redFlags={flags:{}}" % (c, c))
    pg.js("_pasApre={id:%s,a:'grid',motivo:'infortunio',nota:''}; pasManda(%s,'Ale')" % (json.dumps(cid), c))
    pid = pg.js("pasInAttesa(%s).id" % c)
    assert pg.js("csCurrentProto(%s)" % c) == 'self', 'finché non approvi resta dov\'è'
    pg.js("pasDecidi(%s,%s,'si')" % (json.dumps(cid), json.dumps(pid)))
    assert pg.js("pasInAttesa(%s)" % c) is not None, 'senza i mesi non si approva'
    pg.js("pasDecidi(%s,%s,'si',%d)" % (json.dumps(cid), json.dumps(pid), mesi))
    assert pg.js("csCurrentProto(%s)" % c) == 'grid'
    return cid, c


def test_ingresso_con_i_mesi(g):
    pg = g()
    cid, c = _in_grid(pg, 2)
    oggi = pg.js("giornoVero()")
    assert pg.js("gridTempo(%s).scadenza" % c) == pg.js("gridPiuMesi(%s,2)" % json.dumps(oggi))
    assert pg.js("gridStatoTempo(%s).k" % c) == 'attivo' and pg.js("gridModificabile(%s)" % c)
    pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'Ale'};clDisegna()" % (json.dumps(cid), json.dumps(cid))); pg.aspetta(200)
    assert 'Grid fino al' in pg.js("document.getElementById('cl-scheda').textContent")
    assert 'Grid approvato' in pg.js("JSON.stringify(%s.state.journal)" % c), 'nel diario'
    pg.nessun_errore()


def test_admin_approva_grid_coi_tasti_dei_mesi(g):
    pg = g()
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)==='self'&&!pasInAttesa(c)})[0].id"); c = _c(cid)
    pg.js("delete %s.state.demoProto; %s.state.redFlags={flags:{}}" % (c, c))
    pg.js("_pasApre={id:%s,a:'grid',motivo:'infortunio',nota:''}; pasManda(%s,'Ale')" % (json.dumps(cid), c))
    pg.js("adminOpen()"); pg.aspetta(400)
    pid = pg.js("pasInAttesa(%s).id" % c)
    sel = '[data-pas-si="%s"][data-mesi="3"]' % pid
    assert pg.js("!!document.querySelector(%s)" % json.dumps(sel)), 'al posto di Approva, i mesi'
    assert pg.js("[].map.call(document.querySelectorAll('[data-pas-si=\"%s\"][data-mesi]'),function(b){return +b.getAttribute('data-mesi')})" % pid) == [1, 2, 3, 4, 5], 'da 1 a 5 mesi'
    pg.p.click(sel); pg.aspetta(300)
    assert pg.js("csCurrentProto(%s)" % c) == 'grid'
    assert pg.js("gridTempo(%s).periodi[0].mesi" % c) == 3
    pg.nessun_errore()


@pytest.mark.parametrize('da,mesi,atteso', [('2027-01-31', 1, '2027-02-28'), ('2028-01-31', 1, '2028-02-29'), ('2026-12-12', 2, '2027-02-12'),
                                             ('2026-08-31', 6, '2027-02-28'), ('2026-12-12', -2, '2026-10-12')])
def test_mesi_di_calendario(g, da, mesi, atteso):
    pg = g(960)
    assert pg.js("gridPiuMesi(%s,%d)" % (json.dumps(da), mesi)) == atteso


def test_scadenza_solo_lettura_e_riattivazione(g):
    pg = g()
    cid, c = _in_grid(pg, 1)
    sc = pg.js("gridTempo(%s).scadenza" % c)
    _sposta(pg, 25)
    gs = pg.js("gridStatoTempo(%s)" % c)
    assert gs['k'] == 'proroga' and gs['finestra'] == 10, gs
    _sposta(pg, 10)
    assert pg.js("gridStatoTempo(%s).k" % c) == 'scaduto' and not pg.js("gridModificabile(%s)" % c)
    # in Grid: solo lettura
    pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'Ale'};clDisegna()" % (json.dumps(cid), json.dumps(cid))); pg.aspetta(200)
    assert 'solo lettura' in pg.js("document.getElementById('cl-scheda').textContent")
    pg.js("clEntra(%s)" % json.dumps(cid)); pg.aspetta(2500)
    assert pg.js("window._gridBloccato") is True
    assert not pg.js("document.getElementById('grid-solo-lettura').hidden")
    assert pg.js("document.getElementById('grid-toolbar').classList.contains('sola-lettura')")
    pg.js("gridNewSchedaOpen()"); pg.aspetta(200)
    assert not pg.js("var m=document.getElementById('grid-new-modal'); !!(m && m.classList.contains('open'))")
    # riattivazione: chiede il trainer, l'Admin dà 2 mesi da oggi
    assert pg.js("gridChiediProroga(%s,'Ale')" % c) is True
    assert pg.js("gridChiediProroga(%s,'Ale')" % c) is False, 'una richiesta alla volta'
    pg.js("gridDecidiProroga(%s,2)" % json.dumps(cid))
    assert pg.js("gridTempo(%s).scadenza" % c) == pg.js("gridPiuMesi(giornoVero(),2)") != sc
    assert pg.js("gridModificabile(%s)" % c)
    pg.nessun_errore()


def test_proroga_parte_dalla_scadenza(g):
    pg = g()
    cid, c = _in_grid(pg, 3)
    sc = pg.js("gridTempo(%s).scadenza" % c)
    assert pg.js("gridChiediProroga(%s,'Ale')" % c) is False, 'troppo presto'
    _sposta(pg, pg.js("gridGiorniFra(giornoVero(),%s)" % json.dumps(sc)) - 14)
    assert pg.js("gridStatoTempo(%s).k" % c) == 'proroga'
    pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'Ale'};clDisegna()" % (json.dumps(cid), json.dumps(cid))); pg.aspetta(200)
    pg.p.click('#cl-scheda [data-grid-chiedi]'); pg.aspetta(200)
    assert 'richiesta inviata' in pg.js("document.getElementById('cl-scheda').textContent")
    assert cid in pg.js("gridDaDecidere().map(function(c){return c.id})")
    pg.js("adminOpen()"); pg.aspetta(300)
    pg.p.click('[data-grid-cl=%s][data-mesi="2"]' % json.dumps(cid)); pg.aspetta(300)
    assert pg.js("gridTempo(%s).scadenza" % c) == pg.js("gridPiuMesi(%s,2)" % json.dumps(sc))
    assert cid not in pg.js("gridDaDecidere().map(function(c){return c.id})")
    pg.nessun_errore()


def test_proroga_rifiutata_alla_scadenza_si_blocca(g):
    pg = g()
    cid, c = _in_grid(pg, 2)
    sc = pg.js("gridTempo(%s).scadenza" % c)
    _sposta(pg, pg.js("gridGiorniFra(giornoVero(),%s)" % json.dumps(sc)) - 3)
    pg.js("gridChiediProroga(%s,'Ale')" % c); pg.js("adminOpen()"); pg.aspetta(300)
    pg.p.click('[data-grid-no=%s]' % json.dumps(cid)); pg.aspetta(200)
    assert pg.js("gridModificabile(%s)" % c), 'fino alla scadenza si scrive ancora'
    _sposta(pg, 4)
    assert not pg.js("gridModificabile(%s)" % c)
    assert 'Grid non prorogato' in pg.js("JSON.stringify(%s.state.journal)" % c)
    pg.nessun_errore()


def test_uscire_da_grid_chiude_il_periodo(g):
    pg = g()
    cid, c = _in_grid(pg, 2)
    sc = pg.js("gridTempo(%s).scadenza" % c)
    _sposta(pg, pg.js("gridGiorniFra(giornoVero(),%s)" % json.dumps(sc)) - 5)
    pg.js("gridChiediProroga(%s,'Ale')" % c)
    pg.js("_pasApre={id:%s,a:'open',motivo:'obiettivo',nota:''}; pasManda(%s,'Ale')" % (json.dumps(cid), c))   # da Grid a Open è libero
    assert pg.js("csCurrentProto(%s)" % c) == 'open'
    assert pg.js("gridTempo(%s).scadenza" % c) is None and pg.js("gridProrogaInAttesa(%s)" % c) is None
    assert cid not in pg.js("gridDaDecidere().map(function(c){return c.id})")
    pg.nessun_errore()


def test_clienti_di_prima_senza_scadenza(g):
    pg = g()
    cid = pg.js("_csList.filter(function(c){var s=gridStatoTempo(c);return s&&s.k==='senza'})[0].id"); c = _c(cid)
    assert pg.js("gridModificabile(%s)" % c), 'finché non la imposti si scrive'
    assert cid in pg.js("gridDaDecidere().map(function(c){return c.id})")
    pg.js("adminOpen()"); pg.aspetta(300)
    assert 'senza scadenza' in pg.js("document.getElementById('admin-modal').textContent")
    pg.p.click('[data-grid-cl=%s][data-mesi="4"]' % json.dumps(cid)); pg.aspetta(300)
    assert pg.js("gridTempo(%s).scadenza" % c) == pg.js("gridPiuMesi(giornoVero(),4)")
    pg.nessun_errore()


def test_data_di_supabase_non_del_computer(g):
    """l'accesso rinnovato da Supabase porta la sua ora: se il computer è indietro di 10 giorni, la scadenza non si sposta"""
    pg = g(960)
    pg.js("localStorage.removeItem('sb_ora_scarto')")
    pg.js("_sbSessSave({access_token:'x',refresh_token:'y',expires_in:3600,expires_at:Math.floor((Date.now()+10*86400000)/1000)+3600})")
    assert pg.js("gridGiorniFra(pasGiorno(Date.now()), giornoVero())") == 10
    pg.js("localStorage.removeItem('sb_ora_scarto')")


def test_i_clienti_finti_mostrano_i_quattro_casi(g):
    pg = g()
    k = sorted(pg.js("_csList.map(function(c){var s=gridStatoTempo(c);return s&&s.k}).filter(Boolean)"))
    assert {'attivo', 'proroga', 'scaduto', 'senza'} <= set(k), k


def test_verso_grid_sempre_richiesta(sandbox):
    """senza richiesta non c'è il momento in cui l'Admin sceglie i mesi: verso Grid non può essere libero"""
    pg = sandbox(960)
    assert pg.js("Object.keys(PAS_REGOLE).filter(function(r){return r!=='grid' && PAS_REGOLE[r].grid!=='R'})") == []


# ── 14/12: la riconferma ogni 6 mesi ──────────────────────────────────

def test_mesi_al_massimo_cinque(g):
    pg = g()
    cid, c = _in_grid(pg, 9)
    assert pg.js("gridTempo(%s).periodi.slice(-1)[0].mesi" % c) == 5
    pg.nessun_errore()


def test_riconferma_fissata_all_ingresso_e_sempre_visibile(g):
    pg = g(960)
    cid, c = _in_grid(pg, 2)
    assert pg.js("gridTempo(%s).riconferma" % c) == pg.js("gridPiuMesi(giornoVero(),6)")
    pg.js("_clProto=''; _clAperto=%s;_clPtScelto={id:%s,pt:'Ale'};clDisegna()" % (json.dumps(cid), json.dumps(cid))); pg.aspetta(200)
    q = pg.js("document.getElementById('cl-scheda').textContent")
    assert 'Grid fino al' in q and 'riconferma' in q and pg.js("gridFmt(gridTempo(%s).riconferma)" % c) in q
    seg = pg.js("document.querySelector('.cl-r[data-cl-id=\"%s\"] .gr-segno').textContent" % cid)
    assert seg.strip() == '· %d gg' % pg.js("gridStatoTempo(%s).giorniFine" % c), seg
    pg.nessun_errore()


def test_riconferma_si(g):
    pg = g()
    cid, c = _in_grid(pg, 5)
    ric = pg.js("gridTempo(%s).riconferma" % c)
    _sposta(pg, pg.js("gridGiorniFra(giornoVero(),%s)" % json.dumps(ric)) - 20)
    assert cid not in pg.js("gridDaDecidere().map(function(c){return c.id})"), 'non ancora'
    _sposta(pg, 6)   # 14 giorni prima
    assert cid in pg.js("gridDaDecidere().map(function(c){return c.id})"), 'da 15 giorni prima è in Admin'
    pg.js("adminOpen()"); pg.aspetta(300)
    assert 'Riconferma di Grid entro il ' + pg.js("gridFmt(%s)" % json.dumps(ric)) in pg.js("document.getElementById('admin-modal').textContent")
    pg.p.click('[data-grid-ric=%s]' % json.dumps(cid)); pg.aspetta(300)
    assert pg.js("gridTempo(%s).riconferma" % c) == pg.js("gridPiuMesi(%s,6)" % json.dumps(ric)), 'altri 6 mesi dalla data di riconferma'
    assert cid not in pg.js("gridDaDecidere().map(function(c){return c.id})")
    assert 'Grid riconfermato' in pg.js("JSON.stringify(%s.state.journal)" % c)
    pg.nessun_errore()


def test_riconferma_no_o_dimenticata_solo_lettura(g):
    for come in ('no', 'niente'):
        pg = g()
        cid, c = _in_grid(pg, 5)
        pg.js("gridDaiMesi(%s,5,'proroga')" % c)   # la scadenza va oltre la riconferma: conta la prima delle due
        ric = pg.js("gridTempo(%s).riconferma" % c)
        assert pg.js("gridStatoTempo(%s).fine" % c) == ric
        _sposta(pg, pg.js("gridGiorniFra(giornoVero(),%s)" % json.dumps(ric)) - 3)
        if come == 'no':
            pg.js("gridRiconferma(%s,false)" % json.dumps(cid))
            assert pg.js("gridModificabile(%s)" % c), 'fino al giorno della riconferma si scrive (tempo per cambiare protocollo)'
            assert cid not in pg.js("gridDaDecidere().map(function(c){return c.id})")
        _sposta(pg, 4)
        assert pg.js("gridStatoTempo(%s).k" % c) == 'scaduto' and not pg.js("gridModificabile(%s)" % c), come
        assert pg.js("gridStatoTempo(%s).perRiconferma" % c)
        pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'Ale'};clDisegna()" % (json.dumps(cid), json.dumps(cid))); pg.aspetta(150)
        assert 'non riconfermato' in pg.js("document.getElementById('cl-scheda').textContent")
        # il trainer chiede di riattivarlo; l'Admin dà i mesi: vale anche come riconferma
        assert pg.js("gridChiediProroga(%s,'Ale')" % c)
        pg.js("gridDecidiProroga(%s,2)" % json.dumps(cid))
        assert pg.js("gridModificabile(%s)" % c) and pg.js("gridTempo(%s).riconferma" % c) == pg.js("gridPiuMesi(giornoVero(),6)")
        pg.nessun_errore()


def _esci_e_rientra(pg, cid, c, giorni_fuori):
    pg.js("_pasApre={id:%s,a:'open',motivo:'obiettivo',nota:''}; pasManda(%s,'Ale')" % (json.dumps(cid), c))
    assert pg.js("csCurrentProto(%s)" % c) == 'open'
    _sposta(pg, giorni_fuori)
    pg.js("_pasApre={id:%s,a:'grid',motivo:'infortunio',nota:''}; pasManda(%s,'Ale')" % (json.dumps(cid), c))
    pg.js("pasDecidi(%s,%s,'si',2)" % (json.dumps(cid), json.dumps(pg.js("pasInAttesa(%s).id" % c))))
    assert pg.js("csCurrentProto(%s)" % c) == 'grid'


def test_uscire_e_rientrare_non_azzera_i_sei_mesi(g):
    pg = g()
    cid, c = _in_grid(pg, 3)
    ric = pg.js("gridTempo(%s).riconferma" % c)
    _sposta(pg, 40)
    _esci_e_rientra(pg, cid, c, 1)
    assert pg.js("gridTempo(%s).riconferma" % c) == ric, 'un giorno fuori: il conto continua'
    pg.nessun_errore()


def test_dopo_un_mese_fuori_il_conto_riparte(g):
    pg = g()
    cid, c = _in_grid(pg, 3)
    ric = pg.js("gridTempo(%s).riconferma" % c)
    _sposta(pg, 40)
    _esci_e_rientra(pg, cid, c, 32)
    assert pg.js("gridTempo(%s).riconferma" % c) == pg.js("gridPiuMesi(giornoVero(),6)") != ric
    pg.nessun_errore()


def test_admin_tasti_riconferma_e_mesi(g):
    pg = g(960)
    pg.js("adminOpen()"); pg.aspetta(300)
    mesi = pg.js("[].map.call(document.querySelectorAll('#pas-admin .grid-t [data-mesi]'),function(b){return +b.getAttribute('data-mesi')})")
    assert mesi and max(mesi) == 5
    pg.nessun_errore()


# ── 15/12: il tempo di Grid e la scheda da rifare, insieme ────────────

def test_quadro_mostra_la_scheda(g):
    pg = g(960)
    for cid in pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)==='grid'}).map(function(c){return c.id})"):
        c = _c(cid)
        s = pg.js("gridScheda(%s)" % c)
        assert s and s['target'] >= 8, (cid, s)
        assert s['scritta'], (cid, 'chi l\'ha scritta')
        pg.js("_clProto=''; _clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna()" % (json.dumps(cid), json.dumps(cid))); pg.aspetta(80)
        t = pg.js("(document.querySelector('#cl-scheda .gr-sch')||{}).textContent||''")
        if s['rifare']:
            assert t.startswith('Scheda da rifare') and (s['chi'] is None or 'tocca a ' + s['chi'] in t), (cid, t)
        else:
            assert 'Scheda: %d di %d sedute' % (s['done'], s['target']) in t, (cid, t)
    pg.nessun_errore()


def test_demo_schede_come_nella_realta(g):
    """le schede si susseguono: ognuna ha fatto le sue sedute prima della successiva; quella in uso è una sola;
    chi ha la scheda finita ha un trainer a cui tocca rifarla"""
    pg = g()
    e = pg.js("""(function(){var e=[]; _csList.filter(function(c){return c.state&&c.state.grid&&(c.state.grid.schede||[]).length}).forEach(function(c){
      var sc=c.state.grid.schede, cur=sc.filter(function(s){return s.isCurrent&&!s.archivedAt});
      if(cur.length!==1) e.push(c.id+' schede in uso: '+cur.length);
      sc.concat(c.state.grid.archive||[]).forEach(function(s){ if(!s.isCurrent&&s.sessionCount<s.activeFor) e.push(c.id+' scheda vecchia non finita'); });
      if(cur[0]&&gridIsSchedaExhausted(cur[0])&&!cur[0].assignedTo) e.push(c.id+' da rifare senza trainer');
      var tot=sc.concat(c.state.grid.archive||[]).reduce(function(a,s){return a+s.log.length},0), vere=clSedute(c).filter(function(z){return z.proto==='grid'}).length;
      if(tot!==vere) e.push(c.id+' sedute nelle schede '+tot+' / in Grid '+vere); }); return e})()""")
    assert e == [], e
    k = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)==='grid'}).map(function(c){return gridScheda(c).rifare})")
    assert True in k and False in k, 'ci sono sia schede in corso sia da rifare'


def test_da_rifare_solo_chi_e_in_grid_con_il_suo_tempo(g):
    pg = g(960)
    ids = pg.js("gridRifareCollect().map(function(x){return x.clientId})")
    assert ids and all(pg.js("csCurrentProto(%s)" % _c(i)) == 'grid' for i in ids)
    # chi esce da Grid con la scheda finita sparisce dalla lista
    cid = ids[0]; c = _c(cid)
    pg.js("delete %s.state.demoProto; _pasApre={id:%s,a:'open',motivo:'obiettivo',nota:''}; pasManda(%s,'Ale')" % (c, json.dumps(cid), c))
    assert cid not in pg.js("gridRifareCollect().map(function(x){return x.clientId})")
    pg.js("gridRifareRender(); document.getElementById('proto-grid-rifare').classList.add('expanded'); gridRifareRender()")
    t = pg.js("[].map.call(document.querySelectorAll('#proto-grid-rifare-list .rifare-item'),function(r){return r.textContent})")
    assert t and all(re.search(r'\d+ gg|sola lettura|senza data', x) for x in t), t
    pg.nessun_errore()


def test_previsione_scheda_oltre_il_tempo(g):
    pg = g()
    cid, c = _in_grid(pg, 1)
    # una scheda da 40 sedute in un mese non ci sta
    pg.js("""(function(){var c=%s; c.state.grid=c.state.grid||{}; c.state.grid.archive=[]; c.state.grid.schede=[{id:'x',cells:[],log:[],description:'prova',createdAt:new Date().toISOString(),createdBy:'Ale',isCurrent:true,status:'active',sessionCount:0,activeFor:40}];})()""" % c)
    pv = pg.js("gridPrevisione(%s,40)" % c)
    assert pv['oltre'] and pv['ciStanno'] < 40
    pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'Ale'};clDisegna()" % (json.dumps(cid), json.dumps(cid))); pg.aspetta(100)
    assert 'finisce dopo il' in pg.js("document.querySelector('#cl-scheda .gr-sch').textContent")
    assert not pg.js("gridPrevisione(%s,2)" % c)['oltre']
    pg.nessun_errore()


def test_pagina_grid_tempo_in_testa_e_nuova_scheda(g):
    pg = g(960)
    cid = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)==='grid'&&gridModificabile(c)&&gridStatoTempo(c).k!=='senza'})[0].id")
    pg.js("_currentPT='PR'; _clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna(); clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid)))
    pg.aspetta(2500)
    t = pg.js("document.getElementById('grid-tempo-testa').textContent")
    assert 'Grid fino al' in t and pg.js("gridFmt(gridStatoTempo(%s).fine)" % _c(cid)) in t, t
    assert pg.js("!document.getElementById('grid-tempo-testa').hidden")
    st = pg.js("document.getElementById('grid-current-stats').textContent")
    assert re.search(r'\d\d/\d\d/\d{4}', st), st
    pg.js("gridNewSchedaOpen()"); pg.aspetta(200)
    pg.p.fill('#grid-new-activefor-input', '200'); pg.aspetta(100)
    t = pg.js("document.getElementById('grid-new-tempo').textContent")
    assert 'ci stanno circa' in t and 'serve altro tempo' in t, t
    pg.p.fill('#grid-new-activefor-input', '1'); pg.aspetta(100)
    assert 'serve altro tempo' not in pg.js("document.getElementById('grid-new-tempo').textContent")
    pg.nessun_errore()


def test_grafico_col_mouse_fuori_niente_acceso(sandbox):
    """15/12 (Paolo): nella finestra del grafico, quando il mouse esce non resta selezionato niente, anche con un cliente aperto"""
    pg = sandbox(1920)
    pg.js(DEMO); pg.aspetta(500)
    pg.js("_clAperto=_csList.filter(function(c){return c.state&&csCurrentProto(c)==='self'})[0].id; clDisegna(); pasSchemaApri('grafico')"); pg.aspetta(300)
    acceso = "document.querySelectorAll('#ps-mappa .io, #ps-mappa .dentro, #ps-mappa .verso').length"
    assert pg.js(acceso) == 0, 'aperta: pulita'
    box = pg.js("(function(){var r=document.querySelector('#ps-mappa .mp-p[data-fp=load]').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
    pg.p.mouse.move(box[0], box[1]); pg.aspetta(150)
    assert pg.js(acceso) > 0, 'col mouse sopra si accende'
    pg.p.mouse.move(5, 5); pg.aspetta(150)
    assert pg.js(acceso) == 0, 'col mouse fuori si spegne'
    pg.nessun_errore()
