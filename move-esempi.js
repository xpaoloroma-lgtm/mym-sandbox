/* MOVE · i blocchi di esempio, le famiglie e il posto dove stanno i blocchi.
   Lo usano TUTTE E DUE le pagine di Move (l'editor e la seduta): così i blocchi sono gli stessi di qua e di là.
   - Clienti veri: i blocchi sono quelli fatti con l'editor ('move-blocchi' in questo browser). Se non ce ne sono, non ce ne sono.
   - Clienti di esempio (demo): un elenco a parte ('move-blocchi-demo'), che parte con i blocchi qui sotto. Si possono cambiare,
     aggiungere, togliere: restano nella demo e non toccano mai i blocchi veri.
   Gli esercizi sono nomi veri del foglio Esercizi (colonna Move). Il cardio è vuoto: nel foglio non c'è ancora nessun esercizio con la voce Cardio.
   I nomi dei blocchi sono solo la posizione più un numero.

   15/12/2026 LE CARATTERISTICHE DI UN BLOCCO sono i due parametri del foglio Esercizi per Move:
   - la POSIZIONE (colonna Move: In piedi, Seduto, Prono/Sup., Quadrupedia);
   - le FAMIGLIE (colonna Famiglia Move) dei suoi esercizi: sono gli stimoli che il blocco dà.
   Con i clienti veri la famiglia si legge dal foglio Esercizi. Nel foglio oggi nessun esercizio ha ancora la famiglia: per far vedere come
   funziona, SOLO nella demo c'è una famiglia di esempio per gli esercizi qui sotto (MOVE_FAM_DEMO). È una scelta di Claude, non una
   classificazione: quella vera la fa Paolo nel foglio Esercizi. */
var MOVE_FAM = ['Mobilità dorsale','Mobilità anca','Mobilità colonna in rotazione','Coordinazione','Overhead','Stretching','Ritmo scapolo-omerale','Catene dinamiche','Intensità'];
/* un colore per famiglia, smorzati, per riconoscerle a colpo d'occhio nei blocchi e nello storico */
var MOVE_FAM_COL = {'Mobilità dorsale':'#7fa7d9','Mobilità anca':'#d9a25f','Mobilità colonna in rotazione':'#a58fd6','Coordinazione':'#6cc3b4',
  'Overhead':'#e0c76a','Stretching':'#9fc27a','Ritmo scapolo-omerale':'#d98aa8','Catene dinamiche':'#c9875f','Intensità':'#e07a6a'};
var MOVE_FAM_CORTO = {'Mobilità dorsale':'Dorsale','Mobilità anca':'Anca','Mobilità colonna in rotazione':'Rotazione','Coordinazione':'Coordinazione',
  'Overhead':'Overhead','Stretching':'Stretching','Ritmo scapolo-omerale':'Scapolo-omerale','Catene dinamiche':'Catene','Intensità':'Intensità'};
