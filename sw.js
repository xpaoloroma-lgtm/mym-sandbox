/* LA SANDBOX COME APP SUL TELEFONO (6/12/2026)
   Questo file lavora anche a pagina chiusa: riceve gli avvisi e li mostra come notifica;
   toccando la notifica apre la Sandbox (o porta davanti quella già aperta) nel punto giusto.
   Non salva pagine in memoria: la Sandbox si carica sempre fresca da internet, come prima. */
self.addEventListener('install', function(){ self.skipWaiting(); });
self.addEventListener('activate', function(e){ e.waitUntil(self.clients.claim()); });

self.addEventListener('push', function(e){
  var d = {};
  try{ d = e.data ? e.data.json() : {}; }catch(x){ d = { titolo:'Sandbox', testo:e.data ? e.data.text() : '' }; }
  var fatti = [self.registration.showNotification(d.titolo || 'Sandbox', {
    body: d.testo || '', icon: 'icona-192.png', badge: 'icona-192.png',
    tag: d.etichetta || 'sandbox', renotify: true, data: { url: d.url || './' }
  })];
  /* il numero sull'icona: quante richieste aspettano */
  if(typeof d.numero === 'number' && self.navigator && self.navigator.setAppBadge){
    fatti.push(d.numero > 0 ? self.navigator.setAppBadge(d.numero) : self.navigator.clearAppBadge());
  }
  e.waitUntil(Promise.all(fatti).catch(function(){}));
});

self.addEventListener('notificationclick', function(e){
  e.notification.close();
  var url = new URL((e.notification.data && e.notification.data.url) || './', self.registration.scope).href;
  e.waitUntil(self.clients.matchAll({ type:'window', includeUncontrolled:true }).then(function(finestre){
    for(var i = 0; i < finestre.length; i++){
      if(finestre[i].url.indexOf(self.registration.scope) === 0 && !/pannello=/.test(finestre[i].url)){
        finestre[i].postMessage({ avviso:url });
        return finestre[i].focus();
      }
    }
    return self.clients.openWindow(url);
  }));
});
