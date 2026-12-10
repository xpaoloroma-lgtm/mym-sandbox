"""
DATE (10/12/2026): i clienti di esempio e i conti dei giorni dipendono da "oggi". Due volte una prova si è rotta da sola al
cambio di giorno. Qui la Sandbox si apre in tanti giorni diversi dell'anno (orologio finto) e in ognuno deve valere il modello
(test_modello.py): stati, protocolli, richieste, fuori regola, Admin, elenco e quadro coerenti.
I giorni scelti sono quelli dove di solito le cose si rompono: inizio e fine mese e anno, febbraio (anche bisestile),
i cambi dell'ora legale, un lunedì e una domenica.
"""
import datetime
import pytest
from test_modello import REGOLE, CAMMINO, DEMO

GIORNI = ['2026-12-10', '2027-01-01', '2027-01-31', '2027-02-28', '2028-02-29', '2027-03-28', '2027-03-29',
          '2027-06-15', '2027-10-31', '2027-12-31', '2027-07-05', '2027-07-11']


def _apri(sandbox, giorno, larghezza=1920):
    t = datetime.datetime.fromisoformat(giorno + 'T10:30:00')
    pg = sandbox(larghezza, orologio=t)
    assert pg.js("new Date().toISOString().slice(0,10)") == giorno
    pg.js(DEMO); pg.aspetta(600)
    pg.js("window.confirm=function(){return true}")
    pg.js(REGOLE)
    return pg


@pytest.mark.parametrize('giorno', GIORNI)
def test_il_modello_vale_ogni_giorno(sandbox, giorno):
    pg = _apri(sandbox, giorno)
    e = pg.js("[].concat.apply([], _csList.filter(function(c){return c.state}).map(function(c){return MODELLO.cliente(c).concat(MODELLO.pagine(c)).map(function(m){return m+' · '+c.id})})).concat(MODELLO.admin())")
    assert e == [], '\n'.join(e)
    # i clienti di esempio coprono sempre tutti i casi: ogni stato e ogni protocollo con qualcuno dentro
    stati = set(pg.js("_csList.map(function(c){return clStato(c).k})"))
    assert {'nuovo', 'attivo', 'fermo', 'uscito'} <= stati, stati
    protos = set(pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito}).map(function(c){return csCurrentProto(c)})"))
    assert {'open', 'self', 'load', 'move', 'grid'} <= protos, protos
    # nei clienti di esempio si è fuori regola solo per una red flag accesa dopo l'ingresso
    cause = pg.js("_csList.map(function(c){return fuoriRegola(c)}).filter(Boolean).map(function(f){return f.causa})")
    assert all(c == 'rf' for c in cause), cause
    pg.nessun_errore()


@pytest.mark.parametrize('giorno', ['2027-02-28', '2027-03-28', '2027-12-31'])
def test_cammino_a_caso_in_giorni_difficili(sandbox, giorno):
    pg = _apri(sandbox, giorno)
    r = pg.js(CAMMINO.replace('__PASSI__', '200').replace('__SEME__', '5'))
    assert r['errori'] == [], '\n'.join(r['errori'])
    pg.nessun_errore()


@pytest.mark.parametrize('giorno', ['2027-01-01', '2027-03-28', '2027-10-31'])
def test_ore_e_quadro_nei_giorni_difficili(sandbox, giorno):
    """le pagine principali si aprono senza errori anche il primo dell'anno e nei giorni del cambio dell'ora"""
    pg = _apri(sandbox, giorno)
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito&&clSedute(c).length})[0].id")
    pg.js("_clAperto=%r;_clPtScelto={id:%r,pt:'PR'};clDisegna()" % (cid, cid)); pg.aspetta(300)
    pg.js("cdOpen(%r)" % cid); pg.aspetta(300); pg.js("cdClose()")
    pg.js("oreOpen()"); pg.aspetta(400); pg.js("oreClose(); riuOpen()"); pg.aspetta(400)
    assert pg.js("document.getElementById('ore-data').value") == giorno
    pg.nessun_errore()
