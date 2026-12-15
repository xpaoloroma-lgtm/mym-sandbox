"""
IL MODELLO DELLA SANDBOX (10/12/2026)
Paolo: "servono test strutturali di comprensione del sistema a livello concettuale".

Qui sotto ci sono i concetti della Sandbox, scritti come regole. Ogni regola ha la sua prova. Poi una prova fa vivere
dei clienti finti per centinaia di passi, con azioni a caso fatte con le funzioni vere della Sandbox, e dopo ogni passo
controlla che TUTTE le regole siano ancora vere e che le pagine dicano la stessa cosa.
Se domani cambia qualcosa (un protocollo nuovo, una regola, una pagina), queste regole dicono se il sistema ha ancora senso.

I CONCETTI
1. CLIENTE. Un cliente è sempre in uno e un solo stato:
   nuovo (nessun protocollo, nessuna richiesta) · in attesa (nessun protocollo, primo protocollo chiesto all'Admin) ·
   pronto (ha un protocollo, nessuna seduta) · attivo (ultima seduta da 30 giorni o meno) · fermo (oltre 30) · uscito.
2. PROTOCOLLO ATTUALE. È quello dell'ultimo passaggio fatto (libero o approvato). Una richiesta in attesa non lo cambia.
   Una richiesta rifiutata non lo cambia.
3. PASSAGGIO. Ha tre forme, decise dalla tabella delle regole e poi dalle red flag:
   libero (avviene subito, l'Admin riceve l'avviso) · richiesta (avviene solo se l'Admin approva) · non si può (non parte).
   Un cliente ha al massimo una richiesta in attesa alla volta.
4. RED FLAG. Stringono e non allargano mai: libero → richiesta → non si può.
   Approvare una richiesta che nel frattempo è diventata "non si può" non la esegue.
5. FUORI REGOLA. Un cliente è fuori regola solo se è entrato nel suo protocollo e oggi le red flag lo vorrebbero
   approvato (a) o lo escludono (r).
6. ADMIN. Da decidere sono esattamente: le richieste in attesa di tutti i clienti, più i clienti fuori regola che le red flag
   vorrebbero approvati (a) e su cui l'Admin non ha ancora detto niente. Gli avvisi sono i passaggi liberi non ancora visti.
7. STORIA. Niente si cancella: i passaggi e il diario crescono soltanto. Ogni passaggio fatto ha il suo segno nel diario.
8. LE PAGINE DICONO LA STESSA COSA. L'elenco e il quadro mostrano lo stesso protocollo e lo stesso stato del modello.
9. USCITA. Un cliente uscito non entra e non chiede passaggi; rientrando torna com'era (stesso protocollo, stessa storia).
10. GRID A TEMPO (12/12). In Grid si scrive solo fino alla scadenza che l'Admin ha dato (da 1 a 5 mesi; e ogni 6 mesi la riconferma, 14/12). Dopo, Grid si vede
   ma non si scrive. Per restare il trainer chiede negli ultimi 15 giorni (10 se il periodo è di 1 mese) o dopo la scadenza;
   c'è al massimo una richiesta aperta; i mesi di una proroga partono dalla scadenza. Uscendo da Grid il periodo si chiude.
"""
import json
import pytest

DEMO = "window.MYM_DEMO=true; _csList=demoGenera(); ingressoClose(); csOpen()"

