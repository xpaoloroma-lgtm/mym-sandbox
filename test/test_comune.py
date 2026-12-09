"""Cose che valgono in tutta la Sandbox."""
import pytest
from conftest import LARGHEZZE


@pytest.mark.parametrize('file', ['self.html', 'load.html', 'move.html', 'esercizi.html'])
@pytest.mark.parametrize('larghezza', LARGHEZZE)
def test_la_pagina_si_apre_senza_errori(apri, file, larghezza):
    pg = apri(file, larghezza)
    pg.nessun_errore()
    assert pg.js("document.documentElement.scrollWidth <= innerWidth + 1"), 'la pagina esce di lato'


@pytest.mark.parametrize('larghezza', LARGHEZZE)
def test_la_sandbox_si_apre_senza_errori(sandbox, larghezza):
    pg = sandbox(larghezza)
    pg.nessun_errore()


@pytest.mark.parametrize('file', ['self.html', 'load.html', 'index.html'])
def test_ombra_del_testo_luce_unica(apri, file):
    """5/12: luce in alto a sinistra; il nome sta alto (6 px), il resto basso (2 px); 40% più leggera (0,39)."""
    pg = apri(file, sessione=(file == 'index.html'))
    assert pg.js("ombraFissa(4.6)") == '6px 6px 2px rgba(0,0,0,0.39)'
    for h in (6.1, 3, 2.3):
        assert pg.js("ombraFissa(%s)" % h) == '2px 2px 0.7px rgba(0,0,0,0.39)'


def test_grana_ridotta(apri):
    pg = apri('self.html')
    assert pg.js("getComputedStyle(document.documentElement).getPropertyValue('--grana').trim()") == '0.042'


# ── BARRA IN ALTO, ZONA DI DESTRA (6/12) ──
import json


def _vis(pg):
    return pg.js("""[].filter.call(document.querySelectorAll('header .header-right > *'),function(e){var r=e.getBoundingClientRect();return r.width>0&&r.height>0}).map(function(e){return e.id})""")


def _demo(pg):
    pg.js("window.MYM_DEMO=true; _csList=demoGenera(); ingressoClose(); csOpen()"); pg.aspetta(800)
    return pg.js("_csList.filter(function(c){return rfActiveFlagsForClient(c.id).length && c.state && csCurrentProto(c)==='open' && clSedute(c).length && !c.state.uscito})[0].id")


@pytest.mark.parametrize('larghezza', (1920, 960))
def test_barra_senza_cliente_solo_strumenti(sandbox, larghezza):
    """Senza un cliente in mano a destra ci sono solo Esercizi, Admin e l'etichetta demo: niente Red Flags fisso, niente + cliente."""
    pg = sandbox(larghezza)
    _demo(pg)
    assert _vis(pg) == ['nv-ese', 'nv-adm', 'demo-btn']
    for f in ("oreOpen()", "navVai('sandbox'); riuOpen()"):
        pg.js(f); pg.aspetta(900)
        assert _vis(pg) == ['nv-ese', 'nv-adm', 'demo-btn']
    assert pg.js("document.getElementById('demo-btn').textContent") == 'demo'
    pg.nessun_errore()


def test_barra_cliente_scelto_in_protocolli(sandbox):
    pg = sandbox(960)
    cid = _demo(pg)
    pg.js("_clAperto=%s; clDisegna()" % json.dumps(cid)); pg.aspetta(400)
    # 8/12: in Protocolli cliente e red flag li dice il quadro; la barra non li ripete
    assert pg.js("document.querySelectorAll('#nv-cli .nv-cli-b').length") == 0


