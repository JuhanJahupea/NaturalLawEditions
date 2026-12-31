# The tables of the citation rows (editions/<ed>/passes/additions.json, step CG; tools/transcription/cg_rows.py).
# A converter calls texts() before tools/nle.py write_tables: a citation row can name a text the edition's other rows do not
# name, and write_tables writes a table only for a text of the converter's list.
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def _head_catalogue():
    r = subprocess.run(['git', 'show', 'HEAD:catalogue.json'], cwd=ROOT, capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else json.load(open(os.path.join(ROOT, 'catalogue.json')))

# the label of the cited passages, as most tables against the text give it
SOURCE_LABEL = {'cicero-latin': 'source (Cicero)', 'seneca-latin': 'source (Seneca)', 'digest-latin': 'source (Justinian)',
                'codex-latin': 'source (Justinian)', 'institutes-latin': 'source (Justinian)', 'aquinas-summa-latin': 'source (Aquinas)',
                'tacitus-latin': 'source (Tacitus)', 'caesar-latin': 'source (Caesar)', 'wolff-philosophia-practica-1738': 'source (Wolff)',
                'grotius-de-jure-belli-1646': 'source (Grotius)', 'pufendorf-de-jure-naturae-1688': 'source (Pufendorf)',
                'pufendorf-de-officio-1673': 'source (Pufendorf)', 'pufendorf-de-statu-imperii-1667': 'source (Pufendorf)',
                'cumberland-de-legibus-1672': 'source (Cumberland)', 'locke-two-treatises-1764': 'source (Locke)',
                'aurelius-meditations-1742': 'source (Marcus Aurelius)', 'hutcheson-institutio-1745': 'source (Hutcheson)',
                'hutcheson-inquiry-1726': 'source (Hutcheson)', 'vattel-1773': 'source (Vattel)', 'suarez-de-legibus-1612': 'source (Suárez)',
                'kames-sketches-1788': 'source (Sketches)', 'kames-criticism-1785': 'source (Elements of Criticism)'}

# the family a citation row takes where the edition has no table against the text: key, label, colour, dark colour
# (tools/transcription/cg_rows.py writes the family into edition.json, or a converter that sets the families takes them from families())
FAMILY = {'cicero-latin': ('C', 'Cicero', '#8a3b2e', '#e39a8c'), 'seneca-latin': ('S', 'Seneca', '#2c4f86', '#8fb0ea'),
          'digest-latin': ('R', 'Roman law', '#7a5c1e', '#d9b872'), 'codex-latin': ('R', 'Roman law', '#7a5c1e', '#d9b872'),
          'institutes-latin': ('R', 'Roman law', '#7a5c1e', '#d9b872'), 'aquinas-summa-latin': ('T', 'Aquinas', '#6a4c93', '#b9a3e0'),
          'tacitus-latin': ('A', 'Tacitus and Caesar', '#4a6b2e', '#a6cf86'), 'caesar-latin': ('A', 'Tacitus and Caesar', '#4a6b2e', '#a6cf86'),
          'grotius-de-jure-belli-1646': ('G', 'Grotius', '#2f6b4f', '#7cc4a0'), 'pufendorf-de-jure-naturae-1688': ('P', 'Pufendorf', '#6a4c93', '#b9a1e0'),
          'pufendorf-de-officio-1673': ('P', 'Pufendorf', '#6a4c93', '#b9a1e0'), 'pufendorf-de-statu-imperii-1667': ('P', 'Pufendorf', '#6a4c93', '#b9a1e0'),
          'cumberland-de-legibus-1672': ('Cu', 'Cumberland', '#5a6b12', '#bccf5f'), 'locke-two-treatises-1764': ('Lo', 'Locke', '#b5462f', '#f08a72'),
          'aurelius-meditations-1742': ('Au', 'Marcus Aurelius', '#5c4b2a', '#d9b77a'), 'hutcheson-institutio-1745': ('H', 'Hutcheson', '#a0522d', '#e8a070'),
          'hutcheson-inquiry-1726': ('Hu', 'Hutcheson, Inquiry', '#a0522d', '#e8a070'), 'vattel-1773': ('V', 'Vattel', '#6a4c93', '#b9a1e0'),
          'wolff-philosophia-practica-1738': ('W', 'Wolff', '#b5462f', '#f08a72'), 'suarez-de-legibus-1612': ('U', 'Suárez', '#0f7480', '#6fc6cf'),
          'kames-sketches-1788': ('S', 'Kames, Sketches of the History of Man', '#7a3f62', '#e0a3c6'),
          'kames-criticism-1785': ('K', 'Kames, Elements of Criticism', '#5b3f8a', '#bba3e6')}
SPARE = ['#3f5f7a', '#7a3f3f', '#3f7a5c', '#6b5a12', '#5a3f7a', '#2e6f8e', '#8a5a2e', '#4a4ab0']

def families(ed, fams):
    """For a converter that writes the families of edition.json itself: its families, and after them a family for each key that
    a citation row of the additions names and the list lacks (label and colours as FAMILY gives them for the row's table)."""
    p = os.path.join(ROOT, 'editions', ed, 'passes', 'additions.json')
    fams = list(fams)
    if not os.path.exists(p): return fams
    have = {f['key'] for f in fams}
    for r in json.load(open(p))['rows']:
        if r['step'] != 'CG' or r['family'] in have: continue
        k, lab, col, dark = FAMILY[r['table']]
        used = {f.get('color') for f in fams}
        if col in used: col = next(c for c in SPARE if c not in used)
        fams.append({'key': r['family'], 'label': lab, 'color': col, 'dark': dark}); have.add(r['family'])
    return fams

# the description of a table that holds only citation rows, for a converter whose tables all come from passes
DESCRIPTION = ('Citation rows (passes/additions.json, step CG): places of the text that the edition names and that hold the point '
               'it cites them for. status match: confidence >= 0.5; possible: below.')

def texts(ed, tx, extra):
    """Adds to the converter's list of texts (tx: dicts with id and sigla) an entry for each table of the edition's
    additions that the list lacks, and to its table headers (extra) the toLayer of a table against an edition and the
    sourceLabel of a table against a source text. A source text keeps its catalogue entry and sigla; an edition is not
    a text of the catalogue (tools/nle.py update_catalogue). Returns tx and extra."""
    p = os.path.join(ROOT, 'editions', ed, 'passes', 'additions.json')
    if not os.path.exists(p): return tx, extra
    want = []
    for r in json.load(open(p))['rows']:
        if r['table'] not in want: want.append(r['table'])
    have = {t['id'] for t in tx}
    cat = _head_catalogue()
    T = {t['id']: t for t in cat['texts']}; E = {e['id']: e for e in cat['editions']}
    extra = dict(extra or {})
    for tid in want:
        if tid in have: continue
        if tid in SOURCE_LABEL: extra.setdefault(tid, {}).setdefault('sourceLabel', SOURCE_LABEL[tid])
        if tid in E:
            e = E[tid]
            tx.append({'id': tid, 'sigla': [], 'author': e.get('author', ''), 'title': e.get('title', ''), 'imprint': e.get('imprint', ''),
                       'date': e.get('date', ''), 'lang': e.get('lang', ''), 'layer': 'The %s edition of this collection.' % tid})
            extra.setdefault(tid, {}).setdefault('toLayer', "The %s edition's transcription (editions/%s/text.json)." % (tid, tid))
        elif tid in T:
            tx.append(dict(T[tid]))
        else:
            raise KeyError('a table of the additions names a text the catalogue does not have: %s' % tid)
    return tx, extra
