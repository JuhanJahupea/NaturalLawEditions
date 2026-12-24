# The readings of the first editions from the keyed texts of ECCO-TCP, for the variants layer of the four Kames editions
# (tools/convert_kames.py, convert_kames_criticism.py, convert_kames_sketches.py, convert_kames_tracts.py).
# tools/transcription/kames_collate.py writes the items to work/<dir>/collation.json and their marks into data.json; here the
# items are read back, checked against the marks that Split found in data.json, and given their passage.
import os
from nle import load

KEYS = ('id', 'unit', 'type', 'content', 'placed', 'passage', 'at', 'wholeNotes', 'otherReadings', 'otherPassage', 'otherPages', 'otherLink')


def part_text(u, part): return u['text'] if part == 't' else u['notes'][int(part[1:])]['text']


def collation(X, data, prefix):
    """The collation items beside data.json (none if collation.json is absent) and the file's counts. Every mark of the prefix in
    data.json has its item, and every item's marks stand as the item gives them."""
    p = os.path.join(os.path.dirname(os.path.abspath(data)), 'collation.json')
    if not os.path.exists(p): return [], None
    C = load(p); U = {u['id']: u for u in X.units}; items = []
    for it in C['items']:
        assert it['id'].startswith(prefix + '.') and it['unit'] in U, it['id']
        assert X.var_at.get(it['id'], []) == it.get('at', []), it['id']
        assert X.older.get(it['id'], []) == it.get('otherReadings', []), it['id']
        assert X.whole.get(it['id'], []) == it.get('wholeNotes', []), it['id']
        it = dict(it)
        if it.get('at'): it['passage'] = ' … '.join(part_text(U[it['unit']], q)[a:b].strip() for q, a, b in it['at'])
        items.append({k: it[k] for k in KEYS if k in it})
    ids = {it['id'] for it in items}
    marks = {v for v in list(X.var_at) + list(X.older) + list(X.whole) if v.startswith(prefix + '.')}
    assert marks <= ids, sorted(marks - ids)[:5]
    return items, C


def editor_ids(X, ids, prefix):
    """The marks of data.json that are not the collation's belong to the editor's items (ids)."""
    for d in (X.var_at, X.older, X.whole):
        rest = {v for v in d if not v.startswith(prefix + '.')} - set(ids)
        assert not rest, sorted(rest)[:5]