/* 21/12/2026: famiglia di esempio per tutti gli 80 esercizi di Move (solo demo, scelta di Claude: la classificazione vera la fa Paolo nel foglio Esercizi) */
var MOVE_FAM_DEMO = {};
[['Mobilità dorsale', ['Cat Camel','Foam Roller Back to Extend','Elbows Sphinx Position','Seated Dorsal Extention','Rolling reverse floorslide to cat position','Candlestick Supine']],
 ['Mobilità anca', ['Sumo Squat','Hello Rocking','Seated Ring Adduction','Seated Ring Abduction','Wall Sit Ring Adduction','Wall Sit Ring Abduction','Ring Supine Single Leg Add-Abd']],
 ['Mobilità colonna in rotazione', ['T-Spine','Easy T-Spine','Windmill','Bench EZ Russian Twist','Bench EZ OH Russian Twist','Bench EZ Halo Russian Twist','Wall Sitting Russian Twist','Seated Cervical Mobility Rotation']],
 ['Coordinazione', ['Single Leg Balance','Hurdle Step Over','Overcoming Hurdle','Back Overcoming Hurdle','Lateral Overcoming Hurdle','Half Lateral Overcoming Hurdle','Front Overcoming Hurdle','Heel Toe Overcoming Hurdle','Speed Ladder (sensibility/rehab)','Legs Bird Dog','Arms Bird Dog','Slider Bird Dog','Slider Unilateral Bird Dog','1/2 DeadBug','OH Ball Switch','Hula-Hoop','Fitball - Hula Hoop']],
 ['Overhead', ['Stick Military Press','Stick Seated Military Press','Stick Shoulder Mob Flex','Slamball Military Press','Slamball Half-Kneeling Military Press','Slamball Seated Military Press','Box Squat to OH']],
 ['Stretching', ['Mermaid','Calf Ankle Abduction','Kneeling ankle ball squat','Running Calf','Seated Cervical Mobility Inclination','Seated Cervical Mobility Flex-Extention']],
 ['Ritmo scapolo-omerale', ['Wallslide','Unilateral Wallslide','Floorslide','Supine Floorslide','Fitball Floorslide','Wall Spider','Ring Supine French Press','Inclined Bench Ring French Press']],
 ['Catene dinamiche', ['Box Squat','Box Touch Squat','Squat to Calf Raise','Romanian DeadLift','Elasti-Res Hip Bridge','Single Hip Bridge','Ring Supine Single Leg Chain','Gluteus Bird Dog','Elasti-Res Crab Walk']],
 ['Intensità', ['Wall Sit','Box Leg Extension','Farmer Walk sandbell','SuitCase Carry sandbell','Slamball Thruster','Barbell Plank Tap','Barbell Mountain Climber','Supine Pin to Pin Elasti-Res Climber','Reverse Crunch','Scissor Supine','Perturbative Pallof Press']]
].forEach(function(g){ g[1].forEach(function(n){ MOVE_FAM_DEMO[n] = g[0]; }); });
/* 21/12: i blocchi sono di due tipi. NORMALE: 2 esercizi + cardio (5'). COMPLEMENTARE: 3 esercizi, niente cardio.
   Ogni blocco è di UNA famiglia sola (i suoi esercizi sono tutti della stessa famiglia); il cardio è fuori da questa regola.
   Il cardio degli esempi è vuoto: nel foglio Esercizi non c'è ancora nessun esercizio con la voce Cardio. */
