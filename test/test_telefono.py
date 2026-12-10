"""
TELEFONO E TABLET (10/12/2026): Ore e Riunioni si usano dal telefono. Qui la Sandbox si apre come su un telefono vero
(misure dello schermo, dita al posto del mouse, "telefono" dichiarato al browser), con un Supabase finto in memoria
(finto_supabase.py) che salva e rilegge come quello vero, così si prova anche quello che si salva.

Limite: il motore di Safari (WebKit) non si scarica da questa macchina di prova; gli iPhone sono imitati con Chrome
(misure, tocco, scala). Per provare Safari vero serve permettere il sito di Playwright nelle impostazioni di rete.

Numeri scelti, non misurati:
- sul telefono una scritta non scende sotto 9 px e un tasto non sotto 32 px (il dito è più grosso del mouse;
  Apple consiglia 44, Google 48: 32 è il minimo sotto cui si sbaglia tasto);
- ogni tasto deve potersi portare a schermo e toccare senza che niente lo copra (la barra in basso, la colonna dei giorni).
"""
import hashlib, json, os
import pytest
from conftest import SESSIONE_FINTA, DISPOSITIVI
from finto_supabase import FintoSupabase

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTROLLO = open(os.path.join(RADICE, 'test', 'schermo.js'), encoding='utf-8').read()

TELEFONI = ['iPhone SE', 'iPhone 13', 'iPhone 15 Pro Max', 'Pixel 7', 'Galaxy S8']
TUTTI = TELEFONI + ['iPhone 13 landscape', 'iPad Mini', 'Galaxy Tab S4']
PW = {'Ale': 'prova-ale', 'Fil': 'prova-fil'}   # password di prova, valgono solo qui


def _impronta(nome, pw):
    return hashlib.sha256((nome.lower() + '·' + pw).encode('utf-8')).hexdigest()


def _db():
    return FintoSupabase(trainer=[
        {'nome': 'Ale', 'attivo': True, 'pw_hash': _impronta('Ale', PW['Ale']), 'nick': None, 'conta_ore': True},
        {'nome': 'Fil', 'attivo': True, 'pw_hash': _impronta('Fil', PW['Fil']), 'nick': None, 'conta_ore': True},
        {'nome': 'Ile', 'attivo': True, 'pw_hash': None, 'nick': None, 'conta_ore': True},
        {'nome': 'PR', 'attivo': True, 'pw_hash': None, 'nick': None, 'conta_ore': False},
    ], giornata=[], ore_log=[], riu_giro=[{'id': 'corrente', 'durata': 1}], riu_ora=[], riu_puo=[], riunione_stato=[])


class _Telefono:
    def __init__(self, browser, base_url):
        self.browser, self.base_url, self.aperti = browser, base_url, []

    def __call__(self, dispositivo='iPhone 13', db=None):
        from conftest import Pagina
        d = dict(DISPOSITIVI[dispositivo]); d.pop('default_browser_type', None)
        cx = self.browser.new_context(**d); self.aperti.append(cx)
        cx.add_init_script(SESSIONE_FINTA)
        cx.route('**/*supabase.co/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]'))
        cx.route('**/fonts.googleapis.com/**', lambda r: r.abort()); cx.route('**/fonts.gstatic.com/**', lambda r: r.abort())
        db = db if db is not None else _db()
        for patt, fn in db.rotte().items():
            cx.route(patt, fn)
        pg = Pagina(cx.new_page()); pg.db = db
        pg.p.goto(self.base_url + '/index.html'); pg.aspetta(2500)
        return pg


@pytest.fixture
def telefono(browser, base_url):
    t = _Telefono(browser, base_url)
    yield t
    for cx in t.aperti: cx.close()


def _controlla(pg, dove):
    """i controlli dello schermo (schermo.js) con i limiti del telefono. Le scritte e i tasti che passano sotto la barra fissa
    in basso o sotto la colonna ferma dei giorni non contano qui: si controlla a parte che si possano scoprire e toccare."""
    pg.js("window.__FONT_MIN=9; window.__TASTO_MIN=32")
    pg.js(CONTROLLO)
    pb = pg.js("__controllaSchermo()")
    pb = [x for x in pb if x['tipo'] not in ('tasto coperto', 'testo coperto', 'testi sovrapposti', 'testo nascosto in parte')]
    assert pb == [], '%s: %s' % (dove, '\n'.join('%s | %s | %s' % (x['tipo'], x['dove'], x['cosa']) for x in pb[:15]))


