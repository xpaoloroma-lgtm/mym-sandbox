/* OMBRA DEL TESTO (5/12) · luce unica in alto a sinistra a 45°, ombra in basso a destra.
   Gli oggetti stanno a due altezze sul piano:
   - ALTO: il nome dell'esercizio (e in Load anche i valori grandi): ombra staccata, 6 px, sfumata 2 px;
   - BASSO: numero, famiglia, nota e trattino della nota: ombra vicina, 2 px, sfumata 0,7 px.
   Spostamenti in pixel interi: anche sugli schermi con pochi pixel il bordo dell'ombra resta pulito.
   È la variante 1 delle prove "ombre3" scelta da Paolo. I numeri sono scelte, non misure. */
(function(){
  var ALTO = '6px 6px 2px rgba(0,0,0,0.39)', BASSO = '2px 2px 0.7px rgba(0,0,0,0.39)';   /* 5/12: ombra più leggera del 40% (era 0.65) */
  /* "rilievo" è l'altezza che ogni pagina dà ai suoi oggetti: 4.6 è il nome, tutto il resto sta basso */
  window.ombraFissa = function(rilievo){ return rilievo === 4.6 ? ALTO : BASSO; };
})();
