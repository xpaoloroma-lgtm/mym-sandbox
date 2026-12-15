"""LOAD (15/12/2026): i dati di esempio. Solo nella demo; ogni cliente la sua scheda, sempre la stessa; date vere; nomi veri."""
import json
from test_percorsi import _demo, _entra, _cornice, _cli


def _load(pg, n=0):
    _demo(pg)
    ids = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)==='load'&&clStato(c).k==='attivo'}).map(function(c){return c.id})")
    cid = ids[n % len(ids)]
    _entra(pg, cid); pg.aspetta(4000)
    fr = _cornice(pg, 'load.html')
    fr.evaluate("(function(){var b=[].filter.call(document.querySelectorAll('button'),function(x){return /consultazione/i.test(x.textContent)&&x.offsetParent})[0]; if(b) b.click();})()")
    pg.aspetta(400)
    return cid, fr


def test_load_demo_nomi_veri_e_carichi(sandbox):
    pg = sandbox(1920)
    cid, fr = _load(pg)
    nomi = fr.evaluate("[].map.call(document.querySelectorAll('#zlist .dd .v'),function(v){return v.textContent})")
    assert nomi and not any(n.startswith('Es. ') for n in nomi), nomi
    assert fr.evaluate("inIper().length") >= 1
    # il fondamentale in ipertrofia ha un carico e uno storico che sale nei giorni di seduta
    for s in fr.evaluate("inIper().map(function(s){return s.id})"):
        st = fr.evaluate("ST[%s].storico" % json.dumps(s))
        assert st and fr.evaluate("ST[%s].kgSalvato" % json.dumps(s)) == st[-1]['val']
        num = [float(x['val'].replace('kg', '').replace(',', '.')) for x in st]
        assert num == sorted(num)
        sedute = fr.evaluate("LOG.filter(function(e){return e.t==='session'}).map(function(e){return e.g})")
        assert all(x['g'] in sedute for x in st), 'i cambi di carico cadono in giorni di seduta'
    # le sedute sono quelle in Load della Sandbox
    n_sb = pg.js("clSedute(%s).filter(function(s){return s.proto==='load'&&s.date<'%s'}).length" % (_cli(pg, cid), pg.js("(function(){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)})()")))
    assert fr.evaluate("LOG.filter(function(e){return e.t==='session'}).length") == n_sb
    # le date sono quelle vere: OGGI è oggi
    assert fr.evaluate("dataDi(OGGI)") == fr.evaluate("(function(){var d=new Date();return d.getDate()+' '+NOMEM[d.getMonth()]})()")
    # ogni variazione va da un esercizio della corsia a quello dopo
    for e in fr.evaluate("LOG.filter(function(e){return e.t==='variation'})"):
        segs = fr.evaluate("LANES.filter(function(L){return L.id===%s})[0].segs.map(function(s){return s.x})" % json.dumps(e['fam']))
        assert e['from'] in segs and e['to'] in segs
    pg.nessun_errore()


def test_load_demo_sempre_uguale_e_diverso_per_cliente(sandbox):
    pg = sandbox(960, altezza=900)
    a_cid, fr = _load(pg, 0)
    a = fr.evaluate("JSON.stringify([LANES,ST])")
    pg2 = sandbox(960, altezza=900)
    _, fr2 = _load(pg2, 0)
    assert fr2.evaluate("JSON.stringify([LANES,ST])") == a
    pg3 = sandbox(960, altezza=900)
    b_cid, fr3 = _load(pg3, 1)
    if b_cid != a_cid:
        assert fr3.evaluate("JSON.stringify([LANES,ST])") != a
    pg.nessun_errore()


def test_load_fuori_demo_non_cambia(apri):
    pg = apri('load.html', 1920, 1000)
    assert pg.js("ST.row.ex") == 'Es. C' and pg.js("dataDi(0)") == '13 apr'
