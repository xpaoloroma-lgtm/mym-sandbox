"""
PROTOCOLLI: il sistema deve reggere quando se ne aggiunge uno, se ne toglie uno o si cambia una regola (10/12/2026).
Paolo: "se un domani dovessi aggiungere un nuovo protocollo, o aggiungerne diversi, o modificare qualcosa, il sistema deve
reagire correttamente".

Come è fatto:
- I protocolli stanno in un elenco solo, PROTOCOLLI in index.html. Tutto il resto li legge da lì.
- REGISTRO COMPLETO: per ogni protocollo dell'elenco, le prove controllano che ci sia tutto quello che serve
  (nome, colore, come si entra, regole dei passaggi da e verso, red flag, posto nel grafico, colonna nella pagina Red Flags,
  filtro nell'elenco). Se manca qualcosa, la prova dice cosa e dove.
- NIENTE ELENCHI SPARSI: una prova legge il codice e fallisce se qualcuno scrive di nuovo un elenco di protocolli a mano.
- PROTOCOLLO DI PROVA: si aggiunge un protocollo finto ("Prova") con protoAggiungi e si controlla che tutta la Sandbox
  lo tratti come gli altri: elenco, filtri, quadro, timeline, Dettagli, regole, red flag, Admin, entrata.
- LE REGOLE APPROVATE: la tabella dei passaggi e quella delle red flag sono scritte qui come le ha decise Paolo.
  Se il codice cambia senza che lui l'abbia deciso, la prova se ne accorge; se lui decide una regola nuova, si cambia anche qui.
- INVARIANTI: su centinaia di clienti a caso (red flag, protocollo, progressione) valgono sempre le stesse leggi:
  le red flag stringono e non allargano mai; senza pagina non si entra; senza valutazione delle red flag non si va.
"""
import json, os, re
import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORGENTE = open(os.path.join(RADICE, 'index.html'), encoding='utf-8').read()


def _chiavi_dal_codice():
    blocco = SORGENTE[SORGENTE.index('var PROTOCOLLI = ['):]
    blocco = blocco[:blocco.index('];')]
    return re.findall(r"\{k:'([a-z0-9_]+)'", blocco)


CHIAVI = _chiavi_dal_codice()
DEMO = "window.MYM_DEMO=true; _csList=demoGenera(); ingressoClose(); csOpen()"

# ── le regole come le ha decise Paolo (documento "regole-passaggi-protocollo", 26/11, 7/12, 9/12/2026) ──
REGOLE_APPROVATE = {   # 12/12/2026: riscritta come l'ha dettata Paolo; lo stesso protocollo è il reset
    'nuovo':      {'open': 'L', 'self': 'R', 'load': 'R', 'lift': 'R', 'move': 'L', 'grid': 'R'},
    'openMeta':   {'open': 'R', 'self': 'L', 'load': 'L', 'lift': 'R', 'move': 'R', 'grid': 'R'},
    'openFinita': {'open': 'X', 'self': 'L', 'load': 'L', 'lift': 'R', 'move': 'R', 'grid': 'R'},
    'self':       {'open': 'L', 'self': 'L', 'load': 'L', 'lift': 'R', 'move': 'R', 'grid': 'R'},
    'load':       {'open': 'L', 'self': 'L', 'load': 'L', 'lift': 'R', 'move': 'R', 'grid': 'R'},
    'lift':       {'open': 'L', 'self': 'L', 'load': 'L', 'lift': 'X', 'move': 'R', 'grid': 'R'},
    'move':       {'open': 'L', 'self': 'X', 'load': 'X', 'lift': 'X', 'move': 'X', 'grid': 'R'},
    'grid':       {'open': 'L', 'self': 'L', 'load': 'R', 'lift': 'R', 'move': 'L', 'grid': 'X'},
}
# ── red flag e protocolli (documento "red-flag-protocolli", 7/12/2026): v sì · g sì con le regole · a approvazione · r non possibile ──
RF_APPROVATE = {
    'lift': {'beta-bloccanti': 'v', 'statine': 'a', 'diabete': 'a', 'ipertensione': 'a', 'osteoporosi': 'a', 'asma': 'v'},
    'load': {'beta-bloccanti': 'v', 'statine': 'g', 'diabete': 'g', 'ipertensione': 'a', 'osteoporosi': 'g', 'asma': 'v'},
    'self': {'beta-bloccanti': 'v', 'statine': 'g', 'diabete': 'g', 'ipertensione': 'g', 'osteoporosi': 'g', 'asma': 'g'},
    'open': {'beta-bloccanti': 'v', 'statine': 'g', 'diabete': 'g', 'ipertensione': 'g', 'osteoporosi': 'g', 'asma': 'g'},
    'move': {'beta-bloccanti': 'v', 'statine': 'v', 'diabete': 'v', 'ipertensione': 'v', 'osteoporosi': 'g', 'asma': 'v'},
    'grid': {'beta-bloccanti': 'v', 'statine': 'v', 'diabete': 'v', 'ipertensione': 'v', 'osteoporosi': 'v', 'asma': 'v'},
}

