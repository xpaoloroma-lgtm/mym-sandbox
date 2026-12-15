"""
FREQUENZA, DATE E CLIENTI FINTI (12/12/2026).
- Nell'elenco dei Protocolli la colonna "ultimo" (giorni dall'ultima seduta) è diventata la frequenza media a settimana su tutta la
  storia: sedute (un giorno conta una volta) diviso le settimane dalla prima seduta a oggi o all'uscita, minimo una settimana.
  Un decimale con la virgola, senza freccine.
- Le date a schermo sono sempre giorno, mese, anno (formato europeo): mai 2026-12-12 né "dic 12".
- I clienti finti sono tanti e distribuiti: ogni protocollo ha più clienti, c'è chi sta sempre nello stesso protocollo, chi gira
  su molti protocolli e chi ha una frequenza che cambia molto da un periodo all'altro.
"""
import json
import re
from test_modello import DEMO


def _demo(sandbox, larghezza=1920):
    pg = sandbox(larghezza)
    pg.js(DEMO); pg.aspetta(600)
    return pg


# ── frequenza ─────────────────────────────────────────────────────────

def test_frequenza_conto(sandbox):
    pg = _demo(sandbox)
    r = pg.js("""(function(){ function g(fa){ var d=new Date(); d.setHours(12,0,0,0); d.setDate(d.getDate()-fa); return d.toISOString(); }
      function cl(giorni, uscito){ return {id:'X', state:{journal:giorni.map(function(fa){return {ts:g(fa),kind:'session',proto:'open'}}), uscito:uscito||null}}; }
      var setti = []; for(var i=0;i<70;i+=7){ setti.push(70-i); setti.push(68-i); }      /* 2 a settimana per 10 settimane, la prima 70 giorni fa */
      return { due: clFrequenza(cl(setti)), nuovo: clFrequenza(cl([2])), vuoto: clFrequenza(cl([])),
               doppio: clFrequenza({id:'Y', state:{journal:[{ts:g(3),kind:'session',proto:'open'},{ts:g(3),kind:'session',proto:'move'}]}}),
               uscito: clFrequenza(cl([71, 64], g(57))), testo: clFrequenzaTesto(cl(setti)) }; })()""")
    assert abs(r['due'] - 2) < 0.1, r          # due a settimana
    assert r['nuovo'] == 1                     # appena cominciato: minimo una settimana, non 7
    assert r['vuoto'] is None
    assert r['doppio'] == 1                    # due protocolli lo stesso giorno = un giorno
    assert abs(r['uscito'] - 1) < 0.01, r      # si conta fino all'uscita, non fino a oggi
    assert re.fullmatch(r'\d+,\d', r['testo']), r['testo']


def test_colonna_al_posto_di_ultimo(sandbox):
    pg = _demo(sandbox)
    pg.js("csOpen()"); pg.aspetta(400)
    testa = pg.js("document.querySelector('#cl-testa').innerText")
    assert 'a settimana' in testa.lower() and 'ultimo' not in testa.lower(), testa
    righe = pg.js("""[].map.call(document.querySelectorAll('.cl-r'),function(r){var u=r.querySelector('.cl-ultimo');return {id:r.getAttribute('data-cl-id')||'', t:u?u.innerText:''}})""")
    assert righe
    attivi = pg.js("_csList.filter(function(c){return clStato(c).k==='attivo'}).map(function(c){return [c.id, clFrequenzaTesto(c)]})")
    testi = ' | '.join(r['t'] for r in righe)
    assert 'giorni fa' not in testi and '↑' not in testi and '↓' not in testi
    for cid, f in attivi[:20]:
        assert re.fullmatch(r'\d+,\d', f), (cid, f)
    assert any(re.search(r'\d+,\d\s*a settimana', r['t'], re.I) for r in righe), testi[:300]


def test_ordina_per_frequenza(sandbox):
    pg = _demo(sandbox)
    pg.js("csOpen()"); pg.aspetta(300)
    pg.js("document.querySelector('#cl-testa [data-ord=\"freq\"]').click()"); pg.aspetta(300)
    f = pg.js("""[].map.call(document.querySelectorAll('.cl-r'),function(r){var c=_csList.filter(function(x){return x.id===r.getAttribute('data-cl-id')})[0];return c?clFrequenza(c):null}).filter(function(x){return x!==null})""")
    assert len(f) > 10 and f == sorted(f, reverse=True), f[:10]


