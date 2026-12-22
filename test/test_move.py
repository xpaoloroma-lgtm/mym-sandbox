"""MOVE, la seduta (21/12/2026). In alto lo stato del cliente (livello, calibrazione, SRT); la seduta ha almeno 3 blocchi normali
e poi i complementari; ogni blocco ha una famiglia sola; con una calibrazione serve almeno un blocco normale di ogni famiglia calibrata;
i complementari vengono dopo i 3 normali e non ripetono esercizi dei normali. A destra l'ultimo mese per famiglia e i blocchi.
Le note di ogni esercizio e le note del cliente si salvano. Fatta per mezzo monitor."""
import json, pytest
from test_percorsi import _demo, _cli, _entra, _cornice, _oggi


def _move(pg, liv=None):
    _demo(pg)
    ids = pg.js("_csList.filter(function(c){return c.state&&csCurrentProto(c)==='move'&&clStato(c).k!=='uscito'}).map(function(c){return c.id})")
    for cid in ids:
        _entra(pg, cid); pg.aspetta(2500)
        fr = _cornice(pg, 'move-seduta')
        assert fr
        if liv is None or fr.evaluate("STATO.liv") == liv:
            return cid, fr
    pytest.skip('nessun cliente di esempio al livello %s' % liv)


def _metti(fr, id, zona, i):
    """come il trascinamento: la stessa mossa, senza mouse"""
    return fr.evaluate("""(function(){var r=mossa({da:'lib',id:%s},{dove:'sed',z:%s,i:%d}); if(!r||r.no) return r?r.no:'nulla';
      NORM=r.norm; COMP=r.comp; disegna(); cambiato(); return ''})()""" % (json.dumps(id), json.dumps(zona), i))


def test_esempi_una_famiglia_per_blocco():
    import subprocess, os
    js = os.path.join(os.path.dirname(__file__), '..', 'move-esempi.js')
    out = subprocess.run(['node', '-e', "var location={search:'?demo=1'},window={}; eval(require('fs').readFileSync(%s,'utf8')); var b=MOVE_ESEMPI.filter(function(b){return moveFamiglie(b,null).length!==1}); console.log(JSON.stringify([b.length, MOVE_ESEMPI.filter(function(b){return moveTipo(b)==='comp'}).every(function(b){return b.e.length===3&&!b.cardio})]))" % json.dumps(js)], capture_output=True, text=True)
    assert json.loads(out.stdout) == [0, True], out.stderr


def test_stato_in_alto(sandbox):
    pg = sandbox(960, altezza=900)
    cid, fr = _move(pg, 3)
    t = fr.evaluate("document.getElementById('stato').innerText")
    assert 'LIVELLO' in t.upper() and 'CALIBRAZIONE' in t.upper() and 'SRT' in t.upper()
    for k in fr.evaluate("STATO.cal.map(function(k){return k.fam})"):
        assert k in t
    assert fr.evaluate("getComputedStyle(document.getElementById('testa')).display") == 'none', 'dentro la Sandbox la barra è quella della Sandbox'
    assert fr.evaluate("document.querySelectorAll('#rf-box, .rf-box').length") == 0, 'le red flag stanno nella barra della Sandbox'
    pg.nessun_errore()


