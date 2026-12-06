"""PAGINA ESERCIZI e ATTREZZI."""
import pytest


@pytest.fixture
def esercizi(apri):
    def _f(larghezza=960):
        pg = apri('esercizi.html', larghezza)
        if pg.js("document.body.className").strip(): pg.p.click('button.tab[data-p="tab"]'); pg.aspetta(300)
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
