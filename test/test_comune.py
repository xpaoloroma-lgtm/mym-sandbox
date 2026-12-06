"""Cose che valgono in tutta la Sandbox."""
import pytest
from conftest import LARGHEZZE


@pytest.mark.parametrize('file', ['self.html', 'load.html', 'move.html', 'esercizi.html'])
@pytest.mark.parametrize('larghezza', LARGHEZZE)
def test_la_pagina_si_apre_senza_errori(apri, file, larghezza):
    pg = apri(file, larghezza)
    pg.nessun_errore()
    assert pg.js("document.documentElement.scrollWidth <= innerWidth + 1"), 'la pagina esce di lato'


@pytest.mark.parametrize('larghezza', LARGHEZZE)
def test_la_sandbox_si_apre_senza_errori(sandbox, larghezza):
    pg = sandbox(larghezza)
    pg.nessun_errore()


@pytest.mark.parametrize('file', ['self.html', 'load.html', 'index.html'])
def test_ombra_del_testo_luce_unica(apri, file):
    """5/12: luce in alto a sinistra; il nome sta alto (6 px), il resto basso (2 px); 40% più leggera (0,39)."""
    pg = apri(file, sessione=(file == 'index.html'))
    assert pg.js("ombraFissa(4.6)") == '6px 6px 2px rgba(0,0,0,0.39)'
    for h in (6.1, 3, 2.3):
        assert pg.js("ombraFissa(%s)" % h) == '2px 2px 0.7px rgba(0,0,0,0.39)'


def test_grana_ridotta(apri):
    pg = apri('self.html')
    assert pg.js("getComputedStyle(document.documentElement).getPropertyValue('--grana').trim()") == '0.042'
