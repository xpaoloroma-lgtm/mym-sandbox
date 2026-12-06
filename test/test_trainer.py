"""TRAINER (6/12): un elenco solo (tabella trainer), gestito in Admin; chiave fissa, nick visibile, attivo/non attivo, conta le ore."""
import json
import pytest

RIGHE = [
    {'nome': 'Ale', 'attivo': True, 'pw_hash': 'x', 'nick': None, 'conta_ore': True},
    {'nome': 'Fil', 'attivo': True, 'pw_hash': 'x', 'nick': None, 'conta_ore': True},
    {'nome': 'Neo', 'attivo': True, 'pw_hash': None, 'nick': 'Neo Nick', 'conta_ore': True},
    {'nome': 'PR', 'attivo': True, 'pw_hash': None, 'nick': None, 'conta_ore': False},
    {'nome': 'Ste', 'attivo': False, 'pw_hash': 'x', 'nick': None, 'conta_ore': True},
    {'nome': 'VDR', 'attivo': False, 'pw_hash': None, 'nick': None, 'conta_ore': False},
]
VECCHIE = [{'nome': n, 'attivo': True, 'pw_hash': 'x'} for n in ('Ale', 'Fil', 'Flower', 'Ile', 'Ste')]   # tabella prima dell'aggiornamento


def _rotte(righe, scritte):
    def tr(route):
        req = route.request
        if req.method == 'GET':
            return route.fulfill(status=200, content_type='application/json', body=json.dumps(righe))
        scritte.append((req.method, req.url, req.post_data))
        return route.fulfill(status=200, content_type='application/json', body='[]')
    return {'**/rest/v1/trainer**': tr}


@pytest.fixture
def con_trainer(sandbox):
    def _f(righe=RIGHE, larghezza=960):
        scritte = []
        pg = sandbox(larghezza, rotte=_rotte(righe, scritte), attesa=1500)
        pg.js("window.MYM_DEMO=true; _csList=demoGenera(); ingressoClose(); csOpen()")
        pg.p.wait_for_function("PT_LIST.indexOf('Neo')>=0 || PT_LIST.indexOf('Flower')>=0", timeout=15000)
        pg.scritte = scritte
        return pg
    return _f


def test_lista_dalla_tabella(con_trainer):
    pg = con_trainer()
    lista = pg.js("PT_LIST.slice()")
    assert set(lista) == {'Ale', 'Fil', 'Neo', 'PR'}, 'solo gli attivi; VDR e Ste fuori'
    assert pg.js("ptNick('Neo')") == 'Neo Nick' and pg.js("ptNick('Ale')") == 'Ale'
    assert 'PR' not in pg.js("orePTs()"), 'chi non conta le ore non è nel conteggio ore'
    assert pg.js("orePTs()").count('Neo') == 1
    pg.nessun_errore()


def test_tabella_prima_dell_aggiornamento(con_trainer):
    """Senza le colonne nuove la Sandbox funziona come prima: PR resta, il conteggio ore esclude PR e VDR."""
    pg = con_trainer(VECCHIE)
    lista = pg.js("PT_LIST.slice()")
    assert 'PR' in lista and 'Flower' in lista and 'VDR' not in lista
    assert 'PR' not in pg.js("orePTs()")
    pg.nessun_errore()


def test_scelta_del_pt_mostra_il_nick_e_solo_gli_attivi(con_trainer):
    pg = con_trainer()
    cid = pg.js("_csList.filter(function(c){return ((c.state&&csCurrentProto(c))||'open')==='open'})[0].id")
    pg.js("_clAperto=%s; clDisegna()" % json.dumps(cid)); pg.aspetta(400)
    nomi = pg.js("[].map.call(document.querySelectorAll('.cl-pt'),function(b){return b.textContent})")
    assert 'Neo Nick' in nomi and 'Ste' not in nomi and 'VDR' not in nomi
    assert pg.js("document.querySelector('.cl-pt[data-pt=\"Neo\"]').textContent") == 'Neo Nick', 'il dato resta la chiave'


def test_self_e_load_usano_la_lista_della_sandbox(con_trainer):
    pg = con_trainer()
    for file in ('self.html', 'load.html'):
        pg.js("prototipoOpen(%s,'X')" % json.dumps(file)); pg.aspetta(1800)
        fr = [f for f in pg.p.frames if file in f.url][-1]
        assert set(fr.evaluate("PT_LIST.slice()")) == {'Ale', 'Fil', 'Neo', 'PR'}
        assert fr.evaluate("ptNick('Neo')") == 'Neo Nick'
        pg.js("prototipoClose()"); pg.aspetta(400)
    pg.nessun_errore()


