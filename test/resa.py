"""
MISURA DELLA RESA (10/12/2026)
Serve a controllare che quello che si apre si mostri in un colpo solo: niente scritte che compaiono e poi cambiano,
niente pezzi che saltano, niente schermate intermedie che spariscono.

Come misura
- Filma la pagina mentre succede l'azione (fotogrammi veri di Chrome, compresi i riquadri interni come Esercizi).
- Confronta ogni fotogramma con quello prima: dove l'immagine cambia, c'è un "cambio".
- I cambi vicini nel tempo (meno di PAUSA ms l'uno dall'altro) sono un "colpo" solo: una dissolvenza, una tabella che compare.
  Ogni colpo in più dopo il primo è una cosa che l'occhio vede assestarsi.
- In parallelo guarda le scritte: una casella il cui testo cambia due volte senza che nessuno tocchi niente è una scritta
  che si riscrive (es. "tutto salvato" che diventa "salvato alle 11:10").
- Le animazioni che girano per sempre (il tasto che pulsa, il cursore) vengono fermate durante la misura,
  perché non sono un assestamento.

Numeri che sono scelte, non misure
- PAUSA = 250 ms: due cambi più lontani di così l'occhio li vede come due momenti diversi.
- SOGLIA = 1% dei punti di un quadretto 16x16 che cambiano di almeno 24 su 255: sotto, è rumore della compressione.
"""
import base64, io, time

PAUSA = 250
SOGLIA_PUNTI = 24
GRIGLIA = 16

FERMA_ANIMAZIONI = r"""(function(){
  function ferma(w){ try{
    (w.document.getAnimations?w.document.getAnimations():[]).forEach(function(a){
      try{ var t=a.effect&&a.effect.getTiming&&a.effect.getTiming(); if(t&&t.iterations===Infinity){ a.pause();
        /* nella pagina principale un tasto che pulsa (Admin) ricomincia la pulsazione quando la barra si aggiorna: lì si spegne del tutto */
        if(w===w.top){ a.currentTime=0; var el=a.effect.target; if(el&&el.setAttribute) el.setAttribute('data-resa-ferma',''); } } }catch(e){} });
    if(!w.document.getElementById('resa-ferma')){ var st=w.document.createElement('style'); st.id='resa-ferma';
      st.textContent='[data-resa-ferma],[data-resa-ferma]::before,[data-resa-ferma]::after{animation:none!important}'; (w.document.head||w.document.documentElement).appendChild(st); }
    for(var i=0;i<w.frames.length;i++) ferma(w.frames[i]);
  }catch(e){} }
  ferma(window);
})()"""

OSSERVA_SCRITTE = r"""(function(){
  window.__scritte=[]; var t0=performance.now();
  function chiave(el){ var s=[], x=el; while(x && x.nodeType===1 && s.length<5){ var i=0, y=x; while((y=y.previousElementSibling)) i++;
      s.unshift(x.id?('#'+x.id):(x.tagName.toLowerCase()+(x.className&&typeof x.className==='string'?'.'+x.className.trim().split(/\s+/)[0]:'')+':'+i)); if(x.id) break; x=x.parentElement; } return s.join('>'); }
  window.__mut=[];
  function vistaDoc(w){ try{ var fe=w.frameElement; while(fe){ var cf=fe.ownerDocument.defaultView.getComputedStyle(fe); if(cf.visibility==='hidden'||cf.display==='none'||fe.closest('.off')) return false; fe=fe.ownerDocument.defaultView.frameElement; } }catch(e){} return true; }
  function vista(el){ if(!el||!el.getBoundingClientRect) return false; var r=el.getBoundingClientRect(); if(r.width<2||r.height<2) return false;
    var w=el.ownerDocument.defaultView, c=w.getComputedStyle(el); if(c.visibility==='hidden' || c.display==='none' || +c.opacity<0.05) return false;
    try{ var fe=w.frameElement; while(fe){ var cf=fe.ownerDocument.defaultView.getComputedStyle(fe); if(cf.visibility==='hidden'||cf.display==='none') return false;
      if(fe.closest('.off')) return false; fe=fe.ownerDocument.defaultView.frameElement; } }catch(e){}
    return true; }
  function guarda(w, dove){ try{
    if(w.__guardato) return; w.__guardato=1;
    new w.MutationObserver(function(ms){
      /* i cambi della pagina (non solo delle scritte): servono a contare i "colpi" anche dove Chrome disegna lento */
      var conta=ms.some(function(m){ if(m.type==='attributes'&&m.attributeName==='data-resa-ferma') return false;
        var el=m.target.nodeType===1?m.target:m.target.parentElement; if(!el) return false; if(el.id==='resa-ferma'||(el.closest&&el.closest('#resa-ferma'))) return false;
        if(!vistaDoc(w)) return false;
        if(m.type==='attributes' && !(m.attributeName==='style'||m.attributeName==='class') && !vista(el)) return false;
        if(m.type!=='attributes' && !vista(el)) return false;
        return true; });
      if(conta) window.__mut.push(Math.round(performance.now()));
      ms.forEach(function(m){
      var el=m.type==='characterData'?m.target.parentElement:m.target; if(!el||el.nodeType!==1) return;
      if(el.childElementCount>3) return;                 /* blocchi grandi ridisegnati: li vedono i fotogrammi */
      var tx=(el.textContent||'').trim().slice(0,60); if(!tx && !vista(el)) return;
      window.__scritte.push([Math.round(performance.now()), dove+chiave(el), tx, vista(el)]);
    }); }).observe(w.document.documentElement,{subtree:true,childList:true,characterData:true});
  }catch(e){} }
  guarda(window,'');
  setInterval(function(){ for(var i=0;i<window.frames.length;i++){ try{ var f=window.frames[i]; guarda(f, (f.frameElement&&f.frameElement.id||'frame')+'|'); }catch(e){} } FERMA(); }, 30);
  function FERMA(){ %s }
})()""" % FERMA_ANIMAZIONI