def test_regole_della_seduta(sandbox):
    pg = sandbox(1920)
    cid, fr = _move(pg, 3)
    fr.evaluate("NORM=[];COMP=[];disegna()")
    cal = fr.evaluate("calOggi()")
    altra = fr.evaluate("LIB.filter(function(b){return moveTipo(b)==='norm'&&calOggi().indexOf(famiglia(b))===-1}).map(function(b){return b.id})")
    comp = fr.evaluate("LIB.filter(function(b){return moveTipo(b)==='comp'})[0].id")
    # i complementari aspettano i 3 normali
    assert _metti(fr, comp, 'comp', 0) == 'prima i 3 normali'
    # un normale non va tra i complementari
    assert _metti(fr, altra[0], 'comp', 0) == 'è un blocco normale'
    # i posti liberi sono per le famiglie calibrate che mancano
    for i in range(3 - len(cal)):
        assert _metti(fr, altra[i], 'norm', i) == ''
    no = _metti(fr, altra[3], 'norm', 3 - len(cal))
    assert no.startswith('serve un blocco di'), no
    assert 'manca un blocco di' in fr.evaluate("document.getElementById('manca').textContent")
    for k, f in enumerate(cal):
        b = fr.evaluate("LIB.filter(function(b){return moveTipo(b)==='norm'&&famiglia(b)===%s})[0].id" % json.dumps(f))
        assert _metti(fr, b, 'norm', 3 - len(cal) + k) == ''
    assert fr.evaluate("document.getElementById('manca').textContent") == ''
    # ora i complementari; non ripetono esercizi dei normali
    dup = fr.evaluate("(function(){var s=eserciziNorm(NORM);return (LIB.filter(function(b){return moveTipo(b)==='comp'&&b.e.some(function(e){return s[e]})})[0]||{}).id||''})()")
    if dup:
        assert 'già nei normali' in _metti(fr, dup, 'comp', 0)
    ok = fr.evaluate("(function(){var s=eserciziNorm(NORM);return LIB.filter(function(b){return moveTipo(b)==='comp'&&!b.e.some(function(e){return s[e]})})[0].id})()")
    assert _metti(fr, ok, 'comp', 0) == ''
    # oltre i 3 normali si può mettere un quarto normale di qualsiasi famiglia
    assert _metti(fr, altra[5], 'norm', 3) == ''
    pg.nessun_errore()


def test_la_seduta_salva_blocchi_e_note(sandbox):
    pg = sandbox(1920)
    cid, fr = _move(pg)
    fr.evaluate("NORM=[];COMP=[];disegna()")
    ids = fr.evaluate("LIB.filter(function(b){return moveTipo(b)==='norm'&&calOggi().indexOf(famiglia(b))!==-1}).map(function(b){return b.id}).concat(LIB.filter(function(b){return moveTipo(b)==='norm'&&calOggi().indexOf(famiglia(b))===-1}).map(function(b){return b.id}))")
    for i in range(3):
        assert _metti(fr, ids[i], 'norm', i) == ''
    oggi = _oggi(pg)
    s = pg.js("(%s.state.moveSedute||[]).filter(function(s){return s.data===%s})[0]" % (_cli(pg, cid), json.dumps(oggi)))
    assert s and len(s['blocchi']) == 3
    # la nota accanto a un esercizio
    fr.evaluate("var i=document.querySelector('#seduta input[data-nota]'); i.value='più lento'; i.dispatchEvent(new Event('input',{bubbles:true}))"); pg.aspetta(900)
    s = pg.js("(%s.state.moveSedute||[]).filter(function(s){return s.data===%s})[0]" % (_cli(pg, cid), json.dumps(oggi)))
    assert s['blocchi'][0]['note'][0] == 'più lento'
    # le note del cliente
    fr.evaluate("var c=document.getElementById('carta'); c.innerHTML='<div>spalla meglio</div>'; c.dispatchEvent(new Event('input'))"); pg.aspetta(900)
    assert 'spalla meglio' in pg.js("%s.state.moveNote" % _cli(pg, cid))
    # si ricarica: tutto riparte da lì
    fr.evaluate("location.reload()"); pg.aspetta(3000)
    fr = _cornice(pg, 'move-seduta')
    assert fr.evaluate("pieni(NORM).length") == 3
    assert fr.evaluate("document.querySelector('#seduta input[data-nota]').value") == 'più lento'
    assert 'spalla meglio' in fr.evaluate("document.getElementById('carta').innerHTML")
    # togliere un blocco: si salva
    fr.evaluate("document.querySelector('#seduta [data-via]').click()"); pg.aspetta(600)
    s = pg.js("(%s.state.moveSedute||[]).filter(function(s){return s.data===%s})[0]" % (_cli(pg, cid), json.dumps(oggi)))
    assert len(s['blocchi']) == 2
    pg.nessun_errore()


