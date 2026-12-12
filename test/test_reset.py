"""
RESET (12/12/2026): lo stesso protocollo verso se stesso. Paolo: Open a metà su Open "si può con richiesta" (il cliente o qualcuno
vuole ricominciare), Self e Load "vedi te" (scelta: libero), Open finita, Move, Grid e Lift niente reset.
Nel cambio di protocollo il reset compare come "Reset" accanto agli altri protocolli, solo dove esiste.
"""
import json
from test_modello import DEMO


def _cli(pg, cond):
    return pg.js("(_csList.filter(function(c){return c.state&&!c.state.uscito&&clStato(c).k==='attivo'&&!rfAccese(c).length&&(%s)})[0]||{}).id" % cond)


def _c(cid):
    return "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)


def test_reset_di_open_a_meta_con_richiesta(sandbox):
    pg = sandbox(1920); pg.js(DEMO); pg.aspetta(500)
    cid = _cli(pg, "csCurrentProto(c)==='open'&&!pasOpenFinita(c)&&c.state.type&&!pasInAttesa(c)")
    assert cid
    c = _c(cid)
    assert pg.js("pasRegola(%s,'open','open')" % c) == 'richiesta'
    n0 = pg.js("(%s.state.openArchive||[]).length" % c)
    # il trainer lo chiede dal quadro: c'è il tasto Reset tra le destinazioni
    pg.js("_clAperto=%s; _pasApre={id:%s,a:'',motivo:'',nota:''}; clDisegna()" % (json.dumps(cid), json.dumps(cid))); pg.aspetta(200)
    assert pg.js("!!document.querySelector('#cl-scheda [data-pas-a=open]')") and 'Reset' in pg.js("document.querySelector('#cl-scheda [data-pas-a=open]').textContent")
    pg.js("_pasApre={id:%s,a:'open',motivo:'obiettivo',nota:''}; pasManda(%s,'PR')" % (json.dumps(cid), c))
    r = pg.js("pasInAttesa(%s)" % c)
    assert r and r['da'] == 'open' and r['a'] == 'open'
    assert pg.js("(%s.state.openArchive||[]).length" % c) == n0, 'finché l\'Admin non approva non cambia niente'
    pg.js("pasDecidi(%s,%s,'si')" % (json.dumps(cid), json.dumps(r['id'])))
    assert pg.js("csCurrentProto(%s)" % c) == 'open', 'resta in Open'
    assert pg.js("(%s.state.openArchive||[]).length" % c) == n0 + 1, 'la progressione va in archivio'
    assert pg.js("(%s.state.openArchive||[]).slice(-1)[0].motivo" % c).startswith('Reset')
    assert not pg.js("%s.state.type" % c), 'si sceglie una progressione nuova'
    pg.nessun_errore()


def test_reset_libero_in_self_e_load_e_niente_reset_dove_non_ce(sandbox):
    pg = sandbox(1920); pg.js(DEMO); pg.aspetta(500)
    for proto in ('self', 'load'):
        cid = _cli(pg, "csCurrentProto(c)===%s&&!pasInAttesa(c)" % json.dumps(proto)); c = _c(cid)
        assert pg.js("pasRegola(%s,%s,%s)" % (c, json.dumps(proto), json.dumps(proto))) == 'libero', proto
        pg.js("_pasApre={id:%s,a:%s,motivo:'obiettivo',nota:''}; pasManda(%s,'PR')" % (json.dumps(cid), json.dumps(proto), c))
        assert pg.js("csCurrentProto(%s)" % c) == proto
        assert pg.js("%s.state.journal.slice(-1)[0].detail" % c).startswith('Reset di ' + proto.capitalize())
    for proto in ('move', 'grid'):
        cid = _cli(pg, "csCurrentProto(c)===%s" % json.dumps(proto)); c = _c(cid)
        assert pg.js("pasRegola(%s,%s,%s)" % (c, json.dumps(proto), json.dumps(proto))) == 'no', proto
        pg.js("_clAperto=%s; _pasApre={id:%s,a:'',motivo:'',nota:''}; clDisegna()" % (json.dumps(cid), json.dumps(cid))); pg.aspetta(150)
        assert 'Reset' not in pg.js("(document.querySelector('#cl-scheda .pas-verso')||{}).textContent||''"), proto
    cid = _cli(pg, "csCurrentProto(c)==='open'&&c.state.type&&pasOpenFinita(c)")
    if cid:
        assert pg.js("pasRegola(%s,'open','open')" % _c(cid)) == 'no', 'Open finita: niente reset'
    pg.nessun_errore()
