"""
SUITE DI PROVE DELLA SANDBOX (6/12/2026)
Tecnologia della Sandbox: pagine HTML statiche con JavaScript senza librerie, dati su Supabase.
Quindi le prove aprono le pagine vere in Chrome (Playwright) e controllano quello che si vede e quello che succede.

Regole delle prove:
- Supabase non viene mai toccato: ogni chiamata viene fermata e riceve una risposta vuota.
- Il login vero non viene mai aggirato: dove serve entrare nella Sandbox si usa una sessione finta,
  che vale solo su localhost (copia di prova), mai sulla Sandbox pubblicata.
- Ogni pagina viene provata anche a metà monitor (960) e più stretta (820), oltre che a 1920.
- Una prova fallisce anche se la pagina scrive errori JavaScript.

Si lancia con:  bash test/esegui.sh      (oppure: python3 -m pytest test -q)
"""
import os, socket, subprocess, time, contextlib
import pytest
from playwright.sync_api import sync_playwright

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
LARGHEZZE = (1920, 960, 820)
DISPOSITIVI = {}
SESSIONE_FINTA = ("try{localStorage.setItem('sb_sandbox_sess',JSON.stringify({access_token:'prova',"
                  "refresh_token:'prova',expires_at:Date.now()+3600000}))}catch(e){}")


def _porta_libera():
    with contextlib.closing(socket.socket()) as s:
        s.bind(('127.0.0.1', 0)); return s.getsockname()[1]


@pytest.fixture(scope='session')
def base_url():
    porta = _porta_libera()
    srv = subprocess.Popen(['python3', '-m', 'http.server', str(porta), '--bind', '127.0.0.1'], cwd=RADICE,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            socket.create_connection(('127.0.0.1', porta), timeout=0.2).close(); break
        except OSError:
            time.sleep(0.1)
    yield 'http://localhost:%d' % porta
    srv.kill()


@pytest.fixture(scope='session')
def browser():
    with sync_playwright() as p:
        DISPOSITIVI.update(p.devices)    # telefoni e tablet già descritti da Playwright (test_telefono.py)
        b = p.chromium.launch(executable_path=CHROME, args=['--no-proxy-server'])
        yield b
        b.close()


class Pagina:
    """Una pagina aperta, con l'elenco degli errori JavaScript che ha scritto."""
    def __init__(self, page):
        self.p = page; self.errori = []
        page.on('pageerror', lambda e: self.errori.append(str(e)[:300]))

    def js(self, codice, *a): return self.p.evaluate(codice, *a)
    def aspetta(self, ms): self.p.wait_for_timeout(ms)
    def nessun_errore(self): assert self.errori == [], 'errori JavaScript: %s' % self.errori


def _contesto(browser, larghezza, altezza=1000, sessione=False, rotte=None, orologio=None):
    cx = browser.new_context(viewport={'width': larghezza, 'height': altezza})
    if orologio is not None:      # 10/12: il giorno "di oggi" per la pagina (le prove sulle date); il tempo poi scorre normale
        cx.clock.install(time=orologio)
    if sessione:
        cx.add_init_script(SESSIONE_FINTA)
    cx.route('**/*supabase.co/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]'))
    cx.route('**/drive.google.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<body>filmato finto</body>'))
    cx.route('**/fonts.googleapis.com/**', lambda r: r.abort())
    cx.route('**/fonts.gstatic.com/**', lambda r: r.abort())
    for patt, fn in (rotte or {}).items():   # risposte finte apposta per una prova (registrate dopo: vincono)
        cx.route(patt, fn)
    return cx


@pytest.fixture
def apri(browser, base_url):
    """apri('self.html', 960) → Pagina. Chiude tutto alla fine della prova."""
    aperti = []
    def _apri(file, larghezza=960, altezza=1000, sessione=False, attesa=1200, rotte=None, orologio=None):
        cx = _contesto(browser, larghezza, altezza, sessione, rotte, orologio); aperti.append(cx)
        pg = Pagina(cx.new_page())
        pg.p.goto(base_url + '/' + file); pg.aspetta(attesa)
        return pg
    yield _apri
    for cx in aperti: cx.close()


# ── SELF: giornata di esempio con il Round 1 pieno ──
SELF_GIORNATA = """(()=>{ S=seed(); S.demo=true; var ids=propIds();
  S.today=[[ids[0],ids[1],ids[2],ids[3],ids[4]],[null,null,null,null,null]];
  save(); openDay(); if(typeof splashClose==='function') splashClose(); })()"""


@pytest.fixture
def self_pagina(apri):
    def _f(larghezza=960):
        pg = apri('self.html', larghezza)
        pg.js(SELF_GIORNATA); pg.aspetta(700)
        return pg
    return _f


@pytest.fixture
def load_pagina(apri):
    def _f(larghezza=960):
        pg = apri('load.html', larghezza, attesa=1800)
        pg.p.get_by_text('Solo consultazione').click(); pg.aspetta(500)
        return pg
    return _f


@pytest.fixture
def sandbox(apri):
    """La Sandbox (index.html) con la sessione finta, già dentro."""
    def _f(larghezza=960, rotte=None, attesa=2500, altezza=1000, orologio=None):
        pg = apri('index.html', larghezza, altezza, sessione=True, attesa=attesa, rotte=rotte, orologio=orologio)
        return pg
    return _f


@pytest.fixture
def open_cliente(sandbox):
    """Open con un cliente di esempio, scheda aperta."""
    def _f(larghezza=960):
        pg = sandbox(larghezza)
        pg.js("(()=>{ window.MYM_DEMO=true; _csList=demoGenera(); })()")
        pg.js("pannelloEntra('Giulia Santoro','PR')"); pg.aspetta(1500)
        return pg
    return _f