def test_trascinare_dalla_colonna_dei_blocchi(sandbox):
    pg = sandbox(960, altezza=900)
    cid, fr = _move(pg)
    fr.evaluate("NORM=[];COMP=[];disegna();blElenco()")
    fx = pg.js("(function(){var f=document.getElementById('load-frame').getBoundingClientRect();return [f.left,f.top]})()")
    a = fr.locator('#bl .li:not(.gia)').first.bounding_box()
    b = fr.locator('#z-norm .posto').first.bounding_box()
    x0, y0, x1, y1 = fx[0] + a['x'] + 40, fx[1] + a['y'] + 12, fx[0] + b['x'] + 80, fx[1] + b['y'] + 20
    pg.p.mouse.move(x0, y0); pg.p.mouse.down()
    for k in range(1, 13):
        pg.p.mouse.move(x0 + (x1 - x0) * k / 12, y0 + (y1 - y0) * k / 12)
    pg.p.mouse.up(); pg.aspetta(700)
    assert fr.evaluate("pieni(NORM).length") == 1
    pg.nessun_errore()


def test_ultimo_mese_e_ingrandito(sandbox):
    pg = sandbox(960, altezza=900)
    cid, fr = _move(pg, 3)
    cal = fr.evaluate("calOggi()")
    nomi = fr.evaluate("[].map.call(document.querySelectorAll('#hm .n'),function(e){return e.title})")
    assert nomi[:len(cal)] == cal, 'le famiglie calibrate in cima'
    assert fr.evaluate("document.querySelectorAll('#hm .c.on').length") > 0
    fr.evaluate("document.getElementById('zapri').click()")
    assert fr.evaluate("document.getElementById('mod').classList.contains('on')")
    assert fr.evaluate("ZMODO") == 'sedute', 'di base per seduta'
    r = fr.evaluate("(function(){var m=document.querySelector('.mw').getBoundingClientRect();return [m.left,m.right,innerWidth]})()")
    assert r[0] >= 0 and r[1] <= r[2]
    fr.evaluate("document.querySelector('#zmodo [data-m=settimane]').click()")
    assert fr.evaluate("ZMODO") == 'settimane'
    pg.nessun_errore()


def test_ricerca_e_filtri(sandbox):
    pg = sandbox(960, altezza=900)
    cid, fr = _move(pg, 3)
    assert fr.evaluate("document.querySelector('#bl .grp').textContent") == 'Calibrazione'
    fr.evaluate("document.querySelector('#tipo [data-t=comp]').click()")
    assert fr.evaluate("[].every.call(document.querySelectorAll('#bl .li'),function(e){return moveTipo(LIB.filter(function(b){return b.id===e.dataset.b})[0])==='comp'})")
    fr.evaluate("var s=document.getElementById('ffam'); s.value=MOVE_FAM[0]; s.dispatchEvent(new Event('change'))")
    assert fr.evaluate("[].every.call(document.querySelectorAll('#bl .li'),function(e){return famiglia(LIB.filter(function(b){return b.id===e.dataset.b})[0])===MOVE_FAM[0]})")
    assert fr.evaluate("document.getElementById('ffam').multiple") is False
    pg.nessun_errore()


@pytest.mark.parametrize('w,h', [(960, 900), (940, 860), (960, 700), (1920, 1000)])
def test_mezzo_monitor(sandbox, w, h):
    pg = sandbox(w, altezza=h)
    cid, fr = _move(pg, 3)
    m = fr.evaluate("""(function(){var d=document.documentElement, f=[].slice.call(document.querySelectorAll('.box')).map(function(b){var r=b.getBoundingClientRect();return [r.left,r.right,r.bottom]});
      return {sw:d.scrollWidth,iw:innerWidth,ih:innerHeight,f:f,note:document.getElementById('carta').getBoundingClientRect().height}})()""")
    assert m['sw'] <= m['iw']
    for l, r, b in m['f']:
        assert l >= 0 and r <= m['iw'] + 1 and b <= m['ih'] + 1
    assert m['note'] >= 60
    pg.nessun_errore()


