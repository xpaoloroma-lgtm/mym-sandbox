"""FUORI REGOLA (8/12/2026): un cliente in un protocollo che con le sue red flag va approvato o non è possibile.
Si vede in elenco, quadro, timeline, Admin e quando si accende la red flag. Si entra lo stesso: il segno resta finché il trainer non cambia."""
import json
from test_percorsi import _demo, _cli


def test_demo_fuori_regola_solo_per_red_flag_accese_dopo(sandbox):
    """Nei clienti finti l'unico motivo per stare fuori regola è una red flag accesa dopo l'ingresso."""
    pg = sandbox(960)
    _demo(pg)
    fuori = pg.js("_csList.filter(function(c){return fuoriRegola(c)}).map(function(c){var f=fuoriRegola(c);return [c.id,f.k,f.causa]})")
    # 12/12: quali altri clienti risultano fuori regola dipende dal giorno (i dati finti contano da oggi): fissi solo i due casi costruiti apposta
    nomi = [x[0] for x in fuori]
    assert 'Laura Moretti' in nomi and 'Simone Arena' in nomi, fuori
    assert all(x[2] == 'rf' for x in fuori), fuori
    # nessun passaggio libero verso un protocollo che, con le red flag di quel giorno, andava approvato
    sbagliati = pg.js("""(function(){var o=[];_csList.forEach(function(c){var fl=(c.state&&c.state.redFlags&&c.state.redFlags.flags)||{};
      pasLista(c).forEach(function(p){ if(p.stato!=='libero'||!p.fatto||!rfValutato(p.a)) return; var ff={};
        Object.keys(fl).forEach(function(k){ if(fl[k].attivo&&(+fl[k].dal||0)<=p.fatto) ff[k]=fl[k]; });
        var lv=rfLivello({id:c.id,state:{redFlags:{flags:ff}}},p.a).k; if(lv==='a'||lv==='r') o.push(c.id); }); }); return o})()""")
    assert sbagliati == []
    pg.nessun_errore()


def test_laura_si_vede_dappertutto(sandbox):
    pg = sandbox(1920)
    _demo(pg)
    f = pg.js("fuoriRegola(%s)" % _cli(pg, 'Laura Moretti'))
    assert f['k'] == 'r' and f['causa'] == 'rf' and f['dopo'] == ['ipertensione']
    assert pg.js("!!document.querySelector('.cl-r[data-cl-id=\"Laura Moretti\"] .cl-proto.fuori')"), 'elenco'
    assert not pg.js("!!document.querySelector('.cl-r[data-cl-id=\"Ivo Mancini\"] .cl-proto.fuori')")
    pg.js("_clAperto='Laura Moretti';_clPtScelto={id:'Laura Moretti',pt:'PR'};clDisegna()"); pg.aspetta(400)
    assert 'Open non è possibile' in pg.js("document.querySelector('#cl-scheda .st-rf').textContent")
    assert pg.js("!!document.querySelector('#cl-scheda .cl-tl-fuori.r')"), 'timeline'
    assert pg.js("document.querySelector('#cl-scheda .cl-cambia').classList.contains('urgente')")
    assert pg.js("!document.querySelector('#cl-scheda [data-entra]').disabled"), 'si entra lo stesso'
    pg.nessun_errore()


