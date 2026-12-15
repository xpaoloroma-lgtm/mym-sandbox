"""MOVE (15/12/2026): i blocchi hanno le caratteristiche dei due parametri del foglio Esercizi (posizione e famiglia),
la seduta salva i suoi blocchi e le note nel cliente, e lo storico di Move dice quali blocchi e quali stimoli sono stati dati."""
import json, os
from test_percorsi import _demo, _cli, _entra, _cornice, _oggi

FOTO = os.environ.get('MOVE_FOTO')


def _move(pg, larghezza):
    _demo(pg)
    cid = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)==='move'&&clStato(c).k==='attivo'&&clSedute(c).filter(function(s){return s.proto==='move'}).length>=4})[0].id")
    _entra(pg, cid); pg.aspetta(4000)
    fr = _cornice(pg, 'move-seduta')
    assert fr
    return cid, fr


def test_blocchi_di_esempio_con_famiglie_e_posizioni(sandbox):
    pg = sandbox(1920)
    cid, fr = _move(pg, 1920)
    if FOTO: pg.p.screenshot(path=FOTO + '/move1920.png')
    n = fr.evaluate("LIB.length")
    assert n >= 16, 'più blocchi di esempio'
    # ogni blocco di esempio mostra le sue famiglie (demo) e ha la barra colorata
    assert fr.evaluate("[].every.call(document.querySelectorAll('#bl .bk'),function(b){return b.querySelector('.fams .fam')})")
    fams = fr.evaluate("(function(){var m={};LIB.forEach(function(b){moveFamiglie(b,ESE).forEach(function(f){m[f]=1})});return Object.keys(m).length})()")
    assert fams >= 8, 'gli esempi coprono quasi tutte le famiglie'
    # filtro per famiglia
    fr.evaluate("document.querySelector('#filtri [data-ff=\"Overhead\"]').click()")
    vis = fr.evaluate("[].map.call(document.querySelectorAll('#bl .bk'),function(b){return b.dataset.b})")
    assert vis and all(fr.evaluate("moveFamiglie(LIB.filter(function(b){return b.id===%s})[0],ESE).indexOf('Overhead')!==-1" % json.dumps(i)) for i in vis)
    # filtro per posizione: dalla posizione degli esercizi
    fr.evaluate("document.querySelector('#filtri [data-ff=\"Overhead\"]').click(); document.querySelector('#filtri [data-f=\"Seduto\"]').click()")
    assert fr.evaluate("[].every.call(document.querySelectorAll('#bl .bk'),function(b){return movePosizioni(LIB.filter(function(x){return x.id===b.dataset.b})[0],ESE).indexOf('Seduto')!==-1})")
    pg.nessun_errore()


def test_storico_di_move_blocchi_e_stimoli(sandbox):
    pg = sandbox(1920)
    cid, fr = _move(pg, 1920)
    passate = pg.js("clSedute(%s).filter(function(s){return s.proto==='move'&&s.date<'%s'}).length" % (_cli(pg, cid), _oggi(pg)))
    assert fr.evaluate("document.getElementById('tl-panel').classList.contains('mv-fisso')"), 'a 1920 lo storico resta aperto'
    col = fr.evaluate("document.querySelectorAll('#mv-sto .mv-h .mv-c').length")
    assert col == min(10, passate + 1), 'una colonna per seduta, l\'ultima è oggi'
    assert fr.evaluate("document.querySelector('#mv-sto .mv-h .mv-c:last-of-type').textContent") == 'oggi'
    assert fr.evaluate("document.querySelectorAll('#mv-sto .mv-r:not(.mv-h)').length") == 9 + 4, 'nove famiglie e quattro posizioni'
    # le sedute di esempio sono sempre le stesse
    a = fr.evaluate("JSON.stringify(mvSedute())"); b = fr.evaluate("JSON.stringify(mvSedute())")
    assert a == b
    # il conto a destra di ogni riga è il numero di sedute con quello stimolo
    ok = fr.evaluate("""(function(){var S=mvSedute().slice(-MV_N);return MOVE_FAM.every(function(f,i){
      var n=S.filter(function(s){return s.blocchi.some(function(b){return moveFamiglie(b,ESE).indexOf(f)!==-1})}).length;
      var r=document.querySelectorAll('#mv-sto .mv-r:not(.mv-h)')[i]; return +r.querySelector('.mv-n').textContent===n;})})()""")
    assert ok
    # l'elenco: prima oggi, poi le altre dalla più recente, date gg/mm/aaaa
    date = fr.evaluate("[].map.call(document.querySelectorAll('#mv-sto .mv-sd-d'),function(d){return d.textContent})")
    assert date[0] == 'Oggi' and all(len(d) == 10 and d[2] == '/' for d in date[1:])
    if FOTO: pg.p.screenshot(path=FOTO + '/move-sto.png')
    pg.nessun_errore()


