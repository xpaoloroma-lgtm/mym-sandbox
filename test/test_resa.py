"""
RESA: quello che si apre deve comparire in un colpo solo (10/12/2026).
Paolo: "voglio un'esperienza fluida… che non ci siano più scritture grafiche che vanno a cancellarsi, che vanno a risostituirsi".
Lo strumento di misura è test/resa.py (fotogrammi veri di Chrome + scritte che cambiano). Le soglie sono scelte, non misure:
- al massimo 2 colpi per un'apertura: la barra/finestra che risponde al clic e il contenuto (per le pagine in cornice);
- nessuna scritta visibile che cambia due volte da sola;
- nessun blocco del programma più lungo di 400 ms mentre si apre Esercizi (prima del 10/12 era 1,3 secondi).
I tempi assoluti di questa macchina di prova non contano (Chrome qui disegna senza scheda grafica, più lento di un computer vero):
contano i colpi e l'ordine delle cose.
"""
import json
import pytest
import resa

DEMO = "window.MYM_DEMO=true; _csList=demoGenera(); ingressoClose(); csOpen()"


def _cli(proto):
    return ("(_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)==='%s'&&clSedute(c).length})[0]||{}).id" % proto)


def _scegli(proto):
    return DEMO + ";(function(){var id=%s;_clAperto=id;_clPtScelto={id:id,pt:'PR'};clDisegna();window.__id=id})()" % _cli(proto)


# nome, preparazione, azione, quanti colpi al massimo
APERTURE = [
    ('Protocolli', None, DEMO, 1),
    ('quadro del cliente', DEMO, "(function(){var id=%s;_clAperto=id;_clPtScelto={id:id,pt:'PR'};clDisegna()})()" % _cli('open'), 1),
    ('Dettagli', _scegli('open'), "cdOpen(window.__id)", 1),
    ('grafico dei protocolli', DEMO, "pasSchemaApri('grafico')", 1),
    ('regole dei passaggi', DEMO, "pasSchemaApri('regole')", 1),
    ('Admin', DEMO, "adminOpen()", 1),
    ('Red Flags', DEMO, "rfpOpen()", 1),
    ('Ore', None, "oreOpen()", 1),
    ('Riunioni', None, "riuOpen()", 1),
    ('Esercizi', None, "eseOpen()", 2),
    ('entra in Open', _scegli('open'), "clEntra(window.__id)", 2),
    ('entra in Self', _scegli('self'), "clEntra(window.__id)", 2),
    ('entra in Load', _scegli('load'), "clEntra(window.__id)", 2),
    ('entra in Move', _scegli('move'), "clEntra(window.__id)", 2),
    ('entra in Grid', _scegli('grid'), "clEntra(window.__id)", 2),
]


@pytest.mark.parametrize('larghezza', (1920, 960))
@pytest.mark.parametrize('nome,prepara,azione,massimo', APERTURE, ids=[a[0] for a in APERTURE])
def test_si_apre_in_un_colpo(sandbox, larghezza, nome, prepara, azione, massimo):
    pg = sandbox(larghezza)
    if prepara:
        pg.js(prepara); pg.aspetta(1200)
    lunga = nome.startswith('entra') or nome == 'Esercizi'
    r = resa.registra(pg, lambda: pg.js(azione), durata=3500 if lunga else 1800)
    if len(r.colpi) > massimo or r.riscritte():
        # una seconda misura, da capo: un colpo in più vero si ripete, un rallentamento della macchina di prova no
        pg = sandbox(larghezza)
        if prepara:
            pg.js(prepara); pg.aspetta(1200)
        r = resa.registra(pg, lambda: pg.js(azione), durata=3500 if lunga else 1800)
    assert len(r.colpi) <= massimo, '%s: %s' % (nome, r.racconto())
    assert r.riscritte() == {}, '%s: scritte che si riscrivono da sole %s' % (nome, r.riscritte())
    pg.nessun_errore()


# ── ESERCIZI ──

def _ese(pg):
    return [x for x in pg.p.frames if x.url.endswith('esercizi.html')][0]


def _stato_remoto(ts):
    """lo stato degli Esercizi su Supabase, più recente di quello del file: con una modifica riconoscibile"""
    return [{'stato': {'ts': ts, 'ns': 0, 'cambi': [], 'MOD': {'Floorslide': {'fmv': 'Coordinazione'}}, 'ADD': []}}]


