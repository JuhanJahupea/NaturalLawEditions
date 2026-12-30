# tur_turnbull_rows.py: Turnbull's reuse of his own earlier books in the Principles of Moral and Christian Philosophy (1740), as two
# passes of editions/turnbull-principles-1740 (TRIAGE J31, item 12.9): the Philosophical Enquiry concerning the Connexion betwixt the
# Doctrines and Miracles of Jesus Christ (1731; the collection holds the 3rd ed. of 1739) and the Treatise on Ancient Painting (1740).
# The rows are the twelve that tools/transcription/tel_reuse.py --suggest found (runs of twelve words or more of Turnbull's own
# wording, third texts left out) and Claude Opus read and kept on 2026-12-22: work/turnbull_life/reuse/principles_suggested.json.
# This script places each passage in the Principles text (text.json, as tools/convert_turnbull.py writes it) and writes the passes.
# Usage: python3 tools/transcription/tur_turnbull_rows.py     (then tools/convert_turnbull.py work/turnbull/data.json)
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK

ED = 'turnbull-principles-1740'
SUG = os.path.join(WORK, 'turnbull_life', 'reuse', 'principles_suggested.json')
AUTH = {'turnbull-miracles-1739': 'Turnbull, A Philosophical Enquiry concerning the Connexion betwixt the Doctrines and Miracles of Jesus Christ (1731; the 3rd ed. of 1739)',
        'turnbull-ancient-painting-1740': 'Turnbull, A Treatise on Ancient Painting (1740)'}
WHY = {   # what Turnbull repeats, per earlier unit (read with both passages)
    'C7.17': 'The ends of the parts of nature judged by their tendency to the good of the whole, as in the Treatise on Ancient Painting.',
    'C7.38': 'The regular and proportionate state as the natural and prosperous one, health as the example: the wording of the Treatise on Ancient Painting.',
    'C7.39': 'The truth and beauty of a figure measured by nature fitting every limb to the strength and activity of the species: the wording of the Treatise on Ancient Painting.',
    'C7.43': 'The pleasure of tragic sorrow carried by the sense of virtue: a long passage of the Treatise on Ancient Painting repeated.',
    'P3.4.10': 'Samples of power and knowledge as the proof of power and knowledge: the argument of the Philosophical Enquiry.',
    'P2.7.2': "Christ's only works of power to hurt, the fig-tree and the swine, and his other works of mercy: the answer of the Philosophical Enquiry repeated.",
    'P2.8.1': 'The divine commission proved once the claims are proved by samples: the wording of the Philosophical Enquiry.',
    'P2.8.2': "Christ's miracles appealed to as one continued proof of his mission: the wording of the Philosophical Enquiry.",
    'P2.8.3': 'Samples analogous to the power and knowledge claimed as the proof of a divine mission: the wording of the Philosophical Enquiry.'}
DESC = {'turnbull-miracles-1739': "Turnbull's reuse of his Philosophical Enquiry concerning the Connexion betwixt the Doctrines and Miracles of Jesus Christ.",
        'turnbull-ancient-painting-1740': "Turnbull's reuse of his Treatise on Ancient Painting."}
BASE = {'turnbull-miracles-1739': 9000, 'turnbull-ancient-painting-1740': 9200}
STEPS = {'S': 'Shared wording: content-word 4-grams, then word alignment; runs of twelve words or more of Turnbull\'s own wording (tools/transcription/tel_reuse.py --suggest)',
         'K': 'Read by Claude Opus, every candidate: keep or drop'}


def find(u, passage):
    """(part, start, end) of the passage in the unit's text or notes; spaces and quotation marks compared loosely."""
    parts = [('t', u['text'])] + [('n%d' % i, n['text']) for i, n in enumerate(u.get('notes', []))]
    for part, t in parts:
        k = t.find(passage)
        if k >= 0: return part, k, k + len(passage)
    rx = re.compile(r'\s+'.join(re.escape(w) for w in passage.split()))
    for part, t in parts:
        m = rx.search(t)
        if m: return part, m.start(), m.end()
    return None


def main():
    S = json.load(open(SUG, encoding='utf-8'))['rows']
    T = json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))
    U = {u['id']: u for u in T['units']}; ORDER = {u['id']: i for i, u in enumerate(T['units'])}
    rows = collections.defaultdict(list)
    for s in S:
        assert s['edition'] == ED
        at = find(U[s['unit']], s['passage'])
        assert at, ('not found', s['unit'], s['passage'][:60])
        part, a, b = at
        work = AUTH[s['toEdition']]
        rows[s['toEdition']].append({
            'id': 0, 'unit': s['unit'], 'at': [[part, a, b]], 'family': 'T', 'work': work, 'locus': s['toUnit'], 'page': '',
            'inNote': part.startswith('n'), 'label': s['label'], 'confidence': 0.8, 'status': 'match', 'step': 'S',
            'passage': s['passage'], 'source': s['source'],
            'reason': '%d words shared with %s %s in runs of four or more. %s' % (s['words'], work.split(' (')[0], s['toUnit'], WHY[s['toUnit']]),
            'links': [],
            'review': {'step': 'K', 'verdict': 'keep', 'confidence': 0.8, 'reason': 'Read with both passages: ' + WHY[s['toUnit']], 'date': '2026-12-22'},
            'toUnit': s['toUnit']})
    for tid, R in sorted(rows.items()):
        R.sort(key=lambda r: (ORDER[r['unit']], r['at'][0][0] != 't', r['at'][0][0], r['at'][0][1]))
        for i, r in enumerate(R): r['id'] = BASE[tid] + i
        P = {'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': '2026-12-30',
             'textLayer': "The collection's edition %s (editions/%s/text.json)." % (tid, tid),
             'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': STEPS,
                       'description': DESC[tid] + ' status match: confidence >= 0.5.', 'sourceLabel': 'source (Turnbull)'},
             'rows': R}
        fn = os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json')
        with open(fn, 'w', encoding='utf-8') as f: json.dump(P, f, ensure_ascii=False, indent=1); f.write('\n')
        print(fn, len(R), 'rows', [(r['unit'], r['locus'], r['at'][0]) for r in R])


if __name__ == '__main__':
    main()
