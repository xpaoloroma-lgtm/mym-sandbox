"""PAGINA ESERCIZI e ATTREZZI."""
import pytest


@pytest.fixture
def esercizi(apri):
    def _f(larghezza=960):
        pg = apri('esercizi.html', larghezza)
        if pg.js("document.body.className").strip(): pg.p.click('button.tab[data-p="tab"]'); pg.aspetta(300)
        pg.p.wait_for_function("window.ESE_RIGHE_TUTTE===true", timeout=8000)   # le righe sotto lo schermo arrivano a pezzi
        return pg
    return _f


def test_elenco_attrezzi_solo_quelli_dettati(esercizi):
    pg = esercizi()
    nomi = pg.js("ATTREZZI.map(function(a){return a.nome})")
    assert nomi[0] == 'Corpo libero' and pg.js("ATTREZZI[0].nessuno") is True
    for tolto in ['Tagadà', 'Harpoon', 'Perturbative', 'Stick', 'P.T.', 'Muro', 'Manubri leggeri']:
        assert tolto not in nomi, tolto + ' non deve esserci'
    for c in ['Kettlebell', 'Manubri', 'Power Block', 'Slam ball', 'Dead ball', 'Sandbag', 'Sandbell', 'Med ball',
              'Cavi', 'Half rack', 'Panca regolabile', 'Speed ladder', 'Foam roller']:
        assert c in nomi, c + ' manca'


def test_pesi_degli_attrezzi(esercizi):
    pg = esercizi()
    a = pg.js("(function(){var o={};ATTREZZI.forEach(function(x){o[x.nome]=x});return o})()")
    assert a['Kettlebell']['pezzi'] == [[4, 3], [6, 2], [8, 2], [10, 3], [12, 2], [16, 2], [20, 1]]
    assert a['Sandbell']['pezzi'] == [[5, 2], [10, 2], [16, 2]]
    assert a['Sandbag']['pezzi'] == [[2.5, 1], [5, 1], [7.5, 1], [10, 1], [12.5, 2], [15, 2]]
    assert a['Dead ball']['pezzi'] == [[15, 1], [20, 1]]
    assert [p[0] for p in a['Med ball']['pezzi']] == [2, 4, 6]
    assert (a['Manubri']['da'], a['Manubri']['a']) == (2, 16)
    assert (a['Power Block']['da'], a['Power Block']['a']) == (4, 24)
    assert (a['Slam ball']['da'], a['Slam ball']['a']) == (2, 10)
    assert not a['Cavi'].get('aPeso'), 'i cavi hanno il carico libero, niente peso'


def test_nessun_esercizio_con_attrezzo_fuori_elenco(esercizi):
    pg = esercizi()
    fuori = pg.js("R.filter(function(r){ return (r.attr && ATT_NOMI.indexOf(r.attr)<0) || (r.attr2 && ATT_NOMI.indexOf(r.attr2)<0); }).length")
    assert fuori == 0


def test_due_attrezzi_e_quanti_pezzi(esercizi):
    pg = esercizi()
    assert pg.js("attMax('Corpo libero')") == 1
    assert pg.js("attMax('Kettlebell')") >= 2


@pytest.mark.parametrize('larghezza', (1920, 960, 820))
def test_contatore_della_ricerca(esercizi, larghezza):
    pg = esercizi(larghezza)
    tutti = pg.js("R.length")
    pg.p.fill('#q', 'squat'); pg.aspetta(400)
    trovati = int(pg.js("document.getElementById('q-n').textContent.replace(/\\D/g,'')") or 0)
    righe = pg.js("[].filter.call(document.querySelectorAll('.wrap tbody tr'),function(t){return t.offsetParent!==null && !t.classList.contains('fr')}).length")
    assert 0 < trovati < tutti
    assert trovati == righe
    pg.nessun_errore()


@pytest.mark.parametrize('larghezza', (1920, 960))
def test_pannello_nuovo_esercizio_si_chiude(esercizi, larghezza):
    pg = esercizi(larghezza)
    pg.p.click('#add-apri'); pg.aspetta(300)
    assert pg.js("document.getElementById('add-scheda').hidden") is False
    pg.p.click('#add-x'); pg.aspetta(200)
    assert pg.js("document.getElementById('add-scheda').hidden") is True
    pg.p.click('#add-apri'); pg.aspetta(200); pg.p.keyboard.press('Escape'); pg.aspetta(200)
    assert pg.js("document.getElementById('add-scheda').hidden") is True
    pg.p.click('#add-apri'); pg.aspetta(200); pg.p.click('#add-apri'); pg.aspetta(200)
    assert pg.js("document.getElementById('add-scheda').hidden") is True, 'il tasto apre e chiude'


