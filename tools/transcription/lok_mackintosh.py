# lok_mackintosh.py: Mackintosh's Letter to Pitt (1792) quotes Locke, Second Treatise §§ 157-158, in its Appendix (App.1.1). The rows
# were found against the keyed text of 1690 (EEBO-TCP A48901, by printed page; tools/transcription/mvg_reuse.py). They point to this
# collection's edition of 1764 (locke-two-treatises-1764): the source passage in the words of 1764, the locus the section, the page of
# 1690 in the row's note.
# repoint(rows): rows of 1690 (locus "p. 378") or rows already repointed -> rows on 1764. mvg_reuse.py lp --write calls it when it
# writes the pass; lok_reuse.py --write calls refresh(), which redoes the pass on the current text of 1764. The reuse table and the
# catalogue entry come from the pass when tools/convert_mackintosh.py lp runs.
import difflib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lok_shared as S

MK = 'mackintosh-letter-pitt-1792'
TO = S.ED                       # locke-two-treatises-1764
UNITS = ('II.157', 'II.158')
DATE = '2026-12-30'
PASS = os.path.join(S.ROOT, 'editions', MK, 'passes', TO + '.json')
OLD = os.path.join(S.ROOT, 'editions', MK, 'passes', 'locke-two-treatises-1690.json')
TABLE = {'pass': 'editions/%s/passes/%s.json' % (MK, TO),
         'description': "The Appendix's extract from Locke's Second Treatise (sections 157-158), read against the first edition (1690) "
                        "and repointed to the edition of 1764 (locke-two-treatises-1764): the source passages are the words of 1764; each "
                        "row's note gives the page of 1690. status match: confidence >= 0.5.",
         'sourceLabel': 'source (Locke)'}


def units():
    return {u['id']: u for u in S.load(os.path.join(S.ROOT, 'editions', TO, 'text.json'))['units'] if u['id'] in UNITS}


def span(T, src):
    """The unit of UNITS and the span of its text that holds the words of src: the matching blocks of two words or more."""
    q = [w for w, a, b in S.word_spans(src)]; best = None
    for uid in UNITS:
        W = S.word_spans(T[uid]['text'])
        sm = difflib.SequenceMatcher(None, [w for w, a, b in W], q, autojunk=False)
        bl = [b for b in sm.get_matching_blocks() if b.size >= 2]
        n = sum(b.size for b in bl)
        if bl and (not best or n > best[0]): best = (n, uid, W[bl[0].a][1], W[bl[-1].a + bl[-1].size - 1][2])
    n, uid, a, b = best
    assert n >= 0.8 * len(q), (src[:60], n, len(q))
    return uid, a, b, n


def shared(p, q):
    """The words of passage p in runs of four or more shared with q (the count the reason gives)."""
    sm = difflib.SequenceMatcher(None, [w for w, a, b in S.word_spans(p)], [w for w, a, b in S.word_spans(q)], autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks() if b.size >= 4)


def repoint(rows, T=None):
    T = T or units(); out = []
    for r in rows:
        loc90 = r['note'].split(': ', 1)[1].split(' (')[0] if r.get('note') else r['locus']
        uid, a, b, _ = span(T, r['source'])
        n = shared(r['passage'], T[uid]['text'][a:b])
        x = dict(r)
        x.update({'work': 'Locke, Two Treatises of Government (London 1764)', 'locus': uid, 'page': '', 'source': T[uid]['text'][a:b],
                  'reason': "%d words of Locke's Second Treatise, § %s (1690, %s), in runs of four or more, which Mackintosh quotes."
                            % (n, uid.split('.')[1], loc90),
                  'links': [['Locke %s' % uid, '?ed=%s#%s' % (TO, uid)]], 'toUnit': uid,
                  'note': '1690: %s (EEBO-TCP A48901). First read against the keyed text of 1690.' % loc90})
        out.append(x)
    return out


def write(rows, steps):
    P = {'format': 'nle-pass/1', 'edition': MK, 'text': TO, 'date': DATE, 'table': dict(TABLE, steps=steps), 'rows': rows}
    P['table'] = {k: P['table'][k] for k in ('pass', 'steps', 'description', 'sourceLabel')}
    S.dump(P, PASS)
    if os.path.exists(OLD): os.remove(OLD)
    return P


def refresh():
    """Redo the pass on the current text of 1764 (from the 1690 pass if it is still there). True if the pass changed: then
    tools/convert_mackintosh.py lp has to run for the reuse table."""
    src = OLD if os.path.exists(OLD) else PASS
    P0 = S.load(src); before = open(PASS, encoding='utf-8').read() if os.path.exists(PASS) else ''
    write(repoint(P0['rows']), P0['table']['steps'])
    changed = open(PASS, encoding='utf-8').read() != before
    print(MK, len(P0['rows']), 'rows on', TO, '(pass changed: rerun tools/convert_mackintosh.py lp)' if changed else '(pass unchanged)')
    return changed


if __name__ == '__main__':
    refresh()
