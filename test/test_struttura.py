"""
STRUTTURA (10/12/2026): controlli sul codice stesso, senza aprire pagine. Servono a non rompere i collegamenti
tra i pezzi quando si aggiunge o si sposta qualcosa.
- Ogni file che una pagina carica (script, cornici, pagine dei protocolli) esiste.
- Ogni tabella di Supabase che il codice usa esiste davvero. L'elenco delle tabelle vere è scritto qui sotto
  (letto da Supabase il 10/12/2026, in sola lettura): quando si crea una tabella nuova, si aggiunge anche qui.
- Problemi noti che aspettano una decisione di Paolo: sono segnati come "attesi". La prova ricorda che ci sono e
  diventa rossa il giorno in cui vengono risolti, così si toglie il segno.
"""
import os, re
import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGINE = ['index.html', 'esercizi.html', 'self.html', 'load.html', 'move.html']
SORG = {p: open(os.path.join(RADICE, p), encoding='utf-8').read() for p in PAGINE}

TABELLE_SUPABASE = {'disponibilita', 'esercizi_stato', 'exercises', 'giornata', 'mese_chiuso', 'ore_log', 'push_chiavi',
                    'push_iscrizioni', 'riu_giro', 'riu_ora', 'riu_puo', 'riu_sera', 'riu_sera_giro', 'riu_sera_puo',
                    'riu_sera_stato', 'riunione_stato', 'scheda', 'sessions', 'tariffa', 'trainer', 'varie'}
# il codice le usa ma su Supabase non ci sono (10/12/2026): le pagine Prezzi e Incassi extra delle Ore non possono salvare
MANCANTI_NOTE = {'prezzo', 'incasso_extra'}


@pytest.mark.parametrize('pagina', PAGINE)
def test_i_file_caricati_esistono(pagina):
    s = SORG[pagina]
    file = set(re.findall(r'<script[^>]+src="([^":]+)"', s)) | set(re.findall(r"prototipoOpen\('([a-z\-]+\.html)'", s))
    file |= set(re.findall(r"entra:'([a-z\-]+\.html)'", s))
    mancano = [f for f in file if not os.path.exists(os.path.join(RADICE, f))]
    assert mancano == [], mancano


def test_tabelle_di_supabase_esistono():
    usate = set()
    for s in SORG.values():
        usate |= set(re.findall(r"rest/v1/([a-z_]+)", s))
    nuove = usate - TABELLE_SUPABASE - MANCANTI_NOTE
    assert nuove == set(), 'il codice usa tabelle che su Supabase non ci sono: %s' % sorted(nuove)
    assert MANCANTI_NOTE <= usate, 'una tabella segnata come mancante non è più usata: toglierla dall\'elenco'


@pytest.mark.xfail(strict=True, reason='10/12/2026: le tabelle prezzo e incasso_extra mancano su Supabase. Crearle o togliere il codice è una decisione di Paolo')
def test_nessuna_tabella_mancante():
    assert not MANCANTI_NOTE


@pytest.mark.xfail(strict=True, reason='10/12/2026: la password admin è scritta in chiaro nel file pubblicato. Spostarla è una decisione di Paolo')
def test_nessuna_password_in_chiaro_nel_file():
    assert not re.search(r"var _ADMIN_PWD\s*=\s*'[^']+'", SORG['index.html'])