PROVA = {'k': 'prova', 'nome': 'Prova', 'colore': '#5fb3c8', 'entra': 'prova.html',
         'da': {'open': 'L', 'self': 'R', 'load': 'R', 'lift': 'X', 'move': 'R', 'grid': 'R'},
         'verso': {'nuovo': 'R', 'openMeta': 'R', 'openFinita': 'L', 'self': 'R', 'load': 'R', 'lift': 'X', 'move': 'X', 'grid': 'R'},
         'rf': {'beta-bloccanti': 'v', 'statine': 'g', 'diabete': 'g', 'ipertensione': 'a', 'osteoporosi': 'r', 'asma': 'v'}}
PAGINA_PROVA = '<!DOCTYPE html><html><head><title>Prova</title></head><body style="background:#111;color:#ddd"><header><span class="bc">Prova</span></header><main id="prova-dentro">protocollo di prova</main></body></html>'


def _sandbox_prova(sandbox, larghezza=1920, def_=None):
    rotte = {'**/prova.html*': lambda r: r.fulfill(status=200, content_type='text/html', body=PAGINA_PROVA)}
    pg = sandbox(larghezza, rotte=rotte)
    assert pg.js("protoAggiungi(%s)" % json.dumps(def_ or PROVA)) is True
    pg.js(DEMO); pg.aspetta(800)
    return pg


def _metti_in(pg, cid, proto, giorni=0):
    """porta un cliente finto in un protocollo con un passaggio approvato di qualche giorno fa (come farebbe l'Admin)"""
    pg.js("""(function(){var c=_csList.filter(function(c){return c.id===%s})[0]; delete c.state.demoProto;
      var da=csCurrentProto(c)||'nuovo', t=Date.now()-%d*86400000;
      /* quello che il cliente ha fatto dopo quel giorno non c'è (era già in Prova) */
      function prima(x){ var d=x&&(x.ts||x.date); return !d || new Date(d).getTime() <= t; }
      if(Array.isArray(c.state.journal)) c.state.journal=c.state.journal.filter(prima);
      if(c.state.open&&Array.isArray(c.state.open.log)) c.state.open.log=c.state.open.log.filter(prima);
      c.state.passaggi=(c.state.passaggi||[]).concat([{id:'p'+t,da:da,a:%s,motivo:'obiettivo',stato:'approvato',ts:t,deciso:t,fatto:t,pt:'PR'}]);
      _clAperto=c.id;_clPtScelto={id:c.id,pt:'PR'};clDisegna()})()""" % (json.dumps(cid), giorni, json.dumps(proto)))
    pg.aspetta(300)


# ═══════════ 1. REGISTRO COMPLETO ═══════════

def test_l_elenco_dei_protocolli_si_legge():
    assert CHIAVI == ['lift', 'load', 'self', 'open', 'move', 'grid'], CHIAVI


