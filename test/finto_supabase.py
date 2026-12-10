"""
SUPABASE FINTO (10/12/2026)
Un piccolo Supabase in memoria, solo per le prove: risponde alle chiamate REST della Sandbox come farebbe quello vero
(leggere con i filtri, scrivere, aggiornare, cancellare), così una prova può salvare una giornata e poi rileggerla.
Il Supabase vero non viene mai toccato.

Si può anche far sbagliare apposta:
- guasto('giornata', 'errore')  → risponde 500
- guasto('giornata', 'rete')    → la chiamata non arriva (come senza rete)
- guasto('giornata', 'rete', volte=1) → solo la prima volta, poi torna a funzionare
- guasto(None, ...)             → tutte le tabelle

Le chiavi delle righe (per "salva sopra se c'è già") sono quelle delle tabelle vere, scritte qui sotto.
"""
import json
from urllib.parse import urlparse, parse_qsl, unquote

CHIAVI = {
    'giornata': ('pt', 'data'),
    'trainer': ('nome',),
    'esercizi_stato': ('id',),
    'riu_giro': ('id',),
    'riu_ora': ('data', 'ora'),
    'riu_puo': ('pt', 'data', 'ora'),
    'riunione_stato': ('pt',),
    'mese_chiuso': ('pt', 'mese'),
    'scheda': ('id',),
    'varie': ('id',),
    'disponibilita': ('pt', 'data'),
}


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _vale(riga, col, cond):
    v = riga.get(col)
    op, _, x = cond.partition('.')
    x = unquote(x)
    if op == 'eq': return str(v) == x or (_num(v) is not None and _num(v) == _num(x))
    if op == 'neq': return str(v) != x
    if op == 'is': return v is None if x == 'null' else str(v).lower() == x
    if op == 'in': return str(v) in [s.strip('"') for s in x.strip('()').split(',')]
    if op in ('gte', 'gt', 'lte', 'lt'):
        a, b = (_num(v), _num(x)) if _num(v) is not None and _num(x) is not None else (str(v), x)
        if v is None: return False
        return {'gte': a >= b, 'gt': a > b, 'lte': a <= b, 'lt': a < b}[op]
    return True


class FintoSupabase:
    def __init__(self, **tabelle):
        self.tab = {k: [dict(r) for r in v] for k, v in tabelle.items()}
        self.scritte = []          # (metodo, tabella, filtri, corpo)
        self.guasti = {}           # tabella o '*' → [modo, volte rimaste (None = sempre)]

    def guasto(self, tabella, modo, volte=None):
        self.guasti[tabella or '*'] = [modo, volte]

    def ripara(self):
        self.guasti = {}

    def righe(self, tabella):
        return self.tab.get(tabella, [])

    def _filtri(self, query):
        return [(k, v) for k, v in parse_qsl(query, keep_blank_values=True) if k not in ('select', 'order', 'limit', 'offset', 'on_conflict')]

    def _scelte(self, tabella, filtri):
        return [r for r in self.tab.setdefault(tabella, []) if all(_vale(r, c, f) for c, f in filtri)]

    def rotta(self, route):
        req = route.request
        u = urlparse(req.url)
        if '/rest/v1/' not in u.path:
            return route.fulfill(status=200, content_type='application/json', body='[]')
        tabella = u.path.split('/rest/v1/', 1)[1].strip('/')
        g = self.guasti.get(tabella) or self.guasti.get('*')
        if g:
            modo, volte = g
            if volte is not None:
                g[1] -= 1
                if g[1] <= 0: self.guasti = {k: v for k, v in self.guasti.items() if v is not g}
            if modo == 'rete':
                return route.abort('internetdisconnected')
            return route.fulfill(status=500, content_type='application/json', body='{"message":"errore finto"}')
        filtri = self._filtri(u.query)
        m = req.method
        if m == 'GET':
            return route.fulfill(status=200, content_type='application/json', body=json.dumps(self._scelte(tabella, filtri)))
        corpo = json.loads(req.post_data) if req.post_data else None
        self.scritte.append((m, tabella, filtri, corpo))
        if m == 'POST':
            nuove = corpo if isinstance(corpo, list) else [corpo]
            ch = CHIAVI.get(tabella)
            fondi = 'merge-duplicates' in (req.headers.get('prefer') or '')
            for r in nuove:
                gia = None
                if ch and all(c in r for c in ch):
                    gia = next((x for x in self.tab.setdefault(tabella, []) if all(str(x.get(c)) == str(r.get(c)) for c in ch)), None)
                if gia is not None and fondi: gia.update(r)
                elif gia is not None: return route.fulfill(status=409, content_type='application/json', body='{"message":"duplicate key"}')
                else: self.tab.setdefault(tabella, []).append(dict(r))
            return route.fulfill(status=201, content_type='application/json', body=json.dumps(nuove))
        if m == 'PATCH':
            for r in self._scelte(tabella, filtri): r.update(corpo or {})
            return route.fulfill(status=200, content_type='application/json', body='[]')
        if m == 'DELETE':
            via = self._scelte(tabella, filtri)
            self.tab[tabella] = [r for r in self.tab.get(tabella, []) if r not in via]
            return route.fulfill(status=200, content_type='application/json', body=json.dumps(via))
        return route.fulfill(status=200, content_type='application/json', body='[]')

    def rotte(self):
        return {'**/*supabase.co/**': self.rotta}