# le regole del modello, in JavaScript: ognuna restituisce l'elenco di quello che non torna per un cliente
REGOLE = r"""
window.MODELLO = {
  stati: ['nuovo','attesa','pronto','attivo','fermo','uscito'],
  cliente: function(c){
    var e = [], st = c.state || {}, k = clStato(c).k, att = pasInAttesa(c), up = pasUltimo(c), proto = csCurrentProto(c);
    if(MODELLO.stati.indexOf(k) < 0) e.push('1 stato sconosciuto ' + k);
    if(!!st.uscito !== (k === 'uscito')) e.push('1 uscito non torna');
    if(k === 'nuovo' && (proto || att)) e.push('1 nuovo ma ha protocollo o richiesta');
    if(k === 'attesa' && (proto || !att)) e.push('1 in attesa ma ' + (proto ? 'ha un protocollo' : 'senza richiesta'));
    if(['pronto','attivo','fermo'].indexOf(k) >= 0 && !proto) e.push('1 ' + k + ' senza protocollo');
    if(k === 'pronto' && clSedute(c).length) e.push('1 pronto con sedute');
    if(pasLista(c).filter(function(p){ return p.stato === 'attesa'; }).length > 1) e.push('3 più di una richiesta in attesa');
    if(up && proto && proto !== up.a){
      /* il protocollo attuale è quello dell'ultimo passaggio, a meno di sedute fatte dopo in un altro (storia vecchia) */
      var dopo = clSedute(c).filter(function(s){ return String(s.date).slice(0,10) > pasGiorno(up.fatto); });
      if(!dopo.length) e.push('2 protocollo attuale ' + proto + ' ma ultimo passaggio verso ' + up.a);
    }
    pasLista(c).forEach(function(p){
      if(['attesa','approvato','rifiutato','libero'].indexOf(p.stato) < 0) e.push('3 passaggio in stato ' + p.stato);
      if((p.stato === 'approvato' || p.stato === 'libero') && !p.fatto) e.push('3 passaggio fatto senza data');
      if((p.stato === 'attesa' || p.stato === 'rifiutato') && p.fatto) e.push('2 richiesta non fatta ma con data');
    });
    var g = gridStatoTempo(c), t = gridTempo(c);
    if(proto !== 'grid' && g) e.push('10 stato di Grid fuori da Grid');
    if(g){
      if((g.k === 'scaduto') === gridModificabile(c)) e.push('10 scaduto ma si scrive (o il contrario)');
      if(t && (t.richieste || []).filter(function(r){ return r.stato === 'attesa'; }).length > 1) e.push('10 più di una richiesta di restare');
      if(t && t.scadenza){ var ult = t.periodi[t.periodi.length - 1]; if(!ult || ult.al !== t.scadenza || ult.mesi < 1 || ult.mesi > GRID_MESI_MAX) e.push('10 scadenza senza il suo periodo');
        else if(ult.al !== gridPiuMesi(ult.dal, ult.mesi)) e.push('10 periodo di ' + ult.mesi + ' mesi sbagliato'); }
      /* 14/12: chi è in Grid con una scadenza ha anche la riconferma, entro 6 mesi (più i 15 giorni in cui la si può dare in anticipo); passata la riconferma (o scadenza) non si scrive */
      var gs10 = gridStatoTempo(c);
      if(gs10 && gs10.scadenza){
        if(!gs10.riconferma) e.push('10 in Grid senza riconferma');
        else if(gs10.riconferma > gridPiuMesi(pasGiorno(oraVera() + GRID_PROROGA * 864e5), 6)) e.push('10 riconferma oltre i 6 mesi: ' + gs10.riconferma);
        var passata = gs10.giorni < 0 || gs10.giorniRic < 0;
        if(passata === gridModificabile(c)) e.push('10 ' + (passata ? 'passata la data ma si scrive' : 'nelle date ma non si scrive'));
      }
    }
    if(proto !== 'grid' && t && t.scadenza) e.push('10 fuori da Grid con una scadenza aperta');
    var fr = null; try{ fr = fuoriRegola(c); }catch(x){ e.push('5 fuoriRegola: ' + x.message); }
    if(fr){
      if(!proto || ['a','r'].indexOf(rfLivello(c, proto).k) < 0) e.push('5 fuori regola senza motivo');
      if(!clSedute(c).filter(function(s){ return s.proto === proto; }).length && !pasFatti(c).some(function(p){ return p.a === proto; })) e.push('5 fuori regola senza essere entrato');
    }
    return e;
  },
  /* la regola di un passaggio calcolata da zero, solo dalle tabelle e dalle leggi scritte qui sopra (non dalle funzioni della Sandbox):
     se la Sandbox dà un'altra risposta, una delle due ha capito male */
  regola: function(c, da, a){
    var riga = PAS_REGOLE[da === 'open' ? (pasOpenFinita(c) ? 'openFinita' : 'openMeta') : da] || {};
    var base = {L:'libero', R:'richiesta', X:'no'}[riga[a] || (da === a ? 'X' : 'R')];   /* 12/12: lo stesso protocollo è il reset, solo dove la tabella lo dice */
    if(!protoPronto(a)) return 'no';
    var tab = RF_PROTO[a]; if(!tab || RF_VALUTATE.some(function(id){ return !tab[id]; })) return 'no';
    var f = (c.state.redFlags && c.state.redFlags.flags) || {}, accese = RF_VALUTATE.filter(function(id){ return f[id] && f[id].attivo; });
    var peso = {v:0, g:1, a:2, r:3}, peggio = 0;
    accese.forEach(function(id){ peggio = Math.max(peggio, peso[tab[id]]); });
    var pesano = accese.filter(function(id){ return tab[id] !== 'v'; }).length;
    if(pesano >= 3) peggio = 3; else if(pesano >= 2) peggio = Math.max(peggio, 2);   /* la somma: 2 → approvazione, 3 → non si può */
    if(peggio === 3) return 'no';
    if(peggio === 2 && base === 'libero') return 'richiesta';
    return base;
  },
  admin: function(){
    var e = [], att = 0, avv = 0;
    pasClienti().forEach(function(c){ pasLista(c).forEach(function(p){ if(p.stato === 'attesa') att++; if(p.stato === 'libero' && !p.visto) avv++; });
      var fr = fuoriRegola(c); if(fr && fr.k === 'a' && !fr.vaCambiato && !c.state.uscito) att++; });
    att += gridDaDecidere().length;
    if(pasDaApprovare() !== att) e.push('6 Admin: da approvare ' + pasDaApprovare() + ' invece di ' + att);
    if(pasAvvisi() !== avv) e.push('6 Admin: avvisi ' + pasAvvisi() + ' invece di ' + avv);
    return e;
  },
  pagine: function(c){
    var e = [], r = document.querySelector('.cl-r[data-cl-id="' + c.id.replace(/"/g, '\\"') + '"]');
    var k = clStato(c).k, proto = csCurrentProto(c);
    if(k === 'uscito'){ return e; }
    if(!r){ e.push('8 manca nell\'elenco'); return e; }
    var t = r.textContent;
    if(proto && t.indexOf(CL_NOME[proto]) < 0) e.push('8 l\'elenco non dice ' + CL_NOME[proto]);
    if(_clAperto === c.id){
      var q = document.getElementById('cl-scheda'); if(q && proto && q.textContent.indexOf(CL_NOME[proto]) < 0) e.push('8 il quadro non dice ' + CL_NOME[proto]);
    }
    return e;
  }
};
"""