@pytest.mark.parametrize('k', CHIAVI)
def test_registro_completo(sandbox, k):
    """per ogni protocollo dell'elenco c'è tutto quello che serve: se manca qualcosa, la prova dice cosa"""
    pg = sandbox(1920)
    pg.js(DEMO); pg.aspetta(600)
    manca = pg.js("""(function(k){var m=[], p=protoDi(k), tutti=protoChiavi();
      if(!p.nome) m.push('nome'); if(!/^#[0-9a-f]{6}$/i.test(p.colore||'')) m.push('colore');
      if(p.entra!==null && ['open','move','grid'].indexOf(p.entra)<0 && !/\\.html$/.test(p.entra)) m.push('entra: '+p.entra);
      if(CL_NOME[k]!==p.nome || CL_COLORE[k]!==p.colore) m.push('CL_NOME/CL_COLORE non allineati');
      var righe = k==='open' ? ['openMeta','openFinita'] : [k];
      righe.forEach(function(r){ var reg=PAS_REGOLE[r]; if(!reg){ m.push('PAS_REGOLE: manca la riga '+r); return; }
        tutti.forEach(function(a){ if(a!==k && ['L','R','X'].indexOf(reg[a])<0) m.push('PAS_REGOLE.'+r+': manca verso '+a); }); });
      ['nuovo'].concat(tutti.filter(function(x){return x!==k})).forEach(function(d){
        (d==='open'?['openMeta','openFinita']:[d]).forEach(function(r){ var reg=PAS_REGOLE[r]||{};
          if(['L','R','X'].indexOf(reg[k])<0) m.push('PAS_REGOLE.'+r+': manca la colonna '+k); }); });
      if(!rfValutato(k)) m.push('RF_PROTO: red flag non valutate');
      if(RFP_CHIAVI.indexOf(k)<0) m.push('pagina Red Flags: manca la colonna');
      if(PAS_PROTO.indexOf(k)<0) m.push('PAS_PROTO');
      if(!document.querySelector('#cl-filtri [data-proto="'+k+'"], .cl-f[data-proto="'+k+'"]')) m.push('filtro nell\\'elenco');
      var nomiMappa=[].map.call(document.querySelectorAll('#mappa .mp-p'),function(b){return b.textContent.trim()});
      if(p.grafico==='barra'){ if(!document.querySelector('#mp-leg .mp-'+k)) m.push('tasto nella barra del grafico (#mp-leg)'); }
      else if(nomiMappa.indexOf(p.nome)<0) m.push('grafico dei protocolli (#mappa)');
      return m})(%s)""" % json.dumps(k))
    assert manca == [], '%s: manca %s' % (k, manca)
    pg.nessun_errore()


def test_colori_del_grafico_uguali_all_elenco(sandbox):
    """il grafico è disegnato a mano: i suoi colori devono essere quelli di PROTOCOLLI (un colore cambiato in un posto solo si vede)"""
    pg = sandbox(1920)
    diversi = pg.js("""[].map.call(document.querySelectorAll('#mappa .mp-p'),function(b){var n=b.textContent.trim(),
        k=protoChiavi().filter(function(k){return CL_NOME[k]===n})[0], c=b.style.getPropertyValue('--c').trim();
        return k && c.toLowerCase()!==CL_COLORE[k].toLowerCase() ? n+' '+c+' invece di '+CL_COLORE[k] : null}).filter(Boolean)""")
    assert diversi == []


def test_regole_e_red_flag_come_decise(sandbox):
    pg = sandbox(960)
    assert pg.js("JSON.parse(JSON.stringify(PAS_REGOLE))") == REGOLE_APPROVATE
    assert pg.js("JSON.parse(JSON.stringify(RF_PROTO))") == RF_APPROVATE
    assert pg.js("PROTOCOLLI.filter(function(p){return !p.entra}).map(function(p){return p.k})") == ['lift'], 'oggi solo Lift non ha una pagina'


def test_finestra_regole_disegnata_dalla_tabella(sandbox):
    """la finestra "Regole dei passaggi" mostra esattamente PAS_REGOLE: ogni partenza, ogni protocollo, nel gruppo giusto
    (12/12: come flusso, libero · con richiesta · non si può; il reset compare solo dove c'è)"""
    pg = sandbox(1920)
    pg.js(DEMO); pg.aspetta(400)
    pg.js("pasSchemaApri('regole')"); pg.aspetta(300)
    letto = pg.js("""(function(){var o={};[].forEach.call(document.querySelectorAll('#ps-box .pf-r[data-psk]'),function(r){var k=r.dataset.psk;o[k]={};
  [].forEach.call(r.querySelectorAll('.pf-g'),function(g){[].forEach.call(g.querySelectorAll('[data-pf-a]'),function(i){o[k][i.getAttribute('data-pf-a')]=g.getAttribute('data-pf-g');});});});return o})()""")
    assert set(letto) == set(REGOLE_APPROVATE), letto.keys()
    for riga, regole in REGOLE_APPROVATE.items():
        da = 'open' if riga.startswith('open') else riga
        for a, v in regole.items():
            if a == da and v == 'X':
                assert a not in letto[riga], (riga, 'reset che non esiste')
            else:
                assert letto[riga].get(a) == v, (riga, a, letto[riga].get(a), v)
    assert pg.js("[].map.call(document.querySelectorAll('#ps-box .pf-testa b'),function(b){return b.textContent})") == ['Libero', 'Con richiesta', 'Non si può']
    pg.nessun_errore()

