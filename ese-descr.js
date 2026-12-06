/* LA DESCRIZIONE E IL FILMATO DELL'ESERCIZIO, passando col mouse sul suo nome.
   Nel riquadro che esce c'è la descrizione e, se l'esercizio ha un filmato, il tasto per vederlo: il filmato si apre a tutto schermo
   sopra la pagina (anche quando la pagina sta dentro una cornice, come Open a due clienti), e si chiude con la X, con Esc o cliccando fuori.
   Il riquadro resta aperto mentre il mouse ci va sopra: sparisce solo quando il mouse lascia sia il nome sia il riquadro.
   Una cosa sola per tutta la Sandbox (Open, Self, Load, Move): la descrizione è quella scritta nella pagina Esercizi,
   con le sue modifiche salvate. Se per quell'esercizio lì non c'è scritto niente, non esce niente.
   DOVE VALE: DAPPERTUTTO, DA SOLO. Non serve dire al sistema dove stanno i nomi: passando col mouse su una scritta,
   se quella scritta è il nome di un esercizio che ha qualcosa da mostrare (descrizione, filmato o nota di esempio), il riquadro esce.
   Vale quindi per le card, gli elenchi di scelta, lo storico, e per ogni pagina o riquadro aggiunto in futuro, senza toccare niente:
   basta che la pagina carichi questo file. Restano fuori solo i campi dove si scrive, i menu a tendina e la testata.
   (EseDescr.attacca('selettore') esiste ancora, per i posti dove il nome sta dentro un elemento con altro testo attorno.) */