CAMMINO = r"""(function(PASSI, SEME){
  var seme = SEME; function caso(){ seme = (seme * 1103515245 + 12345) % 2147483648; return seme / 2147483648; }
  function uno(a){ return a[Math.floor(caso() * a.length)]; }
  var errori = [], fatti = {};
  var clienti = _csList.filter(function(c){ return c.state; }).slice(0, 14);
  clienti.forEach(function(c){ delete c.state.demoProto; });
  var prima = {}; clienti.forEach(function(c){ prima[c.id] = {p:pasLista(c).length, j:(c.state.journal || []).length}; });
  var MOTIVI = ['obiettivo','infortunio','rientro','frequenza'];
  for(var i = 0; i < PASSI; i++){
    var c = uno(clienti), da = csCurrentProto(c) || 'nuovo', k = clStato(c).k, az = uno(['chiedi','chiedi','decidi','decidi','redflag','esce','seduta','vede','giorni','grid','grid']);
    fatti[az] = (fatti[az] || 0) + 1;
    if(az === 'chiedi'){
      var verso = uno(protoChiavi()),   /* anche il reset (verso lo stesso protocollo) */ regola = pasRegola(c, da, verso), att = pasInAttesa(c), n0 = pasLista(c).length;
      if(regola !== MODELLO.regola(c, da, verso)) errori.push('4 la Sandbox dice ' + regola + ', le tabelle dicono ' + MODELLO.regola(c, da, verso) + ' · ' + da + '>' + verso);
      _pasApre = {id:c.id, a:verso, motivo:da === 'nuovo' ? 'primo' : uno(MOTIVI), nota:''};
      pasManda(c, 'PR');
      var n1 = pasLista(c).length;
      if(k === 'uscito' || att || regola === 'no'){ if(n1 !== n0 && regola === 'no') errori.push('3 partito un passaggio che non si può ' + da + '>' + verso); }
      else if(regola === 'libero' && csCurrentProto(c) !== verso) errori.push('3 libero ma non è avvenuto ' + da + '>' + verso);
      else if(regola === 'richiesta' && (csCurrentProto(c) || 'nuovo') !== da) errori.push('2 la richiesta ha cambiato il protocollo ' + da + '>' + verso);
    } else if(az === 'decidi'){
      var r = pasInAttesa(c); if(!r) continue;
      var si = caso() < 0.6, ora = pasRegola(c, r.da, r.a), mesi = 1 + Math.floor(caso() * 6);
      pasDecidi(c.id, r.id, si ? 'si' : 'no', r.a === 'grid' ? mesi : undefined);
      if(si && ora !== 'no' && r.a === 'grid' && (gridTempo(c) || {}).scadenza !== gridPiuMesi(giornoVero(), Math.min(mesi, GRID_MESI_MAX))) errori.push('10 approvato Grid per ' + mesi + ' mesi ma la scadenza è ' + (gridTempo(c) || {}).scadenza);
      if(si && ora !== 'no' && csCurrentProto(c) !== r.a) errori.push('2 approvato ma il protocollo non è cambiato');
      if(si && ora === 'no' && r.stato === 'approvato') errori.push('4 approvato un passaggio diventato impossibile');
      if(!si && (csCurrentProto(c) || 'nuovo') !== (r.da === 'nuovo' ? 'nuovo' : r.da) && r.da !== 'nuovo') errori.push('2 rifiutato ma il protocollo è cambiato');
    } else if(az === 'redflag'){
      var id = uno(RF_VALUTATE), f = c.state.redFlags = c.state.redFlags || {flags:{}}; f.flags = f.flags || {};
      if(f.flags[id] && f.flags[id].attivo && caso() < 0.5) f.flags[id].attivo = false; else f.flags[id] = {attivo:true, note:'', dal:Date.now()};
      pasSalva(c);
    } else if(az === 'esce'){
      var proto0 = csCurrentProto(c), storia0 = JSON.stringify(c.state.passaggi || []);
      if(c.state.uscito){ delete c.state.uscito; } else { c.state.uscito = new Date().toISOString(); }
      pasSalva(c);
      if(!c.state.uscito && (csCurrentProto(c) !== proto0 || JSON.stringify(c.state.passaggi || []) !== storia0)) errori.push('9 rientrando non è tornato com\'era');
    } else if(az === 'seduta'){
      var p = csCurrentProto(c); if(!p || c.state.uscito) continue;
      c.state.journal = c.state.journal || []; c.state.journal.push({ts:new Date().toISOString(), kind:'session', proto:p, pt:'PR'});
      if(c.state.open && Array.isArray(c.state.open.log) && p === 'open') c.state.open.log.push({date:new Date().toISOString().slice(0,10), type:'session', pt:'PR'});
      pasSalva(c);
      if(['attivo'].indexOf(clStato(c).k) < 0) errori.push('1 dopo una seduta di oggi lo stato è ' + clStato(c).k);
    } else if(az === 'giorni'){
      /* il tempo passa: da 1 a 40 giorni (l'ora "vera" della Sandbox si sposta) */
      var sc0 = Number(localStorage.getItem('sb_ora_scarto')) || 0; localStorage.setItem('sb_ora_scarto', String(sc0 + (1 + Math.floor(caso() * 40)) * 86400000));
    } else if(az === 'grid'){
      var gs = gridStatoTempo(c); if(!gs) continue;
      var ok = gridChiediProroga(c, 'PR');
      if(ok !== (!gs.attesa && (gs.k === 'proroga' || gs.k === 'scaduto'))) errori.push('10 richiesta di restare ' + (ok ? 'accettata' : 'rifiutata') + ' con Grid ' + gs.k);
      if(ok && caso() < 0.7){ var sc1 = gridTempo(c).scadenza, scaduto = gs.k === 'scaduto', m = 1 + Math.floor(caso() * 6);
        gridDecidiProroga(c.id, m);
        /* i mesi partono dalla scadenza se non è passata (anche quando a bloccare era la riconferma), sennò da oggi; al massimo 5 */
        var atteso = gridPiuMesi(sc1 && sc1 >= giornoVero() ? sc1 : giornoVero(), Math.min(m, GRID_MESI_MAX));
        if(gridTempo(c).scadenza !== atteso) errori.push('10 proroga di ' + m + ' mesi: scadenza ' + gridTempo(c).scadenza + ' invece di ' + atteso);
        if(!gridModificabile(c)) errori.push('10 prorogato ma non si scrive'); }
      else if(ok){ gridDecidiProroga(c.id, 'no'); }
      /* 14/12 la riconferma dei 6 mesi, quando è da decidere: sì o no a caso */
      var g2 = gridStatoTempo(c);
      if(g2 && g2.ricDaDecidere && caso() < 0.6){ var ric0 = g2.riconferma, si2 = caso() < 0.7; gridRiconferma(c.id, si2);
        if(si2 && gridTempo(c).riconferma !== gridPiuMesi(ric0 >= giornoVero() ? ric0 : giornoVero(), 6)) errori.push('10 riconferma: la prossima è ' + gridTempo(c).riconferma); }
    } else if(az === 'vede'){
      _clAperto = c.id; _clPtScelto = {id:c.id, pt:'PR'};
    }
    try{ clDisegna(); }catch(x){ errori.push('disegno: ' + x.message); }
    clienti.forEach(function(x){ MODELLO.cliente(x).concat(MODELLO.pagine(x)).forEach(function(m){ errori.push(m + ' · ' + x.id + ' · passo ' + i + ' (' + az + ')'); }); });
    MODELLO.admin().forEach(function(m){ errori.push(m + ' · passo ' + i); });
    clienti.forEach(function(x){ if(pasLista(x).length < prima[x.id].p || (x.state.journal || []).length < prima[x.id].j) errori.push('7 si è perso qualcosa · ' + x.id + ' · passo ' + i);
      prima[x.id] = {p:pasLista(x).length, j:(x.state.journal || []).length}; });
    if(errori.length > 15) break;
  }
  return {errori: errori.filter(function(e, i, a){ return a.indexOf(e) === i; }).slice(0, 15), fatti: fatti};
})(__PASSI__, __SEME__)"""


