/* OMBRA DEL TESTO SUGLI SCHERMI CON POCHI PIXEL (5/12)
   L'ombra proiettata delle lettere ha strati sottilissimi (mezzo pixel): il filo chiaro sul fianco verso la luce,
   il filo d'ombra di contatto e il nucleo quasi senza sfumatura. Su uno schermo nitido (2 pixel o più per punto) non si notano.
   Su uno schermo con meno pixel il browser li arrotonda a un pixel intero: attorno alla lettera compare un bordo scuro netto
   e la scritta sembra sfocata o frastagliata.
   Qui, solo su quegli schermi: via il filo chiaro, il filo di contatto diventa una sfumatura leggera,
   e ogni strato d'ombra ha almeno 1,6 px di sfumatura. Direzione e lunghezza dell'ombra restano quelle calcolate.
   Se la finestra passa da uno schermo all'altro, le ombre si ricalcolano. 1,5 e 1,6 sono scelte, non misure. */
(function(){
  function basso(){ return (window.devicePixelRatio || 1) < 1.5; }
  window.ombraSchermo = function(s, soloSfumata){
    if(!basso() || !s) return s;
    var v = s.split(/,(?![^(]*\))/);
    if(!soloSfumata && v.length > 2){ v.shift(); v[0] = '0 1px 1.5px rgba(0,0,0,0.55)'; }
    return v.map(function(t, i){
      if(!soloSfumata && i === 0) return t;
      var m = t.trim().match(/^(-?[\d.]+)px (-?[\d.]+)px ([\d.]+)px (rgba\(.*\))$/); if(!m) return t;
      return (+m[1]).toFixed(1) + 'px ' + (+m[2]).toFixed(1) + 'px ' + Math.max(1.6, +m[3] * 1.4).toFixed(1) + 'px ' + m[4];
    }).join(',');
  };
  var mq = null;
  function guarda(){
    if(mq) mq.removeEventListener('change', cambia);
    mq = window.matchMedia('(resolution: ' + (window.devicePixelRatio || 1) + 'dppx)');
    mq.addEventListener('change', cambia);
  }
  function cambia(){ guarda(); window.dispatchEvent(new Event('resize')); }
  guarda();
})();