def test_esercizi_versione_di_supabase_senza_ricarica_visibile(sandbox):
    """Se su Supabase c'è una versione più recente, la pagina si ricarica: deve succedere mentre è ancora nascosta.
    Quando compare, ha già i dati di Supabase, e dopo non si ricarica più."""
    remoto = json.dumps(_stato_remoto(4102444800000))
    rotte = {'**/rest/v1/esercizi_stato*': lambda r: r.fulfill(status=200, content_type='application/json',
                                                               body=remoto if r.request.method == 'GET' else '')}
    pg = sandbox(1920, rotte=rotte)
    pg.js("""(function(){window.__ev=[];var f=document.getElementById('ese-frame');
      f.addEventListener('load',function(){__ev.push('carica:'+(f.style.visibility==='hidden'?'nascosta':'VISTA'))});
      new MutationObserver(function(){__ev.push('vis:'+(f.style.visibility||'vista'))}).observe(f,{attributes:true,attributeFilter:['style']});
      eseOpen()})()""")
    pg.p.wait_for_function("document.getElementById('ese-frame').style.visibility===''", timeout=8000); pg.aspetta(1500)
    ev = pg.js("__ev")
    assert all(e != 'carica:VISTA' for e in ev), ev
    assert ev.count('vis:vista') == 1, ev
    assert _ese(pg).evaluate("R.filter(function(r){return r.nome==='Floorslide'})[0].fmv") == 'Coordinazione', 'dati di Supabase'
    pg.nessun_errore()


def test_esercizi_si_mostra_dopo_il_controllo_su_supabase(sandbox):
    """La pagina resta nascosta finché il controllo su Supabase non ha risposto; con una risposta lenta compare la scritta
    'caricamento' (dopo 400 ms, scelta) e sparisce quando la pagina si vede."""
    pg = sandbox(1920)
    pg.js("""(function(){var f=window.fetch;window.fetch=function(u,o){if(String(u).indexOf('esercizi_stato')<0)return f.apply(this,arguments);
      var a=arguments,t=this;return new Promise(function(r){setTimeout(function(){r(f.apply(t,a))},900)})};
      window.__ev=[];var s=document.getElementById('ese-screen'),fr=document.getElementById('ese-frame');
      new MutationObserver(function(){__ev.push((s.classList.contains('sbx-attende')?'attende':'-')+'/'+(fr.style.visibility||'vista'))}).observe(s,{attributes:true});
      new MutationObserver(function(){__ev.push((s.classList.contains('sbx-attende')?'attende':'-')+'/'+(fr.style.visibility||'vista'))}).observe(fr,{attributes:true,attributeFilter:['style']});
      eseOpen()})()""")
    pg.aspetta(250)
    assert not pg.js("document.getElementById('ese-screen').classList.contains('sbx-attende')"), 'prima dei 400 ms niente scritta'
    pg.aspetta(350)
    assert pg.js("document.getElementById('ese-frame').style.visibility") == 'hidden', 'aspetta Supabase'
    assert pg.js("document.getElementById('ese-screen').classList.contains('sbx-attende')")
    assert 'caricamento' in pg.js("getComputedStyle(document.getElementById('ese-screen'),'::after').content")
    pg.p.wait_for_function("document.getElementById('ese-frame').style.visibility===''", timeout=8000)
    assert not pg.js("document.getElementById('ese-screen').classList.contains('sbx-attende')")
    pg.nessun_errore()


def test_esercizi_nessun_blocco_lungo_aprendo(sandbox):
    """Aprendo Esercizi nessun blocco del programma supera i 400 ms (scelta): la tabella si scrive prima per le righe
    che si vedono, poi il resto a pezzi; le Interdipendenze si calcolano solo quando si aprono."""
    pg = sandbox(1920)
    pg.js("""(function(){window.__lt=[];new PerformanceObserver(function(l){l.getEntries().forEach(function(e){__lt.push(Math.round(e.duration))})}).observe({entryTypes:['longtask']});eseOpen()})()""")
    pg.p.wait_for_function("(function(){try{return document.getElementById('ese-frame').contentWindow.ESE_RIGHE_TUTTE===true}catch(e){return false}})()", timeout=15000)
    lt = pg.js("__lt")
    assert max(lt or [0]) <= 400, lt
    assert _ese(pg).evaluate("document.querySelectorAll('#tb tr').length") == 1777
    pg.nessun_errore()