window.EseDescr = (function(){
  var MAPPA = null, VIDEO = {}, ESE = {}, inCorso = null, SEL = [], tip = null, timer = null, sopra = null, via = null, nomeAperto = '';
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
    'Rower':'spinge di gambe, poi tira con le braccia; ritorno lento',
    'Skill Climber': 'passo regolare, busto alto, senza appoggiarsi ai manici',
    'Uphill Walk': 'camminata in salita a passo costante, respiro sotto controllo',
    'Step (tempo)': 'sale e scende a ritmo fisso per tutta la durata',
    'Step (slow)': 'salita lenta e controllata, tutto il piede sullo step',
    'Burpees Step-Out': 'burpee senza salto: un piede alla volta indietro e avanti',
    'Up & Down': 'va a terra e si rialza, a ritmo costante',
    'Knee Plank to Touch': 'plank sulle ginocchia, tocca la spalla opposta senza ruotare il bacino',
    'Cable Standing Low Row': 'in piedi, tira il cavo basso al fianco, scapole indietro',
    'TRX Jack Knife': 'piedi nelle maniglie, porta le ginocchia al petto e torna in plank',
    'Vertical Traction': 'tirata dall\'alto, gomiti verso i fianchi, busto fermo',
    'Renegade Push Up': 'mani sui manubri: un piegamento, poi una tirata per lato',
    'Sandbag Press': 'spinta della sandbag sopra la testa, addome tenuto',
    'Sandbag V-Push': 'spinta della sandbag in avanti e in alto, gambe stabili',
    'Ball Shot': 'lancio della palla contro il muro, riceve e riparte',
    'Heavy Ball Shot': 'come il ball shot, con la palla pesante e ritmo più lento',
    'Loaded Lunge': 'affondo con il carico, ginocchio dietro vicino a terra',
    'Skill Power Walk': 'camminata spinta contro la resistenza, passi lunghi',
    'Skierg': 'tirata delle maniglie dall\'alto al fianco, ritmo regolare',
    'Landmine Twister': 'bilanciere a braccia tese, da un fianco all\'altro senza muovere il bacino',
    'Fitball Rollout': 'avambracci sulla fitball, la allontana e la riporta tenendo l\'addome',
    'Skill Back Walk': 'camminata all\'indietro, passi corti e controllati',
    'Fitball Wall Squat': 'fitball tra schiena e muro, scende fino a 90 gradi',
    'Sit Up': 'da sdraiato a seduto, piedi a terra, senza tirare il collo',
    'Rack Squat': 'squat con il bilanciere dal rack, scende sotto controllo',
    'Easy Up & Down': 'va a terra e si rialza con l\'appoggio, senza fretta',
    'Prone SRT': 'da prono si rialza in piedi, sequenza sempre uguale',
    'Sandbag Bent Over Row': 'busto inclinato, tira la sandbag all\'ombelico',
    'Reaper': 'movimento continuo, ritmo costante per tutta la stazione',
    'Spider Rack Push Up': 'piegamento al rack portando un ginocchio verso il gomito',
    'Half/Half Push Up': 'mezza discesa, pausa, poi discesa completa e spinta',
    '3 Impulse Squat': 'in basso fa tre piccoli rimbalzi, poi risale',
    'Standing Bike': 'pedalata in piedi sui pedali, ritmo sostenuto',
    'Skierg (Sprint)': 'tirate veloci e complete, tutto il tempo della stazione',
    'BBJ': 'ritmo costante, atterraggio morbido',
    'Rower Seat Plank': 'plank con i piedi sul sedile del vogatore, bacino fermo',
    'Rower Seat Spider Plank': 'piedi sul sedile, porta un ginocchio alla volta verso il gomito',
    'Rower Seat Body Saw': 'piedi sul sedile, scivola avanti e indietro tenendo il plank',
    'Jack Knife Rower Seat': 'piedi sul sedile, porta le ginocchia al petto e torna in plank',
    'Piledriver Squat': 'squat con il landmine tra le gambe, busto alto',
    'Cable Lift': 'tira il cavo dal basso verso l\'alto in diagonale, bacino fermo'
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
        var l = (MOD[r.nome] && ('link' in MOD[r.nome])) ? MOD[r.nome].link : r.link;      /* filmato: solo indirizzi veri */
        l = String(l || '').trim();
        if(/^https?:\/\//i.test(l)) VIDEO[norm(r.nome)] = l;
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
  function nascondi(){ if(timer){ clearTimeout(timer); timer = null; } if(via){ clearTimeout(via); via = null; } sopra = null; if(tip) tip.style.display = 'none'; }
  function trattieni(){ if(via){ clearTimeout(via); via = null; } }
  function nascondiTra(){ trattieni(); via = setTimeout(function(){ via = null; nascondi(); }, 260); }     /* il tempo di portare il mouse dal nome al riquadro */
  function mostra(el, testo, esempio, video){
    if(!tip){
      var st = document.createElement('style');
      st.textContent = '#ese-tip{position:fixed;z-index:20000;display:none;max-width:340px;min-width:150px;box-sizing:border-box;padding:10px 13px;background:#14120e;'
        + 'border:1px solid rgba(212,168,74,.55);border-radius:3px;box-shadow:0 8px 24px rgba(0,0,0,.6);'
        + 'font-family:inherit;font-size:14px;font-weight:400;line-height:1.45;letter-spacing:0;text-transform:none;text-shadow:none;color:rgba(240,235,222,.98);white-space:normal;text-align:left;cursor:default;}'
        + '#ese-tip::before{content:"";position:absolute;left:0;right:0;top:-10px;height:10px;}#ese-tip.su::before{top:auto;bottom:-10px;}#ese-tip.lato::before{top:0;bottom:0;left:-14px;right:auto;width:14px;height:auto;}'     /* ponte: tra nome e riquadro il mouse non cade nel vuoto */
        + '#ese-tip .et-n{font-size:9px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:rgba(200,214,228,.6);}'
        + '#ese-tip i{display:block;margin-top:6px;font-style:normal;font-size:9px;letter-spacing:1.5px;text-transform:uppercase;color:rgba(200,214,228,.5);}'
        + '#ese-tip .et-v{all:unset;box-sizing:border-box;display:flex;align-items:center;gap:9px;margin-top:10px;height:30px;padding:0 12px 0 10px;border:1px solid rgba(212,168,74,.6);border-radius:3px;'
        + 'font-family:inherit;font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#f0d28c;background:rgba(212,168,74,.1);cursor:pointer;}'
        + '#ese-tip .et-v:first-child, #ese-tip .et-n + .et-v{margin-top:8px;}'
        + '#ese-tip .et-v b{font-size:11px;font-weight:400;}#ese-tip .et-v:hover{background:rgba(212,168,74,.3);color:#fff;}';
      document.head.appendChild(st);
      tip = document.createElement('div'); tip.id = 'ese-tip'; document.body.appendChild(tip);
      tip.addEventListener('mouseenter', trattieni);
      tip.addEventListener('mouseleave', nascondiTra);
      tip.addEventListener('mousedown', function(e){ e.stopPropagation(); }, true);
      tip.addEventListener('click', function(e){ var b = e.target.closest('.et-v'); if(!b) return; e.preventDefault(); e.stopPropagation(); var u = b.getAttribute('data-u'), n = nomeAperto; nascondi(); filmato(u, n); });
    }
    tip.textContent = ''; nomeAperto = nomeDi(el);
    if(testo){ var d = document.createElement('div'); d.textContent = testo; tip.appendChild(d); }
    else { var n = document.createElement('div'); n.className = 'et-n'; n.textContent = nomeAperto; tip.appendChild(n); }
    if(esempio){ var e = document.createElement('i'); e.textContent = 'nota di esempio'; tip.appendChild(e); }
    if(video){ var v = document.createElement('button'); v.type = 'button'; v.className = 'et-v'; v.setAttribute('data-u', video); v.innerHTML = '<b>▶</b>Video'; tip.appendChild(v); }
    tip.style.display = 'block';
    tip.style.maxWidth = Math.min(340, window.innerWidth - 16) + 'px';
    var r = el.getBoundingClientRect(), t = tip.getBoundingClientRect();
    try{ var rg = document.createRange(); rg.selectNodeContents(el); var rr = rg.getBoundingClientRect(); if(rr.width > 0 && rr.height > 0) r = rr; }catch(e){}   /* misura la scritta, non la casella che la contiene */
    var x, y, su = false, lato = false;
    /* di fianco no se coprirebbe un tasto della stessa cella (es. "cambia esercizio" sul bordo destro in Open, "ipertrofia" in Load) */
    function copreTasti(x0, y0){
      var c = el.closest('.scheda-slot, .row, .srow, .block, .slotbox'); if(!c) return false;
      return [].some.call(c.querySelectorAll('button, [data-mv]'), function(b){
        if(el.contains(b) || b.contains(el)) return false;
        var q = b.getBoundingClientRect(); if(!q.width) return false;
        return q.left < x0 + t.width && q.right > x0 && q.top < y0 + t.height && q.bottom > y0;
      });
    }
    var yLato = Math.max(8, Math.min(r.top - 4, window.innerHeight - t.height - 8));
    if(r.right + 12 + t.width <= window.innerWidth - 8 && !copreTasti(r.right + 12, yLato)){   /* di fianco: non copre quello che sta sotto */
      lato = true; x = r.right + 12; y = Math.max(8, Math.min(r.top - 4, window.innerHeight - t.height - 8));
    } else {
      x = Math.max(8, Math.min(r.left, window.innerWidth - t.width - 8)); y = r.bottom + 8;
      if(y + t.height > window.innerHeight - 8){ y = Math.max(8, r.top - t.height - 8); su = true; }   /* sotto non c'è posto: sopra */
    }
    tip.classList.toggle('su', su); tip.classList.toggle('lato', lato);
    tip.style.left = Math.round(x) + 'px'; tip.style.top = Math.round(y) + 'px';
  }
  /* IL FILMATO, a tutto schermo sopra la pagina più esterna (così copre anche la testata e l'altra colonna di Open). */
  function filmato(url, nome){
    var W = window; try{ if(window.top && window.top.document && window.top.document.body) W = window.top; }catch(e){ W = window; }
    var D = W.document, vecchio = D.getElementById('ese-video'); if(vecchio) vecchio.remove();
    if(!D.getElementById('ese-video-css')){
      var st = D.createElement('style'); st.id = 'ese-video-css';
      st.textContent = '#ese-video{position:fixed;inset:0;z-index:2147483000;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:14px;box-sizing:border-box;background:rgba(4,4,3,.94);visibility:visible;}'
        + '#ese-video .ev-t{display:flex;align-items:center;gap:14px;width:min(100%, calc((100vh - 84px) * 16 / 9));font-family:inherit;}'
        + '#ese-video .ev-n{flex:1 1 auto;min-width:0;font-size:15px;font-weight:600;letter-spacing:.3px;color:rgba(240,235,222,.98);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}'
        + '#ese-video .ev-b{all:unset;box-sizing:border-box;flex:none;display:flex;align-items:center;justify-content:center;width:34px;height:34px;border:1px solid rgba(180,195,210,.3);border-radius:3px;font-size:15px;color:rgba(220,230,240,.85);cursor:pointer;text-decoration:none;}'
        + '#ese-video .ev-b:hover{border-color:rgba(212,168,74,.8);color:#fff;background:rgba(212,168,74,.2);}'
        + '#ese-video .ev-q{width:min(100%, calc((100vh - 84px) * 16 / 9));aspect-ratio:16 / 9;max-height:calc(100vh - 84px);background:#000;border:1px solid rgba(212,168,74,.4);border-radius:3px;overflow:hidden;}'
        + '#ese-video iframe{display:block;width:100%;height:100%;border:0;background:#000;}';
      D.head.appendChild(st);
    }
    var o = D.createElement('div'); o.id = 'ese-video';
    o.innerHTML = '<div class="ev-t"><span class="ev-n"></span><a class="ev-b" target="_blank" rel="noopener" title="Apri in un\'altra scheda">↗</a><button type="button" class="ev-b ev-x" title="Chiudi (Esc)">✕</button></div><div class="ev-q"><iframe allow="autoplay; fullscreen; encrypted-media" allowfullscreen></iframe></div>';
    o.querySelector('.ev-n').textContent = nome || '';
    o.querySelector('a.ev-b').href = url;
    o.querySelector('iframe').src = url;
    function chiudi(){ o.remove(); W.removeEventListener('keydown', tasto, true); if(W !== window) window.removeEventListener('keydown', tasto, true); }
    function tasto(e){ if(e.key === 'Escape'){ e.preventDefault(); e.stopPropagation(); chiudi(); } }
    o.addEventListener('click', function(e){ if(e.target === o || e.target.closest('.ev-x')) chiudi(); });
    W.addEventListener('keydown', tasto, true); if(W !== window) window.addEventListener('keydown', tasto, true);
    D.body.appendChild(o);
  }
  var FUORI = 'input, textarea, select, option, [contenteditable], header, nav, #nv, #ese-tip, #ese-video';
  function haQualcosa(k){ return !!(k && MAPPA && (MAPPA[k] || VIDEO[k] || ESE[k])); }
  /* trova l'elemento che porta il nome di un esercizio: prima i posti dichiarati, poi qualunque scritta corta che sia un nome conosciuto */
  function trova(t){
    var el = SEL.length ? t.closest(SEL.join(',')) : null;
    if(el) return el;
    if(!MAPPA || t.closest(FUORI)) return null;
    var n = t, giri = 0;
    while(n && n.nodeType === 1 && giri < 3 && n !== document.body){
      if((n.textContent || '').length > 70) break;
      if(haQualcosa(norm(nomeDi(n)))) return n;
      n = n.parentElement; giri++;
    }
    return null;
  }
  /* il riquadro risponde solo sopra la SCRITTA del nome, non su tutta la casella che la contiene:
     nelle celle di Open e Self la casella del nome è larga quanto la cella, e il riquadro usciva anche
     passando sul vuoto a destra, coprendo il tasto per cambiare esercizio (6/12) */
  function sullaScritta(el, x, y){
    try{ var rg = document.createRange(); rg.selectNodeContents(el); var r = rg.getBoundingClientRect();
      if(!r.width || !r.height) return true;
      return x >= r.left - 4 && x <= r.right + 4 && y >= r.top - 3 && y <= r.bottom + 3; }catch(er){ return true; }
  }
  var mmCoda = null;
  document.addEventListener('mousemove', function(e){
    if(mmCoda) return; var ev = {target:e.target, clientX:e.clientX, clientY:e.clientY, buttons:e.buttons};
    mmCoda = requestAnimationFrame(function(){ mmCoda = null; guarda(ev); });
  }, true);
  document.addEventListener('mouseover', guarda);
  function guarda(e){
    if(!e.target || !e.target.closest) return;
    if(premuto || e.buttons || lascia){ nascondi(); return; }
    if(tip && tip.contains(e.target)){ trattieni(); return; }
    var el = trova(e.target);
    if(el && !sullaScritta(el, e.clientX, e.clientY)) el = null;
    if(el === sopra){ trattieni(); return; }
    if(!el){ if(sopra && tip && tip.style.display === 'block'){ if(!via) nascondiTra(); } else nascondi(); return; }
    nascondi();
    sopra = el;
    timer = setTimeout(function(){
      timer = null;
      carica().then(function(m){
        if(premuto || lascia || sopra !== el || !document.contains(el)) return;
        var k = norm(nomeDi(el)), d = m[k], v = VIDEO[k] || '';
        if(d) mostra(el, d, false, v); else if(ESE[k]) mostra(el, ESE[k], true, v); else if(v) mostra(el, '', false, v);
      });
    }, 280);
  }
  document.addEventListener('mouseout', function(e){
    if(!sopra) return;
    var verso = e.relatedTarget;
    if(verso && (sopra.contains(verso) || (tip && tip.contains(verso)))) return;
    if(tip && tip.style.display === 'block') nascondiTra(); else nascondi();
  });
  ['scroll', 'mousedown', 'keydown'].forEach(function(t){ window.addEventListener(t, function(e){ if(tip && e.target && e.target.nodeType === 1 && tip.contains(e.target)) return; nascondi(); }, true); });
  /* TRASCINARE (5/12). Sul nome si va anche per prenderlo e spostarlo su e giù. Le pagine che trascinano (Self) fermano il
     mousedown, quindi il riquadro non si chiudeva e durante il trascinamento ricompariva sui nomi sotto il mouse.
     Ora: col tasto premuto il riquadro si chiude e non compare; lasciato il tasto, non ricompare finché il mouse
     non si sposta un po' (24 px) da dove è stato lasciato. Un clic dentro il riquadro (tasto Video) resta un clic normale. */
  var premuto = false;
  window.addEventListener('pointerdown', function(e){
    if(tip && e.target && e.target.nodeType === 1 && tip.contains(e.target) && !e.target.matches('#ese-tip')) return;
    premuto = true;
    if(tip && e.target === tip && e.isTrusted){
      /* preso il bordo del riquadro o il ponticello verso il nome: il riquadro sparisce e la pressione va a quello che c'è sotto (il blocco da trascinare) */
      e.stopPropagation(); e.preventDefault(); nascondi();
      var sotto = document.elementFromPoint(e.clientX, e.clientY);
      if(sotto) sotto.dispatchEvent(new PointerEvent('pointerdown', e));
      return;
    }
    nascondi();
  }, true);
  var lascia = null;   /* dove è stato lasciato il tasto: niente riquadro finché il mouse non se ne allontana di 24 px */
  window.addEventListener('pointerup', function(e){
    if(!premuto) return; premuto = false; nascondi(); lascia = {x:e.clientX, y:e.clientY};
  }, true);
  window.addEventListener('mousemove', function(e){
    if(lascia && Math.abs(e.clientX - lascia.x) + Math.abs(e.clientY - lascia.y) > 24) lascia = null;
  }, true);
  window.addEventListener('pointercancel', function(){ premuto = false; }, true);
  carica();   /* i nomi si imparano subito, così il riconoscimento funziona dal primo passaggio del mouse */
  return { attacca:function(s){ if(SEL.indexOf(s) === -1) SEL.push(s); carica(); }, di:function(n){ return MAPPA ? (MAPPA[norm(n)] || ESE[norm(n)] || '') : ''; }, video:function(n){ return VIDEO[norm(n)] || ''; }, apriVideo:filmato, pronta:carica };
})();
