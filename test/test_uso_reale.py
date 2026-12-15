"""USO REALE (8/12/2026): coerenza, semplicità, niente ridondanza.

Coerenza   = la stessa cosa (protocollo, red flag, fuori regola, fatti, sedute) dice la stessa cosa in ogni posto dove si vede.
Semplicità = le cose di tutti i giorni si fanno con pochi clic veri; ogni tasto visibile fa qualcosa; il quadro ha sempre la stessa forma.
Ridondanza = in una stessa schermata una riga, un tasto o un fatto non compaiono due volte.

I limiti di clic e di righe sono una scelta, non una misura: se una modifica li sfora, va discussa prima di alzarli."""
import json
import pytest
from test_percorsi import _demo, _cli


# ── strumenti ──

def _quadro(pg, cid, pt='PR'):
    pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:%s};clDisegna()" % (json.dumps(cid), json.dumps(cid), json.dumps(pt))); pg.aspetta(250)


def _testi_visibili(pg, radice):
    """le righe di testo visibili dentro una zona (foglie con testo), per cercare i doppioni"""
    return pg.js("""(function(){var o=[];[].forEach.call(document.querySelectorAll(%s+' *'),function(e){
        if(e.children.length||!e.offsetParent) return; var t=(e.textContent||'').replace(/\\s+/g,' ').trim(); if(t.length>=25) o.push(t);}); return o})()""" % json.dumps(radice))


def _doppi(lista):
    visti, d = set(), []
    for x in lista:
        if x in visti: d.append(x)
        visti.add(x)
    return d


class Clic:
    """conta i clic veri (mouse), come farebbe il trainer"""
    def __init__(self, pg): self.pg, self.n = pg, 0
    def __call__(self, sel):
        self.pg.p.click(sel); self.n += 1; self.pg.aspetta(250)


CLIENTI_CASO = ['Laura Moretti', 'Simone Arena', 'Anna Mariani', 'Ilaria Conte', 'Pietro Rinaldi', 'Ivo Mancini', 'Giorgia Ferrara', 'Emma Valli']


# ── COERENZA ──

def test_coerenza_protocollo_ovunque(sandbox):
    """Per ogni cliente il protocollo di adesso è lo stesso in elenco, quadro, Dettagli, ultimo tratto della timeline e periodo di adesso."""
    pg = sandbox(1920)
    _demo(pg)
    errori = pg.js("""(function(){var o=[];_csList.forEach(function(c){
        if(!c.state||c.state.uscito) return; var p=csCurrentProto(c); if(!p) return; var N=CL_NOME[p];
        var r=document.querySelector('.cl-r[data-cl-id="'+CSS.escape(c.id)+'"] .cl-proto'); var rt=r?r.textContent.replace((r.querySelector('.gr-segno')||{}).textContent||'',''):'';   /* 12/12: in Grid accanto al nome c'è la scadenza */
        if(r&&rt!==N) o.push(c.id+' elenco '+r.textContent);
        _clAperto=c.id; clDisegna(); var q=document.querySelector('#cl-scheda .cs-testa .cl-proto'); if(!q||q.textContent!==N) o.push(c.id+' quadro '+(q&&q.textContent));
        var t=clTratti(c); if(t.length&&t[t.length-1].proto!==p) o.push(c.id+' timeline '+t[t.length-1].proto);
        var per=cdPeriodi(c); if(per.length&&per[0].proto!==p) o.push(c.id+' dettagli '+per[0].proto);
      }); _clAperto=null; clDisegna(); return o})()""")
    assert errori == [], errori
    pg.nessun_errore()