TOCCABILI = r"""(function(radice){
  /* ogni tasto e casella visibile: si porta al centro dello schermo e si guarda che il dito, lì, prenda proprio lui */
  var out = [], el = [].slice.call(document.querySelectorAll(radice + ' button, ' + radice + ' input:not([type=hidden]), ' + radice + ' select, ' + radice + ' textarea'));
  el.forEach(function(e){
    if(!e.getClientRects().length || e.disabled) return;
    var cs = getComputedStyle(e); if(cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity < 0.05) return;
    if(cs.pointerEvents === 'none') return;   /* spento apposta (le frecce delle ore finché non si mette la password) */
    for(var x = e; x; x = x.parentElement){ var c = getComputedStyle(x); if(c.display === 'none' || +c.opacity < 0.05 || c.visibility === 'hidden') return; }
    e.scrollIntoView({block:'center', inline:'center'});
    var r = e.getBoundingClientRect(); if(r.width < 1 || r.height < 1) return;
    if(r.bottom <= 0 || r.top >= innerHeight || r.right <= 0 || r.left >= innerWidth) return;   /* in un pannello chiuso, fuori dallo schermo (il foglio Admin delle Ore) */
    var cx = Math.max(1, Math.min(innerWidth - 2, r.left + r.width / 2)), cy = Math.max(1, Math.min(innerHeight - 2, r.top + r.height / 2));
    var su = document.elementFromPoint(cx, cy);
    if(!su || !(su === e || e.contains(su) || (su.tagName === 'LABEL' && su.control === e))){
      var t = (e.textContent || e.placeholder || e.id || '').trim().slice(0, 30);
      out.push((e.id ? '#' + e.id : e.tagName.toLowerCase() + '.' + String(e.className).split(' ')[0]) + ' "' + t + '" coperto da ' + (su ? (su.id ? '#' + su.id : su.tagName.toLowerCase() + '.' + String(su.className).split(' ')[0]) : 'niente'));
    }
  });
  window.scrollTo(0, 0);
  return out;
})(%s)"""


# ═══════════ SCHERMO ═══════════

@pytest.mark.parametrize('dispositivo', TUTTI)
def test_ore_e_riunioni_sullo_schermo(telefono, dispositivo):
    pg = telefono(dispositivo)
    _controlla(pg, 'inizio')
    for tab in ('p-segna', 'p-recap', 'p-schede', 'p-corr'):
        pg.js("oreOpen(); oreTab('%s')" % tab); pg.aspetta(500)
        _controlla(pg, 'Ore ' + tab)
    pg.js("oreClose(); riuOpen()"); pg.aspetta(700)
    _controlla(pg, 'Riunioni')
    pg.nessun_errore()


@pytest.mark.parametrize('dispositivo', TELEFONI + ['iPhone 13 landscape'])
def test_ogni_tasto_si_puo_toccare(telefono, dispositivo):
    """niente resta per sempre sotto la barra in basso o sotto la colonna dei giorni: scorrendo, ogni tasto si scopre e si tocca"""
    pg = telefono(dispositivo)
    pg.js("oreOpen()"); pg.aspetta(400)
    pg.p.tap('#ore-strip .ore-strip-btn >> text=Ale'); pg.aspetta(300)
    pg.p.fill('#ore-pw', PW['Ale']); pg.p.tap('#ore-pw-ok'); pg.aspetta(300)     # con la password: le frecce si accendono
    pg.js("oreFuoriApri()"); pg.aspetta(200)                                        # e anche le ore fuori orario
    for tab in ('p-segna', 'p-recap', 'p-schede', 'p-corr'):
        pg.js("oreTab('%s')" % tab); pg.aspetta(400)
        assert pg.js(TOCCABILI % json.dumps('#ore-screen')) == [], 'Ore ' + tab
    pg.js("oreClose(); riuOpen()"); pg.aspetta(700)
    assert pg.js(TOCCABILI % json.dumps('#riu-screen')) == [], 'Riunioni'
    pg.nessun_errore()