def test_scheda_attrezzi(esercizi):
    pg = esercizi()
    pg.p.click('button.tab[data-p="att"]'); pg.aspetta(400)
    assert pg.js("document.querySelectorAll('#pg-att tr').length") > 10
    pg.nessun_errore()


FAM_MOVE = ['Mobilità dorsale', 'Mobilità anca', 'Mobilità colonna in rotazione', 'Coordinazione', 'Overhead',
            'Stretching', 'Ritmo scapolo-omerale', 'Catene dinamiche', 'Intensità']   # 15/12: Intensità


def _riga(pg, pos):
    """il primo esercizio in tabella con (o senza) la posizione di Move"""
    return pg.js("(function(){var tr=[].filter.call(document.querySelectorAll('#tb tr'),function(t){var b=t.querySelector('[data-f=\"pos\"] .pv');return %s})[0];return tr?+tr.querySelector('[data-f=\"fmv\"]').dataset.i:null})()"
                 % ("b && b.textContent!=='—'" if pos else "b && b.textContent==='—'"))


@pytest.mark.parametrize('larghezza', (1920, 960))
def test_famiglie_di_move(esercizi, larghezza):
    """9/12/2026: gli esercizi di Move si classificano con le famiglie di Move (dettate da Paolo), in una colonna loro."""
    pg = esercizi(larghezza)
    assert pg.js("FAM_MOVE") == FAM_MOVE
    # le colonne stanno nel gruppo del loro protocollo: la Famiglia con Open, Self e Open Load; Load da solo; Move con la sua famiglia
    assert pg.js("[].map.call(document.querySelectorAll('thead tr.gr th'),function(t){return t.textContent+'/'+t.colSpan})") == \
        ['/2', 'Open · Self · Open Load/4', 'Load/1', 'Move/2', 'Attrezzi/2']
    assert pg.js("[].map.call(document.querySelectorAll('thead tr.lb th'),function(t){return t.dataset.k})")[2:9] == \
        ['open', 'open', 'ost', 'fam', 'ste', 'pos', 'fmv']
    # senza posizione in Move la famiglia di Move non si sceglie
    i = _riga(pg, False)
    assert pg.js("document.querySelector('#tb [data-f=\"fmv\"][data-i=\"%d\"]').disabled" % i)
    # con la posizione si sceglie dal menu, con tutte le famiglie
    i = _riga(pg, True)
    pg.p.click('#tb [data-f="fmv"][data-i="%d"]' % i); pg.aspetta(200)
    assert pg.js("[].map.call(document.querySelectorAll('#pm button[data-v]'),function(b){return b.textContent}).slice(1)") == FAM_MOVE
    pg.p.click('#pm button[data-v="Overhead"]'); pg.aspetta(200)
    assert pg.js("R[%d].fmv" % i) == 'Overhead'
    assert pg.js("MOD[R[%d]._k].fmv" % i) == 'Overhead', 'resta salvata'
    # il filtro trova gli esercizi di quella famiglia
    pg.js("var s=document.getElementById('f-fmv'); s.value='Overhead'; s.dispatchEvent(new Event('input'))"); pg.aspetta(200)
    assert pg.js("document.querySelectorAll('#tb tr').length") == pg.js("R.filter(function(r){return r.fmv==='Overhead'}).length") >= 1
    assert pg.js("[].map.call(document.querySelectorAll('#f-fmv option'),function(o){return o.textContent}).slice(1)") == FAM_MOVE, 'solo le famiglie di Move'
    pg.js("var s=document.getElementById('f-fmv'); s.value=''; s.dispatchEvent(new Event('input'))"); pg.aspetta(200)
    # tolto da Move, la famiglia di Move si svuota
    pg.p.click('#tb [data-f="pos"][data-i="%d"]' % i); pg.aspetta(200)
    pg.p.click('#pm button[data-v=""]'); pg.aspetta(200)
    assert not pg.js("R[%d].fmv" % i)
    pg.nessun_errore()


def test_nuovo_esercizio_di_move_chiede_la_famiglia(esercizi):
    pg = esercizi(1920)
    pg.p.click('#add-apri'); pg.aspetta(200)
    assert pg.js("document.getElementById('add-fmv').classList.contains('off')"), 'senza Move non si sceglie'
    pg.p.fill('#add-nome', 'Prova famiglia Move')
    pg.p.click('#add-pos .as-c[data-v="In piedi"]')
    pg.p.click('#add-da .as-c >> nth=0')
    pg.p.click('#add-btn'); pg.aspetta(200)
    assert 'famiglia di Move' in pg.js("document.getElementById('add-err').textContent")
    pg.p.click('#add-fmv .as-c[data-v="Coordinazione"]')
    pg.p.click('#add-btn'); pg.aspetta(300)
    r = pg.js("R.filter(function(r){return r.nome==='Prova famiglia Move'})[0]")
    assert r['pos'] == 'In piedi' and r['fmv'] == 'Coordinazione'
    pg.nessun_errore()


