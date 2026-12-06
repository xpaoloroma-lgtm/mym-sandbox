"""LOAD: la parte Open fatta con le celle di Open; l'ipertrofia resta com'è."""
import pytest


def _celle(pg): return pg.p.query_selector_all('#zlist .row.oc')


@pytest.mark.parametrize('larghezza', (1920, 960, 820))
def test_stazioni_open_come_celle_di_open(load_pagina, larghezza):
    pg = load_pagina(larghezza)
    c = _celle(pg); assert len(c) == pg.js("inOpen().length") >= 4
    st = pg.js("""(function(){var c=document.querySelector('#zlist .row.oc'), v=c.querySelector('.oc-nome .dd .v'), l=c.querySelector('.rlab .n');
      return [getComputedStyle(v).fontSize, getComputedStyle(l).fontSize, getComputedStyle(l).letterSpacing, c.querySelector('.kgw input').placeholder, c.querySelector('textarea').placeholder, !!c.querySelector('.ritmo')]})()""")
    assert st[0] in ('24px', '21px') and st[1] == '9px' and st[2] == '3px'
    assert st[3:] == ['carico', 'note', False]
    assert '40″ di pausa' in pg.js("document.querySelector('.openzona .zhead').textContent")
    assert pg.js("document.querySelectorAll('#zlist .slotbox').length") == pg.js("inIper().length"), 'l\'ipertrofia resta a riquadri'
    pg.nessun_errore()


def test_tutte_le_stazioni_stanno_nella_finestra(load_pagina):
    pg = load_pagina(960)
    ultima = _celle(pg)[-1].bounding_box()
    assert ultima['y'] + ultima['height'] <= 1000


def test_carico_va_nello_storico(load_pagina):
    pg = load_pagina()
    c = _celle(pg)[0]; i = c.query_selector('.kgw input'); i.click(); i.type('40 kg'); pg.aspetta(150)
    assert 'sporco' in c.query_selector('.kgw').get_attribute('class')
    c.query_selector('[data-kg-ok]').click(); pg.aspetta(400)
    assert 'storico' in pg.js("document.getElementById('kgq').textContent").lower()


def test_nota_si_salva(load_pagina):
    pg = load_pagina()
    t = _celle(pg)[1].query_selector('textarea'); t.click(); t.type('gomiti stretti'); pg.p.mouse.click(500, 300); pg.aspetta(200)
    assert pg.js("ST[inOpen()[1].id].nt") == 'gomiti stretti'


def test_nome_apre_il_cambio_esercizio(load_pagina):
    pg = load_pagina()
    _celle(pg)[2].query_selector('.dd').click(); pg.aspetta(400)
    assert 'cambio esercizio' in pg.js("document.body.innerText").lower()


def test_passa_in_ipertrofia_chiede_conferma(load_pagina):
    pg = load_pagina()
    b = pg.p.query_selector('#zlist .row.oc [data-mv]'); b.click(); pg.aspetta(400)
    assert 'passa in ipertrofia' in pg.js("document.body.innerText").lower()
    pg.nessun_errore()
