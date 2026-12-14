/* ══ LO STORICO ══ uno solo per tutta la Sandbox (7/12/2026, riorganizzato l'8/12/2026).
   Una fonte sola: la scheda del cliente (c.state). Una lingua sola, la stessa del quadro e dei Dettagli:

   IL PERIODO   una riga per ogni tratto passato in un protocollo (lo stesso tratto della timeline, stesso colore):
                protocollo · dal → al · durata · sedute · con chi. Un clic lo apre e mostra i suoi fatti.
                Il periodo di adesso è aperto, gli altri chiusi.
   IL FATTO     una riga: data · cosa · dettaglio · trainer (Storico.riga, la stessa del quadro).
   LE SEDUTE    non si elencano una per una: sono la linea della timeline e il numero del periodo.

   Cosa va dove:
   - Quadro        la timeline dell'ultimo anno e gli ultimi fatti del percorso.
   - Dettagli      tutta la timeline e tutti i periodi, di tutti i protocolli, con i fatti del PERCORSO:
                   passaggi, progressioni (iniziata, ★ finita, ✕ chiusa col perché), red flag, decisioni dell'Admin, uscita.
   - Storico di un protocollo (la colonna a scomparsa a destra, uguale in Open, Self, Load, Move, Grid):
                   in cima il nome del cliente, che apre i Dettagli; sotto i periodi passati in QUEL protocollo,
                   con i fatti del percorso e in più quelli del LAVORO di quel protocollo (Open: avanzamenti e variazioni).
   Con tanti fatti un periodo ne mostra i più recenti (FATTI_MAX) e gli altri a richiesta. */