def test_admin_sezione_trainer(con_trainer):
    pg = con_trainer()
    pg.js("adminOpen()"); pg.aspetta(800)
    righe = pg.js("[].map.call(document.querySelectorAll('#tr-admin tr[data-tr]'),function(r){return [r.dataset.tr, r.classList.contains('spento')]})")
    assert len(righe) == 6, 'in Admin si vedono tutti, anche i non attivi'
    assert dict(righe)['VDR'] is True and dict(righe)['Ale'] is False
    assert '4 attivi su 6' in pg.js("document.querySelector('#tr-admin h4').textContent")
    assert pg.js("!!document.querySelector('#tr-admin [data-del]')") is False, 'eliminare non si può'
    pg.nessun_errore()


def test_disattivare_e_riattivare(con_trainer):
    pg = con_trainer()
    pg.p.on('dialog', lambda d: d.accept())
    pg.js("adminOpen()"); pg.aspetta(800)
    pg.p.click('#tr-admin tr[data-tr="Fil"] [data-tr-att]'); pg.aspetta(400)
    assert 'Fil' not in pg.js("PT_LIST.slice()")
    assert any(m == 'PATCH' and 'nome=eq.Fil' in u and '"attivo": false' in (d or '').replace('":false', '": false') for m, u, d in pg.scritte)
    pg.p.click('#tr-admin tr[data-tr="Fil"] [data-tr-att]'); pg.aspetta(400)
    assert 'Fil' in pg.js("PT_LIST.slice()")
    pg.nessun_errore()


def test_cambiare_il_nick(con_trainer):
    pg = con_trainer()
    pg.js("adminOpen()"); pg.aspetta(800)
    pg.p.fill('#tr-admin tr[data-tr="Ale"] [data-tr-nick]', 'Alessandro'); pg.p.press('#tr-admin tr[data-tr="Ale"] [data-tr-nick]', 'Tab'); pg.aspetta(400)
    assert pg.js("ptNick('Ale')") == 'Alessandro'
    assert 'Ale' in pg.js("PT_LIST.slice()"), 'la chiave non cambia'
    assert any(m == 'PATCH' and 'nome=eq.Ale' in u and 'Alessandro' in (d or '') for m, u, d in pg.scritte)
    # un nick già usato non si può
    pg.p.fill('#tr-admin tr[data-tr="Fil"] [data-tr-nick]', 'neo nick'); pg.p.press('#tr-admin tr[data-tr="Fil"] [data-tr-nick]', 'Tab'); pg.aspetta(300)
    assert pg.js("ptNick('Fil')") == 'Fil'


def test_aggiungere_un_trainer(con_trainer):
    pg = con_trainer()
    pg.js("adminOpen()"); pg.aspetta(800)
    pg.p.fill('#tr-n-chiave', 'Gio'); pg.p.fill('#tr-n-nick', 'Giorgio'); pg.p.click('#tr-n-ok'); pg.aspetta(500)
    assert 'Gio' in pg.js("PT_LIST.slice()") and pg.js("ptNick('Gio')") == 'Giorgio'
    assert any(m == 'POST' and '"nome": "Gio"' in (d or '').replace('":"', '": "') for m, u, d in pg.scritte)
    pg.p.fill('#tr-n-chiave', 'ale'); pg.p.click('#tr-n-ok'); pg.aspetta(300)
    assert 'già' in pg.js("document.getElementById('tr-esito').textContent")


def test_ore_trainer_solo_da_leggere(con_trainer):
    pg = con_trainer()
    pg.js("oreOpen()"); pg.aspetta(800)
    assert pg.js("document.querySelectorAll('#ore-trainer-lista [data-off], #ore-trainer-lista [data-del], #ore-trainer-lista [data-pw]').length") == 0
    nomi = pg.js("[].map.call(document.querySelectorAll('#ore-trainer-lista .ore-trainer-chip-nome'),function(e){return e.textContent})")
    assert 'Neo Nick' in nomi and 'Ste' not in nomi and 'PR' not in nomi
    pg.nessun_errore()