@pytest.mark.parametrize('dispositivo', TELEFONI)
def test_niente_scorre_di_lato(telefono, dispositivo):
    pg = telefono(dispositivo)
    for az in ("void 0", "oreOpen()", "oreTab('p-recap')", "oreTab('p-schede')", "oreTab('p-corr')", "oreClose(); riuOpen()"):
        pg.js(az); pg.aspetta(400)
        assert pg.js("document.scrollingElement.scrollWidth <= innerWidth + 1"), az
    pg.nessun_errore()


def test_su_telefono_solo_ore_e_riunioni(telefono):
    """sul telefono la Sandbox mostra Ore e Riunioni; il resto (Open, Protocolli, Esercizi) è per il computer della sala"""
    pg = telefono('iPhone 13')
    vis = pg.js("[].filter.call(document.querySelectorAll('button, .proto-card'),function(b){return b.offsetParent&&b.getBoundingClientRect().width>0}).map(function(b){return b.textContent.replace(/\\s+/g,' ').trim()})")
    testo = ' '.join(vis).upper()
    assert 'ORE' in testo and 'RIUNIONI' in testo
    assert not pg.js("var b=document.getElementById('ese-screen-btn'); !!(b&&b.offsetParent)"), 'Esercizi non sul telefono'
    pg.nessun_errore()


# ═══════════ ORE: SEGNARE UNA GIORNATA DAL TELEFONO ═══════════

def _ore_ale(pg, pw=None):
    pg.js("oreOpen(); oreTab('p-segna')"); pg.aspetta(400)
    pg.p.tap('#ore-strip .ore-strip-btn >> text=Ale'); pg.aspetta(300)
    pg.p.fill('#ore-pw', pw or PW['Ale']); pg.p.tap('#ore-pw-ok'); pg.aspetta(300)


@pytest.mark.parametrize('dispositivo', ('iPhone SE', 'Pixel 7'))
def test_ore_si_segna_si_salva_si_rilegge(telefono, dispositivo):
    pg = telefono(dispositivo)
    _ore_ale(pg)
    assert 'sbloccato' in pg.js("document.getElementById('ore-lock').textContent")
    for _ in range(12): pg.p.tap('.ore-cella-dovevi .ore-freccia.su')     # 6 ore
    for _ in range(3): pg.p.tap("button[onclick=\"oreStep('ore-in-flex',1)\"]")
    for _ in range(2): pg.p.tap("button[onclick=\"oreStep('ore-in-uno',1)\"]")
    pg.p.tap('#ore-save-btn'); pg.aspetta(600)
    esito = pg.js("document.getElementById('ore-esito').textContent")
    assert esito.startswith('Segnate') and 'per il' in esito, esito
    righe = pg.db.righe('giornata')
    assert len(righe) == 1 and righe[0]['pt'] == 'Ale' and righe[0]['dovevi'] == 6 and righe[0]['flex'] == 3 and righe[0]['uno_a_uno'] == 2
    assert 'sbloccato' not in pg.js("document.getElementById('ore-lock').textContent"), 'dopo il salvataggio si richiude'
    # un altro telefono, lo stesso Supabase: la giornata c'è
    pg2 = telefono(dispositivo, db=pg.db)
    pg2.js("oreOpen(); oreTab('p-segna')"); pg2.aspetta(400)
    pg2.p.tap('#ore-strip .ore-strip-btn >> text=Ale'); pg2.aspetta(300)
    assert pg2.js("document.getElementById('ore-in-flex').value") == '3'
    assert pg2.js("document.getElementById('ore-in-dovevi').value") in ('6', '6.0')
    pg.nessun_errore(); pg2.nessun_errore()


def test_ore_password_sbagliata(telefono):
    pg = telefono('iPhone 13')
    _ore_ale(pg, pw='sbagliata')
    assert 'Password sbagliata' in pg.js("document.getElementById('ore-pw-nota').textContent")
    assert pg.js("document.getElementById('ore-save-btn').disabled")
    pg.nessun_errore()


def test_ore_giornata_vuota_non_si_salva(telefono):
    pg = telefono('iPhone 13')
    _ore_ale(pg)
    pg.p.tap('#ore-save-btn'); pg.aspetta(400)
    assert 'dovevi esserci' in pg.js("document.getElementById('ore-esito').textContent")
    assert pg.db.righe('giornata') == []
    pg.nessun_errore()


