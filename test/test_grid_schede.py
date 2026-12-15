"""
LE SCHEDE DI GRID (15/12/2026). Paolo: "se si cambia si cambia" — una scheda alla volta, niente schede che vanno avanti in parallelo;
chi lavora deve capire al volo. Regole:
- la scheda nuova si usa da subito; quella di prima diventa PASSATA (con dal → al, tabella e sedute intatte, si legge e non si modifica);
- le passate oltre le ultime due vanno da sole in ARCHIVIO con la loro tabella (prima restava solo la descrizione) e si aprono da lì;
- niente archiviazione da confermare prima di scrivere la nuova;
- le sedute vanno sempre sulla scheda in uso, una al giorno anche se oggi si è cambiata scheda;
- senza scheda in uso la seduta non si perde (prima spariva in silenzio);
- sulle passate e sull'archivio gli strumenti di scrittura sono spenti.
"""
import json
from test_modello import DEMO

DESC = 'Lavoro di forza per arti inferiori e core, due volte a settimana, carichi moderati'


def _dentro(sandbox, cid=None, w=1920):
    pg = sandbox(w, altezza=900); pg.js(DEMO); pg.aspetta(400)
    cid = cid or pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)==='grid'&&gridModificabile(c)&&gridStatoTempo(c).k!=='senza'})[0].id")
    pg.js("_currentPT='PR'; csOpen(); _clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna(); clEntra(%s)" % ((json.dumps(cid),) * 3))
    pg.aspetta(2500)
    pg.js("if(typeof sessionAutoClose==='function') sessionAutoClose(); if(window._sessionAutoTimer){clearTimeout(_sessionAutoTimer);_sessionAutoTimer=null}")
    return pg, cid


def _nuova(pg, k=0, sedute=10):
    pg.js("gridNewSchedaOpen()"); pg.aspetta(150)
    assert pg.js("document.getElementById('grid-new-modal').classList.contains('open')"), 'si apre subito, senza archiviare prima'
    pg.p.fill('#grid-new-desc-input', DESC + ' ' + str(k))
    pg.p.fill('#grid-new-activefor-input', str(sedute))
    pg.js("document.querySelector('#grid-new-pt-strip .grid-modal-pt-btn').click()")
    pg.p.click('#grid-new-confirm-btn'); pg.aspetta(250)


def test_una_scheda_alla_volta(sandbox):
    pg, cid = _dentro(sandbox)
    prima = pg.js("state.grid.schede.filter(function(s){return s.isCurrent})[0].id")
    _nuova(pg, 0)
    r = pg.js("""(function(){var sc=state.grid.schede; return {inuso:sc.filter(function(s){return s.isCurrent&&!s.archivedAt}).map(function(s){return s.description}),
      bozze:sc.filter(function(s){return s.status==='draft'}).length, vecchia:(sc.concat(state.grid.archive||[]).filter(function(s){return s.id===%s})[0]||{})}})()""" % json.dumps(prima))
    assert len(r['inuso']) == 1 and r['inuso'][0].endswith(' 0'), r
    assert r['bozze'] == 0
    assert r['vecchia'].get('finitaIl') and not r['vecchia'].get('isCurrent'), 'quella di prima è passata, con il giorno in cui è finita'
    assert pg.js("document.querySelector('#grid-page-current .grid-scheda-label').textContent") == 'In uso'
    pg.nessun_errore()


