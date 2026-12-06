"""AVVISI SUL TELEFONO (6/12): la Sandbox come app (manifest, sw.js) e l'avviso all'admin quando un trainer chiede un passaggio."""
import json
import pytest


def test_manifest_e_icone(apri, base_url):
    pg = apri('index.html', sessione=True, attesa=1500)
    href = pg.js("document.querySelector('link[rel=manifest]').getAttribute('href')")
    m = pg.p.request.get(base_url + '/' + href).json()
    assert m['display'] == 'standalone' and m['start_url'] == './index.html'
    for i in m['icons']:
        r = pg.p.request.get(base_url + '/' + i['src']); assert r.ok and r.headers['content-type'] == 'image/png'
    assert pg.p.request.get(base_url + '/sw.js').ok


def test_sw_registrato(sandbox):
    pg = sandbox(960)
    pg.p.wait_for_function("navigator.serviceWorker.getRegistration().then(function(r){return !!r})", timeout=10000)
    assert pg.js("navigator.serviceWorker.getRegistration().then(function(r){return r.active?r.active.scriptURL:(r.installing||r.waiting).scriptURL})").endswith('/sw.js')
    pg.nessun_errore()


def _cattura(scritte):
    def f(route):
        scritte.append((route.request.method, route.request.post_data))
        if route.request.method == 'GET':
            return route.fulfill(status=200, content_type='application/json', body=json.dumps({'chiave': 'BEl62iUYgUivxIkv69yViEuiBIa-Ib9-SkvMeAtA3LFgDzkrxZJjSgSnfckjBJuBkr3qBUYIHBQFLXYp5Nksh8U'}))
        return route.fulfill(status=200, content_type='application/json', body='{"mandati":1,"tolti":0,"iscritti":1}')
    return {'**/functions/v1/avvisi**': f}


def test_avviso_all_admin_quando_si_chiede_un_passaggio(sandbox):
    scritte = []
    pg = sandbox(960, rotte=_cattura(scritte))
    pg.js("window.MYM_DEMO=false; avvisaAdmin({id:'Mario Rossi'}, {pt:'Ste', da:'open', a:'self'})"); pg.aspetta(800)
    post = [d for m, d in scritte if m == 'POST']
    assert len(post) == 1
    corpo = json.loads(post[0])
    assert corpo['ruolo'] == 'admin' and 'apri=admin' in corpo['url']
    assert 'Ste' in corpo['testo'] and 'Mario Rossi' in corpo['testo'] and 'Self' in corpo['testo']


def test_nella_demo_nessun_avviso(sandbox):
    scritte = []
    pg = sandbox(960, rotte=_cattura(scritte))
    pg.js("window.MYM_DEMO=true; avvisaAdmin({id:'Mario Rossi'}, {pt:'Ste', da:'open', a:'self'})"); pg.aspetta(600)
    assert scritte == []


def test_pasmanda_chiama_l_avviso(apri):
    """Il collegamento c'è: quando nasce una richiesta in attesa parte l'avviso."""
    pg = apri('index.html', sessione=True)
    src = pg.p.request.get(pg.p.url).text()
    i = src.index('function pasManda(')
    assert "window.avvisaAdmin(c, p)" in src[i:i + 1500]


def test_admin_sezione_avvisi(sandbox):
    scritte = []
    pg = sandbox(960, rotte=_cattura(scritte))
    pg.p.context.grant_permissions(['notifications'])
    pg.js("window.MYM_DEMO=true; _csList=demoGenera(); ingressoClose(); adminOpen()"); pg.aspetta(1200)
    assert 'Avvisi sul telefono' in pg.js("document.getElementById('avv-admin').textContent")
    assert pg.js("!!document.querySelector('[data-avv=attiva]')")
    pg.p.click('[data-avv=attiva]'); pg.aspetta(3000)
    assert any(m == 'GET' for m, d in scritte), 'chiede la chiave alla funzione'
    pg.nessun_errore()


def test_apri_admin_dall_avviso(apri):
    pg = apri('index.html?apri=admin', sessione=True, attesa=4000)
    assert pg.js("document.getElementById('admin-pw-modal').classList.contains('open')")
    assert 'apri=admin' not in pg.p.url