# ── date europee ──────────────────────────────────────────────────────

SCAN = r"""(function(){var out=[];function guarda(d,dove){if(!d||!d.body)return;var w=d.createTreeWalker(d.body,NodeFilter.SHOW_TEXT);var n;
  while((n=w.nextNode())){var pe=n.parentElement; if(!pe||/^(SCRIPT|STYLE|TEMPLATE|NOSCRIPT)$/.test(pe.tagName)||!pe.getClientRects().length) continue;
    var t=n.nodeValue, m=t.match(/\b\d{1,2}\/\d{1,2}\/\d{2}\b(?!\d)|\b\d{4}[-\/.]\d{1,2}[-\/.]\d{1,2}\b|\b(gen|feb|mar|apr|mag|giu|lug|ago|set|ott|nov|dic)[a-z]*\.? \d{1,2}\b(?! *(gen|feb|mar|apr|mag|giu|lug|ago|set|ott|nov|dic))|\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d/g);
    if(m) out.push(dove+': '+m.join(',')+' | '+t.trim().slice(0,60));}
  [].forEach.call(d.querySelectorAll('input:not([type=date]):not([type=hidden])'),function(i){ if(/\d{4}-\d{2}-\d{2}/.test(i.value||'')) out.push(dove+' campo: '+i.value) });
  [].forEach.call(d.querySelectorAll('iframe'),function(f){try{guarda(f.contentDocument,dove+'>'+(f.id||'frame'))}catch(e){}});}
  guarda(document,'');return out.filter(function(x,i,a){return a.indexOf(x)===i})})()"""


def test_date_a_schermo_europee(sandbox):
    pg = _demo(sandbox)
    trovate = []
    def guarda(n):
        trovate.extend(n + ' ' + x for x in pg.js(SCAN))
    pg.js("csOpen()"); pg.aspetta(400); guarda('protocolli')
    for cid in pg.js("_csList.filter(function(c){return c.state}).map(function(c){return c.id})"):
        pg.js("_clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna()" % (json.dumps(cid), json.dumps(cid))); guarda('quadro')
    cid = pg.js("_csList.filter(function(c){return c.state&&clSedute(c).length>40})[0].id")
    pg.js("cdOpen(%s)" % json.dumps(cid)); pg.aspetta(300); guarda('dettagli'); pg.js("cdClose()")
    pg.js("adminOpen()"); pg.aspetta(300); guarda('admin'); pg.js("window.adminClose&&adminClose()")
    pg.js("rfpOpen()"); pg.aspetta(300); guarda('red flag'); pg.js("window.rfpClose&&rfpClose()")
    pg.js("oreOpen()"); pg.aspetta(500)
    for t in ('p-segna', 'p-recap', 'p-schede', 'p-corr'):
        pg.js("oreTab('%s')" % t); pg.aspetta(300); guarda('ore ' + t)
    pg.js("oreClose(); riuOpen()"); pg.aspetta(500); guarda('riunioni'); pg.js("window.riuClose&&riuClose()")
    for proto in ('open', 'grid', 'self', 'load', 'move'):
        c = pg.js("(_csList.filter(function(c){return c.state&&!c.state.uscito&&csCurrentProto(c)===%s&&clSedute(c).length})[0]||{}).id" % json.dumps(proto))
        assert c, proto
        pg.js("csOpen(); _clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna();clEntra(%s)" % (json.dumps(c), json.dumps(c), json.dumps(c)))
        pg.aspetta(2500); guarda('dentro ' + proto)
    assert trovate == [], '\n'.join(trovate[:20])


def test_funzioni_di_data_europee(sandbox):
    pg = _demo(sandbox)
    r = pg.js("[gridFmt('2027-03-05'), pasQuando ? pasQuando(new Date(2027,2,5,10).getTime()) : '']")
    assert r[0] == '05/03/2027', r
    assert not re.search(r'\d{4}-\d{2}', r[1]) and (not r[1] or re.search(r'\b5\b', r[1])), r


# ── clienti finti ─────────────────────────────────────────────────────