@pytest.mark.parametrize('larghezza', (1920, 960))
def test_barra_dentro_open_cliente_con_red_flag(sandbox, larghezza):
    pg = sandbox(larghezza)
    cid = _demo(pg)
    nomi = pg.js("rfActiveFlagsForClient(%s).map(function(f){return f.name})" % json.dumps(cid))
    pg.js("_clAperto=%s; _clPtScelto={id:%s,pt:'PR'}; clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid))); pg.aspetta(3000)
    assert _vis(pg) == ['nv-cli', 'nv-ese', 'nv-adm', 'demo-btn']
    assert 'con PR' in pg.js("document.getElementById('nv-cli').textContent")
    b = pg.p.query_selector('.nv-cli-b'); assert 'rf' in b.get_attribute('class')
    assert all(n in b.get_attribute('title') for n in nomi)
    # tutto sta nella barra senza sovrapporsi
    sov = pg.js("""(function(){var a=document.getElementById('breadcrumb').getBoundingClientRect(), z=document.getElementById('nv-cli').getBoundingClientRect(); return a.right <= z.left + 1})()""")
    assert sov, 'il percorso finisce sotto la zona del cliente'
    pg.nessun_errore()


def test_dettagli_del_cliente_dalla_barra(sandbox):
    """8/12: i Dettagli si aprono dal nome del cliente nello storico del protocollo, sopra il protocollo; Esc richiude; da lì l'elenco delle red flag."""
    from test_storici import _storico
    pg = sandbox(960)
    cid = _demo(pg)
    pg.js("_clAperto=%s; _clPtScelto={id:%s,pt:'PR'}; clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid))); pg.aspetta(3000)
    fr, dove = _storico(pg, 'open'); fr.click(dove + ' .sto-cli'); pg.aspetta(600)
    assert pg.js("!document.getElementById('cd-screen').classList.contains('off')")
    assert pg.js("document.elementFromPoint(480,400).closest('#cd-screen')!==null"), 'i Dettagli devono stare sopra Open'
    assert pg.js("document.querySelector('#breadcrumb .bc-active').textContent") == 'Dettagli'
    pg.p.click('.cd-rf-elenco'); pg.aspetta(500)
    assert pg.js("document.elementFromPoint(480,400).closest('#rfp-screen')!==null"), 'l\'elenco delle red flag si apre sopra i Dettagli'
    pg.js("rfpClose()"); pg.aspetta(200)
    pg.p.keyboard.press('Escape'); pg.aspetta(400)
    assert pg.js("document.getElementById('cd-screen').classList.contains('off')")
    pg.nessun_errore()


@pytest.mark.parametrize('proto,quale', [('self', 'Self'), ('load', 'Load'), ('move', 'Move')])
def test_barra_dentro_self_load_move(sandbox, proto, quale):
    pg = sandbox(960)
    _demo(pg)
    cid = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)===%s&&clStato(c).k!=='uscito'})[0].id" % json.dumps(proto))
    pg.js("_clPtScelto={id:%s,pt:'PR'}; _clAperto=%s; clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid))); pg.aspetta(2500)
    from test_storici import _storico
    fr, dove = _storico(pg, proto); fr.click(dove + ' .sto-cli'); pg.aspetta(600)
    assert pg.js("document.elementFromPoint(480,400).closest('#cd-screen')!==null"), 'i Dettagli devono stare sopra ' + quale
    pg.nessun_errore()


def test_due_clienti_una_zona_per_cliente(sandbox):
    pg = sandbox(960)
    _demo(pg)
    cid = 'Laura Moretti'   # tutti e due con red flag: una zona ciascuno
    pg.js("_clAperto=%s; _clPtScelto={id:%s,pt:'PR'}; clEntra(%s)" % (json.dumps(cid), json.dumps(cid), json.dumps(cid))); pg.aspetta(3000)
    pg.js("duoScegli(-1)"); pg.aspetta(1200)
    pg.js("(()=>{var b=[].slice.call(document.querySelectorAll('#duo-velo button, #duo-velo [onclick]')).filter(e=>/Davide Orlandi/.test(e.textContent))[0]; if(b) b.click();})()")
    pg.aspetta(3000)
    assert pg.js("document.querySelectorAll('.nv-cli-b').length") == 2
    for f in [x for x in pg.p.frames if 'pannello=' in x.url]:
        assert f.evaluate("[].every.call(document.querySelectorAll('.pan-rf'),function(e){return getComputedStyle(e).display==='none'})"), 'le red flag stanno solo nella barra'
    pg.nessun_errore()


@pytest.mark.parametrize('larghezza', (1920, 1600, 960, 820))
def test_protocolli_quadro_prende_tutta_la_colonna(sandbox, larghezza):
    """7/12: a destra solo la barra e il quadro. Grafico e regole stanno in una finestra; la barra non va a capo."""
    pg = sandbox(larghezza)
    cid = _demo(pg)
    assert pg.js("document.getElementById('mappa').getBoundingClientRect().height") == 0, 'il grafico non sta nella pagina'
    assert pg.js("getComputedStyle(document.getElementById('cl-vuoto')).display") != 'none'
    pg.js("_clAperto=%s; clDisegna()" % json.dumps(cid)); pg.aspetta(800)
    assert pg.js("getComputedStyle(document.getElementById('cl-vuoto')).display") == 'none'
    b = pg.js("[].filter.call(document.querySelectorAll('#pr-barra > *'),function(e){return e.offsetHeight}).map(function(e){return Math.round(e.getBoundingClientRect().top)})")
    assert len(set(b)) == 1, ('barra su una riga', b)
    z = pg.js("(function(){var a=document.getElementById('pr-zona').getBoundingClientRect(),c=document.getElementById('cl-scheda').getBoundingClientRect(),r=document.getElementById('pr-barra').getBoundingClientRect();return [a.left,a.right,a.bottom,c.left,c.right,c.top,c.bottom,r.bottom]})()")
    assert abs(z[3] - z[0]) < 2 and abs(z[4] - z[1]) < 2, 'largo quanto la colonna'
    assert z[5] - z[7] < 20 and abs(z[6] - z[2]) < 2, 'dalla barra al fondo'
    p = pg.js("(function(){var c=document.getElementById('cl-scheda').getBoundingClientRect(),f=document.querySelector('#cl-scheda .cl-piede').getBoundingClientRect();return c.bottom-f.bottom})()")
    assert p < 40, 'i tasti stanno in fondo al quadro'
    pg.nessun_errore()


def test_protocolli_finestra_grafico_e_regole(sandbox):
    pg = sandbox(1920)
    _demo(pg)
    pg.js("_clAperto='Stefano Galli'; clDisegna()"); pg.aspetta(500)
    pg.js("document.getElementById('pg-apri').click()"); pg.aspetta(400)
    assert pg.js("document.getElementById('mappa').getBoundingClientRect().height") > 300
    assert pg.js("!!document.querySelector('#ps-mappa #mappa')")
    assert pg.js("document.querySelector('#ps-box .ps-tabs .on').getAttribute('data-ps-tab')") == 'grafico'
    # 8/12: nella finestra il grafico è pulito, niente acceso per il cliente aperto
    assert pg.js("!document.getElementById('mappa').classList.contains('foco') && !document.querySelector('#mappa .dentro')")
    g = pg.js("(function(){var r=document.getElementById('ps-box').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()")
    pg.js("document.querySelector('[data-ps-tab=regole]').click()"); pg.aspetta(300)
    r = pg.js("(function(){var r=document.getElementById('ps-box').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()")
    assert g == r, ('grafico e regole: la stessa finestra, la stessa grandezza', g, r)
    assert pg.js("document.querySelector('#ps-box .pas-schema').getBoundingClientRect().width") > r[0] * 0.9, 'la tabella riempie la finestra'
    assert pg.js("document.getElementById('mappa').getBoundingClientRect().height") == 0
    assert pg.js("document.querySelector('#ps-box .ps-r.on span').textContent") == 'Move'
    # le red flag del cliente cambiano la sua riga: si vede dove e perché
    assert pg.js("document.querySelectorAll('#ps-box .ps-r.on .ps-rf').length") >= 1
    assert pg.js("document.querySelector('#ps-box .ps-rfperche').textContent.length") > 10
    # Lift non c'è ancora: non è possibile per tutti, non è una red flag
    assert pg.js("[].every.call(document.querySelectorAll('#ps-box .ps-r[data-psk]'),function(r){var i=r.querySelectorAll('i')[3];return i.classList.contains('ps-X')||i.classList.contains('ps-v')})")
    assert 'Lift' not in pg.js("document.querySelector('#ps-box .ps-rfperche').textContent")
    pg.js("document.querySelector('#ps-box [data-ps-chiudi]').click()"); pg.aspetta(300)
    assert not pg.js("document.getElementById('ps-velo').classList.contains('si')")
    assert pg.js("_clAperto") == 'Stefano Galli', 'chiudere la finestra non chiude il quadro'
    pg.nessun_errore()


# ── STATO DEL CLIENTE IN PROTOCOLLI (7/12) ──
def _stati(pg):
    return pg.js("(function(){var o={};_csList.forEach(function(c){o[c.id]=clStato(c).k});return o})()")


def _righe(pg):
    return pg.js("[].map.call(document.querySelectorAll('#cl-lista .cl-r'),function(r){return r.getAttribute('data-cl-id')})")


def test_stati_e_ordine_dell_elenco(sandbox):
    pg = sandbox(960)
    _demo(pg)
    st = _stati(pg)
    assert st['Nadia Conti'] == 'nuovo'
    assert 'uscito' in st.values() and 'pronto' in st.values() and 'fermo' in st.values()
    r = _righe(pg)
    n = sum(1 for c in r if st[c] == 'nuovo')
    assert n >= 3 and all(st[c] == 'nuovo' for c in r[:n]), 'chi è da impostare sta in cima'
    pronti = [i for i, c in enumerate(r) if st[c] == 'pronto']
    assert pronti and max(pronti) < min(i for i, c in enumerate(r) if st[c] in ('attivo', 'fermo'))
    usc = [c for c, k in st.items() if k == 'uscito'][0]
    assert usc not in r, 'gli usciti non si vedono'
    assert 'da impostare' in pg.js("document.querySelector('.cl-r[data-cl-id=\"Nadia Conti\"] .cl-ultimo').textContent").lower()
    pg.nessun_errore()


def test_filtro_stato(sandbox):
    pg = sandbox(960)
    _demo(pg)
    st = _stati(pg)
    for v, atteso in (('st:uscito', 'uscito'), ('st:fermo', 'fermo'), ('st:nuovo', 'nuovo')):
        pg.p.select_option('#cl-f-rf', v); pg.aspetta(300)
        r = _righe(pg); assert r and all(st[c] == atteso for c in r)
    pg.p.select_option('#cl-f-rf', ''); pg.aspetta(300)
    assert not any(st[c] == 'uscito' for c in _righe(pg))


def test_cliente_nuovo_sceglie_il_protocollo_e_non_entra_in_open(sandbox):
    """7/12: il nuovo sceglie il protocollo nella sua scheda e usa un tasto solo: Entra (libero) o Chiedi (approvazione)."""
    pg = sandbox(960)
    _demo(pg)
    pg.js("_clAperto='Nadia Conti'; _clPtScelto={id:'Nadia Conti',pt:'PR'}; clDisegna()"); pg.aspetta(500)
    assert pg.js("!!document.querySelector('#cl-scheda .cl-tl')") is False, 'niente timeline vuota'
    assert pg.js("!!document.querySelector('#cl-scheda .pas-box')") is False, 'niente riquadro del cambio'
    assert pg.js("!!document.querySelector('#cl-scheda .cl-stato')") is False, 'nessuna riga doppia: lo dice già il titolo'
    assert pg.js("document.querySelector('#cl-scheda [data-entra]').disabled"), 'senza scelta non si entra'
    pg.js("clEntra('Nadia Conti')"); pg.aspetta(500)
    assert pg.js("document.getElementById('duo-screen').classList.contains('off') || getComputedStyle(document.getElementById('duo-screen')).display==='none'"), 'non entra in Open di nascosto'
    pg.p.click('#cl-scheda [data-primo="self"]'); pg.aspetta(300)
    assert pg.js("document.querySelector('#cl-scheda [data-entra]').textContent").strip() == 'Chiedi'
    pg.p.click('#cl-scheda [data-primo="open"]'); pg.aspetta(300)
    assert 'Entra' in pg.js("document.querySelector('#cl-scheda [data-entra]').textContent")
    pg.p.click('#cl-scheda [data-entra]'); pg.aspetta(1200)
    st = pg.js("(function(){var c=_csList.filter(function(c){return c.id==='Nadia Conti'})[0];return [csCurrentProto(c), c.state.passaggi.length]})()")
    assert st == ['open', 1], st
    pg.nessun_errore()


def test_cliente_nuovo_chiede_e_resta_in_attesa(sandbox):
    pg = sandbox(960)
    _demo(pg)
    pg.js("_clAperto='Nadia Conti'; _clPtScelto={id:'Nadia Conti',pt:'PR'}; clDisegna()"); pg.aspetta(400)
    pg.p.click('#cl-scheda [data-primo="grid"]'); pg.aspetta(300)
    pg.p.click('#cl-scheda [data-entra]'); pg.aspetta(500)
    assert _stati(pg)['Nadia Conti'] == 'attesa'
    assert pg.js("document.querySelector('#cl-scheda [data-entra]').disabled")
    pg.nessun_errore()


def test_non_viene_piu_e_rientra(sandbox):
    pg = sandbox(960)
    _demo(pg)
    pg.p.on('dialog', lambda d: d.accept())
    cid = pg.js("_csList.filter(function(c){return clStato(c).k==='attivo'})[0].id")
    pg.js("_clAperto=%s; clDisegna()" % json.dumps(cid)); pg.aspetta(400)
    pg.p.click('#cl-scheda [data-esce]'); pg.aspetta(400)
    assert _stati(pg)[cid] == 'uscito' and cid not in _righe(pg)
    pg.p.select_option('#cl-f-rf', 'st:uscito'); pg.aspetta(300)
    pg.js("_clAperto=%s; clDisegna()" % json.dumps(cid)); pg.aspetta(400)
    assert pg.js("document.querySelector('#cl-scheda [data-entra]').disabled")
    pg.p.click('#cl-scheda [data-rientra]'); pg.aspetta(400)
    assert _stati(pg)[cid] == 'attivo'
    pg.nessun_errore()


def test_cliente_nuovo_regole_e_dati_demo(sandbox):
    """7/12: il nuovo parte libero in Open, Move, Load; Self, Lift, Grid su richiesta. Demo: pochi fermi e usciti, più casi caldi."""
    pg = sandbox(960)
    _demo(pg)
    assert pg.js("JSON.stringify(PAS_REGOLE.nuovo)") == '{"open":"L","self":"R","load":"L","lift":"R","move":"L","grid":"R"}'
    pg.js("_clAperto='Nadia Conti'; clDisegna()"); pg.aspetta(400)
    for a, lib in (('open', True), ('move', True), ('load', True), ('self', False), ('grid', False)):
        t = pg.js("document.querySelector('#cl-scheda [data-primo=\"%s\"]').textContent.toLowerCase()" % a)
        assert ('libero' in t) == lib, (a, t)
    assert 'non è possibile' in pg.js("document.querySelector('#cl-scheda [data-primo=\"lift\"]') ? '' : [].filter.call(document.querySelectorAll('#cl-scheda .cl-primo .pas-c'),function(b){return b.textContent.indexOf('Lift')===0})[0].textContent.toLowerCase()"), 'Lift non ha una pagina: non si sceglie'
    st = _stati(pg)
    v = list(st.values())
    assert v.count('fermo') == 3 and v.count('uscito') == 2 and v.count('nuovo') >= 3 and v.count('pronto') >= 2
    assert any(st[c] == 'nuovo' and pg.js("rfActiveFlagsForClient(%s).length" % json.dumps(c)) for c in st), 'un nuovo con red flag'
    pg.nessun_errore()


# ── RED FLAG E PROTOCOLLI (7/12) ──
def test_ogni_protocollo_e_categorizzato_sulle_red_flag(sandbox):
    """Un protocollo senza la sua riga red flag non si può usare: qui si controlla che tutti ce l'abbiano."""
    pg = sandbox(960)
    assert pg.js("PAS_PROTO.filter(function(p){return !rfValutato(p)})") == []
    fuori = pg.js("(window.RF_DATA||[]).map(function(f){return f.id}).filter(function(id){return RF_VALUTATE.indexOf(id)<0})")
    assert fuori == ['post-malattia'], 'solo post-malattia resta fuori, per scelta'


def test_red_flag_stringono_i_passaggi(sandbox):
    pg = sandbox(960)
    _demo(pg)
    pg.js("var c=_csList.filter(function(c){return c.id==='Nadia Conti'})[0]; c.state.redFlags={flags:{ipertensione:{attivo:true,dal:Date.now()}}}")
    assert pg.js("pasRegola(_csList.filter(function(c){return c.id==='Nadia Conti'})[0],'nuovo','load')") == 'richiesta'
    assert pg.js("pasRegola(_csList.filter(function(c){return c.id==='Nadia Conti'})[0],'nuovo','open')") == 'libero'
    pg.js("_clAperto='Nadia Conti'; clDisegna()"); pg.aspetta(400)
    assert 'richiesta' in pg.js("document.querySelector('#cl-scheda [data-primo=\"load\"]').textContent.toLowerCase()")
    pg.p.click('#cl-scheda [data-primo="load"]'); pg.aspetta(300)
    assert 'approvato' in pg.js("document.querySelector('#cl-scheda .pas-rf').textContent")
    pg.p.click('#cl-scheda [data-primo="open"]'); pg.aspetta(300)
    assert not pg.js("document.querySelector('#cl-scheda .pas-rf')"), 'con regole: niente righe, le indicazioni stanno nella scheda della red flag'
    pg.nessun_errore()


def test_protocollo_senza_valutazione_non_e_possibile(sandbox):
    pg = sandbox(960)
    _demo(pg)
    pg.js("delete RF_PROTO.move")
    assert pg.js("pasRegola(_csList.filter(function(c){return c.id==='Nadia Conti'})[0],'nuovo','move')") == 'no'
    assert 'manca la valutazione' in pg.js("rfPerche({state:{}},'move')")


def test_pagina_red_flag_legge_la_tabella(sandbox):
    pg = sandbox(960)
    _demo(pg)
    pg.js("rfpOpen(); _rfpSel='ipertensione'; if(typeof rfpDisegna==='function') rfpDisegna()"); pg.aspetta(500)
    assert pg.js("RFP_MATCH['ipertensione']") == pg.js("['lift','load','self','open','move','grid'].map(function(p){return RF_PROTO[p].ipertensione}).join('')")
    assert pg.js("RFP_PROTO.length") == 6
    pg.nessun_errore()


def test_red_flag_si_sommano_e_grid_resta_aperta(sandbox):
    """2 red flag che pesano sullo stesso protocollo = approvazione, 3 = non è possibile. Grid non la chiude nessuna red flag."""
    pg = sandbox(960)
    f = "{state:{redFlags:{flags:{statine:{attivo:true},diabete:{attivo:true},ipertensione:{attivo:true}}}}}"
    assert pg.js("rfLivello(%s,'self').k" % f) == 'r'
    assert pg.js("rfLivello(%s,'open').k" % f) == 'r'
    assert pg.js("rfLivello(%s,'move').k" % f) == 'v'
    assert pg.js("rfLivello(%s,'grid').k" % f) == 'v'
    due = "{state:{redFlags:{flags:{osteoporosi:{attivo:true},asma:{attivo:true}}}}}"
    assert pg.js("rfLivello(%s,'open').k" % due) == 'a'
    assert pg.js("rfLivello(%s,'load').k" % due) == 'g', 'asma non pesa su Load: resta una sola'
    assert pg.js("pasRegola(%s,'open','grid')" % f) == 'richiesta', 'in Grid si entra sempre con la richiesta'


def test_clienti_finti_fattibili_con_le_red_flag(sandbox):
    pg = sandbox(960)
    _demo(pg)
    righe = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)}).map(function(c){var p=csCurrentProto(c);return [c.id,p,rfLivello(c,p).k]})")
    for nome, p, k in righe:
        if nome in ('Laura Moretti', 'Simone Arena'):
            continue   # casi da provare: red flag accesa dopo l'ingresso, il quadro lo segnala
        assert k != 'r', (nome, p)
        if p in ('self', 'load', 'lift'):
            assert k in ('v', 'g'), (nome, p, k)
    assert [r[1] for r in righe if r[0] == 'Stefano Galli'] == ['move']


