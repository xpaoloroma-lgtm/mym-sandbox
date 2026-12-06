"""SELF: round, regola dei posti 1 e 5, cambio, note, tasti, trascinamento."""
import pytest
from conftest import LARGHEZZE


def test_round2_si_conferma_solo_dopo_il_round1(self_pagina):
    pg = self_pagina()
    pg.js("(()=>{ var ids=propIds(); S.today[1]=[ids[1],ids[0],ids[2],ids[4],ids[3]]; renderAll(); })()"); pg.aspetta(300)
    testo = pg.js("document.querySelectorAll('.rconf')[1].textContent")
    assert 'Prima il Round 1' in testo
    pg.js("confermaRound(1)"); pg.aspetta(200)
    assert not (pg.js("S.conf && S.conf[1]") or None), 'il Round 2 non deve confermarsi prima del Round 1'
    pg.nessun_errore()


def test_round1_libero_round2_non_ripete_posto_1_e_5(self_pagina):
    pg = self_pagina()
    assert pg.js("POSTI_REGOLA") == [0, 4]
    # Round 1: nessun vincolo, nemmeno dalla seduta prima
    assert pg.js("forbiddenAt(0, S.today, 0)") == []
    # Round 2: posto 1 e posto 5 non possono avere la famiglia del Round 1
    rotto = pg.js("(()=>{ var r0=S.today[0]; return breaksRule([r0, [r0[0], r0[2], r0[1], r0[3], r0[4]]]); })()")
    assert rotto and rotto['pos'] in (0, 4)
    ok = pg.js("(()=>{ var r0=S.today[0]; return breaksRule([r0, [r0[1], r0[0], r0[2], r0[4], r0[3]]]); })()")
    assert ok is None
    # si rifiuta solo una mossa nel Round 2
    assert pg.js("(()=>{ var r0=S.today[0]; return checkRule({ok:true, rounds:[[r0[1],r0[0],r0[2],r0[3],r0[4]], S.today[1]]}).ok })()") is True


def test_soglie_del_cambio(self_pagina):
    pg = self_pagina()
    assert pg.js("[SOGLIA_SU, SOGLIA_GIU]") == [1.7, 4.3]
    assert pg.js("document.querySelectorAll('#cb .cb-zona.su, #cb .cb-zona.giu').length") == 2


@pytest.mark.parametrize('larghezza', LARGHEZZE)
def test_cambia_e_togli_sul_bordo_destro(self_pagina, larghezza):
    """6/12: tutti e due a destra, oltre il grafico, uno sopra l'altro; compaiono passando sul blocco."""
    pg = self_pagina(larghezza)
    b = pg.p.query_selector_all('.block')[1]; bb = b.bounding_box()
    pg.p.mouse.move(bb['x'] + bb['width'] * 0.5, bb['y'] + bb['height'] / 2); pg.aspetta(350)
    cg = b.query_selector('.cg').bounding_box(); rm = b.query_selector('.rm').bounding_box()
    assert bb['x'] + bb['width'] - (cg['x'] + cg['width']) <= 12, 'cambia non è sul bordo destro'
    assert abs(cg['x'] - rm['x']) < 1 and cg['y'] < rm['y'], 'devono stare uno sopra l\'altro'
    pg.p.mouse.click(cg['x'] + 10, cg['y'] + 10); pg.aspetta(300)
    assert pg.js("pk && pk.mode") == 'change'
    pg.p.keyboard.press('Escape'); pg.aspetta(250)
    b = pg.p.query_selector_all('.block')[1]; bb = b.bounding_box()
    pg.p.mouse.move(bb['x'] + bb['width'] * 0.5, bb['y'] + bb['height'] / 2); pg.aspetta(300)
    rm = b.query_selector('.rm').bounding_box(); pg.p.mouse.click(rm['x'] + 10, rm['y'] + 10); pg.aspetta(300)
    assert pg.js("S.today[0][1]") is None
    pg.nessun_errore()


def _nota(pg, i):
    return pg.js("S.notes[+document.querySelectorAll('.block .card:not(.omb) .notebox')[%d].dataset.note]||''" % i)


def _apri_nota(pg, i):
    pg.p.query_selector_all('.block .card:not(.omb) .notebox')[i].click(); pg.aspetta(250)


def test_nota_si_salva_da_sola(self_pagina):
    pg = self_pagina()
    _apri_nota(pg, 0); pg.p.fill('#pop-ta', 'clic fuori'); pg.p.mouse.click(900, 990); pg.aspetta(300)
    assert _nota(pg, 0) == 'clic fuori'
    _apri_nota(pg, 0); pg.p.fill('#pop-ta', 'esc'); pg.p.keyboard.press('Escape'); pg.aspetta(300)
    assert _nota(pg, 0) == 'esc'
    _apri_nota(pg, 0); pg.p.fill('#pop-ta', 'buttata'); pg.p.click('#pop-x'); pg.aspetta(300)
    assert _nota(pg, 0) == 'esc', 'Annulla non deve salvare'
    assert pg.js("!!document.getElementById('pop-ok')") is False, 'il tasto Salva non deve esserci'
    pg.nessun_errore()