var MOVE_ESEMPI = [
  {id:'es1',  tipo:'norm', nome:'Quadrupedia 1', e:['Cat Camel','Rolling reverse floorslide to cat position'], cardio:''},
  {id:'es2',  tipo:'norm', nome:'Prono 1',       e:['Elbows Sphinx Position','Foam Roller Back to Extend'],    cardio:''},
  {id:'es3',  tipo:'norm', nome:'In piedi 1',    e:['Sumo Squat','Wall Sit Ring Abduction'],                   cardio:''},
  {id:'es4',  tipo:'norm', nome:'Seduto 1',      e:['Seated Ring Adduction','Seated Ring Abduction'],          cardio:''},
  {id:'es5',  tipo:'norm', nome:'Quadrupedia 2', e:['T-Spine','Easy T-Spine'],                                 cardio:''},
  {id:'es6',  tipo:'norm', nome:'Seduto 2',      e:['Bench EZ Russian Twist','Bench EZ OH Russian Twist'],     cardio:''},
  {id:'es7',  tipo:'norm', nome:'In piedi 2',    e:['Single Leg Balance','Hurdle Step Over'],                  cardio:''},
  {id:'es8',  tipo:'norm', nome:'Quadrupedia 3', e:['Legs Bird Dog','Arms Bird Dog'],                          cardio:''},
  {id:'es9',  tipo:'norm', nome:'In piedi 3',    e:['Stick Military Press','Stick Shoulder Mob Flex'],         cardio:''},
  {id:'es10', tipo:'norm', nome:'Seduto 3',      e:['Stick Seated Military Press','Slamball Seated Military Press'], cardio:''},
  {id:'es11', tipo:'norm', nome:'In piedi 4',    e:['Calf Ankle Abduction','Running Calf'],                    cardio:''},
  {id:'es12', tipo:'norm', nome:'In piedi 5',    e:['Wallslide','Wall Spider'],                                cardio:''},
  {id:'es13', tipo:'norm', nome:'Supino 1',      e:['Supine Floorslide','Ring Supine French Press'],           cardio:''},
  {id:'es14', tipo:'norm', nome:'In piedi 6',    e:['Box Squat','Squat to Calf Raise'],                        cardio:''},
  {id:'es15', tipo:'norm', nome:'Supino 2',      e:['Elasti-Res Hip Bridge','Single Hip Bridge'],              cardio:''},
  {id:'es16', tipo:'norm', nome:'In piedi 7',    e:['Farmer Walk sandbell','Slamball Thruster'],               cardio:''},
  {id:'es17', tipo:'norm', nome:'Supino 3',      e:['Reverse Crunch','Scissor Supine'],                        cardio:''},
  {id:'ec1',  tipo:'comp', nome:'In piedi 8',    e:['Overcoming Hurdle','Lateral Overcoming Hurdle','Front Overcoming Hurdle']},
  {id:'ec2',  tipo:'comp', nome:'Seduto 4',      e:['Seated Cervical Mobility Inclination','Seated Cervical Mobility Flex-Extention','Kneeling ankle ball squat']},
  {id:'ec3',  tipo:'comp', nome:'In piedi 9',    e:['Wall Sitting Russian Twist','Windmill','Seated Cervical Mobility Rotation']},
  {id:'ec4',  tipo:'comp', nome:'Supino 4',      e:['Ring Supine Single Leg Chain','Gluteus Bird Dog','Elasti-Res Crab Walk']},
  {id:'ec5',  tipo:'comp', nome:'In piedi 10',   e:['Wall Sit Ring Adduction','Hello Rocking','Ring Supine Single Leg Add-Abd']},
  {id:'ec6',  tipo:'comp', nome:'In piedi 11',   e:['Barbell Plank Tap','Barbell Mountain Climber','Perturbative Pallof Press']},
  {id:'ec7',  tipo:'comp', nome:'Quadrupedia 4', e:['Fitball Floorslide','Floorslide','Unilateral Wallslide']},
  {id:'ec8',  tipo:'comp', nome:'Prono 2',       e:['Candlestick Supine','Seated Dorsal Extention','Cat Camel']}
];
var MOVE_ESEMPI_V = '3';   /* cambiando gli esempi si alza il numero: la demo riparte da questi */
/* il tipo di un blocco: i blocchi fatti prima del 21/12 non lo scrivono e sono normali */
function moveTipo(b){ return b && b.tipo === 'comp' ? 'comp' : 'norm'; }
function moveDemo(){
  try{ if(/[?&]demo=1/.test(location.search)) return true; }catch(e){}
  try{ return !!(window.parent && window.parent !== window && window.parent.MYM_DEMO); }catch(e){ return false; }
}
function moveChiave(){
  if(!moveDemo()) return 'move-blocchi';
  try{
    if(localStorage.getItem('move-blocchi-demo') == null || localStorage.getItem('move-blocchi-demo-v') !== MOVE_ESEMPI_V){
      localStorage.setItem('move-blocchi-demo', JSON.stringify(MOVE_ESEMPI)); localStorage.setItem('move-blocchi-demo-v', MOVE_ESEMPI_V);
    }
  }catch(e){}
  return 'move-blocchi-demo';
}
/* gli esercizi del foglio Esercizi (con le sue modifiche): nome → {pos, fmv}. Una volta sola per pagina. */
var _moveEse = null, _moveEseCb = [];
function moveEsercizi(cb){
  if(_moveEse){ cb(_moveEse); return; }
  _moveEseCb.push(cb); if(_moveEseCb.length > 1) return;
  function fine(m){ _moveEse = m; var l = _moveEseCb; _moveEseCb = []; l.forEach(function(f){ try{ f(m); }catch(e){} }); }
  fetch('esercizi.html').then(function(r){ return r.text(); }).then(function(t){
    var a = t.indexOf('var R0 = '), f = t.indexOf('\n', a), R0 = JSON.parse(t.slice(a + 9, f).trim().replace(/;$/, ''));
    var salv = {ts:0, MOD:{}, ADD:[]}, mm = t.match(/<script type="application\/json" id="salvati">([\s\S]*?)<\/script>/);
    if(mm){ try{ salv = JSON.parse(mm[1]); }catch(e){} }
    var loc = null; try{ loc = JSON.parse(localStorage.getItem('esercizi-flow-stato') || 'null'); }catch(e){}
    var st = (loc && loc.ts > salv.ts) ? loc : salv, MOD = st.MOD || {}, m = {};
    R0.concat((st.ADD || []).map(function(x){ return {nome:x.nome, pos:''}; })).forEach(function(r){
      var md = MOD[r.nome] || {}, pos = ('pos' in md) ? md.pos : (r.pos || ''), fmv = ('fmv' in md) ? md.fmv : (r.fmv || '');
      m[r.nome] = {pos:pos, fmv:fmv};
    });
    fine(m);
  }).catch(function(){ fine({}); });
}
/* la famiglia di un esercizio: dal foglio; nella demo, se nel foglio non c'è, quella di esempio */
function moveFamiglia(nome, ese){
  var r = ese && ese[nome]; if(r && r.fmv) return r.fmv;
  return moveDemo() ? (MOVE_FAM_DEMO[nome] || '') : '';
}
/* le famiglie di un blocco, senza doppioni, nell'ordine dell'elenco delle famiglie. Il cardio non conta: il cardio è cardio (21/12/2026). */
function moveFamiglie(b, ese){
  var f = {}; (b.e || []).forEach(function(n){ var x = moveFamiglia(n, ese); if(x) f[x] = 1; });
  return MOVE_FAM.filter(function(x){ return f[x]; });
}
/* il segno delle famiglie: la barra a sinistra del blocco divisa nei colori delle sue famiglie (grigia se non ne ha) */
function moveBarra(fam){
  if(!fam.length) return 'rgba(200,196,186,.45)';
  var p = 100 / fam.length;
  return 'linear-gradient(180deg,' + fam.map(function(x, i){ return MOVE_FAM_COL[x] + ' ' + (i * p) + '% ' + ((i + 1) * p) + '%'; }).join(',') + ')';
}
function moveEtichette(fam){
  return fam.map(function(x){ return '<span class="fam" style="--fc:' + MOVE_FAM_COL[x] + '" title="' + x + '">' + MOVE_FAM_CORTO[x] + '</span>'; }).join('');
}
/* la POSIZIONE di un blocco: quella dei suoi esercizi (foglio Esercizi, colonna Move). I blocchi fatti nell'editor non la scrivono:
   si legge dagli esercizi. Se gli esercizi stanno in posizioni diverse, le posizioni sono più d'una (elenco). */
