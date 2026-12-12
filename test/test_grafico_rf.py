"""
GRAFICO DEI PROTOCOLLI (12/12/2026).
- Grid non ha una casella: una cornice tratteggiata intorno a tutto il piano (vale ovunque), con il nome in un angolo.
- Una riga di red flag sopra il piano: accese una o più, ogni protocollo mostra cosa succede con quella combinazione, con lo stesso
  conto dei passaggi (rfLivello, somma compresa): ambra = va approvato, barrato = non si può. Si azzerano a ogni apertura.
"""
import itertools
from test_modello import DEMO


def _apri(sandbox, w=1920, h=1000):
    pg = sandbox(w, altezza=h); pg.js(DEMO); pg.aspetta(500)
    pg.js("csOpen(); pasSchemaApri('grafico')"); pg.aspetta(400)
    return pg


def test_grid_cornice_intorno_al_piano(sandbox):
    pg = _apri(sandbox)
    r = pg.js("""(function(){var g=document.querySelector('#ps-mappa .mp-g').getBoundingClientRect(), c=document.querySelector('#ps-mappa .mp-gc').getBoundingClientRect();
      return [Math.abs(g.left-c.left)<=2, Math.abs(g.right-c.right)<=2, Math.abs(g.top-c.top)<=2, Math.abs(g.bottom-c.bottom)<=2, getComputedStyle(document.querySelector('.mp-gc')).borderTopStyle]})()""")
    assert r[:4] == [True] * 4 and r[4] == 'dashed', r
    assert pg.js("document.querySelector('.mp-gc span').textContent") == 'Grid'
    assert pg.js("document.querySelectorAll('#mappa .mp-k [data-fp=grid]').length") == 0, 'Grid non occupa caselle'
    pg.nessun_errore()


def test_red_flag_nel_grafico_come_le_regole(sandbox):
    pg = _apri(sandbox)
    ids = pg.js("RF_VALUTATE")
    assert pg.js("[].map.call(document.querySelectorAll('#ps-box [data-ps-rf]'),function(b){return b.getAttribute('data-ps-rf')})") == ids
    assert pg.js("document.querySelectorAll('#mappa .mp-p.rf-a, #mappa .mp-p.rf-r').length") == 0, 'senza red flag il grafico è pulito'
    for n in (1, 2, 3):
        for combo in itertools.combinations(ids, n):
            pg.js("_psRf={}; " + "".join("_psRf[%r]=true;" % k for k in combo) + " psRfDisegna()")
            e = pg.js("""(function(){var f={};Object.keys(_psRf).forEach(function(k){f[k]={attivo:true,dal:0}}); var c={id:'',state:{redFlags:{flags:f}}}, o=[];
              [].forEach.call(document.querySelectorAll('#mappa .mp-p[data-fp]'),function(b){var p=b.getAttribute('data-fp'), k=rfLivello(c,p).k;
                if(b.classList.contains('rf-r')!==(k==='r')||b.classList.contains('rf-a')!==(k==='a')) o.push(p+' '+k+' '+b.className);});
              var kg=rfLivello(c,'grid').k, g=document.querySelector('.mp-gc'); if(g.classList.contains('rf-r')!==(kg==='r')) o.push('grid '+kg); return o})()""")
            assert e == [], (combo, e)
    # tre red flag che pesano su Open: Open non si può (la somma), Move sì
    pg.js("_psRf={statine:true,diabete:true,ipertensione:true}; psRfDisegna()")
    assert pg.js("[].every.call(document.querySelectorAll('#mappa .mp-p[data-fp=open]'),function(b){return b.classList.contains('rf-r')})")
    assert not pg.js("[].some.call(document.querySelectorAll('#mappa .mp-p[data-fp=move]'),function(b){return b.classList.contains('rf-r')})")
    pg.nessun_errore()


def test_red_flag_si_azzerano_e_si_cliccano(sandbox):
    pg = _apri(sandbox)
    pg.p.click('#ps-box [data-ps-rf="osteoporosi"]'); pg.aspetta(150)
    assert pg.js("document.querySelector('#ps-box [data-ps-rf=osteoporosi]').classList.contains('on')")
    pg.js("pasSchemaApri('regole')"); pg.aspetta(150); pg.js("pasSchemaApri('grafico')"); pg.aspetta(200)
    assert pg.js("document.querySelectorAll('#ps-box [data-ps-rf].on').length") == 0
    assert pg.js("document.querySelectorAll('#mappa .rf-a, #mappa .rf-r').length") == 0
    pg.nessun_errore()


def test_grafico_a_meta_schermo(sandbox):
    for w, h in ((960, 900), (940, 860)):
        pg = _apri(sandbox, w, h)
        pg.js("_psRf={statine:true,diabete:true,ipertensione:true}; psRfDisegna()")
        r = pg.js("""(function(){var b=document.getElementById('ps-box').getBoundingClientRect(), s=document.querySelector('#ps-box .ps-rfsel').getBoundingClientRect(), m=document.querySelector('#ps-mappa').getBoundingClientRect();
          return [s.right<=b.right+1, m.top>=s.bottom-1, document.getElementById('ps-box').scrollHeight<=document.getElementById('ps-box').clientHeight+2]})()""")
        assert r == [True, True, True], (w, r)
        pg.nessun_errore()