def test_esercizi_righe_complete_e_ordinate(esercizi_soli):
    """Le righe che arrivano a pezzi sono tutte, nell'ordine giusto, e un nuovo filtro ferma i pezzi del disegno prima."""
    pg = esercizi_soli
    ids = pg.js("[].map.call(document.querySelectorAll('#tb tr td.id'),function(t){return +t.textContent})")
    assert len(ids) == 1777 and ids == sorted(ids)
    pg.js("var q=document.getElementById('q'); q.value='squat'; q.dispatchEvent(new Event('input')); q.value=''; q.dispatchEvent(new Event('input')); q.value='lunge'; q.dispatchEvent(new Event('input'))")
    pg.p.wait_for_function("window.ESE_RIGHE_TUTTE===true", timeout=8000); pg.aspetta(300)
    n = pg.js("document.querySelectorAll('#tb tr').length")
    assert n == pg.js("R.filter(function(r){return (r.nome+' '+r.label+' '+r.desc).toLowerCase().indexOf('lunge')>=0}).length")
    pg.nessun_errore()


def test_esercizi_salvataggio_una_scritta_sola(sandbox):
    """Dentro la Sandbox una modifica si salva su Supabase da sola: la scritta in alto cambia una volta, a salvataggio fatto
    ("salvato alle…"), senza passare da "1 modifica non salvata". E la modifica arriva davvero a Supabase."""
    inviati = []
    def rotta(r):
        if r.request.method == 'POST': inviati.append(json.loads(r.request.post_data))
        r.fulfill(status=200, content_type='application/json', body='[]')
    pg = sandbox(1920, rotte={'**/rest/v1/esercizi_stato*': rotta})
    pg.js("eseOpen()")
    pg.p.wait_for_function("document.getElementById('ese-frame').style.visibility===''", timeout=8000); pg.aspetta(800)
    f = _ese(pg)
    prima = len(inviati)
    f.evaluate("""(function(){window.__sv=[];var el=document.getElementById('sv');
      new MutationObserver(function(){__sv.push(el.textContent)}).observe(el,{childList:true,characterData:true,subtree:true});
      var i=R.findIndex(function(r){return r.pos&&!r.fmv});
      document.querySelector('#tb [data-f="fmv"][data-i="'+i+'"]').click();
      document.querySelector('#pm button[data-v="Stretching"]').click(); window.__i=i})()""")
    pg.aspetta(2000)
    sv = f.evaluate("__sv")
    assert len(sv) == 1 and sv[0].startswith('salvato alle'), sv
    assert len(inviati) == prima + 1
    nome = f.evaluate("R[__i]._k")
    assert inviati[-1]['stato']['MOD'][nome]['fmv'] == 'Stretching'
    pg.nessun_errore()


# ── OPEN: entrando da zero non c'è più l'attimo di attesa (serviva solo dopo un cliente uscito dallo stesso posto) ──

def test_open_entra_senza_attesa(sandbox):
    pg = sandbox(1920)
    pg.js(_scegli('open'))
    pg.aspetta(1000)
    pg.js("""(function(){var f=document.querySelector('#duo-screen .duo-f');window.__t0=performance.now();window.__parte=null;
      var o=f.contentWindow; var iv=setInterval(function(){try{ if(f.contentWindow.location.href.indexOf('pannello=')>=0){ window.__parte=performance.now()-__t0; clearInterval(iv);} }catch(e){}},5);
      clEntra(window.__id)})()""")
    pg.aspetta(1500)
    assert pg.js("window.__parte") is not None and pg.js("window.__parte") < 300, pg.js("window.__parte")   # prima: 350 ms fissi più il resto
    pg.nessun_errore()


@pytest.fixture
def esercizi_soli(apri):
    pg = apri('esercizi.html', 1920)
    if pg.js("document.body.className").strip():
        pg.p.click('button.tab[data-p="tab"]'); pg.aspetta(300)
    pg.p.wait_for_function("window.ESE_RIGHE_TUTTE===true", timeout=8000)
    return pg


def test_esercizi_in_una_sandbox_che_non_aspetta(sandbox):
    """La pagina Esercizi nuova dentro una Sandbox che non conosce sbxPronto (come quella in produzione):
    si mostra subito come prima e le righe arrivano tutte, senza aspettare nessuno."""
    pg = sandbox(1920)
    pg.js("window.sbxPronto=undefined; eseOpen()")
    pg.p.wait_for_function("(function(){try{return document.getElementById('ese-frame').contentWindow.ESE_RIGHE_TUTTE===true}catch(e){return false}})()", timeout=15000)
    assert pg.js("document.getElementById('ese-frame').style.visibility") == ''
    assert _ese(pg).evaluate("document.querySelectorAll('#tb tr').length") == 1777
    pg.nessun_errore()
