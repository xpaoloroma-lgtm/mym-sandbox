import pytest
"""CRESCITA NEL TEMPO (7/12/2026): un cliente con tre anni di storia, tutte le red flag, una nota lunga;
260 clienti in più e 25 richieste in attesa. Le pagine devono restare della stessa forma: le cose si accumulano, l'interfaccia no."""

PESA = r"""
(function(){
  window.MYM_DEMO=true; _csList=demoGenera();
  var c=_csList.filter(function(x){return x.id==='Giulia Santoro'})[0], st=c.state;
  // 3 anni di passaggi avanti e indietro
  var giro=['open','load','open','self','open','move','open','load','self','open','grid','open'];
  st.passaggi=[]; var t=Date.now()-1000*86400*1000;
  for(var i=1;i<giro.length;i++){ t+=86400000*80; st.passaggi.push({id:'px'+i,da:giro[i-1],a:giro[i],motivo:['obiettivo','infortunio','rientro','frequenza'][i%4],pt:['Ale','Fil','PR'][i%3],ts:t,fatto:t,stato:i%3?'approvato':'libero'}); }
  // sedute di 3 anni
  st.journal=st.journal||[]; for(var g=1000; g>0; g-=4){ var d=new Date(Date.now()-g*86400000); st.journal.push({ts:d.toISOString(),kind:'session',proto:'open',pt:'Ale'}); }
  // tutte le red flag + custom, nota lunga
  st.redFlags={flags:{},custom:{attivo:true,nome:'Protesi anca destra',cosaFare:'niente flessione oltre 90 gradi',dal:Date.now()-86400000*300}};
  ['beta-bloccanti','statine','diabete','ipertensione','osteoporosi','asma','post-malattia'].forEach(function(k,i){ st.redFlags.flags[k]={attivo:true,note:'nota '+k,dal:Date.now()-86400000*(30*i+5)}; });
  st.notaCliente='Lavora su turni, il martedì arriva sempre stanco. Ginocchio destro operato nel 2023 (menisco). Preferisce non fare esercizi a terra. Ha chiesto di non parlare di dieta.';
  // 10 progressioni chiuse
  st.openArchive=st.openArchive||[]; for(var k=0;k<10;k++){ var e=new Date(Date.now()-86400000*(90*k+20)).toISOString(); st.openArchive.push({label:'Prova '+k,esito:k%2?'completata':'interrotta',motivo:k%2?'':'Infortunio o dolore',step:k%2?9:3,stepTot:9,endDate:e,ptChiusura:'Ale'}); st.journal.push({ts:e,kind:k%2?'progression_complete':'progression_end',proto:'open',pt:'Ale',detail:'Prova '+k+(k%2?'':' · interrotta · 3/9 · Infortunio o dolore')}); }
  // sala piena: 300 clienti
  for(var n=0;n<260;n++) _csList.push({id:'Cliente '+('00'+n).slice(-3), ts:Date.now(), state:{journal:[{ts:new Date(Date.now()-86400000*(n%60)).toISOString(),kind:'session',proto:['open','self','load','move'][n%4],pt:'Ale'}],demoProto:['open','self','load','move'][n%4], redFlags:{flags:n%5?{}:{statine:{attivo:true,dal:Date.now()}}}}});
  // tante richieste in attesa
  for(var q=0;q<25;q++){ var cc=_csList[40+q]; cc.state.passaggi=cc.state.passaggi||[]; cc.state.passaggi.push({id:'rq'+q,da:'open',a:'grid',motivo:'infortunio',pt:'Ale',ts:Date.now()-q*3600000,stato:'attesa'}); }
  ingressoClose(); csOpen();
})();
"""


def _pesante(pg):
    pg.js(PESA); pg.aspetta(1200)