def test_niente_elenchi_di_protocolli_scritti_a_mano():
    """un elenco di protocolli scritto a mano fuori da PROTOCOLLI si dimentica quando se ne aggiunge uno.
    Ammessi solo: l'ordine delle colonne delle regole (che si completa da solo) e i percorsi dei clienti finti."""
    ammessi = ('PROTOCOLLI_ORDINE_REGOLE', 'ALTROVE', 'tappe', "'giro',")   # 12/12: i percorsi dei clienti finti che girano
    trovati = []
    for n, riga in enumerate(SORGENTE.splitlines(), 1):
        if re.search(r"\[\s*'(lift|load|self|open|move|grid)'\s*,\s*'(lift|load|self|open|move|grid)'\s*,\s*'(lift|load|self|open|move|grid)'", riga):
            if not any(a in riga for a in ammessi):
                trovati.append('%d: %s' % (n, riga.strip()[:120]))
    assert trovati == [], '\n'.join(trovati)


def test_niente_lift_scritto_a_mano_nelle_regole():
    """"Lift non ha una pagina" si legge da PROTOCOLLI (entra:null), non da un if scritto apposta"""
    assert "=== 'lift' && !LIFT_PRONTO" not in SORGENTE and 'LIFT_PRONTO)' not in SORGENTE


# ═══════════ 3. UN PROTOCOLLO NUOVO DI PROVA ═══════════

def test_prova_registro_completo(sandbox):
    pg = _sandbox_prova(sandbox)
    assert pg.js("protoChiavi()") == CHIAVI + ['prova']
    assert pg.js("rfValutato('prova')") and pg.js("RFP_CHIAVI.indexOf('prova')") == len(CHIAVI)
    assert pg.js("CL_NOME.prova") == 'Prova' and pg.js("CL_COLORE.prova") == '#5fb3c8'
    assert pg.js("!!document.querySelector('.cl-f[data-proto=\"prova\"]')"), 'filtro nell\'elenco'
    assert pg.js("protoAggiungi(%s)" % json.dumps(PROVA)) is False, 'due volte no'
    pg.nessun_errore()


def test_prova_regole_e_finestra(sandbox):
    pg = _sandbox_prova(sandbox)
    pg.js("pasSchemaApri('regole')"); pg.aspetta(300)
    letto = pg.js("""(function(){var o={};[].forEach.call(document.querySelectorAll('#ps-box .pf-r[data-psk]'),function(r){var k=r.dataset.psk;o[k]={};
  [].forEach.call(r.querySelectorAll('.pf-g'),function(g){[].forEach.call(g.querySelectorAll('[data-pf-a]'),function(i){o[k][i.getAttribute('data-pf-a')]=g.getAttribute('data-pf-g');});});});return o})()""")
    assert 'prova' in letto, 'la riga di Prova'
    assert set(letto['prova']) == set(k for k in PROVA['da']) - {'prova'}, ('la riga di Prova ha tutti i protocolli', letto['prova'])
    assert letto['nuovo'].get('prova') == 'R' and letto['openFinita'].get('prova') == 'L', 'la colonna di Prova nelle altre righe'
    pg.nessun_errore()