@pytest.fixture
def modello(sandbox):
    def _f(larghezza=1920):
        pg = sandbox(larghezza)
        pg.js(DEMO); pg.aspetta(600)
        pg.js("window.confirm=function(){return true}")
        pg.js(REGOLE)
        return pg
    return _f


def test_i_clienti_finti_rispettano_il_modello(modello):
    """prima di tutto: i clienti di esempio, così come nascono, rispettano tutte le regole"""
    pg = modello()
    e = pg.js("[].concat.apply([], _csList.filter(function(c){return c.state}).map(function(c){return MODELLO.cliente(c).concat(MODELLO.pagine(c)).map(function(m){return m+' · '+c.id})})).concat(MODELLO.admin())")
    assert e == [], '\n'.join(e)
    pg.nessun_errore()


@pytest.mark.parametrize('seme', (1, 7, 42, 2026))
def test_cammino_a_caso_il_modello_regge(modello, seme):
    """300 passi a caso (chiedere, decidere, red flag, uscire e rientrare, sedute) e dopo ogni passo tutte le regole"""
    pg = modello()
    r = pg.js(CAMMINO.replace('__PASSI__', '300').replace('__SEME__', str(seme)))
    assert r['errori'] == [], '\n'.join(r['errori'])
    assert all(r['fatti'].get(a, 0) > 10 for a in ('chiedi', 'decidi', 'redflag', 'esce', 'seduta')), r['fatti']
    pg.nessun_errore()


