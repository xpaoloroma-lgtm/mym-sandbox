/* LA DESCRIZIONE DELL'ESERCIZIO, passando col mouse sul suo nome.
   Una cosa sola per tutta la Sandbox (Open, Self, Load, Move): la descrizione è quella scritta nella pagina Esercizi,
   con le sue modifiche salvate. Se per quell'esercizio lì non c'è scritto niente, non esce niente.
   Ogni pagina dice solo dove stanno i suoi nomi:  EseDescr.attacca('selettore dei nomi'). */
window.EseDescr = (function(){
  var MAPPA = null, ESE = {}, inCorso = null, SEL = [], tip = null, timer = null, sopra = null;
  /* NOTE DI ESEMPIO, SOLO CON I CLIENTI FINTI (demo). Inventate per poter vedere il riquadro che esce: non sono le descrizioni vere.
     Valgono solo dove nella pagina Esercizi non c'è scritto niente; con i clienti veri non compaiono mai. */
  var ESEMPI = {
    'Air Squat':'piedi larghi come le spalle, scende fin dove la schiena resta dritta',
    'Goblet Squat':'kettlebell al petto, gomiti stretti, ginocchia in linea con i piedi',
    'Reverse Lunge':'passo indietro lungo, il ginocchio dietro sfiora terra, busto alto',
    'Walked Lunge':'affondi in camminata, passo lungo, spinta sul tallone davanti',
    'Surrender':'mani dietro la testa, scende in ginocchio una gamba alla volta e risale',
    'TRX Lunge':'piede dietro nel TRX, scende piano, il ginocchio davanti non supera la punta',
    'Box Step Up':'sale sul box spingendo solo con la gamba sopra, scende controllato',
    'Hip Thrust':'schiena sulla panca, spinge il bacino in alto, pausa di un secondo in cima',
    'Wall Sit':'schiena al muro, ginocchia a 90 gradi, tiene la posizione',
    'Hip Bridge':'supino, piedi vicini ai glutei, solleva il bacino senza inarcare',
    'Deep Split':'affondo fermo e profondo, scende lento, il tallone davanti resta a terra',
    'Box Squat':'si siede sul box senza lasciarsi cadere, risale senza slancio',
    'Slam':'palla sopra la testa, la sbatte a terra con tutto il corpo',
    'Sled Push':'braccia tese sulla slitta, passi corti e veloci, schiena piatta',
    'Burpees':'giù in plank, petto a terra, su con un salto',
    'Ground to Stand':'da sdraiato a in piedi, come viene meglio, senza fretta',
    'Jumping Jack':'apre e chiude gambe e braccia insieme, ritmo costante',
    'Battlerope':'onde alternate con le corde, ginocchia morbide, busto fermo',
    'Bear Walk':'a quattro zampe con le ginocchia staccate da terra, passi piccoli',
    'Inchworm':'cammina con le mani fino al plank e torna, gambe più tese che può',
    'KB Swing':'spinta dalle anche, braccia rilassate, il kettlebell arriva all\u2019altezza del petto',
    'Deep Split Row':'in affondo profondo, rema con il braccio opposto alla gamba davanti',
    'Thruster':'squat con il peso alle spalle, risalendo lo spinge sopra la testa',
    'Climber':'in plank, porta le ginocchia al petto alternate e veloci',
    'Frogger':'in plank, salta con i piedi all\u2019esterno delle mani e torna indietro',
    'Farmer Carry':'cammina con due pesi ai fianchi, spalle basse, passo normale',
    'Suitcase Walk':'cammina con un peso solo, senza piegarsi di lato',
    'Halo':'gira il kettlebell intorno alla testa, gomiti stretti, busto fermo',
    'Plank':'gomiti sotto le spalle, corpo in linea, non lascia cadere il bacino',
    'Knee Plank':'come il plank ma con le ginocchia a terra',
    'Plank to Touch':'in plank alto, tocca la spalla opposta senza ruotare il bacino',
    'Paloff Press':'elastico di lato, spinge le mani avanti e resiste alla rotazione',
    'Renegade':'plank sui manubri, rema un braccio alla volta senza ruotare',
    'Deadbug':'supino, allunga braccio e gamba opposti, la schiena resta a terra',
    'Rollout':'in ginocchio con la ruota, va avanti finché tiene la schiena, poi torna',
    'Hug & Walk':'abbraccia il sacco al petto e cammina, busto alto',
    'Crunch':'stacca solo le spalle da terra, mento lontano dal petto',
    'Russian Twist':'seduto con il busto inclinato, ruota da un lato all\u2019altro',
    'Cable Row':'tira il cavo all\u2019ombelico, spalle basse, petto aperto',
    'TRX Row':'corpo in linea, tira il petto alle mani, più si inclina più è duro',
    'Gorilla Row':'in posizione di stacco, rema due kettlebell alternati',
    'Cable Pull Down':'tira la sbarra al petto, gomiti verso i fianchi',
    'Australian':'sotto la sbarra bassa, corpo teso, tira il petto alla sbarra',
    'Easy Australian':'come l\u2019Australian ma con le ginocchia piegate',
    'Rack Push Up':'piegamenti con le mani sulla sbarra del rack, corpo in linea',
    'Knee Push Up':'piegamenti con le ginocchia a terra, petto fino a terra',
    'Push Up':'mani poco più larghe delle spalle, corpo in linea, petto a terra',
    'Bench Push Up':'piegamenti con le mani sulla panca',
    'Seated Press':'seduto, spinge i manubri sopra la testa senza inarcare la schiena',
    'Press':'in piedi, spinge il peso sopra la testa, glutei e addome stretti',
    'Run':'corsa a ritmo costante, deve riuscire a dire una frase',
    'Walk':'camminata svelta, braccia che accompagnano',
    'Bike':'pedalata continua, resistenza che permette di parlare',
    'Rower':'spinge di gambe, poi tira con le braccia; ritorno lento'
  };
  function inDemo(){
    try{ if(window.MYM_DEMO) return true; }catch(e){}
    try{ if(window.parent && window.parent !== window && window.parent.MYM_DEMO) return true; }catch(e){}
    try{ if(window.top && window.top !== window && window.top.MYM_DEMO) return true; }catch(e){}
    return false;
  }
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
      ESE = {}; if(inDemo()){ Object.keys(ESEMPI).forEach(function(k){ if(!m[norm(k)]) ESE[norm(k)] = ESEMPI[k]; }); }
      MAPPA = m; return m;
    }).catch(function(){ MAPPA = {}; ESE = {}; if(inDemo()){ Object.keys(ESEMPI).forEach(function(k){ ESE[norm(k)] = ESEMPI[k]; }); } return MAPPA; });
    return inCorso;
  }
  function nomeDi(el){
    var c = el.cloneNode(true);
    [].forEach.call(c.querySelectorAll('i, b, em, button, svg'), function(x){ x.remove(); });
    return c.textContent.trim();
  }
  function nascondi(){ if(timer){ clearTimeout(timer); timer = null; } sopra = null; if(tip) tip.style.display = 'none'; }
  function mostra(el, testo, esempio){
    if(!tip){
      var st = document.createElement('style');
      st.textContent = '#ese-tip{position:fixed;z-index:20000;display:none;max-width:340px;box-sizing:border-box;padding:10px 13px;background:#14120e;'
        + 'border:1px solid rgba(212,168,74,.55);border-radius:3px;box-shadow:0 8px 24px rgba(0,0,0,.6);pointer-events:none;'
        + 'font-family:inherit;font-size:14px;font-weight:400;line-height:1.45;letter-spacing:0;text-transform:none;text-shadow:none;color:rgba(240,235,222,.98);white-space:normal;}'
        + '#ese-tip i{display:block;margin-top:6px;font-style:normal;font-size:9px;letter-spacing:1.5px;text-transform:uppercase;color:rgba(200,214,228,.5);}';
      document.head.appendChild(st);
      tip = document.createElement('div'); tip.id = 'ese-tip'; document.body.appendChild(tip);
    }
    tip.textContent = testo;
    if(esempio){ var e = document.createElement('i'); e.textContent = 'nota di esempio'; tip.appendChild(e); }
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
        var k = norm(nomeDi(el)), d = m[k];
        if(d) mostra(el, d); else if(ESE[k]) mostra(el, ESE[k], true);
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
  return { attacca:function(s){ if(SEL.indexOf(s) === -1) SEL.push(s); carica(); }, di:function(n){ return MAPPA ? (MAPPA[norm(n)] || ESE[norm(n)] || '') : ''; }, pronta:carica };
})();
