/* CONTROLLO DELLO SCHERMO (9/12/2026) — cosa si vede e cosa no, in qualunque momento.
   Si esegue nella Sandbox e, per le cornici visibili (Open, Self, Load, Move), dentro ognuna con il suo spazio.
   Restituisce l'elenco dei problemi, ognuno con tipo, dove e cosa. I limiti sono scelte, non misure:
     FONT_MIN 8px (sotto non si legge a metà monitor), TASTO_MIN 18px (sotto non si prende col mouse). */
(function(){
  var FONT_MIN = window.__FONT_MIN || 8, TASTO_MIN = window.__TASTO_MIN || 18;   /* sul telefono le prove li alzano (test_telefono.py) */
  var PAGINE = ['login-splash', 'ingresso', 'proto-select', 'cs', 'duo-screen', 'load-screen', 'ore-screen', 'riu-screen', 'ese-screen', 'rfp-screen', 'cd-screen', 'nc-velo', 'ps-velo', 'admin-modal', 'admin-client-detail'];
  var FINESTRE = ['#admin-pw-modal.open', '#admin-client-detail.open', '#admin-modal.open', '#nc-velo.si', '#ps-velo.si',
                  '#rf-modal.open', '#ese-screen:not(.off)', '#rfp-screen:not(.off)', '#cd-screen:not(.off)'];

  function nome(e){
    var s = e.tagName.toLowerCase();
    if(e.id) s += '#' + e.id;
    else if(e.className && typeof e.className === 'string') s += '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.');
    var t = (e.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 40);
    return s + (t ? ' "' + t + '"' : '');
  }
  function visibile(e, w){
    if(!e.getClientRects().length) return false;
    var cs = w.getComputedStyle(e);
    if(cs.visibility === 'hidden' || cs.display === 'none') return false;
    for(var x = e; x && x.nodeType === 1; x = x.parentElement){ var c = w.getComputedStyle(x); if(+c.opacity < 0.05) return false; }
    var r = e.getBoundingClientRect(); return r.width > 0.5 && r.height > 0.5;
  }
  /* il rettangolo che si vede davvero: tagliato da chi ha overflow nascosto o a scorrimento */
  function visto(e, w){
    var r = e.getBoundingClientRect(), a = {l:r.left, t:r.top, r:r.right, b:r.bottom};
    for(var x = e.parentElement; x && x !== w.document.documentElement; x = x.parentElement){
      var c = w.getComputedStyle(x);
      if(c.overflowX !== 'visible' || c.overflowY !== 'visible' || c.contain.indexOf('paint') >= 0){
        var q = x.getBoundingClientRect();
        if(c.overflowX !== 'visible'){ a.l = Math.max(a.l, q.left); a.r = Math.min(a.r, q.right); }
        if(c.overflowY !== 'visible'){ a.t = Math.max(a.t, q.top); a.b = Math.min(a.b, q.bottom); }
      }
      if(c.position === 'fixed') break;
    }
    return a;
  }
  /* lo strato attivo: quello che sta sopra a tutto al centro della zona sotto la barra (una pagina o una finestra),
     più la barra in alto che resta sempre usabile. Quello che sta sotto non si usa e non si controlla. */
  function strato(doc){
    var aperte = FINESTRE.map(function(s){ return doc.querySelector(s); }).filter(Boolean);
    return aperte.length ? aperte.slice(-1) : [doc.body];
  }
  /* il figlio di body che contiene un elemento: una pagina, una finestra, una colonna */
  function radice(e, doc){ while(e && e.parentElement && e.parentElement !== doc.body) e = e.parentElement; return e; }
  /* un elemento che sta sotto un'altra pagina intera (Protocolli sotto Open, per esempio) non si vede e non si controlla */
  function sottoUnaPagina(e, a, doc, W, H){
    var x = (Math.max(a.l, 0) + Math.min(a.r, W)) / 2, y = (Math.max(a.t, 0) + Math.min(a.b, H)) / 2;
    var su = doc.elementFromPoint(x, y); if(!su) return false;
    var r1 = radice(su, doc), r2 = radice(e, doc); if(!r1 || r1 === r2 || r1 === doc.body) return false;
    /* sta sopra come pagina: una pagina della Sandbox, o un velo fisso che copre gran parte dello schermo (la domanda della seduta in Load) */
    var pos = doc.defaultView.getComputedStyle(r1).position;
    if(PAGINE.indexOf(r1.id) < 0 && pos !== 'fixed') return false;
    var q = r1.getBoundingClientRect();
    return (Math.min(q.right, W) - Math.max(q.left, 0)) * (Math.min(q.bottom, H) - Math.max(q.top, 0)) >= 0.6 * W * H;
  }
  /* lo storico a scomparsa, aperto, copre la pagina apposta: quello che c'è sotto non conta */
  function pannello(e){ return e.closest && e.closest('#tl-panel, #grid-tl-panel'); }
  function sopraApposta(su, e){ return !!pannello(su) && !pannello(e); }
  function controlla(w, cornice){
    var doc = w.document, W = w.innerWidth, H = w.innerHeight, out = [];
    function p(tipo, e, cosa){ out.push({tipo:tipo, dove:(cornice ? cornice + ' ' : '') + nome(e), cosa:cosa || ''}); }
    var se = doc.scrollingElement || doc.documentElement;
    if(se.scrollWidth > W + 1) out.push({tipo:'scorre di lato', dove:cornice || 'pagina', cosa:se.scrollWidth + ' > ' + W});
    var radici = strato(doc), barra = doc.getElementById('main-header');
    var tutti = [];
    radici.concat(barra && radici[0] !== doc.body && !radici[0].contains(barra) ? [barra] : []).forEach(function(r){ tutti = tutti.concat([].slice.call(r.querySelectorAll('*'))); });
    var testi = [];
    tutti.forEach(function(e){
      if(e.closest('svg') || e.tagName === 'SCRIPT' || e.tagName === 'STYLE' || e.tagName === 'IFRAME' || e.tagName === 'OPTION') return;
      if(!visibile(e, w)) return;
      var a = visto(e, w);
      if(a.r - a.l < 1 || a.b - a.t < 1) return;                    /* scorso via dentro un contenitore: non è un problema */
      if(a.r <= 0 || a.l >= W || a.b <= 0 || a.t >= H) return;       /* tutto fuori: è una colonna a scomparsa o sta più in basso */
      if(sottoUnaPagina(e, a, doc, W, H)) return;
      var r = e.getBoundingClientRect(), cs = w.getComputedStyle(e);
      var proprio = [].some.call(e.childNodes, function(n){ return n.nodeType === 3 && n.textContent.trim(); });
      var tasto = e.matches('button, a[href], input:not([type=hidden]), select, textarea, [role=button]');
      /* esce dallo schermo di lato, solo in parte */
      if((tasto || proprio) && (r.left < -1 || r.right > W + 1) && a.r - a.l < r.width - 2 && (a.l <= 0.5 || a.r >= W - 0.5))
        p('esce di lato', e, Math.round(r.left) + '..' + Math.round(r.right) + ' su ' + W);
      /* le scritte di sfondo (numeri grandi quasi trasparenti) non sono testo da leggere */
      var col = cs.color.match(/rgba?\(([^)]+)\)/), alfa = col && col[1].split(',').length === 4 ? +col[1].split(',')[3] : 1;
      if(proprio && alfa < 0.2) proprio = false;
      if(proprio && parseFloat(cs.fontSize) === 0) proprio = false;   /* testo spento apposta (al suo posto c'è un segno) */
      if(proprio){
        var fs = parseFloat(cs.fontSize);
        if(fs < FONT_MIN) p('testo piccolo', e, fs + 'px');
        /* tagliato senza i puntini */
        if(e.scrollWidth > e.clientWidth + 2 && e.clientWidth > 0 && cs.overflowX !== 'visible' && cs.textOverflow !== 'ellipsis' && cs.whiteSpace === 'nowrap')
          p('testo tagliato', e, e.scrollWidth + ' > ' + e.clientWidth);
        if(a.r - a.l < r.width - 2 && cs.textOverflow !== 'ellipsis' && r.width > 4 && !e.closest('.cd3-fatti, .sto-box, [style*="overflow"]'))
          p('testo nascosto in parte', e, Math.round(a.r - a.l) + ' di ' + Math.round(r.width));
        /* per le sovrapposizioni conta dove sta la scritta, non la scatola (una colonna del mese è alta quanto la timeline) */
        var rg = doc.createRange(); rg.selectNodeContents(e); var tr = rg.getBoundingClientRect();
        testi.push({e:e, a:{l:Math.max(a.l, tr.left), t:Math.max(a.t, tr.top), r:Math.min(a.r, tr.right), b:Math.min(a.b, tr.bottom)}});
      }
      if(tasto && !e.disabled && e.offsetParent){
        if(r.width < TASTO_MIN && r.height < TASTO_MIN && !e.matches('input[type=checkbox], input[type=radio]')) p('tasto piccolo', e, Math.round(r.width) + 'x' + Math.round(r.height));
        /* coperto da qualcos'altro nel suo centro (si vede ma non si prende) */
        var cx = (Math.max(a.l, 0) + Math.min(a.r, W)) / 2, cy = (Math.max(a.t, 0) + Math.min(a.b, H)) / 2;
        var su = doc.elementFromPoint(cx, cy);
        if(su && sopraApposta(su, e)) su = null;
        if(su && su !== e && !e.contains(su) && !su.contains(e) && !(e.tagName === 'LABEL' && e.control === su)){
          var lab = su.closest && su.closest('label'); if(!(lab && lab.contains(e))) p('tasto coperto', e, 'sopra: ' + nome(su));
        }
      }
    });
    /* una scritta coperta da un'altra cosa nel suo centro (un tasto, un riquadro): si vede male o non si vede */
    testi.forEach(function(x){
      var a = x.a; if(a.r - a.l < 2 || a.b - a.t < 2) return;
      var su3 = doc.elementFromPoint((a.l + a.r) / 2, (a.t + a.b) / 2);
      if(x.e.closest('#grid-table, .grid-readonly-table')) return;   /* nel foglio di Grid il testo lungo passa sulle celle vuote accanto, come in un foglio di calcolo */
      if(su3 && su3 !== x.e && !x.e.contains(su3) && !su3.contains(x.e) && !sopraApposta(su3, x.e)) p('testo coperto', x.e, 'sopra: ' + nome(su3));
    });
    /* testi uno sopra l'altro */
    for(var i = 0; i < testi.length; i++) for(var j = i + 1; j < testi.length; j++){
      var A = testi[i], B = testi[j];
      if(A.e.contains(B.e) || B.e.contains(A.e)) continue;
      if(!!pannello(A.e) !== !!pannello(B.e)) continue;   /* lo storico aperto sta sopra la pagina apposta */
      var ox = Math.min(A.a.r, B.a.r) - Math.max(A.a.l, B.a.l), oy = Math.min(A.a.b, B.a.b) - Math.max(A.a.t, B.a.t);
      if(ox > 3 && oy > 3){
        /* conta solo se l'uno copre davvero l'altro (sono visti entrambi in quel punto) */
        var mx = (Math.max(A.a.l, B.a.l) + Math.min(A.a.r, B.a.r)) / 2, my = (Math.max(A.a.t, B.a.t) + Math.min(A.a.b, B.a.b)) / 2;
        var su2 = doc.elementFromPoint(mx, my);
        if(su2 && (A.e.contains(su2) || B.e.contains(su2) || su2.contains(A.e) || su2.contains(B.e))) p('testi sovrapposti', A.e, 'con ' + nome(B.e));
      }
    }
    return out;
  }
  window.__controlla = controlla;
  window.__controllaSchermo = function(){
    var out = controlla(window, '');
    /* le cornici visibili: Open (una o due colonne), Self, Load, Move */
    var su = strato(document)[0];
    [].forEach.call(document.querySelectorAll('iframe'), function(f){
      if(!visibile(f, window) || !su.contains(f)) return;
      var fr = f.getBoundingClientRect(); if(sottoUnaPagina(f, {l:fr.left, t:fr.top, r:fr.right, b:fr.bottom}, document, innerWidth, innerHeight)) return;   /* solo le cornici dello strato attivo: sotto una finestra non si usano */
      var r = f.getBoundingClientRect(); if(r.width < 50 || r.height < 50) return;
      try{ var w = f.contentWindow; if(!w || !w.document || !w.document.body) return;
           out = out.concat(controlla(w, '[' + (f.id || f.name || 'cornice') + ']')); }catch(e){}
    });
    return out;
  };
})();