def test_passate_e_archivio_con_la_tabella(sandbox):
    pg, cid = _dentro(sandbox)
    for k in range(4):
        _nuova(pg, k)
    n = pg.js("state.grid.schede.filter(function(s){return !s.isCurrent&&!s.archivedAt}).length")
    assert n == 2, 'restano due passate'
    arch = pg.js("state.grid.archive.map(function(a){return (a.cells||[]).length})")
    assert arch and any(x > 0 for x in arch), ('in archivio c\'è la tabella', arch)
    # si apre e si legge
    pg.js("gridGoToPage(0)"); pg.aspetta(300)
    pg.js("[].filter.call(document.querySelectorAll('.grid-archive-row'),function(r){var a=state.grid.archive.filter(function(x){return x.id===r.dataset.id})[0];return a&&(a.cells||[]).length})[0].click()"); pg.aspetta(200)
    assert pg.js("document.getElementById('grid-vedi-modal').classList.contains('open')")
    assert pg.js("!!document.querySelector('#grid-vedi-modal table')")
    # sulle pagine che non sono la scheda in uso gli strumenti sono spenti
    assert pg.js("document.querySelector('.grid-toolbar').classList.contains('sola-lettura')")
    pg.js("document.getElementById('grid-vedi-modal').classList.remove('open'); gridResetToCurrentPage()"); pg.aspetta(200)
    assert not pg.js("document.querySelector('.grid-toolbar').classList.contains('sola-lettura')")
    pg.nessun_errore()


def test_sedute_sulla_scheda_in_uso_una_al_giorno(sandbox):
    pg, cid = _dentro(sandbox)
    pg.js("gridLogSession('10:00')")
    tot0 = pg.js("state.grid.schede.concat(state.grid.archive||[]).reduce(function(a,s){return a+(s.log||[]).length},0)")
    _nuova(pg, 0)
    pg.js("gridLogSession('18:00')")
    tot1 = pg.js("state.grid.schede.concat(state.grid.archive||[]).reduce(function(a,s){return a+(s.log||[]).length},0)")
    assert tot1 == tot0, 'cambiando scheda oggi non si segna una seconda seduta'
    assert pg.js("gridSedutaOggi(state)")
    pg.nessun_errore()


def test_senza_scheda_la_seduta_non_si_perde(sandbox):
    pg, cid = _dentro(sandbox)
    # nessuna scheda
    pg.js("state.grid.schede=[]; state.grid.archive=[]; state.grid.log=[]")
    pg.js("gridLogSession('10:00')")
    r = pg.js("state.grid.schede.filter(function(s){return s.isCurrent}).map(function(s){return [s.sessionCount, s.activeFor]})")
    assert r == [[1, None]], r
    # solo una bozza (vecchia logica): si usa da oggi
    pg.js("state.grid.schede=[{id:'b',cells:[],log:[],description:'bozza',createdAt:new Date().toISOString(),isCurrent:false,status:'draft',sessionCount:0,activeFor:8}]; state.grid.archive=[]; state.grid.log=[]")
    pg.js("gridLogSession('10:00')")
    assert pg.js("state.grid.schede[0].isCurrent && state.grid.schede[0].status") == 'active'
    assert pg.js("state.grid.schede[0].sessionCount") == 1
    pg.nessun_errore()


def test_bozza_vecchia_va_usata_prima_di_una_nuova(sandbox):
    pg, cid = _dentro(sandbox)
    pg.js("state.grid.schede.push({id:'b2',cells:[],log:[],description:'bozza',createdAt:new Date().toISOString(),isCurrent:false,status:'draft',sessionCount:0,activeFor:8,createdBy:'Ale'})")
    pg.js("gridNewSchedaOpen()"); pg.aspetta(150)
    assert not pg.js("document.getElementById('grid-new-modal').classList.contains('open')")
    assert pg.js("document.getElementById('grid-finalize-modal').classList.contains('open')"), 'prima si usa la bozza che c\'è'
    pg.js("gridFinalizeConfirm()"); pg.aspetta(200)
    assert pg.js("state.grid.schede.filter(function(s){return s.isCurrent&&!s.archivedAt}).length") == 1
    assert pg.js("state.grid.schede.filter(function(s){return s.id==='b2'})[0].isCurrent")
    pg.nessun_errore()


def test_a_meta_schermo(sandbox):
    pg, cid = _dentro(sandbox, w=960)
    _nuova(pg, 0)
    r = pg.js("""(function(){var h=document.querySelector('#grid-page-current .grid-current-header')||document.querySelector('#grid-page-current'); var b=h.getBoundingClientRect();
      var bt=document.getElementById('grid-new-scheda-btn'); var r=bt?bt.getBoundingClientRect():null;
      return [!!r && r.right<=window.innerWidth+1 && r.width>0]})()""")
    assert r == [True], r
    pg.nessun_errore()