def test_admin_resta_e_va_cambiato(sandbox):
    pg = sandbox(1920)
    _demo(pg)
    # 12/12: il secondo cliente "da approvare" dipende dal giorno: si prende quello che c'è (se non c'è, se ne crea uno con una red flag nuova)
    altro = pg.js("(_csList.filter(function(c){var f=fuoriRegola(c);return f&&f.k==='a'&&c.id!=='Simone Arena'})[0]||{}).id")
    if not altro:
        altro = pg.js("""(function(){var c=_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)==='open'&&clStato(c).k==='attivo'&&!rfAccese(c).length&&!c.state.demoPercorso})[0];
          c.state.redFlags={flags:{osteoporosi:{attivo:true,note:'',dal:Date.now()-86400000},asma:{attivo:true,note:'',dal:Date.now()-86400000}},custom:null}; return fuoriRegola(c)&&fuoriRegola(c).k==='a'?c.id:null})()""")
    assert altro
    na = pg.js("_csList.filter(function(c){var f=fuoriRegola(c);return f&&f.k==='a'}).length")
    pg.js("adminOpen()"); pg.aspetta(500)
    assert ('Fuori regola · %d' % pg.js("_csList.filter(function(c){return fuoriRegola(c)}).length")) in pg.js("document.querySelector('#pas-admin h4.fr-tit').textContent")
    assert pg.js("document.querySelectorAll('#pas-admin [data-fr-resta]').length") == na, 'Laura (non è possibile) non ha tasti'
    pg.js("document.querySelector('#pas-admin [data-fr-resta=\"Simone Arena\"]').click()"); pg.aspetta(300)
    assert pg.js("fuoriRegola(%s)" % _cli(pg, 'Simone Arena')) is None
    assert pg.js("Storico.voci(%s).some(function(v){return v.titolo==='Resta in Load'})" % _cli(pg, 'Simone Arena'))
    pg.js("document.querySelector('#pas-admin [data-fr-cambia=\"%s\"]').click()" % altro); pg.aspetta(300)
    f = pg.js("fuoriRegola(%s)" % _cli(pg, altro))
    assert f and f['vaCambiato']
    assert pg.js("fuoriDaDecidere(%s)" % _cli(pg, altro)) is False
    pg.js("adminClose&&adminClose(); _clAperto='%s';_clPtScelto={id:'%s',pt:'PR'};clDisegna()" % (altro, altro)); pg.aspetta(300)
    assert 'va cambiato protocollo' in pg.js("document.querySelector('#cl-scheda .st-rf').textContent")
    assert pg.js("document.querySelector('#cl-scheda .cl-cambia').classList.contains('urgente')")
    pg.nessun_errore()


def test_admin_non_approva_un_passaggio_diventato_impossibile(sandbox):
    pg = sandbox(1920)
    _demo(pg)
    c = _cli(pg, 'Ilaria Conte')
    pg.js("(function(){var c=%s;c.state.redFlags={flags:{statine:{attivo:true,dal:Date.now()},diabete:{attivo:true,dal:Date.now()},ipertensione:{attivo:true,dal:Date.now()}}};})()" % c)
    assert pg.js("pasRegola(%s,'open','load')" % c) == 'no'
    pg.js("adminOpen()"); pg.aspetta(500)
    pid = pg.js("pasInAttesa(%s).id" % c)
    assert not pg.js("!!document.querySelector('#pas-admin [data-pas-si=\"%s\"]')" % pid)
    pg.js("pasDecidi('Ilaria Conte', %s, 'si')" % json.dumps(pid)); pg.aspetta(200)
    assert pg.js("pasInAttesa(%s).stato" % c) == 'attesa'
    pg.nessun_errore()


def test_accendere_una_red_flag_dice_cosa_succede(sandbox):
    pg = sandbox(960)
    _demo(pg)
    pg.js("rfChiedi(true,function(){},'Diabete \\u00b7 Davide Orlandi')"); pg.aspetta(300)
    assert 'Open non è possibile per Davide Orlandi' in pg.js("document.getElementById('admin-pw-fuori').textContent")
    pg.js("adminPwClose()")
    pg.js("rfChiedi(true,function(){},'Asma da sforzo \\u00b7 Laura Moretti')"); pg.aspetta(300)
    assert pg.js("document.getElementById('admin-pw-fuori').textContent") == '', 'era già non possibile: niente da dire'
    pg.nessun_errore()


def test_rientra_ricontrolla(sandbox):
    pg = sandbox(960)
    _demo(pg)
    pg.js("(function(){var c=%s;c.state.uscito=new Date().toISOString();_clAperto=null;clDisegna();var b=document.createElement('button');b.setAttribute('data-rientra','Laura Moretti');b.id='prova-rientra';document.getElementById('cl-scheda').appendChild(b);b.click()})()" % _cli(pg, 'Laura Moretti'))
    pg.aspetta(300)
    assert pg.js("_clAperto") == 'Laura Moretti'
    assert pg.js("_pasApre && _pasApre.motivo") == 'redflag'
    pg.nessun_errore()
