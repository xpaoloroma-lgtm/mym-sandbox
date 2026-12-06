"""OPEN nella Sandbox: celle dell'esercizio, cambia esercizio, riquadro descrizione."""
import pytest


def _celle(pg): return pg.p.query_selector_all('#scheda-slots > .scheda-slot')


@pytest.mark.parametrize('larghezza', (1920, 960))
def test_cella_come_self(open_cliente, larghezza):
    pg = open_cliente(larghezza)
    c = _celle(pg); assert len(c) == 5
    st = pg.js("""(function(){var c=document.querySelectorAll('#scheda-slots > .scheda-slot')[1], n=c.querySelector('.scheda-slot-name'), l=c.querySelector('.scheda-slot-label'), t=c.querySelector('.scheda-note-inp');
      return [getComputedStyle(n).fontSize, getComputedStyle(n).fontWeight, getComputedStyle(l).fontSize, getComputedStyle(l).letterSpacing, getComputedStyle(t).fontSize, n.style.textShadow, t.placeholder]})()""")
    assert st[:5] == ['24px', '400', '9px', '3px', '15px']
    assert '6px 6px 2px' in st[5]
    assert st[6] == 'carico / note'
    pg.nessun_errore()


def test_cambia_esercizio_a_destra_a_meta_altezza(open_cliente):
    pg = open_cliente(960)
    c = _celle(pg)[1]; bb = c.bounding_box()
    pg.p.mouse.move(bb['x'] + bb['width'] - 60, bb['y'] + bb['height'] / 2); pg.aspetta(400)
    sw = c.query_selector('.scheda-slot-swap').bounding_box()
    assert abs((sw['y'] + sw['height'] / 2) - (bb['y'] + bb['height'] / 2)) < 3
    assert bb['x'] + bb['width'] - (sw['x'] + sw['width']) <= 12
    pg.p.mouse.click(sw['x'] + sw['width'] / 2, sw['y'] + sw['height'] / 2); pg.aspetta(500)
    assert pg.js("swapState && swapState.slotKey") == 'lower'


def test_riquadro_solo_sulla_scritta(open_cliente):
    pg = open_cliente(960)
    n = _celle(pg)[1].query_selector('.scheda-slot-name').bounding_box()
    pg.p.mouse.move(n['x'] + 20, n['y'] + n['height'] / 2, steps=3); pg.aspetta(700)
    assert pg.js("document.getElementById('ese-tip').style.display") == 'block'
    tip = pg.js("(function(){var t=document.getElementById('ese-tip').getBoundingClientRect(), s=document.querySelectorAll('#scheda-slots .scheda-slot-swap')[1].getBoundingClientRect(); return [t.left,t.top,t.right,t.bottom,s.left,s.top,s.right,s.bottom]})()")
    copre = tip[0] < tip[6] and tip[2] > tip[4] and tip[1] < tip[7] and tip[3] > tip[5]
    assert not copre, 'il riquadro copre il tasto cambia esercizio'
    pg.p.mouse.move(10, 10); pg.aspetta(500)
    pg.p.mouse.move(n['x'] + n['width'] - 15, n['y'] + n['height'] / 2); pg.aspetta(800)
    assert pg.js("(document.getElementById('ese-tip')||{style:{}}).style.display") != 'block', 'sul vuoto del nome non deve uscire'


def test_ogni_nome_ha_descrizione(open_cliente):
    """Il riquadro vale ovunque: ogni esercizio di Open ha una descrizione o una nota d'esempio."""
    pg = open_cliente(960)
    senza = pg.js("""(async function(){ await EseDescr.pronta(); var e=[]; document.querySelectorAll('#scheda-slots .scheda-slot-name').forEach(function(n){ if(!EseDescr.di(n.textContent.trim())) e.push(n.textContent.trim()); }); return e; })()""")
    assert senza == []


def test_due_clienti_due_storici(sandbox):
    """4/12: con due clienti lo storico c'è per tutti e due e si aprono insieme: uno dal bordo destro, l'altro dalla riga tra i due."""
    pg = sandbox(960)
    pg.js("ingressoClose()"); pg.aspetta(400)
    pg.js("duoEntra('Enrico Marchetti','PR')"); pg.aspetta(3000)
    pg.js("duoScelto && (window._duo.ids[1]||duoScegli(-1))"); pg.aspetta(600)
    pg.js("(()=>{var b=[].slice.call(document.querySelectorAll('#duo-velo button, #duo-velo [onclick]')).filter(e=>/Federica Rota/.test(e.textContent))[0]; if(b) b.click();})()")
    pg.aspetta(3000)
    fr = [[x for x in pg.p.frames if 'pannello=' + c in x.url][0] for c in ('Enrico', 'Federica')]
    aperto = lambda f: f.evaluate("document.getElementById('tl-panel').classList.contains('sto-aperto')")
    pg.p.mouse.move(700, 500, steps=6); pg.aspetta(300); pg.p.mouse.move(957, 500, steps=10); pg.aspetta(700)
    assert aperto(fr[1]) and aperto(fr[0]), 'dal bordo destro si aprono insieme i due storici'
    r = [f.evaluate("(function(){var r=document.getElementById('tl-panel').getBoundingClientRect();return [r.left,r.width]})()") for f in fr]
    assert r[0][1] > 100 and r[1][1] > 100, 'i due pannelli si vedono'
    pg.p.mouse.move(300, 500, steps=8); pg.aspetta(300); pg.p.mouse.move(60, 520, steps=8); pg.aspetta(900)
    assert not aperto(fr[0]) and not aperto(fr[1]), 'andando via si chiudono'
    pg.nessun_errore()