var MOVE_POS = ['In piedi','Seduto','Prono/Sup.','Quadrupedia'];
function movePosizioni(b, ese){
  var p = {};
  (b.e || []).forEach(function(n){ var r = ese && ese[n]; if(r && r.pos && MOVE_POS.indexOf(r.pos) !== -1) p[r.pos] = 1; });
  if(!Object.keys(p).length && b.pos) p[b.pos] = 1;
  return MOVE_POS.filter(function(x){ return p[x]; });
}

/* ═══ 21/12/2026 · LIVELLI DI MOVE, SRT E CALIBRAZIONI ═══
   Livelli: 1 scheda libera senza SRT · 2 libera con SRT · 3 calibrata (una o più calibrazioni: famiglie da tenere, con inizio e, se c'è, fine) · 4 preparazione al benchmark Open (da definire).
   Dal livello 1 al 2 serve l'SRT. Le discriminanti per 2→3 e 3→4 non ci sono ancora.
   Dove sta: nel cliente, state.move = {liv, dal, srt:{stato:'fatto'|'obiettivo'|'non previsto', data}, cal:[{fam, dal, al}], tolte:[{fam, dal, al}]}.
   Chi lo mette e lo cambia non è ancora deciso: oggi nessuna pagina lo scrive. Con i clienti di esempio (demo) se manca si inventa, sempre uguale per quel cliente. */
