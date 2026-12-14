"""
CONTROLLO DEGLI STATI DEL CLIENTE (14/12/2026). Paolo: "un controllo completo delle dinamiche reali... il cliente nuovo, dove, come
si vede, cosa può, non può fare... da iniziare... attivi o disattivati... in modo che non ci siano fraintendimenti né a livello di
funzionalità né a livello grafico".
Per ogni stato (nuovo, in attesa, da iniziare, attivo, fermo, uscito) si controlla: la riga dell'elenco, i filtri dove compare, il
quadro (timeline solo se ci sono sedute, legenda solo per i segni presenti, tasti accesi e spenti con il loro perché), i Dettagli
(gli stessi fatti del quadro, la stessa timeline), cosa succede premendo i tasti.
"""
import json
import re
import pytest
from test_modello import DEMO

STATI = {
    'nuovo':  "clStato(c).k==='nuovo'",
    'attesa': "clStato(c).k==='attesa'",
    'pronto': "clStato(c).k==='pronto'",
    'attivo': "clStato(c).k==='attivo'&&!pasInAttesa(c)",
    'fermo':  "clStato(c).k==='fermo'",
    'uscito': "clStato(c).k==='uscito'",
}
ATTESA = "(function(){var n=_csList.filter(function(c){return c.state&&clStato(c).k==='nuovo'})[0]; _pasApre={id:n.id,a:'self',motivo:'primo',nota:''}; pasManda(n,'PR'); return n.id})()"


def _pg(sandbox, w=960, h=900):
    pg = sandbox(w, altezza=h); pg.js(DEMO); pg.aspetta(500); pg.js(ATTESA); pg.js("csOpen()"); pg.aspetta(300)
    return pg


def _tutti(pg, stato):
    return pg.js("_csList.filter(function(c){return c.state&&(%s)}).map(function(c){return c.id})" % STATI[stato])


def _apri(pg, cid, pt=True):
    pg.js("_clProto=''; _clRf=''; _clStato=%s; _clAperto=%s; _clPtScelto=%s; clDisegna()"
          % ("'uscito'" if pg.js("clStato(_csList.filter(function(c){return c.id===%s})[0]).k" % json.dumps(cid)) == 'uscito' else "''",
             json.dumps(cid), "{id:%s,pt:'PR'}" % json.dumps(cid) if pt else 'null'))
    pg.aspetta(120)


def _quadro(pg):
    return pg.js("""(function(){var b=document.getElementById('cl-scheda'); function t(s){var e=b.querySelector(s);return e?{on:!e.disabled,title:e.title||'',txt:e.innerText}:null}
      return {timeline:!!b.querySelector('.cl-tl'), legenda:b.querySelector('.cl-legenda').innerText, stella:b.innerText.indexOf('\\u2605')-(b.querySelector('.cl-legenda').innerText.indexOf('\\u2605')>=0?0:-1),
        cambia:t('[data-cambia]'), entra:t('[data-entra]'), dettagli:t('[data-dettagli]'), esce:t('[data-esce]'), rientra:t('[data-rientra]'), primo:b.querySelectorAll('[data-primo]').length,
        fatti:[].map.call(b.querySelectorAll('.cl-eventi .sto-r, .cl-eventi > div:not(.cl-ev-altri)'),function(r){return r.innerText.replace(/\\s+/g,' ').trim()}),
        stato:(b.querySelector('.cl-stato')||{}).innerText||'', testo:b.innerText}})()""")


def _dettagli(pg, cid):
    pg.js("cdOpen(%s)" % json.dumps(cid)); pg.aspetta(250)
    # i periodi passati sono chiusi: si aprono tutti, come farebbe chi li legge
    pg.js("(function(){var c=_csList.filter(function(c){return c.id===%s})[0]; cdPeriodi(c).forEach(function(p){_cdAperti[p.i]=true; _cdTutti[p.i]=true;}); cdDisegna&&cdDisegna();})()" % json.dumps(cid)); pg.aspetta(150)
    d = pg.js("""(function(){var b=document.getElementById('cd-corpo'); return {timeline:!!b.querySelector('#cd-tl .cl-tl'), testo:b.textContent.replace(/\\s+/g,' ')}})()""")
    pg.js("cdClose()"); pg.aspetta(100)
    return d


# ── ogni stato c'è nei dati finti ─────────────────────────────────────

def test_ogni_stato_ha_clienti(sandbox):
    pg = _pg(sandbox)
    for k in STATI:
        assert _tutti(pg, k), k
    assert pg.js("_csList.filter(function(c){return c.state&&clStato(c).k==='pronto'&&csCurrentProto(c)!=='open'}).length") >= 1, 'da iniziare anche fuori da Open'
    pg.nessun_errore()


# ── la riga dell'elenco ───────────────────────────────────────────────

ULTIMA = {'nuovo': ('nuovo', 'da impostare'), 'attesa': ('nuovo', 'in attesa'), 'pronto': ('—', 'da iniziare'), 'uscito': ('—', 'uscito')}