@pytest.mark.parametrize('larghezza,altezza', ((1920, 1000), (960, 900), (940, 860)))
def test_nomi_degli_esercizi_hanno_spazio(esercizi, larghezza, altezza):
    """9/12/2026: il nome dell'esercizio era quasi sempre troncato. A tutto schermo si legge intero;
    a metà monitor la colonna del nome ha almeno 210px (prima 184 a 960) e i valori di Famiglia e Load non si troncano (soglie scelte, non misure)."""
    pg = esercizi(larghezza)
    pg.p.set_viewport_size({'width': larghezza, 'height': altezza}); pg.aspetta(300)
    nome = pg.js("document.querySelector('thead tr.lb th:nth-child(2)').getBoundingClientRect().width")
    tronchi = lambda sel: pg.js("[].filter.call(document.querySelectorAll('%s'),function(e){return e.scrollWidth>e.clientWidth+1}).length" % sel)
    if larghezza >= 1920:
        assert tronchi('#tb td:nth-child(2)') <= 5
    else:
        assert nome >= 210
    assert tronchi('#tb td:nth-child(6) .ed-pos.on .pv') == 0
    assert tronchi('#tb td:nth-child(7) .ed-pos.on .pv') == 0
    assert tronchi('thead th') == 0
    assert not pg.js("var w=document.querySelector('.wrap'); w.scrollWidth>w.clientWidth"), 'niente scorrimento orizzontale'


def test_sandbox_in_alto_chiude_la_finestra(sandbox):
    """10/12/2026: dentro la Sandbox, "Sandbox" in alto nella pagina Esercizi chiude la finestra degli esercizi
    (non deve caricare un'altra Sandbox dentro la finestra)."""
    pg = sandbox(1920)
    pg.js("eseOpen()"); pg.aspetta(2500)
    f = [x for x in pg.p.frames if x.url.endswith('esercizi.html')][0]
    f.evaluate("document.querySelector('header .bc a').click()"); pg.aspetta(400)   # nel ramo la barra è nascosta dalla Sandbox; in produzione si vede
    assert pg.js("document.getElementById('ese-screen').classList.contains('off')")
    assert f.url.endswith('esercizi.html'), 'la finestra resta sulla pagina Esercizi'
    pg.nessun_errore()


def test_secondo_attrezzo_dopo_il_primo(esercizi):
    """10/12/2026: Paolo non trovava il secondo attrezzo. Senza il primo non c'è (regola); scelto il primo, il secondo
    compare subito acceso ("+ 2°") nella stessa riga, si sceglie e resta salvato."""
    pg = esercizi(1920)
    i = pg.js("R.findIndex(function(r){return !r.attr})")
    b2 = '#tb [data-f="attr2"][data-i="%d"]' % i
    assert pg.js("document.querySelector('%s').disabled" % b2.replace("'", "\\'"))
    pg.p.click('#tb [data-f="attr"][data-i="%d"]' % i); pg.aspetta(200)
    pg.p.click('#pm button[data-v="Kettlebell"]'); pg.aspetta(300)
    pg.p.mouse.move(5, 5); pg.aspetta(150)
    st = pg.js("(function(){var b=document.querySelector('%s');return [b.disabled,b.classList.contains('appena'),getComputedStyle(b.querySelector('.pv'),'::before').content,getComputedStyle(b.querySelector('.pv')).opacity]})()" % b2.replace("'", "\\'"))
    assert st[0] is False and st[1] is True and '2' in st[2] and float(st[3]) > 0.5, st
    pg.p.click(b2); pg.aspetta(200)
    voci = pg.js("[].map.call(document.querySelectorAll('#pm button[data-v]'),function(b){return b.dataset.v})")
    assert 'Kettlebell' not in voci and 'Corpo libero' not in voci, 'non uguale al primo, niente corpo libero'
    pg.p.click('#pm button[data-v="Manubri"]'); pg.aspetta(300)
    assert pg.js("R[%d].attr2" % i) == 'Manubri' and pg.js("MOD[R[%d]._k].attr2" % i) == 'Manubri'
    assert not pg.js("document.querySelector('%s').classList.contains('appena')" % b2.replace("'", "\\'"))
    pg.nessun_errore()