def test_frasi_della_griglia(sandbox):
    """Le frasi dei paletti decise il 7/12."""
    pg = sandbox(960)
    t = pg.js("[].map.call(document.querySelectorAll('.mp-e'),function(e){return e.textContent.trim()})")
    for f in ('SRT', '2/week', '3/week', 'Riparte anche da affaticato', 'Ricorda da solo gli esercizi, nel dettaglio',
              'Con il trainer impara a dosarsi fino a fine ora', 'Prova, scopre, propone: il trainer assiste'):
        assert f in t, f


# ── TESTI (7/12): sistema per professionisti, niente ovvietà né frasi enfatiche ──
# Le frasi qui sotto sono già state bocciate da Paolo: non devono tornare. La lista si allunga a ogni bocciatura.
BOCCIATE = ['il rischio sta', 'si respira sempre', 'non lo fai allenare', 'veramente', 'attenzione:', 'quasi triplo',
            'certificato medico non filtra', 'perché ti riguarda', 'scegli da dove parte', 'lo assorbe al volo',
            'parla la lingua del trainer', 'non nello zaino', 'a portata di mano']


def test_testi_senza_frasi_bocciate(sandbox):
    pg = sandbox(960)
    _demo(pg)
    import os
    testi = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'rf-dati.js'), encoding='utf-8').read()
    testi += pg.js("JSON.stringify(window.RF_DATA)") + pg.js("document.body.innerText")
    pg.js("rfpOpen(); _rfpSel='ipertensione'; rfpDisegna()"); pg.aspetta(400)
    testi += pg.js("document.body.innerText")
    pg.js("rfpClose(); _clAperto='Nadia Conti'; clDisegna()"); pg.aspetta(400)
    testi += pg.js("document.body.innerText")
    basso = testi.lower()
    trovate = [f for f in BOCCIATE if f in basso]
    assert not trovate, trovate


def test_nuovo_cliente_dalla_finestra_sceglie_il_protocollo_nella_scheda(sandbox):
    """7/12: la finestra "+ nuovo" fa solo l'anagrafica; il primo protocollo si sceglie nella scheda, come ogni decisione sul percorso."""
    pg = sandbox(960)
    _demo(pg)
    pg.js("ncApri()"); pg.aspetta(300)
    assert pg.js("!!document.getElementById('nc-proto')") is False
    pg.p.fill('#nc-nome', 'Prova Nuovo'); pg.aspetta(200)
    pg.p.click('#nc-ok'); pg.aspetta(600)
    assert pg.js("_clAperto") == 'Prova Nuovo'
    assert pg.js("clStato(_csList.filter(function(c){return c.id==='Prova Nuovo'})[0]).k") == 'nuovo'
    assert pg.js("document.querySelectorAll('#cl-scheda .cl-primo .pas-c').length") == 6   # Lift c'è ma spento finché non ha una pagina
    pg.nessun_errore()
