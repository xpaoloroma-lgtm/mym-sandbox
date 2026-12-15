"""
RED FLAG CUSTOM (15/12/2026). Paolo: va ricordato al PT, sia scrivendola sia confermandola, che è una red flag: solo informazioni di
rilievo, non reperti comuni (la protrusione ce l'ha più della metà delle persone) né fastidi del momento. Niente scritte grigie nei campi.
"""
from test_modello import DEMO


def test_avviso_scrivendo_e_confermando(sandbox):
    pg = sandbox(960, altezza=900)
    pg.js(DEMO); pg.aspetta(400)
    cid = pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito&&!(c.state.redFlags&&c.state.redFlags.custom)})[0].id")
    pg.js("rfOpen(%r)" % cid); pg.aspetta(300)
    pg.js("rfToggleExpand('__custom')"); pg.aspetta(150)
    av = pg.js("(document.querySelector('.rf-card.custom .rf-custom-avviso')||{}).textContent||''")
    assert 'protrusione' in av and av == pg.js("RF_CUSTOM_AVVISO")
    assert pg.js("[].every.call(document.querySelectorAll('.rf-card.custom input, .rf-card.custom textarea'),function(e){return !e.placeholder})"), 'niente scritte grigie'
    # all'accensione, la conferma lo ripete
    pg.js("document.querySelector('.rf-card.custom .rf-toggle').click()"); pg.aspetta(200)
    sp = pg.js("(document.getElementById('admin-pw-spiega')||{}).textContent||''")
    assert pg.js("RF_CUSTOM_AVVISO") in sp, sp
    # le altre red flag no
    pg.js("adminPwClose(); document.querySelector('.rf-card:not(.custom) .rf-toggle').click()"); pg.aspetta(200)
    assert pg.js("RF_CUSTOM_AVVISO") not in (pg.js("(document.getElementById('admin-pw-spiega')||{}).textContent||''"))
    pg.nessun_errore()