def test_ore_fuori_orario_chiede_il_perche(telefono):
    pg = telefono('iPhone 13')
    _ore_ale(pg)
    pg.p.tap('#ore-fuori-apri'); pg.aspetta(300)
    pg.p.tap("button[onclick=\"oreStep('ore-fu-flex',1)\"]")
    pg.p.tap('#ore-save-btn'); pg.aspetta(400)
    assert 'perché' in pg.js("document.getElementById('ore-esito').textContent")
    assert pg.db.righe('giornata') == []
    pg.p.fill('#ore-fu-motivo', 'manutenzione'); pg.p.tap('#ore-save-btn'); pg.aspetta(600)
    r = pg.db.righe('giornata')
    assert len(r) == 1 and r[0]['fu_flex'] == 1 and r[0]['fu_motivo'] == 'manutenzione'
    assert any('fuori orario' in str(x[3]) for x in pg.db.scritte if x[1] == 'ore_log'), 'il registro lo scrive'
    pg.nessun_errore()


def test_ore_giornata_a_zero_si_annulla(telefono):
    import datetime
    db = _db()
    db.tab['giornata'].append({'pt': 'Ale', 'data': datetime.date.today().isoformat(), 'flex': 2, 'uno_a_uno': 0, 'segreteria': 0, 'dovevi': 4, 'persa': 2,
                               'fu_flex': 0, 'fu_uno': 0, 'fu_seg': 0, 'fu_motivo': None})
    pg = telefono('iPhone 13', db=db)
    _ore_ale(pg)
    assert pg.js("document.getElementById('ore-in-flex').value") == '2'
    pg.js("['ore-in-dovevi','ore-in-flex','ore-in-uno','ore-in-seg'].forEach(function(i){document.getElementById(i).value=i==='ore-in-dovevi'?'':'0'})")
    pg.p.tap('#ore-save-btn'); pg.aspetta(600)
    assert 'annullata' in pg.js("document.getElementById('ore-esito').textContent")
    assert db.righe('giornata') == []
    assert any('annullato' in str(x[3]) for x in db.scritte if x[1] == 'ore_log')
    pg.nessun_errore()


# ═══════════ ORE: QUANDO SUPABASE NON RISPONDE ═══════════

def _segna_tre(pg):
    for _ in range(8): pg.p.tap('.ore-cella-dovevi .ore-freccia.su')
    for _ in range(3): pg.p.tap("button[onclick=\"oreStep('ore-in-flex',1)\"]")


def test_ore_errore_di_supabase_non_perde_e_avvisa(telefono):
    pg = telefono('iPhone 13')
    _ore_ale(pg); _segna_tre(pg)
    pg.db.guasto('giornata', 'errore')
    pg.p.tap('#ore-save-btn'); pg.aspetta(800)
    assert pg.js("document.getElementById('ore-esito').textContent").startswith('NON salvato')
    assert pg.js("document.getElementById('ore-esito').classList.contains('errore')")
    assert pg.db.righe('giornata') == []
    assert pg.js("document.getElementById('ore-in-flex').value") == '3', 'quello che ha scritto resta lì'
    assert 'sbloccato' in pg.js("document.getElementById('ore-lock').textContent"), 'può riprovare senza password'
    pg.db.ripara(); pg.p.tap('#ore-save-btn'); pg.aspetta(800)
    assert len(pg.db.righe('giornata')) == 1
    pg.nessun_errore()


def test_ore_rete_che_salta_una_volta_riprova_da_sola(telefono):
    pg = telefono('iPhone 13')
    _ore_ale(pg); _segna_tre(pg)
    pg.db.guasto('giornata', 'rete', volte=1)
    pg.p.tap('#ore-save-btn'); pg.aspetta(3000)     # riprova dopo 1,5 s
    assert len(pg.db.righe('giornata')) == 1
    assert pg.js("document.getElementById('ore-esito').textContent").startswith('Segnate')
    pg.nessun_errore()


def test_ore_senza_rete_dopo_i_tentativi_avvisa(telefono):
    pg = telefono('iPhone 13')
    _ore_ale(pg); _segna_tre(pg)
    pg.db.guasto('giornata', 'rete')
    pg.p.tap('#ore-save-btn'); pg.aspetta(8500)     # tre tentativi: subito, dopo 1,5 s, dopo 5 s
    assert pg.js("document.getElementById('ore-esito').textContent").startswith('NON salvato')
    assert pg.db.righe('giornata') == []
    pg.nessun_errore()