def test_la_seduta_salva_blocchi_e_note(sandbox):
    pg = sandbox(1920)
    cid, fr = _move(pg, 1920)
    # si toglie un blocco: la seduta di oggi si salva nel cliente
    fr.evaluate("document.querySelector('#blocchi [data-via]').click()"); pg.aspetta(600)
    oggi = _oggi(pg)
    s = pg.js("(%s.state.moveSedute||[]).filter(function(s){return s.data===%s})[0]" % (_cli(pg, cid), json.dumps(oggi)))
    assert s and len(s['blocchi']) == 2
    assert all('e' in b and 'nome' in b for b in s['blocchi'])
    # note
    fr.evaluate("var c=document.getElementById('carta'); c.innerHTML='<div>spalla meglio</div>'; c.dispatchEvent(new Event('input'))"); pg.aspetta(900)
    assert 'spalla meglio' in pg.js("%s.state.moveNote" % _cli(pg, cid))
    # si esce e si rientra: la seduta riparte da lì, le note pure
    pg.js("closeLoadFrame && closeLoadFrame()") if pg.js("typeof closeLoadFrame==='function'") else None
    _entra(pg, cid); pg.aspetta(4000)
    fr = _cornice(pg, 'move-seduta')
    fr.evaluate("location.reload()"); pg.aspetta(3000)
    fr = _cornice(pg, 'move-seduta')
    assert fr.evaluate("SED.filter(function(x){return x}).length") == 2
    assert 'spalla meglio' in fr.evaluate("document.getElementById('carta').innerHTML")
    pg.nessun_errore()


def test_meta_monitor(sandbox):
    for w, h in ((960, 900), (940, 860)):
        pg = sandbox(w, altezza=h)
        cid, fr = _move(pg, w)
        assert not fr.evaluate("document.getElementById('tl-panel').classList.contains('mv-fisso')"), 'a metà monitor lo storico resta a scomparsa'
        # i blocchi della seduta non escono dalla loro colonna, niente righe tagliate fuori dalla pagina
        assert fr.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
        # si tiene aperto con il tasto e la seduta resta usabile
        fr.evaluate("document.getElementById('mv-fissa').click()"); pg.aspetta(300)
        assert fr.evaluate("document.getElementById('tl-panel').classList.contains('mv-fisso')")
        if FOTO: pg.p.screenshot(path=FOTO + '/move%d.png' % w)
        fr.evaluate("document.getElementById('mv-fissa').click()"); pg.aspetta(200)
        pg.nessun_errore()


def test_cliente_vero_senza_famiglie(sandbox):
    """Fuori dalla demo le famiglie si leggono solo dal foglio Esercizi: senza famiglie lo storico mostra le posizioni e lo dice."""
    pg = sandbox(1920)
    cid, fr = _move(pg, 1920)
    fr.evaluate("MOVE_FAM_DEMO={}; mvStorico()")
    assert fr.evaluate("document.querySelectorAll('#mv-sto .mv-r:not(.mv-h)').length") == 4
    assert 'famiglia' in fr.evaluate("document.querySelector('#mv-sto .mv-nota').textContent")
    pg.nessun_errore()