def test_cammino_con_un_protocollo_nuovo(modello):
    """lo stesso cammino con un protocollo in più (Prova): il modello non dipende da quali protocolli ci sono"""
    from test_protocolli import PROVA
    pg = modello()
    assert pg.js("protoAggiungi(%s)" % json.dumps(PROVA)) is True
    pg.js("clDisegna()")
    r = pg.js(CAMMINO.replace('__PASSI__', '300').replace('__SEME__', '99'))
    assert r['errori'] == [], '\n'.join(r['errori'])
    pg.nessun_errore()


# ── le regole una per una, con un caso costruito apposta ──

def _uno(pg, stato='open'):
    return pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)===%s&&!pasInAttesa(c)})[0].id" % json.dumps(stato))


def _c(cid):
    return "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)


def test_regola_2_la_richiesta_non_sposta(modello):
    pg = modello()
    cid = _uno(pg, 'self'); c = _c(cid)
    pg.js("delete %s.state.demoProto; %s.state.redFlags={flags:{}}" % (c, c))
    assert pg.js("pasRegola(%s,'self','grid')" % c) == 'richiesta'
    pg.js("_pasApre={id:%s,a:'grid',motivo:'infortunio',nota:''}; pasManda(%s,'PR')" % (json.dumps(cid), c))
    assert pg.js("csCurrentProto(%s)" % c) == 'self' and pg.js("clStato(%s).k" % c) != 'attesa'
    pid = pg.js("pasInAttesa(%s).id" % c)
    pg.js("pasDecidi(%s,%s,'no')" % (json.dumps(cid), json.dumps(pid)))
    assert pg.js("csCurrentProto(%s)" % c) == 'self', 'rifiutata: resta'
    pg.nessun_errore()