@pytest.mark.parametrize('larghezza', (960, 1920))
def test_quadro_resta_della_stessa_forma(sandbox, larghezza):
    pg = sandbox(larghezza)
    _pesante(pg)
    pg.js("_clAperto='Giulia Santoro'; _clPtScelto={id:'Giulia Santoro',pt:'PR'}; clDisegna()"); pg.aspetta(600)
    # quanti fatti dipende solo dall'altezza della finestra, mai dal cliente
    assert pg.js("document.querySelectorAll('#cl-scheda .cl-eventi .sto-v').length") == pg.js("clQuantiFatti()")
    assert 'in Dettagli' in pg.js("document.querySelector('#cl-scheda .cl-ev-altri').textContent")
    assert pg.js("document.querySelectorAll('#cl-scheda .cs-testa .cl-rf').length") <= 4, 'al massimo 3 red flag + N'
    nota = pg.js("(function(){var n=document.querySelector('#cl-scheda .cl-nota');return [n.scrollHeight,n.clientHeight]})()")
    assert nota[1] <= 50, 'la nota sta in due righe'
    assert pg.js("(function(){var e=document.getElementById('cl-scheda');return e.scrollHeight-e.clientHeight})()") <= 1, 'tutto dentro, senza scorrere'
    pg.nessun_errore()


def test_dettagli_anni_passati_chiusi(sandbox):
    pg = sandbox(1920)
    _pesante(pg)
    pg.js("cdOpen('Giulia Santoro')"); pg.aspetta(800)
    anni = pg.js("[].map.call(document.querySelectorAll('#cd-sto .sto-anno'),function(e){return e.getAttribute('data-sto-mese')+(e.classList.contains('aperto')?'+':'')})")
    assert len(anni) >= 2 and not any(a.endswith('+') for a in anni), anni
    pg.js("document.querySelector('#cd-sto .sto-anno .sto-mt').click()"); pg.aspetta(300)
    assert pg.js("document.querySelectorAll('#cd-sto .sto-anno.aperto .sto-anno-mesi .sto-mese').length") >= 6
    # le red flag accese sono righe compatte; le schede per modificarle solo a richiesta
    assert pg.js("document.querySelectorAll('#cd-rf .cd-rf2-r').length") == 8
    assert pg.js("!!document.getElementById('cd-rf-carte')") is False
    pg.nessun_errore()


def test_admin_non_diventa_un_muro(sandbox):
    pg = sandbox(960)
    _pesante(pg)
    pg.js("adminOpen()"); pg.aspetta(800)
    assert pg.js("document.querySelectorAll('#pas-admin .pas-riga.attesa').length") == 8
    pg.js("document.querySelector('[data-pas-tutte]').click()"); pg.aspetta(300)
    assert pg.js("document.querySelectorAll('#pas-admin .pas-riga.attesa').length") == 26   # +1: Ilaria Conte, richiesta in attesa tra i casi demo
    assert pg.js("document.querySelectorAll('#pas-admin .pas-riga:not(.attesa):not(.fuori)').length") <= 5
    assert pg.js("document.querySelectorAll('#pas-admin .pas-riga.fuori').length") <= 5, 'fuori regola: al massimo 5, gli altri a richiesta'
    if pg.js("!!document.querySelector('[data-fr-tutti]')"):
        pg.js("document.querySelector('[data-fr-tutti]').click()"); pg.aspetta(300)
        assert pg.js("document.querySelectorAll('#pas-admin .pas-riga.fuori').length") > 5
    pg.nessun_errore()


def test_pagina_red_flag_righe_tutte_uguali(sandbox):
    pg = sandbox(960)
    _pesante(pg)
    pg.js("rfpOpen()"); pg.aspetta(800)
    alte = pg.js("[].map.call(document.querySelectorAll('.rfp-cli'),function(e){return e.offsetHeight})")
    assert alte and max(alte) - min(alte) <= 4, 'stessa altezza con 1 o con 8 red flag'
    # il semaforo del cliente segue la regola vera (somma delle red flag)
    assert pg.js("rfpCodiceCliente(_csList.filter(function(c){return c.id==='Giulia Santoro'})[0])") == pg.js("['lift','load','self','open','move','grid'].map(function(p){return rfLivello(_csList.filter(function(c){return c.id==='Giulia Santoro'})[0],p).k}).join('')")
    pg.nessun_errore()