function moveOggiISO(){ var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
function moveGiorni(iso, n){ var d = new Date(iso + 'T12:00:00'); d.setDate(d.getDate() + n); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
function moveData(iso){ var p = String(iso || '').split('-'); return p.length === 3 ? p[2] + '/' + p[1] + '/' + p[0] : ''; }
function moveRng(t){ var h = 2166136261; t = String(t); for(var i = 0; i < t.length; i++){ h ^= t.charCodeAt(i); h = Math.imul(h, 16777619); } return function(){ h = Math.imul(h ^ (h >>> 15), 2246822507); h = Math.imul(h ^ (h >>> 13), 3266489909); h ^= h >>> 16; return (h >>> 0) / 4294967296; }; }
/* inizio: il primo giorno in Move (dalle sedute della Sandbox), sennò 4 mesi fa */
function moveStato(c, inizio){
  var st = c && c.state && c.state.move;
  if(st && st.liv) return st;
  if(!moveDemo() || !c) return {liv:1, dal:inizio || '', srt:{stato:'obiettivo'}, cal:[], tolte:[]};
  var r = moveRng('livello' + c.id), oggi = moveOggiISO(), d0 = inizio || moveGiorni(oggi, -120), x = r();
  var giorni = Math.max(20, Math.round((new Date(oggi) - new Date(d0)) / 864e5));
  function tra(a, b){ return moveGiorni(d0, Math.round(giorni * (a + (b - a) * r()))); }
  if(x < .28) return {liv:1, dal:d0, srt:{stato:r() < .7 ? 'obiettivo' : 'non previsto'}, cal:[], tolte:[]};
  var srt = tra(.15, .35);
  if(x < .55){
    if(r() < .5) return {liv:2, dal:srt, srt:{stato:'fatto', data:srt}, cal:[], tolte:[]};
    var t0 = tra(.45, .6), t1 = tra(.75, .9), f = MOVE_FAM[Math.floor(r() * MOVE_FAM.length)];
    return {liv:2, dal:t1, srt:{stato:'fatto', data:srt}, cal:[], tolte:[{fam:f, dal:t0, al:t1}]};
  }
  var fs = MOVE_FAM.slice(), cal = [], n = r() < .35 ? 2 : 1;
  for(var k = 0; k < n; k++){ var f2 = fs.splice(Math.floor(r() * fs.length), 1)[0], dal = k ? tra(.8, .97) : tra(.5, .75);
    cal.push({fam:f2, dal:dal, al:r() < .4 ? moveGiorni(oggi, 20 + Math.round(r() * 50)) : ''}); }
  cal.sort(function(a, b){ return a.dal < b.dal ? -1 : 1; });
  return {liv:3, dal:cal[0].dal, srt:{stato:'fatto', data:srt}, cal:cal, tolte:[]};
}
/* le calibrazioni attive a una data (aaaa-mm-gg) */
function moveCalAttive(st, iso){ return (st.cal || []).filter(function(c){ return c.dal <= iso && (!c.al || c.al >= iso); }); }
/* tutte le calibrazioni, anche tolte, per lo storico */
function moveCalTutte(st){ return (st.cal || []).concat(st.tolte || []); }