def test_demo_distribuiti(sandbox):
    pg = _demo(sandbox)
    d = pg.js("""(function(){var d={}; _csList.forEach(function(c){ if(!c.state||c.state.uscito) return; var p=csCurrentProto(c); if(p) d[p]=(d[p]||0)+1; }); return d})()""")
    assert len(pg.js("_csList")) >= 60
    for p in ('open', 'self', 'load', 'move', 'grid'):
        assert d.get(p, 0) >= 5, d


def test_demo_tipi_di_cliente(sandbox):
    pg = _demo(sandbox)
    r = pg.js("""(function(){
      function protoDelle(c){ var x={}; clSedute(c).forEach(function(s){ x[s.proto]=1 }); return Object.keys(x); }
      function settimane(c){ var w={}; clSedute(c).forEach(function(s){ var t=clData(s.date).getTime(); var k=Math.floor(t/(7*864e5)); w[k]=(w[k]||0)+1; });
        var ks=Object.keys(w).map(Number); if(!ks.length) return []; var a=Math.min.apply(0,ks), b=Math.max.apply(0,ks), v=[]; for(var k=a;k<=b;k++) v.push(w[k]||0); return v; }
      function sd(v){ var m=v.reduce(function(a,b){return a+b},0)/v.length; return Math.sqrt(v.reduce(function(a,b){return a+(b-m)*(b-m)},0)/v.length); }
      var l=_csList.filter(function(c){return c.state&&clStato(c).k==='attivo'});
      return {
        fedeli: l.filter(function(c){ var v=settimane(c); return protoDelle(c).length===1 && v.length>40 && sd(v)<0.6 && clFrequenza(c)>=1.5; }).map(function(c){return c.id}),
        giro:   l.filter(function(c){ return protoDelle(c).length>=4; }).map(function(c){return c.id}),
        salt:   l.filter(function(c){ var v=settimane(c); return v.length>20 && sd(v)>=1.2; }).map(function(c){return c.id})
      }; })()""")
    assert len(r['fedeli']) >= 1, r
    assert len(r['giro']) >= 3, r
    assert len(r['salt']) >= 3, r


def test_demo_passaggi_coerenti_col_percorso(sandbox):
    """chi ha girato su tanti protocolli ha un passaggio per ogni cambio, e le sedute di un periodo stanno nel protocollo di quel periodo"""
    pg = _demo(sandbox)
    e = pg.js("""(function(){ var e=[];
      _csList.filter(function(c){return c.state&&(c.state.demoPercorso||[]).length>=3}).forEach(function(c){
        var ps=pasLista(c).filter(function(p){return p.fatto});
        (c.state.demoPercorso||[]).forEach(function(t){
          if(!ps.some(function(p){return p.a===t.proto})) e.push(c.id+': manca il passaggio verso '+t.proto);
          clSedute(c).forEach(function(s){ if(s.date>t.da && s.date<t.a && s.proto!==t.proto) e.push(c.id+': seduta '+s.proto+' del '+s.date+' dentro '+t.proto); });
        }); });
      return e.slice(0,20); })()""")
    assert e == [], '\n'.join(e)


# ── 15/12: la frequenza nel grafico del cliente ───────────────────────

def test_frequenza_sotto_la_timeline(sandbox):
    """sotto le corsie, una barra per settimana nel colore del protocollo e una linea alla media di ogni periodo;
    le barre contano le sedute vere (un giorno una volta), la scala è la stessa per tutti"""
    pg = _demo(sandbox, 960)
    pg.js("csOpen()")
    for cid in pg.js("_csList.filter(function(c){return c.state&&clSedute(c).length>10}).slice(0,12).map(function(c){return c.id})"):
        pg.js("_clProto=''; _clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna()" % (json.dumps(cid), json.dumps(cid))); pg.aspetta(80)
        r = pg.js("""(function(){var b=document.querySelector('#cl-scheda .cl-tl'); if(!b) return null;
          var tot=0; [].forEach.call(b.querySelectorAll('.cl-tl-fq'),function(e){var m=e.title.match(/: (\\d+) sedut/); tot+=+m[1];});
          var c=_csList.filter(function(c){return c.id===%s})[0], oggi=clOggi(), ini=new Date(oggi); ini.setFullYear(ini.getFullYear()-1); ini.setHours(12,0,0,0); ini.setDate(ini.getDate()-((ini.getDay()+6)%%7));
          var g={}; clSedute(c).forEach(function(z){var d=clData(z.date); if(d>=ini&&d<=oggi) g[z.date]=1});
          return {barre:tot, vere:Object.keys(g).length, medie:b.querySelectorAll('.cl-tl-fq-media').length, nome:!!b.querySelector('.cl-tl-fq-nome')}})()""" % json.dumps(cid))
        assert r and r['nome'], cid
        assert r['barre'] == r['vere'], (cid, r)
        assert r['medie'] >= 1, cid
    # senza sedute non c'è
    cid = pg.js("_csList.filter(function(c){return c.state&&clStato(c).k==='pronto'})[0].id")
    pg.js("_clAperto=%s;clDisegna()" % json.dumps(cid))
    assert not pg.js("!!document.querySelector('#cl-scheda .cl-tl-fq-nome')")
    pg.nessun_errore()