def test_coerenza_red_flag_ovunque(sandbox):
    """Le red flag accese sono le stesse (e lo stesso numero) in elenco, quadro, Dettagli e pagina Red Flags."""
    pg = sandbox(1920)
    _demo(pg)
    for cid in CLIENTI_CASO + ['Stefano Galli']:
        custom = pg.js("!!(%s.state.redFlags&&%s.state.redFlags.custom&&%s.state.redFlags.custom.attivo)" % ((_cli(pg, cid),) * 3))
        n = pg.js("rfAccese(%s).length" % _cli(pg, cid)) + (1 if custom else 0)   # la Custom è una red flag per il trainer: conta ovunque
        el = pg.js("""(function(){var c=[].map.call(document.querySelectorAll(%s),function(e){return e.textContent});
                      if(!c.length) return 0; var m=c[c.length-1].match(/^\\+(\\d+)$/); return m ? c.length-1+(+m[1]) : c.length})()""" % json.dumps('.cl-r[data-cl-id="%s"] .cl-rf' % cid))
        assert el == n, (cid, 'elenco', el, n)
        _quadro(pg, cid)
        q = pg.js("""(function(){var c=[].map.call(document.querySelectorAll('#cl-scheda .cs-testa .cl-rf'),function(e){return e.textContent});
                     if(!c.length) return 0; var m=c[c.length-1].match(/^\\+(\\d+)$/); return m ? c.length-1+(+m[1]) : c.length})()""")
        assert q == n, (cid, 'quadro', q, n)
        pg.js("cdOpen(%s)" % json.dumps(cid)); pg.aspetta(300)
        assert pg.js("document.querySelectorAll('#cd-rf .cd-rf2-r').length") == n, (cid, 'dettagli')
        pg.js("cdClose()")
    pg.nessun_errore()


def test_coerenza_fuori_regola_ovunque(sandbox):
    """Chi è fuori regola lo è dappertutto (elenco, quadro, Dettagli, Admin), chi non lo è non ha segni da nessuna parte."""
    pg = sandbox(1920)
    _demo(pg)
    pg.js("adminOpen()"); pg.aspetta(400)
    in_admin = set(pg.js("[].map.call(document.querySelectorAll('#pas-admin .pas-riga.fuori b'),function(e){return e.textContent})"))
    pg.js("adminClose()"); pg.aspetta(200)
    for cid in pg.js("_csList.filter(function(c){return c.state&&!c.state.uscito}).map(function(c){return c.id})"):
        fuori = pg.js("!!fuoriRegola(%s)" % _cli(pg, cid))
        assert pg.js("!!document.querySelector(%s)" % json.dumps('.cl-r[data-cl-id="%s"] .cl-proto.fuori' % cid)) == fuori, (cid, 'elenco')
        assert (cid in in_admin) == fuori, (cid, 'admin')
        if fuori or cid in CLIENTI_CASO:
            _quadro(pg, cid)
            assert pg.js("!!document.querySelector('#cl-scheda .st-rf')") == fuori, (cid, 'quadro')
            pg.js("cdOpen(%s)" % json.dumps(cid)); pg.aspetta(200)
            assert pg.js("!!document.querySelector('#cd-testa .cd3-fuori')") == fuori, (cid, 'dettagli')
            pg.js("cdClose()")
    pg.nessun_errore()


def test_coerenza_fatti_e_sedute_quadro_dettagli(sandbox):
    """I fatti sotto la timeline del quadro sono i primi fatti dei Dettagli, nello stesso ordine e con le stesse parole.
    Le sedute dei periodi in Dettagli sono tutte le sedute del cliente."""
    pg = sandbox(1920)
    _demo(pg)
    for cid in CLIENTI_CASO:
        _quadro(pg, cid)
        q = pg.js("[].map.call(document.querySelectorAll('#cl-scheda .cl-eventi .sto-v'),function(e){var k=e.cloneNode(true),n=k.querySelector('.sto-n'); if(n) n.remove(); return k.textContent})")   # 15/12: senza il numero del passaggio
        d = pg.js("(function(){var c=%s;return [].concat.apply([],cdPeriodi(c).map(function(p){return p.fatti})).map(function(v){var x=document.createElement('div');x.innerHTML=Storico.riga(v,false,null,true);return x.textContent})})()" % _cli(pg, cid))
        assert q == d[:len(q)], (cid, q, d[:len(q)])
        assert pg.js("cdPeriodi(%s).reduce(function(n,p){return n+p.sedute},0)" % _cli(pg, cid)) == pg.js("clSedute(%s).length" % _cli(pg, cid)), cid
    pg.nessun_errore()


# ── RIDONDANZA ──