def test_editor_normale_e_complementare(apri):
    """Editor dei blocchi: complementare = 3 esercizi senza cardio; famiglie diverse nello stesso blocco: non si salva."""
    pg = apri('move.html?demo=1', 960, 900, attesa=3000)
    pg.js("document.querySelector('#b-tipo [data-t=comp]').click()")
    assert pg.js("document.querySelectorAll('#b-posti .posto').length") == 3
    assert 'Cardio' not in pg.js("document.getElementById('b-posti').innerText")
    pg.js("document.querySelector('#b-tipo [data-t=norm]').click()")
    assert 'CARDIO' in pg.js("document.getElementById('b-posti').innerText").upper()
    # due esercizi di famiglie diverse (famiglie di esempio)
    a, b = pg.js("(function(){var f={};Object.keys(MOVE_FAM_DEMO).forEach(function(n){f[MOVE_FAM_DEMO[n]]=f[MOVE_FAM_DEMO[n]]||n});var k=Object.keys(f);return [f[k[0]],f[k[1]]]})()")
    pg.js("var i=document.getElementById('b-nome'); i.value='Prova'; i.dispatchEvent(new Event('input'))")
    for n in (a, b):
        r = pg.js("(function(){var r=[].filter.call(document.querySelectorAll('#e-lista .e-r'),function(x){return x.dataset.e===%s})[0]; if(r){r.click();return true} return false})()" % json.dumps(n))
        if not r:
            pytest.skip('esercizio di esempio non nel foglio: ' + n)
    assert pg.js("document.getElementById('b-salva').disabled") is True
    assert 'Famiglie diverse' in pg.js("document.getElementById('b-msg').textContent")
    pg.nessun_errore()


def test_seduta_di_ieri_incompleta(sandbox):
    """22/12/2026: la seduta si chiude da sola a mezzanotte; si chiede solo se l'ultima era incompleta: tienila così o toglila."""
    pg = sandbox(960, altezza=900)
    cid, fr = _move(pg)
    ieri = fr.evaluate("moveGiorni(OGGI,-1)")
    b = fr.evaluate("JSON.stringify(LIB.filter(function(b){return moveTipo(b)==='norm'})[0])")
    C = _cli(pg, cid)
    def prepara():
        pg.js("(function(){var c=%s; c.state.moveSedute=(c.state.moveSedute||[]).filter(function(s){return s.data!==%s}); c.state.moveSedute.push({data:%s,blocchi:[%s]}); pasSalva(c)})()" % (C, json.dumps(ieri), json.dumps(ieri), b))
        fr.evaluate("location.reload()"); pg.aspetta(2500)
        return _cornice(pg, 'move-seduta')
    fr = prepara()
    assert fr.evaluate("document.getElementById('chiudi-ieri').classList.contains('on')")
    assert '1 blocco normale su 3' in fr.evaluate("document.getElementById('ci-testo').textContent")
    fr.evaluate("document.getElementById('ci-tieni').click()")
    assert pg.js("%s.state.moveSedute.filter(function(s){return s.data===%s})[0].tenuta" % (C, json.dumps(ieri))) is True
    fr.evaluate("location.reload()"); pg.aspetta(2500); fr = _cornice(pg, 'move-seduta')
    assert not fr.evaluate("document.getElementById('chiudi-ieri').classList.contains('on')"), 'già deciso: non si chiede più'
    fr = prepara()
    fr.evaluate("document.getElementById('ci-togli').click()"); pg.aspetta(2500)
    assert pg.js("%s.state.moveSedute.filter(function(s){return s.data===%s}).length" % (C, json.dumps(ieri))) == 0
    pg.nessun_errore()


def test_seduta_completa_non_chiede_niente(sandbox):
    pg = sandbox(960, altezza=900)
    cid, fr = _move(pg)
    ieri = fr.evaluate("moveGiorni(OGGI,-1)")
    bl = fr.evaluate("""JSON.stringify((function(){var cf=moveCalAttive(STATO,moveGiorni(OGGI,-1)).map(function(k){return k.fam}), n=LIB.filter(function(b){return moveTipo(b)==='norm'}), r=[];
      cf.forEach(function(f){var x=n.filter(function(b){return famiglia(b)===f})[0]; if(x) r.push(x)});
      n.forEach(function(b){ if(r.length<3&&r.indexOf(b)===-1) r.push(b)}); return r})())""")
    C = _cli(pg, cid)
    pg.js("(function(){var c=%s; c.state.moveSedute=(c.state.moveSedute||[]).filter(function(s){return s.data!==%s}); c.state.moveSedute.push({data:%s,blocchi:%s}); pasSalva(c)})()" % (C, json.dumps(ieri), json.dumps(ieri), bl))
    fr.evaluate("location.reload()"); pg.aspetta(2500); fr = _cornice(pg, 'move-seduta')
    assert not fr.evaluate("document.getElementById('chiudi-ieri').classList.contains('on')")
    pg.nessun_errore()