def test_prova_passaggi_e_red_flag(sandbox):
    pg = _sandbox_prova(sandbox)
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)==='open'&&!rfAccese(c).length})[0].id")
    cli = "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)
    # Open finita → Prova libero; Open a metà → richiesta (dalla sua colonna)
    finita = pg.js("pasOpenFinita(%s)" % cli)
    assert pg.js("pasRegola(%s,'open','prova')" % cli) == ('libero' if finita else 'richiesta')
    assert pg.js("pasRegola(%s,'move','prova')" % cli) == 'no'
    # con l'ipertensione Prova va approvato, con l'osteoporosi non è possibile
    pg.js("%s.state.redFlags={flags:{ipertensione:{attivo:true,dal:Date.now()}}}" % cli)
    assert pg.js("pasRegola(%s,'self','prova')" % cli) == 'richiesta'
    assert 'Prova va approvato' in pg.js("rfPerche(%s,'prova')" % cli)
    pg.js("%s.state.redFlags={flags:{osteoporosi:{attivo:true,dal:Date.now()}}}" % cli)
    assert pg.js("pasRegola(%s,'open','prova')" % cli) == 'no'
    # la pagina Red Flags ha la colonna di Prova
    pg.js("rfpOpen()"); pg.aspetta(400)
    assert 'Prova' in pg.js("document.getElementById('rfp-screen').textContent")
    pg.nessun_errore()


def test_prova_cliente_dentro_si_vede_ovunque(sandbox):
    """un cliente portato in Prova: elenco, filtro, quadro, timeline, Dettagli e storico parlano di Prova, col suo colore"""
    pg = _sandbox_prova(sandbox)
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)==='open'&&clSedute(c).length})[0].id")
    _metti_in(pg, cid, 'prova', giorni=20)
    assert pg.js("csCurrentProto(_csList.filter(function(c){return c.id===%s})[0])" % json.dumps(cid)) == 'prova'
    riga = '.cl-r[data-cl-id=%s]' % json.dumps(cid)
    assert 'Prova' in pg.js("document.querySelector(%s).textContent" % json.dumps(riga)), 'elenco'
    assert 'Prova' in pg.js("document.getElementById('cl-scheda').textContent"), 'quadro'
    assert pg.js("!!document.querySelector('#cl-scheda .cl-tl-linea[data-tr]')"), 'timeline'
    colori = pg.js("[].map.call(document.querySelectorAll('#cl-scheda .cl-tl-linea'),function(e){return getComputedStyle(e).backgroundColor})")
    assert 'rgb(95, 179, 200)' in colori, ('la corsia di Prova ha il suo colore', colori)
    pg.js("cdOpen(%s)" % json.dumps(cid)); pg.aspetta(400)
    assert 'Prova' in pg.js("document.getElementById('cd-screen').textContent"), 'Dettagli'
    pg.js("cdClose()"); pg.aspetta(200)
    pg.js("document.querySelector('.cl-f[data-proto=\"prova\"]').click()"); pg.aspetta(300)
    assert pg.js("[].map.call(document.querySelectorAll('.cl-r[data-cl-id]'),function(r){return r.dataset.clId})") == [cid], 'filtro'
    pg.nessun_errore()


def test_prova_si_entra_dalla_sua_pagina(sandbox):
    pg = _sandbox_prova(sandbox)
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)==='open'})[0].id")
    _metti_in(pg, cid, 'prova')
    pg.js("clEntra(%s)" % json.dumps(cid)); pg.aspetta(1500)
    assert pg.js("!document.getElementById('load-screen').classList.contains('off')")
    assert pg.js("document.getElementById('load-frame').contentWindow.location.pathname").endswith('/prova.html')
    assert 'Prova' in pg.js("document.getElementById('breadcrumb').textContent")
    pg.nessun_errore()


def test_prova_senza_pagina_non_si_entra(sandbox):
    d = dict(PROVA, entra=None)
    pg = _sandbox_prova(sandbox, def_=d)
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)==='open'})[0].id")
    cli = "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)
    assert pg.js("pasRegola(%s,'open','prova')" % cli) == 'no'
    assert 'non ha ancora una pagina' in pg.js("rfPerche(%s,'prova')" % cli)
    pg.js("pasSchemaApri('regole')"); pg.aspetta(300)
    assert pg.js("[].every.call(document.querySelectorAll('#ps-box .pf-r[data-psk]:not([data-psk=\"prova\"]) [data-pf-a=prova]'),function(i){return i.classList.contains('pf-senza')})"), 'Prova senza pagina: sbiadito ovunque'
    pg.nessun_errore()