def test_media_di_periodo_giusta(sandbox):
    pg = _demo(sandbox, 1920)
    pg.js("csOpen(); _clAperto='Marina Gatti'; _clPtScelto={id:'Marina Gatti',pt:'PR'}; clDisegna()"); pg.aspetta(150)
    medie = pg.js("[].map.call(document.querySelectorAll('#cl-scheda .cl-tl-fq-media'),function(e){return e.title})")
    assert medie and all(re.fullmatch(r'\w+: \d+,\d a settimana', m) for m in medie), medie
    pg.nessun_errore()


def test_demo_protocollo_preferito_si_vede(sandbox):
    """chi gira ha un protocollo dove viene di più: la media lì è più alta che negli altri (nella maggior parte dei clienti)"""
    pg = _demo(sandbox)
    r = pg.js("""(function(){var out=[];
      _csList.filter(function(c){return c.state&&(c.state.demoPercorso||[]).length>=2}).forEach(function(c){
        var per=cdPeriodi(c), m={}; per.forEach(function(p){ var s=Math.max(1,(new Date(p.a)-new Date(p.da))/(7*864e5)); (m[p.proto]=m[p.proto]||[]).push(p.sedute/s); });
        var med={}; Object.keys(m).forEach(function(k){med[k]=m[k].reduce(function(a,b){return a+b},0)/m[k].length});
        var ks=Object.keys(med).sort(function(a,b){return med[b]-med[a]}); if(ks.length>1) out.push(med[ks[0]]-med[ks[ks.length-1]]); });
      return out})()""")
    assert len(r) >= 8 and sum(1 for d in r if d > 0.6) >= len(r) // 2, r


def test_demo_passaggi_diretti_e_permessi(sandbox):
    """nei clienti finti ci sono passaggi diretti tra protocolli (non solo andata e ritorno da Open), e nessuno è vietato dalla tabella"""
    pg = _demo(sandbox)
    r = pg.js("""(function(){var d=0, vietati=[];
      _csList.filter(function(c){return c.state}).forEach(function(c){ pasLista(c).filter(function(p){return p.fatto}).forEach(function(p){
        if(p.da!=='open'&&p.da!=='nuovo'&&p.a!=='open') d++;
        var riga=PAS_REGOLE[p.da==='open'?'openMeta':p.da]||{}; if(p.da!==p.a&&riga[p.a]==='X') vietati.push(c.id+' '+p.da+'>'+p.a); }); });
      return {diretti:d, vietati:vietati}})()""")
    assert r['diretti'] >= 8, r
    assert r['vietati'] == [], r


def test_punti_dei_passaggi_sui_salti(sandbox):
    """15/12 (Paolo): i punti dei passaggi stanno sul salto verticale disegnato, per tutti i clienti, intero e a metà monitor;
    e nei clienti finti i periodi non si accavallano"""
    for w in (1920, 960):
        pg = _demo(sandbox, w)
        pg.js("csOpen()")
        out = pg.js("""(function(){var out=[]; _csList.filter(function(c){return c.state&&clSedute(c).length}).forEach(function(c){
          var tr=clTratti(c); for(var i=1;i<tr.length;i++) if(tr[i].da<tr[i-1].a-864e5) out.push(c.id+' periodi accavallati '+tr[i-1].proto+'/'+tr[i].proto);
          _clProto=''; _clAperto=c.id; _clPtScelto={id:c.id,pt:'PR'}; clDisegna(); var b=document.querySelector('#cl-scheda .cl-tl'); if(!b) return;
          var salti=[].map.call(b.querySelectorAll('.cl-tl-salto'),function(e){var r=e.getBoundingClientRect();return {x:r.left+r.width/2,t:r.top,b:r.bottom}});
          if(!salti.length) return;
          [].forEach.call(b.querySelectorAll('.cl-tl-pas'),function(e){var r=e.getBoundingClientRect(), cx=r.left+r.width/2, cy=r.top+r.height/2;
            if(!salti.some(function(s){return Math.abs(s.x-cx)<3&&cy>=s.t-2&&cy<=s.b+2})) out.push(c.id+' '+e.title);});});
          return out})()""")
        assert out == [], (w, out[:10])
        pg.nessun_errore()


