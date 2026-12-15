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
var MOVE_FAM_DEMO = {
  'Box Squat':'Catene dinamiche', 'Squat to Calf Raise':'Catene dinamiche', 'Single Leg Balance':'Coordinazione', 'Hurdle Step Over':'Coordinazione',
  'Wallslide':'Ritmo scapolo-omerale', 'Wall Sit':'Intensità', 'Box Leg Extension':'Intensità', 'Stick Seated Military Press':'Overhead',
  'Seated Ring Adduction':'Mobilità anca', 'Seated Dorsal Extention':'Mobilità dorsale', 'Elasti-Res Hip Bridge':'Catene dinamiche', '1/2 DeadBug':'Coordinazione',
  'Cat Camel':'Mobilità dorsale', 'Legs Bird Dog':'Coordinazione', 'T-Spine':'Mobilità colonna in rotazione', 'Easy T-Spine':'Mobilità colonna in rotazione',
  'Floorslide':'Ritmo scapolo-omerale', 'Supine Floorslide':'Ritmo scapolo-omerale', 'Stick Military Press':'Overhead', 'Stick Shoulder Mob Flex':'Overhead',
  'Mermaid':'Stretching', 'Windmill':'Mobilità colonna in rotazione', 'Bench EZ Russian Twist':'Mobilità colonna in rotazione', 'Hello Rocking':'Mobilità anca',
  'Kneeling ankle ball squat':'Stretching', 'Calf Ankle Abduction':'Stretching', 'Farmer Walk sandbell':'Intensità', 'Slamball Thruster':'Intensità',
  'Sumo Squat':'Mobilità anca', 'Romanian DeadLift':'Catene dinamiche', 'Seated Cervical Mobility Rotation':'Mobilità colonna in rotazione',
  'Foam Roller Back to Extend':'Mobilità dorsale', 'Elbows Sphinx Position':'Mobilità dorsale', 'Overcoming Hurdle':'Coordinazione', 'Single Hip Bridge':'Catene dinamiche',
  'Slamball Seated Military Press':'Overhead', 'Seated Ring Abduction':'Mobilità anca', 'Wall Spider':'Ritmo scapolo-omerale', 'Arms Bird Dog':'Coordinazione'
};
var MOVE_ESEMPI = [
  {id:'es1',  nome:'In piedi 1',    e:['Box Squat','Squat to Calf Raise'],                     cardio:'', pos:'In piedi'},
  {id:'es2',  nome:'In piedi 2',    e:['Single Leg Balance','Hurdle Step Over'],               cardio:'', pos:'In piedi'},
  {id:'es3',  nome:'In piedi 3',    e:['Wallslide','Wall Sit'],                                cardio:'', pos:'In piedi'},
  {id:'es4',  nome:'Seduto 1',      e:['Box Leg Extension','Stick Seated Military Press'],     cardio:'', pos:'Seduto'},
  {id:'es5',  nome:'Seduto 2',      e:['Seated Ring Adduction','Seated Dorsal Extention'],     cardio:'', pos:'Seduto'},
  {id:'es6',  nome:'Supino 1',      e:['Elasti-Res Hip Bridge','1/2 DeadBug'],                 cardio:'', pos:'Prono/Sup.'},
  {id:'es7',  nome:'Quadrupedia 1', e:['Cat Camel','Legs Bird Dog'],                           cardio:'', pos:'Quadrupedia'},
  /* 15/12: più esempi, così ci sono blocchi diversi per stimolo */
  {id:'es8',  nome:'In piedi 4',    e:['Stick Military Press','Stick Shoulder Mob Flex'],      cardio:'', pos:'In piedi'},
  {id:'es9',  nome:'In piedi 5',    e:['Farmer Walk sandbell','Slamball Thruster'],            cardio:'', pos:'In piedi'},
  {id:'es10', nome:'In piedi 6',    e:['Sumo Squat','Romanian DeadLift'],                      cardio:'', pos:'In piedi'},
  {id:'es11', nome:'In piedi 7',    e:['Windmill','Calf Ankle Abduction'],                     cardio:'', pos:'In piedi'},
  {id:'es12', nome:'In piedi 8',    e:['Overcoming Hurdle','Wall Spider'],                     cardio:'', pos:'In piedi'},
  {id:'es13', nome:'Seduto 3',      e:['Bench EZ Russian Twist','Seated Cervical Mobility Rotation'], cardio:'', pos:'Seduto'},
  {id:'es14', nome:'Seduto 4',      e:['Slamball Seated Military Press','Seated Ring Abduction'], cardio:'', pos:'Seduto'},
  {id:'es15', nome:'Supino 2',      e:['Supine Floorslide','Mermaid'],                         cardio:'', pos:'Prono/Sup.'},
  {id:'es16', nome:'Prono 1',       e:['Elbows Sphinx Position','Foam Roller Back to Extend'], cardio:'', pos:'Prono/Sup.'},
  {id:'es17', nome:'Supino 3',      e:['Single Hip Bridge','1/2 DeadBug'],                     cardio:'', pos:'Prono/Sup.'},
  {id:'es18', nome:'Quadrupedia 2', e:['T-Spine','Hello Rocking'],                             cardio:'', pos:'Quadrupedia'},
  {id:'es19', nome:'Quadrupedia 3', e:['Floorslide','Arms Bird Dog'],                          cardio:'', pos:'Quadrupedia'},
  {id:'es20', nome:'Quadrupedia 4', e:['Easy T-Spine','Kneeling ankle ball squat'],            cardio:'', pos:'Quadrupedia'}
];
var MOVE_ESEMPI_V = '2';   /* cambiando gli esempi si alza il numero: la demo riparte da questi */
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
/* le famiglie di un blocco, senza doppioni, nell'ordine dell'elenco delle famiglie */
function moveFamiglie(b, ese){
  var f = {}; (b.e || []).concat(b.cardio ? [b.cardio] : []).forEach(function(n){ var x = moveFamiglia(n, ese); if(x) f[x] = 1; });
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