def test_prova_senza_red_flag_valutate_non_si_va(sandbox):
    d = {k: v for k, v in PROVA.items() if k != 'rf'}
    pg = _sandbox_prova(sandbox, def_=d)
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)==='open'})[0].id")
    cli = "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)
    assert pg.js("rfValutato('prova')") is False
    assert pg.js("pasRegola(%s,'open','prova')" % cli) == 'no'
    assert 'manca la valutazione' in pg.js("rfPerche(%s,'prova')" % cli)
    pg.nessun_errore()


def test_prova_richiesta_e_approvazione_in_admin(sandbox):
    """una richiesta verso Prova arriva in Admin e, approvata, porta il cliente in Prova"""
    pg = _sandbox_prova(sandbox)
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)==='self'})[0].id")
    cli = "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)
    pg.js("delete %s.state.demoProto" % cli)
    assert pg.js("pasRegola(%s,'self','prova')" % cli) == 'richiesta'
    pg.js("""(function(){var c=%s,t=Date.now();c.state.passaggi=(c.state.passaggi||[]).concat([{id:'q'+t,da:'self',a:'prova',motivo:'obiettivo',stato:'attesa',ts:t,pt:'PR'}]);})()""" % cli)
    pg.js("adminOpen()"); pg.aspetta(500)
    testo = pg.js("document.getElementById('admin-modal').textContent")
    assert 'Prova' in testo, 'la richiesta verso Prova si vede in Admin'
    pid = pg.js("%s.state.passaggi.filter(function(p){return p.stato==='attesa'})[0].id" % cli)
    pg.js("pasDecidi(%s,%s,'si')" % (json.dumps(cid), json.dumps(pid))); pg.aspetta(300)
    assert pg.js("csCurrentProto(%s)" % cli) == 'prova'
    pg.nessun_errore()


# ═══════════ 4. INVARIANTI SU CLIENTI A CASO ═══════════

INVARIANTI = r"""(function(conProva, N){
  var seme = 12345; function caso(){ seme = (seme * 1103515245 + 12345) % 2147483648; return seme / 2147483648; }
  function uno(a){ return a[Math.floor(caso() * a.length)]; }
  var errori = [], tutti = protoChiavi(), RANK = {libero:0, richiesta:1, no:2};
  var c0 = _csList.filter(function(c){ return c.state && !c.state.uscito; })[0];
  for(var n = 0; n < N; n++){
    var c = JSON.parse(JSON.stringify(c0)); c.id = 'caso' + n; delete c.state.demoProto;
    var flags = {}; RF_VALUTATE.forEach(function(id){ if(caso() < 0.35) flags[id] = {attivo:true, dal:Date.now() - Math.floor(caso() * 400) * 86400000}; });
    c.state.redFlags = {flags:flags};
    var senza = JSON.parse(JSON.stringify(c)); senza.state.redFlags = {flags:{}};
    tutti.forEach(function(da){ tutti.forEach(function(a){
      if(a === da) return;
      var r = pasRegola(c, da, a), r0 = pasRegola(senza, da, a);
      if(!(r in RANK)) errori.push('valore strano ' + r + ' ' + da + '>' + a);
      if(RANK[r] < RANK[r0]) errori.push('le red flag hanno allargato ' + da + '>' + a + ' (' + r0 + '→' + r + ')');
      if(!protoPronto(a) && r !== 'no') errori.push('senza pagina si entra: ' + a);
      if(!rfValutato(a) && r !== 'no') errori.push('senza valutazione si va: ' + a);
      var lv = rfLivello(c, a).k;
      if(lv === 'r' && r !== 'no') errori.push('red flag "non possibile" ma ' + r + ': ' + da + '>' + a);
      if(lv === 'a' && r === 'libero') errori.push('red flag "approvazione" ma libero: ' + da + '>' + a);
      /* una red flag in più non allarga mai */
      var altra = RF_VALUTATE.filter(function(id){ return !flags[id]; })[0];
      if(altra){ var c2 = JSON.parse(JSON.stringify(c)); c2.state.redFlags.flags[altra] = {attivo:true, dal:Date.now()};
        if(RANK[pasRegola(c2, da, a)] < RANK[r]) errori.push('una red flag in più ha allargato ' + da + '>' + a); }
    }); });
    /* il semaforo della pagina Red Flags dice la stessa cosa delle regole, red flag per red flag */
    RF_VALUTATE.forEach(function(id){ RFP_CHIAVI.forEach(function(p, i){
      var uno1 = {state:{redFlags:{flags:{}}}}; uno1.state.redFlags.flags[id] = {attivo:true};
      if(rfValutato(p) && RFP_MATCH[id][i] !== rfLivello(uno1, p).k) errori.push('pagina Red Flags diversa dalle regole: ' + id + ' in ' + p);
    }); });
    try{ var fr = fuoriRegola(c); if(fr && ['a','r'].indexOf(fr.k) < 0) errori.push('fuori regola strano'); }catch(e){ errori.push('fuoriRegola: ' + e.message); }
  }
  return errori.filter(function(e, i, a){ return a.indexOf(e) === i; }).slice(0, 20);
})(__PROVA__, __N__)"""