def test_riga_elenco_per_stato(sandbox):
    pg = _pg(sandbox)
    for k in STATI:
        for cid in _tutti(pg, k)[:4]:
            _apri(pg, cid)
            r = pg.js("""(function(){var r=document.querySelector('.cl-r[data-cl-id="'+%s+'"]'); if(!r) return null; var u=r.querySelector('.cl-ultimo');
              return {cls:r.className, b:u.querySelector('b').innerText.trim(), s:u.querySelector('span').innerText.trim().toLowerCase()}})()""" % json.dumps(cid))
            assert r, (k, cid, 'non è in elenco')
            assert 'st-' + k in r['cls'], (k, cid, r)
            if k in ULTIMA:
                assert (r['b'].lower(), r['s']) == ULTIMA[k], (k, cid, r)
            else:
                assert re.fullmatch(r'\d+,\d', r['b']) and r['s'] == 'a settimana', (k, cid, r)
            assert ('fermo' in r['cls'].split()) == (k in ('fermo',) or (k == 'uscito' and 'fermo' in r['cls'])), (k, r)
    pg.nessun_errore()


def test_filtri_per_stato(sandbox):
    """ogni stato ha la sua voce nel filtro e la voce mostra solo quello; senza filtro gli usciti non ci sono"""
    pg = _pg(sandbox)
    for k in STATI:
        pg.js("_clProto=''; _clRf=''; _clStato=%s; _clAperto=null; clDisegna()" % json.dumps(k))
        visti = pg.js("[].map.call(document.querySelectorAll('.cl-r'),function(r){return r.getAttribute('data-cl-id')})")
        assert sorted(visti) == sorted(_tutti(pg, k) if k != 'attivo' else pg.js("_csList.filter(function(c){return c.state&&clStato(c).k==='attivo'}).map(function(c){return c.id})")), k
        assert pg.js("[].some.call(document.querySelectorAll('#cl-f-rf option'),function(o){return o.value==='st:%s'})" % k), ('voce del filtro', k)
    pg.js("_clStato=''; clDisegna()")
    visti = pg.js("[].map.call(document.querySelectorAll('.cl-r'),function(r){return r.getAttribute('data-cl-id')})")
    assert not set(visti) & set(_tutti(pg, 'uscito'))
    # un protocollo come filtro: chi non ha protocollo (nuovo, in attesa) non c'è
    pg.js("_clProto='open'; clDisegna()")
    visti = pg.js("[].map.call(document.querySelectorAll('.cl-r'),function(r){return r.getAttribute('data-cl-id')})")
    assert not set(visti) & set(_tutti(pg, 'nuovo') + _tutti(pg, 'attesa'))
    pg.nessun_errore()


# ── il quadro ─────────────────────────────────────────────────────────

def test_quadro_per_stato(sandbox):
    pg = _pg(sandbox)
    for k in STATI:
        for cid in _tutti(pg, k)[:4]:
            _apri(pg, cid)
            q = _quadro(pg)
            sedute = pg.js("clSedute(_csList.filter(function(c){return c.id===%s})[0]).length" % json.dumps(cid))
            # timeline solo con le sedute
            assert q['timeline'] == (sedute > 0 and k not in ('nuovo', 'attesa')), (k, cid, sedute, q['timeline'])
            # la legenda spiega solo i segni che ci sono
            for simb in ('★', '✕'):
                fuori_legenda = q['testo'].replace(q['legenda'], '')
                assert (simb in q['legenda']) == (simb in fuori_legenda), (k, cid, simb, q['legenda'])
            # Dettagli sempre
            assert q['dettagli'] and q['dettagli']['on'], (k, cid)
            if k == 'nuovo':
                assert q['primo'] >= 4 and not q['cambia'] and not q['esce']
                assert not q['entra']['on'] and q['entra']['title'] == 'Prima il protocollo'
            elif k == 'attesa':
                assert q['primo'] == 0 and not q['cambia']
                assert not q['entra']['on'] and 'Admin' in q['entra']['title']
                assert 'in attesa' in q['stato'].lower()
            elif k == 'uscito':
                assert not q['cambia'], (cid, 'chi è uscito non cambia protocollo')
                assert not q['entra']['on'] and q['entra']['title'] == 'Prima fallo rientrare'
                assert q['rientra'] and not q['esce']
                assert q['fatti'], (cid, 'la sua storia si vede')
                assert 'Uscito il' in q['stato']
            else:
                assert q['entra']['on'], (k, cid, q['entra'])
                assert q['esce'] and not q['rientra']
                assert q['cambia'] or pg.js("!!pasInAttesa(_csList.filter(function(c){return c.id===%s})[0])" % json.dumps(cid)), (k, cid)
                if k == 'pronto':
                    assert 'nessuna seduta' in q['stato'], (cid, q['stato'])
                if k == 'fermo':
                    assert re.match(r'Fermo da \d+ giorni', q['stato']), (cid, q['stato'])
    pg.nessun_errore()