def test_regola_3_una_richiesta_alla_volta(modello):
    pg = modello()
    cid = _uno(pg, 'self'); c = _c(cid)
    pg.js("delete %s.state.demoProto; %s.state.redFlags={flags:{}}" % (c, c))
    pg.js("_pasApre={id:%s,a:'grid',motivo:'infortunio',nota:''}; pasManda(%s,'PR')" % (json.dumps(cid), c))
    n = pg.js("pasLista(%s).length" % c)
    pg.js("_pasApre={id:%s,a:'move',motivo:'infortunio',nota:''}; pasManda(%s,'PR')" % (json.dumps(cid), c))
    assert pg.js("pasLista(%s).length" % c) == n
    pg.nessun_errore()


def test_regola_4_approvare_un_impossibile_non_lo_esegue(modello):
    pg = modello()
    cid = _uno(pg, 'self'); c = _c(cid)
    pg.js("delete %s.state.demoProto; %s.state.redFlags={flags:{}}" % (c, c))
    pg.js("_pasApre={id:%s,a:'lift',motivo:'obiettivo',nota:''}; pasManda(%s,'PR')" % (json.dumps(cid), c))
    assert pg.js("pasInAttesa(%s)" % c) is None, 'verso Lift (senza pagina) non parte nemmeno'
    pg.js("_pasApre={id:%s,a:'grid',motivo:'obiettivo',nota:''}; pasManda(%s,'PR')" % (json.dumps(cid), c))
    pid = pg.js("pasInAttesa(%s).id" % c)
    pg.js("var g=RF_PROTO.grid['asma']; RF_PROTO.grid['asma']='r'; %s.state.redFlags={flags:{asma:{attivo:true,dal:Date.now()}}}" % c)
    pg.js("pasDecidi(%s,%s,'si')" % (json.dumps(cid), json.dumps(pid)))
    assert pg.js("csCurrentProto(%s)" % c) == 'self'
    pg.nessun_errore()


