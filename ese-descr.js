/* LA DESCRIZIONE DELL'ESERCIZIO, passando col mouse sul suo nome.
   Una cosa sola per tutta la Sandbox (Open, Self, Load, Move): la descrizione è quella scritta nella pagina Esercizi,
   con le sue modifiche salvate. Se per quell'esercizio lì non c'è scritto niente, non esce niente.
   Ogni pagina dice solo dove stanno i suoi nomi:  EseDescr.attacca('selettore dei nomi'). */
window.EseDescr = (function(){
  var MAPPA = null, inCorso = null, SEL = [], tip = null, timer = null, sopra = null;
  function norm(x){ return String(x || '').toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, ''); }
  function carica(){
    if(MAPPA) return Promise.resolve(MAPPA);
    if(inCorso) return inCorso;
    inCorso = fetch('esercizi.html').then(function(r){ return r.text(); }).then(function(t){
      var m = {};
      var a = t.indexOf('var R0 = '), f = t.indexOf('\n', a);
      var R0 = JSON.parse(t.slice(a + 9, f).trim().replace(/;$/, ''));
      var salv = {ts:0, MOD:{}, ADD:[]};
      var s = t.match(/<script type="application\/json" id="salvati">([\s\S]*?)<\/script>/);
      if(s){ try{ salv = JSON.parse(s[1]); }catch(e){} }
      var loc = null; try{ loc = JSON.parse(localStorage.getItem('esercizi-flow-stato') || 'null'); }catch(e){}
      var st = (loc && loc.ts > salv.ts) ? loc : salv, MOD = st.MOD || {};
      R0.concat(st.ADD || []).forEach(function(r){
        if(!r || !r.nome) return;
        var d = (MOD[r.nome] && ('desc' in MOD[r.nome])) ? MOD[r.nome].desc : r.desc;
        d = String(d || '').trim();
        if(d) m[norm(r.nome)] = d;
      });
      MAPPA = m; return m;
    }).catch(function(){ MAPPA = {}; return MAPPA; });
    return inCorso;
  }
  function nomeDi(el){
    var c = el.cloneNode(true);
    [].forEach.call(c.querySelectorAll('i, b, em, button, svg'), function(x){ x.remove(); });
    return c.textContent.trim();
  }
  function nascondi(){ if(timer){ clearTimeout(timer); timer = null; } sopra = null; if(tip) tip.style.display = 'none'; }
  function mostra(el, testo){
    if(!tip){
      var st = document.createElement('style');
      st.textContent = '#ese-tip{position:fixed;z-index:20000;display:none;max-width:340px;box-sizing:border-box;padding:10px 13px;background:#14120e;'
        + 'border:1px solid rgba(212,168,74,.55);border-radius:3px;box-shadow:0 8px 24px rgba(0,0,0,.6);pointer-events:none;'
        + 'font-family:inherit;font-size:14px;font-weight:400;line-height:1.45;letter-spacing:0;text-transform:none;text-shadow:none;color:rgba(240,235,222,.98);white-space:normal;}';
      document.head.appendChild(st);
      tip = document.createElement('div'); tip.id = 'ese-tip'; document.body.appendChild(tip);
    }
    tip.textContent = testo;
    tip.style.display = 'block';
    tip.style.maxWidth = Math.min(340, window.innerWidth - 16) + 'px';
    var r = el.getBoundingClientRect(), t = tip.getBoundingClientRect();
    var x = Math.max(8, Math.min(r.left, window.innerWidth - t.width - 8));
    var y = r.bottom + 8;
    if(y + t.height > window.innerHeight - 8) y = Math.max(8, r.top - t.height - 8);   /* sotto non c'è posto: sopra */
    tip.style.left = Math.round(x) + 'px'; tip.style.top = Math.round(y) + 'px';
  }
  document.addEventListener('mouseover', function(e){
    if(!SEL.length || !e.target.closest) return;
    var el = e.target.closest(SEL.join(','));
    if(el === sopra) return;
    nascondi();
    if(!el) return;
    sopra = el;
    timer = setTimeout(function(){
      timer = null;
      carica().then(function(m){
        if(sopra !== el || !document.contains(el)) return;
        var d = m[norm(nomeDi(el))];
        if(d) mostra(el, d);
      });
    }, 280);
  });
  document.addEventListener('mouseout', function(e){
    if(!sopra) return;
    var verso = e.relatedTarget;
    if(verso && sopra.contains(verso)) return;
    nascondi();
  });
  ['scroll', 'mousedown', 'keydown'].forEach(function(t){ window.addEventListener(t, nascondi, true); });
  return { attacca:function(s){ if(SEL.indexOf(s) === -1) SEL.push(s); carica(); }, di:function(n){ return MAPPA ? (MAPPA[norm(n)] || '') : ''; }, pronta:carica };
})();