class Resa:
    def __init__(self, t0, fotogrammi, scritte, mut=()):
        self.t0 = t0; self.fotogrammi = fotogrammi; self.scritte = scritte; self.mut = list(mut)
        self.cambi = []          # (secondi dall'azione, quanti quadretti cambiati, riquadro)
        rif = None                # si confronta con l'ultimo fotogramma "fermo": così si vedono anche le dissolvenze lente
        for t, img in fotogrammi:
            if rif is not None:
                n, box = _confronta(rif, img)
                if n: self.cambi.append((round(t - t0, 3), n, box)); rif = img
            else:
                rif = img
        self.colpi = []          # [inizio, fine, quadretti]
        for t, n, box in self.cambi:
            if t < 0: continue
            if self.colpi and (t - self.colpi[-1][1]) * 1000 <= PAUSA:
                self.colpi[-1][1] = t; self.colpi[-1][2] += n
            else:
                self.colpi.append([t, t, n])

    def colpi_dom(self):
        """come i colpi, ma contati sui cambi della pagina (DOM) invece che sui fotogrammi: non dipende da quanto è lento a disegnare Chrome"""
        c = []
        for ms in self.mut:
            t = ms / 1000.0
            if t < 0: continue
            if c and (t - c[-1][1]) * 1000 <= PAUSA: c[-1][1] = t
            else: c.append([t, t])
        return c

    @property
    def pronto(self):
        """secondi dall'azione all'ultimo cambio"""
        return self.colpi[-1][1] if self.colpi else 0

    def riscritte(self, dopo=0):
        """caselle visibili il cui testo ha preso due valori diversi dopo 'dopo' secondi (senza che nessuno tocchi)"""
        per = {}
        for ms, k, tx, vis in self.scritte:
            if ms / 1000.0 < dopo or not vis: continue
            per.setdefault(k, [])
            if not per[k] or per[k][-1] != tx: per[k].append(tx)
        return {k: v for k, v in per.items() if len(v) >= 2}

    def racconto(self):
        return 'colpi %s · pagina %s · pronto %.2fs' % ([(round(a, 2), round(b, 2), n) for a, b, n in self.colpi],
                                                       [(round(a, 2), round(b, 2)) for a, b in self.colpi_dom()], self.pronto)

    def salva(self, cartella):
        import os; os.makedirs(cartella, exist_ok=True)
        for t, img in self.fotogrammi:
            if any(abs(t - self.t0 - c[0]) < 0.001 for c in self.cambi):
                img.save(os.path.join(cartella, 'f_%05d.png' % int((t - self.t0) * 1000)))


def _confronta(a, b):
    from PIL import ImageChops
    d = ImageChops.difference(a, b).point(lambda v: 255 if v > SOGLIA_PUNTI else 0)
    w, h = d.size; n = 0; box = None
    for y in range(0, h, GRIGLIA):
        for x in range(0, w, GRIGLIA):
            q = d.crop((x, y, min(x + GRIGLIA, w), min(y + GRIGLIA, h)))
            if q.histogram()[255] > GRIGLIA * GRIGLIA * 0.01:
                n += 1
                box = (x, y, x + GRIGLIA, y + GRIGLIA) if box is None else (min(box[0], x), min(box[1], y), max(box[2], x + GRIGLIA), max(box[3], y + GRIGLIA))
    return n, box


def registra(pagina, azione, durata=3000, prima=300, carica=False):
    """pagina: conftest.Pagina (o una page Playwright). azione: funzione senza argomenti. Ritorna Resa.
    carica=True: l'azione apre una pagina nuova (le scritte si guardano dal suo primo istante)."""
    from PIL import Image
    pg = getattr(pagina, 'p', pagina)
    # le pagine che si caricano dopo (cornici di Self, Load, Open, Esercizi…) partono con le animazioni infinite già ferme:
    # fermarle dopo, quando già si vedono, farebbe un salto che non c'è
    pg.context.add_init_script("setInterval(function(){%s},30)" % FERMA_ANIMAZIONI)
    if carica: pg.context.add_init_script(OSSERVA_SCRITTE)
    else: pg.evaluate(OSSERVA_SCRITTE)
    cdp = pg.context.new_cdp_session(pg); grezzi = []
    def arriva(e):
        grezzi.append((time.time(), e['data']))
        try: cdp.send('Page.screencastFrameAck', {'sessionId': e['sessionId']})
        except Exception: pass
    cdp.on('Page.screencastFrame', arriva)
    cdp.send('Page.startScreencast', {'format': 'png', 'everyNthFrame': 1})
    pg.wait_for_timeout(prima)
    t0 = time.time(); pg.evaluate("window.__tAzione=performance.now()")
    azione()
    pg.wait_for_timeout(durata)
    cdp.send('Page.stopScreencast'); pg.wait_for_timeout(50)
    ta = pg.evaluate("window.__tAzione||0")                 # dopo un caricamento di pagina: l'orologio parte dal caricamento
    scritte = [[ms - ta, k, tx, v] for ms, k, tx, v in (pg.evaluate("window.__scritte") or [])]
    mut = [ms - ta for ms in (pg.evaluate("window.__mut") or [])]
    try: cdp.detach()
    except Exception: pass
    foto = [(t, Image.open(io.BytesIO(base64.b64decode(d))).convert('L')) for t, d in grezzi]
    return Resa(t0, foto, scritte, mut)