def test_date_dei_fatti_con_l_anno(sandbox):
    pg = _demo(sandbox, 960)
    pg.js("csOpen(); _clAperto='Marina Gatti'; _clPtScelto={id:'Marina Gatti',pt:'PR'}; clDisegna()"); pg.aspetta(150)
    d = pg.js("[].map.call(document.querySelectorAll('#cl-scheda .sto-d'),function(e){return e.firstChild?e.firstChild.textContent:e.textContent})")
    assert d and all(re.fullmatch(r'\d\d/\d\d/\d{4}', x.strip()) for x in d), d
    # e non escono dalla loro colonna
    assert pg.js("[].every.call(document.querySelectorAll('#cl-scheda .sto-d'),function(e){return e.scrollWidth<=e.clientWidth+1})")
    pg.nessun_errore()


def test_seduta_dopo_mezzanotte_conta_oggi(sandbox):
    """15/12: una seduta segnata tra mezzanotte e l'una è di oggi (ora dello studio), non di ieri; e non se ne segnano due"""
    pg = _demo(sandbox)
    r = pg.js("""(function(){var c={id:'Z',state:{journal:[]}}; var d=new Date(); d.setHours(0,30,0,0);
      c.state.journal.push({ts:d.toISOString(),kind:'session',proto:'self'}); var s=clSedute(c);
      return [s.length, s[0].date, pasGiorno(d.getTime())]})()""")
    assert r[0] == 1 and r[1] == r[2], r


def test_passaggi_numerati_timeline_e_righe(sandbox):
    """15/12 (Paolo): i punti dei passaggi nella timeline hanno un numero (1 il più vecchio) e la riga del passaggio sotto ha lo stesso
    numero nello stesso segno (pieno = approvato, vuoto = libero); anche nei Dettagli"""
    pg = _demo(sandbox, 960)
    pg.js("csOpen()")
    for cid in pg.js("_csList.filter(function(c){return c.state&&pasFatti(c).length>=2&&clSedute(c).length}).slice(0,15).map(function(c){return c.id})"):
        for dove in ('quadro', 'dettagli'):
            if dove == 'quadro':
                pg.js("_clProto=''; _clAperto=%s;_clPtScelto={id:%s,pt:'PR'};clDisegna()" % (json.dumps(cid), json.dumps(cid))); root = '#cl-scheda'
            else:
                pg.js("cdOpen(%s)" % json.dumps(cid)); pg.aspetta(150); root = '#cd-corpo'
            r = pg.js("""(function(){var R=document.querySelector(%s), o=[];
              var p=[].map.call(R.querySelectorAll('.cl-tl-pas[data-n]'),function(e){return {id:e.getAttribute('data-pas'),n:+e.getAttribute('data-n'),pieno:e.classList.contains('approvato'),t:+e.getAttribute('data-t')}});
              p.sort(function(a,b){return a.n-b.n}); p.forEach(function(x,i){ if(x.n!==i+1) o.push('numeri non di fila'); if(i&&p[i-1].t>x.t) o.push('non in ordine di data'); });
              p.forEach(function(x){ var r=R.querySelector('[data-pas-riga="'+x.id+'"]'); if(!r) return;
                if(r.querySelector('.sto-n i').textContent!==String(x.n)) o.push(x.id+' numero diverso'); if(r.classList.contains('pieno')!==x.pieno) o.push(x.id+' segno diverso'); });
              return o})()""" % json.dumps(root))
            assert r == [], (cid, dove, r)
            if dove == 'dettagli':
                pg.js("cdClose()")
    pg.nessun_errore()
