/* ATTREZZI DELLA SALA — primo elenco, dettato da Paolo il 3/12/2026. Da ragionare meglio.
   nome     come lo chiama Paolo
   quanti   quanti ce ne sono (null = non detto)
   nota     quello che ha detto Paolo su quell'attrezzo
   foglio   come si chiama lo stesso attrezzo nella colonna "attr" del foglio Esercizi (per contare gli esercizi che lo usano)
   La prima riga non è un attrezzo: è l'assenza dell'attrezzo (plank, jumping jack). */
window.ATTREZZI = [
  {nome:'Corpo libero', quanti:null, nota:'nessun attrezzo', nessuno:true},
  {nome:'Bike', quanti:1, foglio:'Bike'},
  {nome:'Panca regolabile', quanti:3, foglio:'Bench'},
  {nome:'Manubri leggeri', quanti:null, nota:'il set · al massimo per un thruster'},
  {nome:'Manubri', quanti:null, nota:'tutti i set fino al 16', foglio:'Dumbbell'},
  {nome:'Power Block', quanti:null, nota:'manubri modulabili · quadrati, non rotolano (renegade)'},
  {nome:'Half rack', quanti:2, nota:'squat · hip thrust con il bilanciere del rack', foglio:'Rack'},
  {nome:'Bilanciere', quanti:null, nota:'quello del rack', foglio:'Barbell'},
  {nome:'Landmine', quanti:null, nota:'si monta e si smonta · prese laterali · con i dischi (pile driver)', foglio:'Landmine'},
  {nome:'Dischi', quanti:null, nota:'anche direttamente in mano'},
  {nome:'Kettlebell', quanti:null, nota:'4 kg due coppie · 6 coppia · 8 coppia · 10 uno · 12 coppia · 16 coppia · 20 uno', foglio:'Kettlebell'},
  {nome:'Slam ball', quanti:null, nota:'da 2 a 10', foglio:'SlamBall'},
  {nome:'Dead ball', quanti:2, nota:'15 e 20'},
  {nome:'Battle rope', quanti:null, foglio:'Battle Rope'},
  {nome:'Elastici', quanti:null, nota:'varie resistenze, varie lunghezze', foglio:'Elasti-Res'},
  {nome:'Vogatore', quanti:null, foglio:'Rower'},
  {nome:'Tappeto', quanti:null},
  {nome:'Skillmill', quanti:null, nota:'per la spinta', foglio:'Skillmill'},
  {nome:'Skierg', quanti:null, foglio:'Skierg'},
  {nome:'Tagadà', quanti:null, nota:'c\'è, non si usa', foglio:'Tagadà'}
];