@pytest.mark.parametrize('larghezza', (1920, 960))
def test_niente_doppioni_nel_quadro_e_nei_dettagli(sandbox, larghezza):
    """In una schermata la stessa riga di testo, lo stesso tasto o lo stesso fatto non compaiono due volte."""
    pg = sandbox(larghezza)
    _demo(pg)
    for cid in CLIENTI_CASO:
        _quadro(pg, cid)
        assert _doppi(_testi_visibili(pg, '#cl-scheda')) == [], (cid, 'quadro')
        tasti = pg.js("[].filter.call(document.querySelectorAll('#cl-scheda button'),function(b){return b.offsetParent&&!b.closest('.cl-tl')}).map(function(b){return b.textContent.trim()}).filter(Boolean)")
        assert _doppi(tasti) == [], (cid, 'tasti del quadro', tasti)
        pg.js("cdOpen(%s)" % json.dumps(cid)); pg.aspetta(250)
        pg.js("[].forEach.call(document.querySelectorAll('#cd-per .cd3-p:not(.aperto) .cd3-ph'),function(b){b.click()})"); pg.aspetta(250)
        assert _doppi(_testi_visibili(pg, '#cd-corpo')) == [], (cid, 'dettagli')
        ids = pg.js("[].map.call(document.querySelectorAll('#cd-per [data-pas-riga]'),function(e){return e.getAttribute('data-pas-riga')})")
        assert _doppi(ids) == [], (cid, 'un fatto in due periodi')
        pg.js("cdClose()")
    pg.nessun_errore()


def test_niente_doppioni_in_admin(sandbox):
    """Un cliente fuori regola non compare anche tra le richieste per la stessa cosa; nessuna riga ripetuta."""
    pg = sandbox(1920)
    _demo(pg)
    pg.js("adminOpen()"); pg.aspetta(400)
    righe = pg.js("[].map.call(document.querySelectorAll('#pas-admin .pas-riga'),function(e){return e.textContent.replace(/\\s+/g,' ').trim()})")
    assert righe and _doppi(righe) == []
    pg.nessun_errore()


def test_una_sola_strada_per_ogni_decisione(sandbox):
    """Il cambio di protocollo si decide solo nel quadro: dentro i protocolli e nei Dettagli non ci sono altri tasti per farlo."""
    pg = sandbox(1920)
    _demo(pg)
    _quadro(pg, 'Laura Moretti')
    assert pg.js("document.querySelectorAll('#cl-scheda [data-cambia]').length") == 1
    pg.js("cdOpen('Laura Moretti')"); pg.aspetta(300)
    assert pg.js("document.querySelectorAll('#cd-corpo [data-cambia], #cd-corpo [data-pas-a], #cd-corpo [data-entra]').length") == 0
    pg.nessun_errore()


# ── SEMPLICITÀ: clic veri per le cose di tutti i giorni ──

def test_clic_per_sapere_perche_e_fuori_regola(sandbox):
    pg = sandbox(1920)
    _demo(pg)
    clic = Clic(pg)
    clic('.cl-r[data-cl-id="Laura Moretti"] .cl-capo')
    assert 'non è possibile' in pg.js("document.querySelector('#cl-scheda .st-rf').textContent")
    assert clic.n == 1
    clic('#cl-scheda [data-dettagli]')
    assert pg.js("!document.getElementById('cd-screen').classList.contains('off')")
    assert clic.n == 2, 'tutta la storia in 2 clic'
    pg.p.keyboard.press('Escape'); pg.aspetta(200)
    assert pg.js("_clAperto") == 'Laura Moretti', 'chiusi i Dettagli si è di nuovo sul quadro'
    pg.nessun_errore()