def test_nota_aprendo_un_altra_nota(self_pagina):
    pg = self_pagina()
    _apri_nota(pg, 0); pg.p.fill('#pop-ta', 'prima'); _apri_nota(pg, 1); pg.aspetta(300)
    assert _nota(pg, 0) == 'prima'
    assert pg.js("popId") is not None, 'la seconda nota deve aprirsi al primo clic'


def test_nota_dentro_la_sandbox_clic_sulla_barra(sandbox):
    """Self sta in una cornice: il clic sulla barra della Sandbox non arriva a Self, la nota si salva lo stesso."""
    pg = sandbox(1600)
    pg.js("window.MYM_DEMO=true; prototipoOpen('self.html','Self')"); pg.aspetta(2500)
    fr = [f for f in pg.p.frames if 'self.html' in f.url][-1]
    fr.evaluate("(()=>{ S=seed(); S.demo=true; var ids=propIds(); S.today=[[ids[0],ids[1],ids[2],ids[3],ids[4]],[null,null,null,null,null]]; save(); openDay(); if(typeof splashClose==='function') splashClose(); })()")
    pg.aspetta(800)
    fr.query_selector_all('.block .card:not(.omb) .notebox')[0].click(); pg.aspetta(300)
    fr.fill('#pop-ta', 'dalla barra')
    r = fr.frame_element().bounding_box(); pg.p.mouse.click(r['x'] + r['width'] / 2, max(5, r['y'] - 15)); pg.aspetta(600)
    assert fr.evaluate("popId") is None
    assert 'dalla barra' in fr.evaluate("JSON.stringify(S.notes)")


@pytest.mark.parametrize('larghezza', (1920, 960))
def test_trascinare_col_riquadro_descrizione(self_pagina, larghezza):
    """Sul nome si va anche per trascinare: il riquadro non deve impedirlo né restare aperto."""
    pg = self_pagina(larghezza)
    prima = pg.js("S.today[0].join(',')")
    nm = pg.p.query_selector_all('.block .card:not(.omb) .nm')[2]; r = nm.bounding_box()
    x = r['x'] + 30; y = r['y'] + r['height'] / 2
    pg.p.mouse.move(x, y, steps=4); pg.aspetta(700)
    assert pg.js("document.getElementById('ese-tip').style.display") == 'block', 'il riquadro deve comparire sul nome'
    pg.p.mouse.down(); pg.aspetta(80)
    t = pg.p.query_selector_all('.block')[4].bounding_box()
    for k in range(1, 16):
        pg.p.mouse.move(x, y + (t['y'] + t['height'] / 2 - y) * k / 15); pg.aspetta(30)
    assert pg.js("(document.getElementById('ese-tip')||{style:{}}).style.display") != 'block', 'mentre trascino il riquadro non c\'è'
    pg.p.mouse.up(); pg.aspetta(600)
    assert pg.js("S.today[0].join(',')") != prima, 'il blocco non si è spostato'
    assert pg.js("(document.getElementById('ese-tip')||{style:{}}).style.display") != 'block', 'subito dopo non ricompare'
    pg.nessun_errore()


def test_trascinare_preso_il_bordo_del_riquadro(self_pagina):
    pg = self_pagina(1920)
    prima = pg.js("S.today[0].join(',')")
    nm = pg.p.query_selector_all('.block .card:not(.omb) .nm')[2]; r = nm.bounding_box()
    y = r['y'] + r['height'] / 2
    pg.p.mouse.move(r['x'] + 30, y, steps=4); pg.aspetta(700)
    tip = pg.js("(function(){var t=document.getElementById('ese-tip').getBoundingClientRect();return [t.left,t.top]})()")
    x = tip[0] - 6; pg.p.mouse.move(x, y); pg.aspetta(150)
    pg.p.mouse.down(); t = pg.p.query_selector_all('.block')[4].bounding_box()
    for k in range(1, 16):
        pg.p.mouse.move(x, y + (t['y'] + t['height'] / 2 - y) * k / 15); pg.aspetta(30)
    pg.p.mouse.up(); pg.aspetta(600)
    assert pg.js("S.today[0].join(',')") != prima


def test_colori_meno_oro(self_pagina):
    pg = self_pagina()
    assert pg.js("getComputedStyle(document.documentElement).getPropertyValue('--oliva').trim()") == '#5f8a4a'