def test_senza_chi_sei_non_si_entra(sandbox):
    pg = _pg(sandbox)
    cid = _tutti(pg, 'attivo')[0]
    pg.js("_currentPT=null")
    _apri(pg, cid, pt=False)
    q = _quadro(pg)
    assert not q['entra']['on'] and q['entra']['title'] == 'Seleziona prima chi sei'
    pg.nessun_errore()


# ── i Dettagli dicono la stessa cosa del quadro ───────────────────────

def test_dettagli_come_il_quadro(sandbox):
    pg = _pg(sandbox)
    for k in STATI:
        for cid in _tutti(pg, k)[:3]:
            _apri(pg, cid)
            q = _quadro(pg)
            d = _dettagli(pg, cid)
            assert d['timeline'] == q['timeline'], (k, cid, 'timeline nel quadro e nei Dettagli')
            for f in q['fatti']:
                pezzi = [x for x in re.split(r'\s+', f) if len(x) > 3][:3]
                assert all(x in d['testo'] for x in pezzi), (k, cid, f)
            if not q['fatti']:
                assert 'Ancora niente' in d['testo'] or k not in ('nuovo',), (k, cid)
    pg.nessun_errore()


# ── cosa fanno i tasti ────────────────────────────────────────────────

def _c(cid):
    return "_csList.filter(function(c){return c.id===%s})[0]" % json.dumps(cid)


def test_nuovo_libero_entra_e_diventa_da_iniziare(sandbox):
    pg = _pg(sandbox)
    cid = _tutti(pg, 'nuovo')[0]
    _apri(pg, cid)
    pg.p.click('#cl-scheda [data-primo="move"]'); pg.aspetta(100)
    q = _quadro(pg)
    assert q['entra']['on']
    pg.p.click('#cl-scheda [data-entra]'); pg.aspetta(600)
    assert pg.js("csCurrentProto(%s)" % _c(cid)) == 'move'
    assert pg.js("clStato(%s).k" % _c(cid)) == 'pronto'
    pg.nessun_errore()


def test_nuovo_con_richiesta_resta_in_attesa_poi_admin(sandbox):
    pg = _pg(sandbox)
    cid = _tutti(pg, 'nuovo')[0]
    _apri(pg, cid)
    pg.p.click('#cl-scheda [data-primo="self"]'); pg.aspetta(100)
    t = pg.js("document.querySelector('#cl-scheda [data-entra]').innerText.toLowerCase()")
    assert 'chiedi' in t, t
    pg.p.click('#cl-scheda [data-entra]'); pg.aspetta(200)
    assert pg.js("clStato(%s).k" % _c(cid)) == 'attesa'
    assert pg.js("csCurrentProto(%s)" % _c(cid)) is None
    assert pg.js("pasDaApprovare()") >= 1
    r = pg.js("pasInAttesa(%s).id" % _c(cid))
    pg.js("pasDecidi(%s,%s,'si')" % (json.dumps(cid), json.dumps(r)))
    assert pg.js("clStato(%s).k" % _c(cid)) == 'pronto' and pg.js("csCurrentProto(%s)" % _c(cid)) == 'self'
    pg.nessun_errore()


def test_uscito_e_rientro(sandbox):
    pg = _pg(sandbox)
    cid = _tutti(pg, 'attivo')[0]
    prima = pg.js("csCurrentProto(%s)" % _c(cid))
    pg.p.on('dialog', lambda d: d.accept())
    _apri(pg, cid)
    pg.p.click('#cl-scheda [data-esce]'); pg.aspetta(200)
    assert pg.js("clStato(%s).k" % _c(cid)) == 'uscito'
    _apri(pg, cid)
    pg.p.click('#cl-scheda [data-rientra]'); pg.aspetta(200)
    assert pg.js("clStato(%s).k" % _c(cid)) in ('attivo', 'fermo')
    assert pg.js("csCurrentProto(%s)" % _c(cid)) == prima, 'rientra dov\'era'
    pg.nessun_errore()


# ── a schermo: niente testo che esce dalle caselle ────────────────────

@pytest.mark.parametrize('w,h', [(960, 900), (940, 860), (1920, 1000)])
def test_righe_senza_testo_fuori(sandbox, w, h):
    pg = _pg(sandbox, w, h)
    for k in STATI:
        pg.js("_clProto=''; _clStato=%s; _clAperto=null; clDisegna()" % json.dumps(k)); pg.aspetta(100)
        fuori = pg.js("""[].filter.call(document.querySelectorAll('.cl-r .cl-ultimo b, .cl-r .cl-ultimo span'),function(e){var p=e.closest('.cl-ultimo').getBoundingClientRect(), r=e.getBoundingClientRect();
            return r.width && (r.left<p.left-0.5||r.right>p.right+0.5||e.scrollWidth>e.clientWidth+1)}).map(function(e){return e.closest('.cl-r').getAttribute('data-cl-id')+': '+e.innerText})""")
        assert fuori == [], (w, k, fuori)
    pg.nessun_errore()