# ═══════════ RIUNIONI DAL TELEFONO ═══════════

def _riu_admin_apre(pg, quante=1):
    pg.js("riuOpen()"); pg.aspetta(600)
    pg.js("riuAdminTasto()"); pg.aspetta(200)
    pg.p.fill('#riu-pw-inp', pg.js("_ADMIN_PWD")); pg.js("riuPwVai()"); pg.aspetta(300)
    assert 'acceso' in pg.js("document.getElementById('riu-adm-btn').textContent")
    pg.js("riuSposta(1)"); pg.aspetta(300)      # la settimana dopo: tutte le ore sono future
    celle = pg.js("""[].filter.call(document.querySelectorAll('#riu-screen button.riu-slot'),function(b){return !b.disabled&&b.className.indexOf('passato')<0}).slice(0,%d).map(function(b){return [b.dataset.data,b.dataset.ora]})""" % quante)
    for d, o in celle:
        pg.js("riuSlot(document.querySelector('#riu-screen button.riu-slot[data-data=\"%s\"][data-ora=\"%s\"]'))" % (d, o)); pg.aspetta(200)
    pg.js("riuAdminTasto()"); pg.aspetta(200)
    return celle


def test_riunioni_admin_apre_trainer_risponde_e_conferma(telefono):
    pg = telefono('iPhone 13')
    celle = _riu_admin_apre(pg)
    assert len(pg.db.righe('riu_ora')) == 1
    pg.js("riuIo('Ale')"); pg.aspetta(300)
    pg.p.fill('#riu-pw-inp', PW['Ale']); pg.js("riuPwVai()"); pg.aspetta(300)
    pg.js("riuSplashChiudi && riuSplashChiudi()")
    d, o = celle[0]
    b = '#riu-screen button.riu-slot[data-data="%s"][data-ora="%s"]' % (d, o)
    pg.js("document.querySelector(%s).scrollIntoView({block:'center',inline:'center'})" % json.dumps(b)); pg.aspetta(200)
    pg.p.tap(b); pg.aspetta(500)
    puo = pg.db.righe('riu_puo')
    assert len(puo) == 1 and puo[0]['pt'] == 'Ale', puo
    pg.js("riuFinito()"); pg.aspetta(500)
    assert [r['pt'] for r in pg.db.righe('riunione_stato')] == ['Ale']
    assert 'Confermato' in pg.js("document.getElementById('riu-screen').textContent")
    pg.nessun_errore()


def test_riunioni_errore_torna_indietro_e_avvisa(telefono):
    pg = telefono('iPhone 13')
    celle = _riu_admin_apre(pg)
    pg.js("riuIo('Ale')"); pg.aspetta(300)
    pg.p.fill('#riu-pw-inp', PW['Ale']); pg.js("riuPwVai()"); pg.aspetta(300)
    pg.js("riuSplashChiudi && riuSplashChiudi()")
    pg.db.guasto('riu_puo', 'errore')
    d, o = celle[0]
    pg.js("riuSlot(document.querySelector('#riu-screen button.riu-slot[data-data=\"%s\"][data-ora=\"%s\"]'))" % (d, o)); pg.aspetta(700)
    assert pg.db.righe('riu_puo') == []
    assert not pg.js("document.querySelector('#riu-screen button.riu-slot[data-data=\"%s\"][data-ora=\"%s\"]').className" % (d, o)).count('mio'), 'la casella torna com\'era'
    assert 'NON salvat' in pg.js("document.getElementById('riu-screen').textContent")
    pg.nessun_errore()


def test_riunioni_password_trainer_sbagliata(telefono):
    pg = telefono('iPhone 13')
    pg.js("riuOpen()"); pg.aspetta(600)
    pg.js("riuIo('Ale')"); pg.aspetta(300)
    pg.p.fill('#riu-pw-inp', 'sbagliata'); pg.js("riuPwVai()"); pg.aspetta(300)
    assert not pg.js("[].some.call(document.querySelectorAll('#riu-screen button.io'),function(b){return b.textContent.indexOf('Ale')>=0})")
    assert 'sbagliata' in pg.js("document.getElementById('riu-pw-err').textContent").lower()
    pg.nessun_errore()