(function(){
  if(window.Storico) return;
  var NOME   = {open:'Open', load:'Load', self:'Self', lift:'Lift', move:'Move', grid:'Grid'};
  var COLORE = {open:'#d4a84a', load:'#78a5e1', self:'#e08a6a', lift:'#c88ad8', move:'#78cd9b', grid:'#b4c3d2'};
  var MESI   = ['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'];
  var RF_NOME = {'beta-bloccanti':'Beta-bloccanti', statine:'Statine', diabete:'Diabete', ipertensione:'Ipertensione', osteoporosi:'Osteoporosi', asma:'Asma da sforzo', 'post-malattia':'Post-malattia'};
  var PAS_STATO = {libero:'', approvato:'approvato', attesa:'in attesa', rifiutato:'rifiutato'};
  var APERTI = 2;   /* mesi aperti in cima: una scelta, non una misura */
  var FATTI_MAX = 10;   /* fatti mostrati per periodo prima di "altri N": una scelta, non una misura */
  var PERCORSO = {passaggio:1, progressione:1, redflag:1, uscito:1, tempo:1};   /* tempo: le scadenze di Grid (12/12) */   /* i fatti del percorso: vanno ovunque */
  var LAVORO = {avanzamento:1, variazione:1};                          /* i fatti del lavoro: solo nello storico del loro protocollo */
  var MESI3 = ['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'];

  function esc(t){ return String(t == null ? '' : t).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function giornoDi(v){
    if(!v) return '';
    if(typeof v === 'number') { var d = new Date(v); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
    var s = String(v);
    if(/^\d{4}-\d{2}-\d{2}/.test(s) && s.length > 10){ var d2 = new Date(s); if(!isNaN(d2)) return giornoDi(d2.getTime()); }
    return s.slice(0, 10);
  }
  function tsDi(giorno, ora){ var p = String(giorno).split('-'); var h = String(ora || '12:00').split(':'); return new Date(+p[0], +p[1] - 1, +p[2], +h[0] || 12, +h[1] || 0).getTime(); }
  /* 15/12 (Paolo): con l'anno, sennò non si capisce se i fatti vanno dall'alto o dal basso; giorno, mese, anno */
  function dataBreve(g){ var p = String(g).split('-'); return ('0' + +p[2]).slice(-2) + '/' + ('0' + +p[1]).slice(-2) + '/' + p[0]; }
  function dataLunga(g){ var p = String(g).split('-'); return +p[2] + ' ' + MESI[+p[1] - 1].slice(0, 3) + ' ' + p[0]; }
  function nomeP(p){ return NOME[p] || (p === 'nuovo' ? 'Cliente nuovo' : p || ''); }

  /* tutte le voci del cliente, dalla più recente */
  function voci(c){
    var st = (c && c.state) || {}, out = [];
    var una = {};   /* una seduta per protocollo e per giorno, come nella timeline */
    function metti(v){ if(!v.giorno) return; if(v.tipo === 'seduta'){ var k = v.proto + v.giorno; if(una[k]) return; una[k] = 1; } if(!v.ts) v.ts = tsDi(v.giorno, v.ora); out.push(v); }
    /* Open */
    var ol = (st.open && Array.isArray(st.open.log) && st.open.log) || (Array.isArray(st.log) && st.log) || [];
    ol.forEach(function(e){
      if(!e || !e.date) return;
      if(e.type === 'session') metti({giorno:e.date, ora:e.time || '', proto:'open', tipo:'seduta', titolo:'Seduta', pt:e.pt});
      else if(e.type === 'step'){
        var fam = e.slot || e.fam || '', riga = '';
        if(e.from && e.to_lvl != null) riga = e.from + (e.from_lvl != null ? ' L' + e.from_lvl : '') + ' → ' + e.to + ' L' + e.to_lvl;
        else if(e.label) riga = String(e.label).replace('→', (e.from_lvl != null ? 'L' + e.from_lvl + ' →' : '→'));
        else if(e.to != null) riga = fam + ' ' + (e.from_lvl != null ? 'L' + e.from_lvl + ' → ' : '') + 'L' + e.to;
        var car = (e.load_from || e.load_to) ? (e.load_from || '—') + ' → ' + (e.load_to || '—') : '';
        metti({giorno:e.date, ora:e.time || '', proto:'open', tipo:'avanzamento', titolo:'Avanzamento', dett:riga, dett2:car, nota:e.note, pt:e.pt});
      } else if(e.type === 'variation'){
        metti({giorno:e.date, ora:e.time || '', proto:'open', tipo:'variazione', titolo:'Variazione' + (e.slot ? ' · ' + e.slot : ''), dett:(e.from || '') + ' → ' + (e.to || ''), nota:e.note, pt:e.pt});
      }
    });
    /* Grid: il log della scheda (state.grid.log) e quelli delle singole schede */
    if(st.grid && Array.isArray(st.grid.log)) st.grid.log.forEach(function(e){ if(e && e.date && e.type !== 'step' && e.type !== 'variation') metti({giorno:e.date, ora:e.time || '', proto:'grid', tipo:'seduta', titolo:'Seduta', pt:e.pt}); });
    if(st.grid && Array.isArray(st.grid.schede)) st.grid.schede.forEach(function(s){
      (s && Array.isArray(s.log) ? s.log : []).forEach(function(e){ if(e && e.date) metti({giorno:e.date, ora:e.time || '', proto:'grid', tipo:'seduta', titolo:'Seduta', pt:e.pt}); });
    });
    /* diario */
    var pas = Array.isArray(st.passaggi) ? st.passaggi : [];
    var visti = {};
    out.forEach(function(v){ if(v.tipo === 'seduta') visti[v.proto + v.giorno] = 1; });
    (Array.isArray(st.journal) ? st.journal : []).forEach(function(j){
      if(!j || !j.ts) return;
      var g = giornoDi(j.ts), t = new Date(j.ts).getTime() || 0;
      if(j.kind === 'session' && j.proto){ if(visti[j.proto + g]) return; visti[j.proto + g] = 1; metti({giorno:g, ts:t, proto:j.proto, tipo:'seduta', titolo:'Seduta', pt:j.pt}); }
      else if(j.kind === 'progression_start') metti({giorno:g, ts:t, proto:j.proto || 'open', tipo:'progressione', titolo:'Progressione iniziata', dett:j.detail, pt:j.pt});
      else if(j.kind === 'progression_complete') metti({giorno:g, ts:t, proto:j.proto || 'open', tipo:'progressione', titolo:'Progressione finita', dett:j.detail, pt:j.pt, segno:'★'});
      else if(j.kind === 'progression_end'){
        /* detail: "nome · esito · fatti/totale · motivo". Se è completata la ★ c'è già: niente ✕ */
        var pz = String(j.detail || '').split(' · ');
        if(/^completata/.test(pz[1] || '')) return;
        var nt = (pz[2] || '').split('/');
        metti({giorno:g, ts:t, proto:j.proto || 'open', tipo:'progressione', titolo:'Progressione chiusa', segno:'✕',
               dett:(pz[0] || '') + (nt.length === 2 ? ' · a ' + nt[0] + ' di ' + nt[1] : ''), dett2:pz.slice(3).join(' · ') || 'motivo non segnato', pt:j.pt});
      }
      else if(j.kind === 'progression_reset') metti({giorno:g, ts:t, proto:j.proto || 'open', tipo:'progressione', titolo:'Progressione azzerata', dett:j.detail, pt:j.pt});
      else if(j.kind === 'grid_tempo') metti({giorno:g, ts:t, proto:'grid', tipo:'tempo', titolo:j.titolo || 'Grid', dett:j.detail, pt:j.pt});   /* 12/12: Grid a tempo */
      else if(j.kind === 'protocol_change' && !pas.length) metti({giorno:g, ts:t, proto:j.proto, tipo:'passaggio', titolo:'Passaggio', dett:j.detail, pt:j.pt, tutti:true});
    });
    /* passaggi: valgono per tutti i protocolli */
    pas.forEach(function(p){
      if(!p || !p.ts) return;
      var mot = p.motivo === 'primo' ? 'primo protocollo' : (p.nota || p.motivoNome || '');
      if(!mot){ var md = F('pasMotivoDi'); if(md) try{ mot = md(p); }catch(e){} }   /* anche dentro le pagine dei protocolli: il motivo lo sa la Sandbox */
      /* 8/12: la decisione dell'Admin su un cliente fuori regola: un passaggio dal protocollo a se stesso */
      if(p.conferma){ metti({id:p.id, giorno:giornoDi(p.deciso || p.ts), ts:p.deciso || p.ts, proto:p.a, tipo:'passaggio', titolo:(p.stato === 'approvato' ? 'Resta in ' : 'Va cambiato ') + nomeP(p.a),
             dett:'red flag: ' + (p.nota || ''), dett2:p.stato === 'approvato' ? 'deciso dall\u2019Admin' : 'l\u2019Admin: va cambiato protocollo', pt:p.pt, tutti:true}); return; }
      metti({id:p.id, giorno:giornoDi(p.fatto || p.ts), ts:p.fatto || p.ts, proto:p.a, tipo:'passaggio', titolo:(p.da === 'nuovo' ? 'Primo protocollo' : 'Passaggio'),
             dett:(p.da === 'nuovo' ? NOME[p.a] : nomeP(p.da) + ' → ' + nomeP(p.a)), dett2:[mot, PAS_STATO[p.stato] || ''].filter(Boolean).join(' · '), pt:p.pt, tutti:true});
    });
    /* red flag accese */
    var rf = st.redFlags && st.redFlags.flags;
    if(rf) Object.keys(rf).forEach(function(id){ var f = rf[id]; if(f && f.attivo && f.dal) metti({giorno:giornoDi(f.dal), ts:+f.dal || new Date(f.dal).getTime(), tipo:'redflag', titolo:'Red flag', dett:RF_NOME[id] || id, nota:f.note, tutti:true}); });
    if(st.redFlags && st.redFlags.custom && st.redFlags.custom.attivo && st.redFlags.custom.dal) metti({giorno:giornoDi(st.redFlags.custom.dal), tipo:'redflag', titolo:'Red flag', dett:st.redFlags.custom.nome || 'Custom', tutti:true});
    /* uscita */
    if(st.uscito) metti({giorno:giornoDi(st.uscito), ts:new Date(st.uscito).getTime(), tipo:'uscito', titolo:'Non viene più', tutti:true});
    out.forEach(function(v){ if(v.segno && !v.id) v.id = 'pr-' + v.giorno + '-' + (v.segno === '★' ? 'f' : 'c'); });   /* ★ e ✕ si ritrovano anche dalla timeline */
    out.sort(function(a, b){ return b.ts - a.ts; });
    return out;
  }

  /* i quattro numeri in alto */
  function numeri(lista, proto, c, diDato){
    var sed = lista.filter(function(v){ return v.tipo === 'seduta'; });
    var dal = '';
    if(proto){
      var ent = lista.filter(function(v){ return v.tipo === 'passaggio' && v.proto === proto; })[0];
      dal = ent ? ent.giorno : (sed.length ? sed[sed.length - 1].giorno : '');
    } else dal = lista.length ? lista[lista.length - 1].giorno : '';
    var di = diDato || '';
    if(!di) try{ if(proto && window.parent && typeof window.parent.clChiScheda === 'function') di = window.parent.clChiScheda(c, proto); }catch(e){}
    if(!di){ try{ if(proto && typeof window.clChiScheda === 'function') di = window.clChiScheda(c, proto); }catch(e){} }
    return [['Sedute', String(sed.length)], ['Ultima', sed.length ? dataBreve(sed[0].giorno) : '—'], ['Dal', dal ? dataBreve(dal) + '/' + String(dal).slice(2, 4) : '—'], ['Scheda di', di || '—']];
  }

  function riga(v, conProto, sel, corta){
    var col = v.proto ? COLORE[v.proto] : (v.tipo === 'redflag' ? '#e56464' : 'rgba(180,195,210,.6)');
    if(corta){
      /* una riga sola, per il quadro: data · cosa · dettaglio · trainer. Il dettaglio lungo si taglia (intero al passaggio del mouse e in Dettagli) */
      var resto = [v.dett, v.dett2].filter(Boolean).join(' · ');
      return '<div class="sto-v sto-corta sto-' + v.tipo + (sel ? ' sel' : '') + '"' + (v.id ? ' data-pas-riga="' + esc(v.id) + '"' : '') + ' style="--sc:' + col + '" title="' + esc([v.titolo, resto, v.nota].filter(Boolean).join(' · ')) + '">'
        + '<div class="sto-n"><i></i></div><span class="sto-d">' + dataBreve(v.giorno) + '</span>'
        + '<span class="sto-t">' + (v.segno ? '<b>' + v.segno + '</b> ' : '') + esc(v.titolo) + (conProto && v.proto && v.tipo !== 'passaggio' ? '<em>' + esc(nomeP(v.proto)) + '</em>' : '') + '</span>'
        + '<span class="sto-x">' + esc(resto) + '</span><span class="sto-pt">' + esc(v.pt || '') + '</span></div>';
    }
    return '<div class="sto-v sto-' + v.tipo + (sel ? ' sel' : '') + '"' + (v.id ? ' data-pas-riga="' + esc(v.id) + '"' : '') + ' style="--sc:' + col + '">'
      + '<div class="sto-n"><i></i></div>'
      + '<div class="sto-c">'
      +   '<div class="sto-d">' + dataBreve(v.giorno) + (v.ora ? '<span>' + esc(v.ora) + '</span>' : '') + '</div>'
      +   '<div class="sto-t">' + (v.segno ? '<b>' + v.segno + '</b> ' : '') + esc(v.titolo) + (conProto && v.proto && v.tipo !== 'passaggio' ? '<em>' + esc(nomeP(v.proto)) + '</em>' : '') + '</div>'
      +   (v.dett ? '<div class="sto-x">' + esc(v.dett) + '</div>' : '')
      +   (v.dett2 ? '<div class="sto-y">' + esc(v.dett2) + '</div>' : '')
      +   (v.nota ? '<div class="sto-z">' + esc(v.nota) + '</div>' : '')
      + '</div>'
      + '<div class="sto-pt">' + esc(v.pt || '') + '</div>'
      + '</div>';
  }

  /* ★ e ✕: le voci "progressione finita" e "progressione chiusa". Sono le stesse ovunque:
     segno sulla timeline del quadro (col perché al passaggio del mouse), righe sotto la timeline del quadro,
     voce nello storico del protocollo, voce in Dettagli. Una sola fonte: il diario del cliente. */
  function segni(c, dalTs){
    return voci(c).filter(function(v){ return v.segno && (!dalTs || v.ts >= dalTs); });
  }
  function testoSegno(v){ return [v.titolo, v.dett, v.dett2, v.pt].filter(Boolean).join(' · '); }
  /* il blocco completo: numeri + mesi. opt: {proto: 'open' | null (tutti), vuoto: testo} */
  function html(c, opt){
    opt = opt || {};
    var tutte = voci(c), proto = opt.proto || null;
    var lista = proto ? tutte.filter(function(v){ return v.proto === proto || v.tutti; }) : tutte;
    if(opt.filtro) lista = lista.filter(function(v){ return v.proto === opt.filtro || (v.tutti && v.tipo !== 'passaggio') || (v.tipo === 'passaggio' && v.proto === opt.filtro); });
    var h = '<div class="sto-num">' + numeri(lista, proto || opt.filtro, c, opt.di).map(function(n){ return '<div><span>' + n[0] + '</span><b>' + esc(n[1]) + '</b></div>'; }).join('') + '</div>';
    if(!lista.length) return h + '<div class="sto-vuoto">' + esc(opt.vuoto || 'Niente da mostrare') + '</div>';
    /* il nome del protocollo sulla riga serve solo se nello storico ce n'è più di uno */
    var giri = {}; lista.forEach(function(v){ if(v.proto && v.tipo !== 'passaggio') giri[v.proto] = 1; });
    var piuProto = !proto && !opt.filtro && Object.keys(giri).length > 1;
    var mesi = [], per = {};
    lista.forEach(function(v){ var m = v.giorno.slice(0, 7); if(!per[m]){ per[m] = []; mesi.push(m); } per[m].push(v); });
    var aperti = opt.aperti || {};
    function conta(vv){ var sed = vv.filter(function(v){ return v.tipo === 'seduta'; }).length, altro = vv.length - sed;
      return sed + (sed === 1 ? ' seduta' : ' sedute') + (altro ? ' · ' + altro + (altro === 1 ? ' altro' : ' altri') : ''); }
    function mese(m, i){
      var vv = per[m], p = m.split('-'), nome = MESI[+p[1] - 1] + ' ' + p[0];
      var apri = i < APERTI ? aperti[m] !== false : aperti[m] === true;
      return '<div class="sto-mese' + (apri ? ' aperto' : '') + '" data-sto-mese="' + m + '">'
        + '<button type="button" class="sto-mt"><span>' + nome + '</span><em>' + conta(vv) + '</em></button>'
        + (apri ? '<div class="sto-mv">' + vv.map(function(v){ return riga(v, piuProto, false, opt.corta); }).join('') + '</div>' : '')
        + '</div>';
    }
    /* GLI ANNI PASSATI su una riga ciascuno (anno · sedute · altri): con dieci anni di storia la lista resta corta.
       Un clic apre l'anno e mostra i suoi mesi, chiusi. L'anno in corso e i due mesi più recenti restano come sono. */
    var anno = String(new Date().getFullYear()), lista2 = '', anniFatti = {};
    mesi.forEach(function(m, i){
      var y = m.slice(0, 4);
      if(i < APERTI || y === anno){ lista2 += mese(m, i); return; }
      if(anniFatti[y]) return; anniFatti[y] = 1;
      var suoi = mesi.filter(function(x, j){ return x.slice(0, 4) === y && !(j < APERTI); }), tutte = [];
      suoi.forEach(function(x){ tutte = tutte.concat(per[x]); });
      var apri = aperti['Y' + y] === true;
      lista2 += '<div class="sto-mese sto-anno' + (apri ? ' aperto' : '') + '" data-sto-mese="Y' + y + '">'
        + '<button type="button" class="sto-mt"><span>' + y + '</span><em>' + conta(tutte) + '</em></button>'
        + (apri ? '<div class="sto-mv sto-anno-mesi">' + suoi.map(function(x){ return mese(x, 99); }).join('') + '</div>' : '') + '</div>';
    });
    h += '<div class="sto-lista">' + lista2 + '</div>';
    return h;
  }

  /* monta in un elemento: ridisegna e gestisce il clic sui mesi */
  function monta(el, c, opt){
    if(!el) return;
    opt = opt || {};
    /* il cliente: quello della Sandbox con lo stesso nome, se c'è (la timeline e le sedute stanno lì); lo stato più fresco è quello passato */
    var vecchio = el._sto && el._sto.c && c && el._sto.c.id === c.id;
    el._sto = {c:c, opt:opt, aperti:(vecchio && el._sto.aperti) || {}, tutti:(vecchio && el._sto.tutti) || {}};
    function disegna(){
      if(el._sto.opt.proto){ el.innerHTML = protocollo(el._sto.c, el._sto.opt.proto, el._sto); return; }
      var o = {}; for(var k in el._sto.opt) o[k] = el._sto.opt[k]; o.aperti = el._sto.aperti; el.innerHTML = html(el._sto.c, o);
    }
    if(!el._stoClic){
      el._stoClic = true;
      el.addEventListener('click', function(e){
        if(!e.target.closest) return;
        if(e.target.closest('[data-sto-dettagli]')){ if(el._sto.c) apriDettagli(el._sto.c.id); return; }
        var p = e.target.closest('[data-cd-per]'); if(p){ var k = p.getAttribute('data-cd-per'); var ora = p.parentNode.classList.contains('aperto'); el._sto.aperti[k] = !ora; disegna(); return; }
        var tt = e.target.closest('[data-cd-tutti]'); if(tt){ var kk = tt.getAttribute('data-cd-tutti'); el._sto.tutti[kk] = !el._sto.tutti[kk]; disegna(); return; }
        var b = e.target.closest('.sto-mt'); if(!b) return;
        var m = b.parentNode.getAttribute('data-sto-mese'), ora2 = b.parentNode.classList.contains('aperto');
        el._sto.aperti[m] = !ora2; disegna();
      });
    }
    disegna();
  }

  /* il cliente di questa pagina: nei protocolli dentro la Sandbox è quello in mano alla Sandbox */
  function clienteDaSandbox(){
    try{
      var P = window.parent; if(!P || P === window) return null;
      var m = location.hash.match(/[#&]c=([^&]*)/);
      var id = (m && decodeURIComponent(m[1])) || P._protoCliente || P._navCli, l = P._csList || [];
      for(var i = 0; i < l.length; i++) if(l[i] && l[i].id === id) return l[i];
    }catch(e){}
    return null;
  }

  var CSS = ''
  + '.sto-num{display:grid;grid-template-columns:1fr 1fr;border-bottom:1px solid rgba(180,195,210,.12);}'
  + '.sto-num>div{padding:10px 14px;border-right:1px solid rgba(180,195,210,.08);border-bottom:1px solid rgba(180,195,210,.08);min-width:0;}'
  + '.sto-num span{display:block;font-size:8px;font-weight:600;letter-spacing:2px;text-transform:uppercase;color:rgba(180,195,210,.55);margin-bottom:4px;}'
  + '.sto-num b{display:block;font-size:15px;font-weight:400;color:#f0ebdc;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}'
  + '.sto-vuoto{padding:18px 16px;font-size:12px;color:rgba(180,195,210,.6);}'
  + '.sto-lista{padding:6px 0 30px;}'
  + '.sto-mese{border-bottom:1px solid rgba(180,195,210,.06);}'
  + '.sto-mt{all:unset;box-sizing:border-box;display:flex;align-items:baseline;gap:10px;width:100%;padding:12px 16px 8px;cursor:pointer;}'
  + '.sto-mt span{font-size:9px;font-weight:700;letter-spacing:2.5px;text-transform:uppercase;color:rgba(225,232,240,.78);}'
  + '.sto-mt em{font-style:normal;font-size:10px;color:rgba(180,195,210,.5);margin-left:auto;}'
  + '.sto-mt::before{content:"";width:0;height:0;border-left:4px solid rgba(212,168,74,.7);border-top:3px solid transparent;border-bottom:3px solid transparent;align-self:center;transition:transform .15s;}'
  + '.sto-mese.aperto .sto-mt::before{transform:rotate(90deg);}'
  + '.sto-mt:hover span{color:#E4B85A;}'
  + '.sto-mv{padding:0 0 8px;}'
  + '.sto-anno > .sto-mt span{letter-spacing:3px;color:rgba(212,168,74,.85);}'
  + '.sto-anno-mesi{padding-left:14px;}'
  + '.sto-v{display:grid;grid-template-columns:22px minmax(0,1fr) auto;align-items:start;padding:6px 14px 6px 10px;}'
  + '.sto-n{display:flex;justify-content:center;padding-top:5px;}'
  + '.sto-n i{width:7px;height:7px;border-radius:50%;border:1.5px solid var(--sc);box-sizing:border-box;}'
  + '.sto-seduta .sto-n i{width:5px;height:5px;margin-top:1px;border:0;background:var(--sc);opacity:.75;}'
  + '.sto-passaggio .sto-n i,.sto-redflag .sto-n i,.sto-uscito .sto-n i{background:var(--sc);}'
  + '.sto-d{font-size:10px;color:rgba(180,195,210,.6);letter-spacing:.3px;}'
  + '.sto-d span{margin-left:6px;color:rgba(180,195,210,.35);font-size:9px;}'
  + '.sto-t{font-size:12.5px;color:rgba(225,232,240,.88);margin-top:1px;}'
  + '.sto-seduta .sto-t{color:rgba(225,232,240,.62);}'
  + '.sto-t b{color:#E4B85A;font-weight:400;}'
  + '.sto-t em{font-style:normal;font-size:9px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:var(--sc);margin-left:8px;}'
  + '.sto-x{font-size:11.5px;color:var(--sc);margin-top:2px;}'
  + '.sto-y{font-size:10.5px;color:rgba(200,175,90,.7);margin-top:2px;}'
  + '.sto-z{font-size:10.5px;color:rgba(180,195,210,.6);margin-top:3px;}'
  + '.sto-v.sel{background:rgba(212,168,74,.08);}'
  + '.sto-corta{grid-template-columns:22px 70px auto minmax(0,1fr) auto;align-items:baseline;column-gap:10px;padding:5px 6px 5px 0;}'
  + '.sto-corta .sto-n{padding-top:0;align-self:center;}'
  + '.sto-corta .sto-t,.sto-corta .sto-x{margin:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}'
  + '.sto-corta .sto-x{min-width:0;}'
  + '.sto-pt{font-size:9px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:rgba(212,168,74,.8);padding-top:2px;padding-left:8px;}'
  + '.sto-pannello{display:flex;flex-direction:column;min-height:0;height:100%;overflow-y:auto;}'
  /* 8/12 il periodo e il fatto: uguali in Dettagli e negli storici dei protocolli. Nella colonna stretta la riga va su due linee */
  + '.sto-box{container-type:inline-size;}'
  + '.cd3-p{border-top:1px solid rgba(180,195,210,0.1);}'
  + '.cd3-p:last-child{border-bottom:1px solid rgba(180,195,210,0.1);}'
  + '.cd3-ph{width:100%;box-sizing:border-box;display:grid;grid-template-columns:14px 70px 230px 100px 100px minmax(0,1fr) 70px;align-items:center;gap:12px;padding:11px 6px;background:none;border:0;cursor:pointer;text-align:left;font-family:inherit;color:rgba(220,228,236,.9);font-size:13px;}'
  + '.cd3-ph:hover{background:rgba(255,255,255,0.03);}'
  + '.cd3-ph i{width:10px;height:3px;background:var(--pc);border-radius:2px;}'
  + '.cd3-ph b{font-size:11px;letter-spacing:3px;text-transform:uppercase;color:var(--pc);font-weight:600;}'
  + '.cd3-ph .cd3-c{color:rgba(200,214,228,.7);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}'
  + '.cd3-ph .cd3-d,.cd3-ph .cd3-f{color:rgba(200,214,228,.55);font-size:12px;}'
  + '.cd3-ph .cd3-f{text-align:right;}'
  + '.cd3-p.ora .cd3-ph{color:#f0ebdc;}'
  + '.cd3-fatti{padding:0 6px 12px 32px;}'
  + '.sto-altri{all:unset;cursor:pointer;display:block;margin:6px 0 0 32px;font-size:10px;font-weight:600;letter-spacing:2px;text-transform:uppercase;color:rgba(212,168,74,.85);}'
  + '.sto-altri:hover{color:#E4B85A;}'
  + '.sto-cli{all:unset;box-sizing:border-box;cursor:pointer;display:flex;align-items:baseline;gap:10px;width:100%;padding:12px 14px 4px;}'
  + '.sto-cli b{font-size:15px;font-weight:400;color:#f0ebdc;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}'
  + '.sto-cli span{margin-left:auto;flex:none;font-size:9px;font-weight:600;letter-spacing:2px;text-transform:uppercase;color:rgba(212,168,74,.85);}'
  + '.sto-cli:hover span,.sto-cli:hover b{color:#E4B85A;}'
  + '.sto-di{padding:0 14px 10px;font-size:11px;color:rgba(180,195,210,.6);}'
  + '@container (max-width:560px){'
  +   '.cd3-ph{display:flex;flex-wrap:wrap;gap:3px 10px;padding:10px 8px;}'
  +   '.cd3-ph i{align-self:center;}'
  +   '.cd3-ph .cd3-q{flex:1 1 60%;font-size:12px;}'
  +   '.cd3-ph .cd3-d{order:5;margin-left:20px;}'
  +   '.cd3-ph .cd3-s{order:6;font-size:12px;color:rgba(200,214,228,.75);}'
  +   '.cd3-ph .cd3-c{order:7;flex:1 1 auto;font-size:12px;}'
  +   '.cd3-ph .cd3-f{display:none;}'
  +   '.cd3-fatti{padding:0 4px 10px 10px;}'
  +   '.sto-altri{margin-left:10px;}'
  +   '.sto-corta{grid-template-columns:18px 66px minmax(0,1fr) auto;row-gap:1px;}'
  +   '.sto-corta .sto-x{grid-column:3 / 5;grid-row:2;white-space:normal;font-size:11px;}'
  + '}'
  /* la testata "Storico" uguale in tutti i protocolli */
  + '#tl-panel .tl-panel-header{height:auto!important;padding:16px 16px 12px!important;font-size:8px!important;font-weight:300!important;letter-spacing:4px!important;color:rgba(180,195,210,.6)!important;text-transform:uppercase;display:block!important;}'
  + '#tl-panel #tl-content{overflow-y:auto;}';
  function stile(doc){
    doc = doc || document;
    if(doc.getElementById('storico-css')) return;
    var s = doc.createElement('style'); s.id = 'storico-css'; s.textContent = CSS; (doc.head || doc.documentElement).appendChild(s);
  }
  stile();

  /* lo storico a scomparsa di un protocollo dentro la Sandbox: riempie #tl-content (o lo crea) con lo storico del cliente */
  function pannello(proto){
    var c = clienteDaSandbox();
    var box = document.getElementById('tl-content');
    var panel = document.getElementById('tl-panel');
    if(!panel){
      /* il protocollo non ha la colonna: si aggiunge, uguale alle altre (barretta a destra, scivola fuori col mouse) */
      panel = document.createElement('div'); panel.id = 'tl-panel'; panel.className = 'sto-fisso';
      panel.innerHTML = '<div class="tl-panel-header">Storico</div><div id="tl-content"></div>';
      document.body.appendChild(panel);
      box = document.getElementById('tl-content');
      var s = document.createElement('style'); s.textContent = ''
        + '#tl-panel.sto-fisso{position:fixed;top:0;right:0;bottom:0;width:300px;z-index:60;box-sizing:border-box;padding-left:14px;display:flex;flex-direction:column;'
        + 'background:#141414;border-left:1px solid rgba(212,168,74,0.45);transform:translateX(calc(100% - 14px));transition:transform .2s ease, box-shadow .2s ease;}'
        + '#tl-panel.sto-fisso.sto-aperto{transform:none;box-shadow:-14px 0 30px rgba(0,0,0,0.50);}'
        + '#tl-panel.sto-fisso::before{content:"";position:absolute;left:0;top:0;bottom:0;width:14px;background:rgba(212,168,74,0.07);border-right:1px solid rgba(180,195,210,0.10);pointer-events:none;}'
        + '#tl-panel.sto-fisso::after{content:"Storico";position:absolute;left:1px;top:18px;width:12px;writing-mode:vertical-rl;transform:rotate(180deg);font-size:8px;font-weight:600;letter-spacing:3px;text-transform:uppercase;color:rgba(212,168,74,0.85);pointer-events:none;}'
        + '#tl-panel.sto-fisso .tl-panel-header{flex-shrink:0;padding:16px 16px 12px;border-bottom:1px solid rgba(180,195,210,.12);font-size:8px;font-weight:300;letter-spacing:4px;color:rgba(180,195,210,.6);text-transform:uppercase;}'
        + '#tl-panel.sto-fisso #tl-content{flex:1;min-height:0;overflow-y:auto;}';
      document.head.appendChild(s);
      document.body.style.paddingRight = '14px'; document.body.style.boxSizing = 'border-box';   /* la barretta non copre la pagina */
      scorrevole(panel);
    }
    if(!box) return;
    var st = document.getElementById('tl-stats'); if(st) st.style.display = 'none';   /* Load aveva i suoi numeri a parte: ora sono dentro lo storico */
    monta(box, c, {proto:proto, vuoto:c ? 'Ancora niente in ' + nomeP(proto) : 'Nessun cliente'});
  }
  /* la regola del mouse, la stessa degli altri protocolli: si apre contro il bordo destro, si chiude allontanandosi */
  function scorrevole(panel){
    var aperto = false, t = null;
    function apri(){ clearTimeout(t); t = null; if(!aperto){ aperto = true; panel.classList.add('sto-aperto'); } }
    function chiudi(){ if(t || !aperto) return; t = setTimeout(function(){ t = null; aperto = false; panel.classList.remove('sto-aperto'); }, 280); }
    document.addEventListener('mousemove', function(e){
      if(!aperto){ if(e.clientX >= window.innerWidth - 18) apri(); return; }
      if(e.clientX >= window.innerWidth - panel.offsetWidth - 30){ clearTimeout(t); t = null; } else chiudi();
    }, true);
    document.documentElement.addEventListener('mouseleave', function(e){ if(aperto && e.clientX < window.innerWidth - 4) chiudi(); });
  }

  /* il protocollo in cornice segna la seduta del cliente nella Sandbox (una per giorno e per protocollo) */
  function seduta(proto, pt){
    try{ var P = window.parent, c = clienteDaSandbox(); if(c && P && typeof P.sedutaSegna === 'function') return P.sedutaSegna(c.id, proto, pt || P._currentPT); }catch(e){}
    return false;
  }
  /* le funzioni della Sandbox (timeline, sedute, Dettagli): nella pagina stessa se c'è, sennò in quella di fuori */
  function F(n){
    if(typeof window[n] === 'function') return window[n];
    try{ var P = window.parent; if(P && P !== window && typeof P[n] === 'function') return P[n]; }catch(e){}
    return null;
  }
  /* i Dettagli si aprono sempre nella pagina più esterna, sopra tutto */
  function apriDettagli(id){
    var T = window;
    try{ while(T.parent && T.parent !== T && typeof T.parent.cdOpen === 'function') T = T.parent; }catch(e){}
    if(typeof window.stoImponi === 'function') try{ window.stoImponi(false); }catch(e){}
    if(typeof T.cdOpen === 'function'){ T.cdOpen(id); try{ T.focus(); }catch(e){} }
  }
  /* dentro una cornice (un protocollo) Esc chiude anche le finestre della pagina di fuori (Dettagli aperti dallo storico) */
  function topSandbox(){ var T = window; try{ while(T.parent && T.parent !== T && typeof T.parent.navChiudiUltima === 'function') T = T.parent; }catch(e){} return T; }
  if(window.parent !== window) window.addEventListener('keydown', function(e){
    if(e.key !== 'Escape') return;
    var T = topSandbox(); if(T === window) return;
    try{ if(T.navPila && T.navPila().length && T.navChiudiUltima()){ e.stopImmediatePropagation(); e.preventDefault(); } }catch(x){}
  }, true);
  function giorno(t){ if(!t) return ''; var d = new Date(t); return d.getDate() + ' ' + MESI3[d.getMonth()] + ' ' + d.getFullYear(); }
  function durata(da, a){
    var g = Math.max(1, Math.round((a - da) / 864e5));
    return g < 14 ? g + (g === 1 ? ' giorno' : ' giorni') : g < 61 ? Math.round(g / 7) + ' settimane' : g < 730 ? Math.round(g / 30.4) + ' mesi' : (Math.round(g / 36.5) / 10) + ' anni';
  }
  /* i periodi del cliente, dal più recente. lavoro = il protocollo di cui aggiungere i fatti del lavoro */
  function periodi(c, lavoro){
    var clTratti = F('clTratti'), clSedute = F('clSedute'), clOggi = F('clOggi'), clData = F('clData');
    if(!c || !c.state || !clTratti || !clSedute) return [];
    var tratti = clTratti(c), sed = clSedute(c), oggi = clOggi ? clOggi() : new Date();
    var cd = clData || function(x){ return new Date(x); };
    var fatti = voci(c).filter(function(v){ return PERCORSO[v.tipo] || (lavoro && LAVORO[v.tipo] && v.proto === lavoro); });
    /* 12/12: protocollo scelto ma mai iniziato (nessuna seduta, quindi nessun tratto): un periodo solo, dal primo fatto a oggi,
       così i fatti che il quadro mostra ci sono anche nei Dettagli */
    var cp = F('csCurrentProto'), adesso = cp ? cp(c) : null;
    if(!tratti.length && fatti.length && adesso){
      var primo = fatti.reduce(function(m, v){ var d = cd(v.giorno); return d < m ? d : m; }, oggi);
      tratti = [{proto:adesso, da:primo, a:oggi}];
    }
    var per = tratti.map(function(t, i){
      var ult = i === tratti.length - 1, fine = ult ? new Date(oggi.getTime() + 864e5) : t.a;
      var dentro = sed.filter(function(s){ var d = cd(s.date); return s.proto === t.proto && d >= t.da && (ult ? d < fine : d <= fine); });   /* 14/12: la seduta del giorno del passaggio, nel protocollo di prima, conta (prima si perdeva) */
      var chi = {}; dentro.forEach(function(s){ if(s.pt) chi[s.pt] = (chi[s.pt] || 0) + 1; });
      return {i:i, proto:t.proto, da:t.da, a:ult ? oggi : t.a, ultimo:ult, sedute:dentro.length,
              chi:Object.keys(chi).sort(function(x, y){ return chi[y] - chi[x]; }).map(function(p){ return [p, chi[p]]; }), fatti:[]};
    });
    fatti.forEach(function(v){ var d = cd(v.giorno), dove = per[0]; per.forEach(function(p){ if(d >= p.da) dove = p; }); if(dove) dove.fatti.push(v); });
    return per.reverse();
  }
  /* un periodo: la riga di testa e, se aperto, i suoi fatti. Uguale in Dettagli e negli storici dei protocolli */
  function periodo(p, aperto, tutti, uscito){
    var chi = p.chi.map(function(x){ return x[0] + ' ' + x[1]; }).join(', '), f = p.fatti;
    var vis = tutti ? f : f.slice(0, FATTI_MAX);
    return '<div class="cd3-p' + (aperto ? ' aperto' : '') + (p.ultimo ? ' ora' : '') + '" style="--pc:' + (COLORE[p.proto] || '#8f9aa5') + '">'
      + '<button type="button" class="cd3-ph" data-cd-per="' + p.i + '"><i></i><b>' + esc(nomeP(p.proto)) + '</b>'
      + '<span class="cd3-q">' + giorno(p.da) + ' \u2192 ' + (p.ultimo ? (uscito ? 'uscito' : 'oggi') : giorno(p.a)) + '</span>'
      + '<span class="cd3-d">' + durata(p.da, p.a) + '</span>'
      + '<span class="cd3-s">' + (p.sedute ? p.sedute + (p.sedute === 1 ? ' seduta' : ' sedute') : 'nessuna seduta') + '</span>'
      + '<span class="cd3-c">' + esc(chi) + '</span>'
      + '<span class="cd3-f">' + (f.length ? f.length + (f.length === 1 ? ' fatto' : ' fatti') : '') + '</span></button>'
      + (aperto ? '<div class="cd3-fatti">' + (f.length ? vis.map(function(v){ return riga(v, false, null, true); }).join('')
          + (f.length > FATTI_MAX ? '<button type="button" class="sto-altri" data-cd-tutti="' + p.i + '">' + (tutti ? 'solo i pi\u00f9 recenti' : 'altri ' + (f.length - FATTI_MAX)) + '</button>' : '')
          : '<div class="sto-vuoto">Nessun fatto in questo periodo</div>') + '</div>' : '')
      + '</div>';
  }
  /* lo storico di un protocollo: il cliente (apre i Dettagli) e i periodi in quel protocollo */
  function protocollo(c, proto, stato){
    stato = stato || {};
    var uscito = !!(c && c.state && c.state.uscito);
    var h = '<div class="sto-box">';
    if(c && c.id){
      var di = ''; try{ var cs = F('clChiScheda'); if(cs) di = cs(c, proto) || ''; }catch(e){}
      h += '<button type="button" class="sto-cli" data-sto-dettagli title="Dettagli del cliente"><b>' + esc(c.id) + '</b><span>Dettagli \u203a</span></button>'
        + (di ? '<div class="sto-di">scheda di ' + esc(di) + '</div>' : '');
    }
    var per = periodi(c, proto).filter(function(p){ return p.proto === proto; });
    if(!per.length) return h + '<div class="sto-vuoto">' + esc(c ? 'Ancora niente in ' + nomeP(proto) : 'Nessun cliente') + '</div></div>';
    h += per.map(function(p, n){
      var ap = (p.i in (stato.aperti || {})) ? stato.aperti[p.i] : n === 0;
      return periodo(p, ap, (stato.tutti || {})[p.i], uscito);
    }).join('');
    return h + '</div>';
  }
  window.Storico = {periodi:periodi, periodo:periodo, protocollo:protocollo, giorno:giorno, durata:durata, apriDettagli:apriDettagli, FATTI_MAX:FATTI_MAX, PERCORSO:PERCORSO, LAVORO:LAVORO, seduta:seduta, voci:voci, html:html, monta:monta, riga:riga, segni:segni, testoSegno:testoSegno, pannello:pannello, stile:stile, cliente:clienteDaSandbox, NOME:NOME, COLORE:COLORE};
})();