def test_regola_6_admin_conta_giusto(modello):
    pg = modello()
    assert pg.js("MODELLO.admin()") == []
    cid = _uno(pg, 'self'); c = _c(cid)
    pg.js("delete %s.state.demoProto; %s.state.redFlags={flags:{}}" % (c, c))
    prima = pg.js("pasDaApprovare()")
    pg.js("_pasApre={id:%s,a:'grid',motivo:'obiettivo',nota:''}; pasManda(%s,'PR')" % (json.dumps(cid), c))
    assert pg.js("pasDaApprovare()") == prima + 1
    pg.js("adminOpen()"); pg.aspetta(400)
    assert cid in pg.js("document.getElementById('admin-modal').textContent")
    pg.nessun_errore()


def test_regola_9_uscito_non_entra_e_rientra_com_era(modello):
    pg = modello()
    cid = _uno(pg, 'open'); c = _c(cid)
    proto = pg.js("csCurrentProto(%s)" % c)
    pg.js("%s.state.uscito=new Date().toISOString(); clDisegna()" % c)
    assert pg.js("clStato(%s).k" % c) == 'uscito'
    pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'PR'}; clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid))); pg.aspetta(300)
    assert pg.js("document.getElementById('duo-screen').classList.contains('off')"), 'uscito: non si entra'
    pg.js("delete %s.state.uscito; clDisegna()" % c)
    assert pg.js("csCurrentProto(%s)" % c) == proto
    pg.nessun_errore()


# ── il modello si accorge dei guasti: si rompe apposta una regola della Sandbox e il cammino deve dirlo ──
GUASTI = [
    ('una richiesta passa senza Admin', "pasLibero=function(){return true}"),
    ('le red flag non chiedono più l\'approvazione', "var _r=rfLivello; rfLivello=function(c,p){var l=_r(c,p); return l.k==='a'?{k:'v',da:[]}:l}"),
    ('l\'Admin rifiuta ma il passaggio avviene', "var _d=pasDecidi; pasDecidi=function(a,b,c){return _d(a,b,c==='no'?'si':c)}"),
    ('l\'Admin non vede le richieste', "pasDaApprovare=function(){return 0}"),
    ('le red flag allargano', "var _g=pasRegola; pasRegola=function(c,d,a){var r=_g(c,d,a); return r==='no'?'richiesta':r}"),
]


@pytest.mark.parametrize('guasto', GUASTI, ids=[g[0] for g in GUASTI])
def test_il_modello_si_accorge_dei_guasti(modello, guasto):
    """una prova che passa sempre non serve: qui si rompe la Sandbox apposta e il modello deve accorgersene"""
    pg = modello()
    pg.js(guasto[1])
    r = pg.js(CAMMINO.replace('__PASSI__', '300').replace('__SEME__', '1'))
    assert r['errori'], 'il guasto "%s" non è stato visto' % guasto[0]