def test_clic_sul_blocchetto(sandbox):
    """22/12/2026: clic su un blocchetto dell'ultimo mese: il blocco di quella seduta entra con un clic, o un altro della stessa famiglia."""
    pg = sandbox(960, altezza=900)
    cid, fr = _move(pg)
    fr.evaluate("NORM=[];COMP=[];disegna();mese()")
    c = fr.evaluate("""(function(){var T=tutteSedute(); var c=[].slice.call(document.querySelectorAll('#hm .c[data-d]')).filter(function(e){
      var s=T.filter(function(x){return x.data===e.dataset.d})[0]; return e.dataset.d!==OGGI&&s.blocchi.some(function(b){return famiglia(b)===e.dataset.f&&moveTipo(b)==='norm'})}).pop(); return c?[c.dataset.f,c.dataset.d]:null})()""")
    assert c, "ci sono sedute nell'ultimo mese"
    fr.evaluate("[].slice.call(document.querySelectorAll('#hm .c[data-d]')).filter(function(e){return e.dataset.d===%s&&e.dataset.f===%s})[0].click()" % (json.dumps(c[1]), json.dumps(c[0])))
    assert fr.evaluate("document.getElementById('scelta').classList.contains('on')")
    assert c[0] in fr.evaluate("document.getElementById('sc-t').textContent")
    fams = fr.evaluate("[].map.call(document.querySelectorAll('#sc-corpo .sc-b'),function(b){return famiglia(LIB.filter(function(x){return x.id===b.dataset.sc})[0])})")
    assert set(fams) == {c[0]}, 'solo blocchi di quella famiglia'
    # un complementare prima dei 3 normali non entra: lo dice e la finestra resta aperta
    comp = fr.evaluate("(function(){var b=[].filter.call(document.querySelectorAll('#sc-corpo .sc-b'),function(b){return moveTipo(LIB.filter(function(x){return x.id===b.dataset.sc})[0])==='comp'})[0]; if(b){b.click();return true} return false})()")
    if comp:
        assert 'prima i 3 normali' in fr.evaluate("document.getElementById('sc-no').textContent")
    ult = fr.evaluate("[].filter.call(document.querySelectorAll('#sc-corpo .sc-b.ult'),function(b){return moveTipo(LIB.filter(function(x){return x.id===b.dataset.sc})[0])==='norm'})[0].dataset.sc")
    fr.evaluate("(function(id){[].filter.call(document.querySelectorAll('#sc-corpo .sc-b'),function(b){return b.dataset.sc===id})[0].click()})(%s)" % json.dumps(ult)); pg.aspetta(600)
    assert fr.evaluate("inSeduta(%s)" % json.dumps(ult))
    assert not fr.evaluate("document.getElementById('scelta').classList.contains('on')")
    # dal nome della famiglia: tutti i blocchi della famiglia
    fr.evaluate("document.querySelector('#hm .n[data-fam]').click()")
    assert fr.evaluate("document.querySelectorAll('#sc-corpo .sc-b').length") == fr.evaluate("LIB.filter(function(b){return famiglia(b)===document.querySelector('#hm .n[data-fam]').dataset.fam}).length")
    assert fr.evaluate("document.querySelectorAll('#sc-corpo .sc-b.gia').length") >= 0
    pg.nessun_errore()


def test_scelta_accanto_al_mouse(sandbox):
    """22/12/2026: la finestra della scelta si apre accanto al punto cliccato, dentro lo schermo."""
    pg = sandbox(960, altezza=900)
    cid, fr = _move(pg)
    n = fr.locator('#hm .n[data-fam]').nth(3)
    n.click()
    box = fr.evaluate("(function(){var r=document.querySelectorAll('#hm .n[data-fam]')[3].getBoundingClientRect();return {x:r.left,y:r.top,width:r.width,height:r.height}})()")
    r = fr.evaluate("(function(){var r=document.getElementById('sc-mw').getBoundingClientRect();return [r.left,r.top,r.right,r.bottom,innerWidth,innerHeight]})()")
    cx, cy = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
    assert r[0] >= 0 and r[1] >= 0 and r[2] <= r[4] and r[3] <= r[5]
    assert r[2] <= cx and abs(r[1] - cy) < 60 or r[3] - r[1] > r[5] - 100, r
    pg.nessun_errore()