@pytest.mark.parametrize('con_prova', (False, True), ids=('protocolli di oggi', 'con Prova'))
def test_invarianti_su_clienti_a_caso(sandbox, con_prova):
    pg = _sandbox_prova(sandbox) if con_prova else sandbox(960)
    if not con_prova:
        pg.js(DEMO); pg.aspetta(600)
    assert pg.js(INVARIANTI.replace('__PROVA__', 'true' if con_prova else 'false').replace('__N__', '300')) == []
    pg.nessun_errore()


def test_red_flag_stringono_cambiando_le_regole(sandbox):
    """se Paolo cambia una regola (qui: da Grid verso Load diventa libero), la Sandbox segue la tabella senza altro da toccare"""
    pg = sandbox(960)
    pg.js(DEMO); pg.aspetta(400)
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito})[0].id")
    cli = "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)
    pg.js("%s.state.redFlags={flags:{}}" % cli)
    assert pg.js("pasRegola(%s,'grid','load')" % cli) == 'richiesta'
    pg.js("PAS_REGOLE.grid.load='L'")
    assert pg.js("pasRegola(%s,'grid','load')" % cli) == 'libero'
    pg.js("pasSchemaApri('regole')"); pg.aspetta(300)
    assert pg.js("document.querySelector('#ps-box .pf-r[data-psk=\"grid\"] [data-pf-a=load]').parentNode.getAttribute('data-pf-g')") == 'L'
    pg.nessun_errore()


def test_prova_cliente_nuovo_la_puo_scegliere(sandbox):
    """il primo protocollo di un cliente nuovo si sceglie fra tutti quelli dell'elenco: c'è anche Prova, con la sua regola (richiesta)"""
    pg = _sandbox_prova(sandbox)
    cid = pg.js("(_csList.filter(function(c){return clStato(c).k==='nuovo'})[0]||{}).id")
    assert cid, 'nei clienti finti c\'è un cliente nuovo'
    pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna()" % (json.dumps(cid), json.dumps(cid))); pg.aspetta(300)
    scelte = pg.js("[].map.call(document.querySelectorAll('#cl-scheda .cl-primo button'),function(b){return b.textContent.trim()})")
    assert any('Prova' in x for x in scelte), scelte
    pg.nessun_errore()


def test_red_flag_nuova_senza_valutazione_blocca_in_sicurezza(sandbox):
    """se domani si aggiunge una red flag e non si dice cosa vuol dire per ogni protocollo, la Sandbox non indovina:
    i protocolli risultano "da valutare" e i passaggi non si fanno, finché la tabella non è completa"""
    pg = sandbox(960)
    pg.js(DEMO); pg.aspetta(400)
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito})[0].id")
    cli = "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)
    pg.js("RF_VALUTATE.push('rf-prova')")
    assert pg.js("protoChiavi().filter(function(k){return rfValutato(k)})") == []
    assert pg.js("pasRegola(%s,'self','open')" % cli) == 'no'
    pg.js("protoChiavi().forEach(function(k){RF_PROTO[k]['rf-prova']='v'})")
    assert pg.js("protoChiavi().filter(function(k){return !rfValutato(k)})") == []
    pg.nessun_errore()