def test_clic_per_entrare_e_per_chiedere_un_cambio(sandbox):
    pg = sandbox(1920)
    _demo(pg)
    clic = Clic(pg)
    clic('.cl-r[data-cl-id="Ivo Mancini"] .cl-capo')
    clic('#cl-scheda [data-pt="PR"]')
    clic('#cl-scheda [data-cambia]')
    clic('#cl-scheda [data-pas-a="load"]')
    clic('#cl-scheda [data-pas-m]:not([data-pas-m="nota"])')
    clic('#cl-scheda [data-pas-manda]')
    assert clic.n <= 6, 'cambio di protocollo in al massimo 6 clic'
    st = pg.js("(function(){var c=%s;var p=pasLista(c)[pasLista(c).length-1];return [p.a,p.stato]})()" % _cli(pg, 'Ivo Mancini'))
    assert st[0] == 'load' and st[1] in ('libero', 'attesa')
    # entrare in un altro cliente: cliente, trainer, Entra
    clic2 = Clic(pg)
    clic2('.cl-r[data-cl-id="Sofia Neri"] .cl-capo')
    clic2('#cl-scheda [data-pt="PR"]')
    clic2('#cl-scheda [data-entra]')
    pg.aspetta(2000)
    assert clic2.n == 3
    assert pg.js("!document.getElementById('duo-screen').classList.contains('off')"), 'Sofia è in Open: si apre Open'
    pg.nessun_errore()


def test_grafico_e_regole_a_un_clic(sandbox):
    pg = sandbox(1920)
    _demo(pg)
    clic = Clic(pg)
    clic('#pg-apri')
    assert pg.js("!!document.querySelector('#ps-mappa #mappa')")
    clic('[data-ps-tab="regole"]')
    assert pg.js("!!document.querySelector('#ps-box .pf')")
    pg.p.keyboard.press('Escape'); pg.aspetta(200)
    assert pg.js("!document.getElementById('ps-velo').classList.contains('si')")
    pg.nessun_errore()


# ── SEMPLICITÀ: ogni tasto visibile fa qualcosa ──

def _tasti_quadro(pg):
    return pg.js("""[].filter.call(document.querySelectorAll('#pr-barra button, #cl-scheda button'),function(b){return b.offsetParent&&!b.disabled})
        .map(function(b,i){b.setAttribute('data-prova',i);return i})""")


def _impronta(pg):
    return pg.js("""JSON.stringify([document.body.innerHTML.length, _clAperto, JSON.stringify(_pasApre||null), JSON.stringify(_clPtScelto||null),
        [].map.call(document.querySelectorAll('.off,.si,.aperto,.expanded,.open'),function(e){return e.id||e.className}).join('|')])""")


@pytest.mark.parametrize('cid', ('Laura Moretti', 'Ilaria Conte'))
def test_ogni_tasto_del_quadro_fa_qualcosa(sandbox, cid):
    """Un tasto che non fa niente è rumore: ogni tasto visibile e attivo del quadro e della barra, cliccato, cambia qualcosa e non dà errori."""
    pg = sandbox(1920)
    _demo(pg)
    _quadro(pg, cid)
    n = len(_tasti_quadro(pg))
    assert n >= 8
    morti = []
    for i in range(n):
        pg2 = sandbox(1920)
        pg2.p.on('dialog', lambda d: d.accept())
        _demo(pg2); _quadro(pg2, cid); _tasti_quadro(pg2)
        nome = pg2.js("(document.querySelector('[data-prova=\"%d\"]')||{}).textContent" % i)
        prima = _impronta(pg2)
        pg2.p.click('[data-prova="%d"]' % i, timeout=3000); pg2.aspetta(400)
        if _impronta(pg2) == prima: morti.append(nome)
        pg2.nessun_errore()
    assert morti == [], 'tasti che non fanno niente: %s' % morti


# ── SEMPLICITÀ: stessa forma con poca o tanta storia ──

def test_quadro_stessi_tasti_con_poca_o_tanta_storia(sandbox):
    """Il trainer trova i tasti sempre negli stessi posti: un cliente con 2 sedute e uno con 3 anni hanno gli stessi tasti nel quadro."""
    pg = sandbox(1920)
    _demo(pg)
    def tasti(cid):
        _quadro(pg, cid)
        return pg.js("[].filter.call(document.querySelectorAll('#cl-scheda .cl-piede button, #cl-scheda .cl-uscita button'),function(b){return b.offsetParent}).map(function(b){return b.className.split(' ')[0]+':'+(b.getAttribute('data-pt')?'pt':b.textContent.trim())})")
    assert tasti('Laura Moretti') == tasti('Pietro Rinaldi')
    pg.nessun_errore()
