# hob_cite.py batches | write: citation rows of Leviathan (1651): the places where Hobbes names a text of the collection's Latin
# sources and gives its words in English (shared wording cannot find a translation). Run with python3 -I.
#  - The places (CITES below), found by searching the text for the authors and works of the collection (Cicero, Seneca, Justinian,
#    the Digest, Aquinas, Grotius, Suárez, Bellarmine; tools/transcription/hob_reuse.py screens the Latin). Each names the author
#    and the kind of text, not the book and section: the candidate places are the passages of the source that say what Hobbes
#    gives (found by searching the Latin for the words his English renders).
#    Left out: Hobbes's mentions of Cicero, Aristotle and Thomas as authorities without a passage (I.4.13, II.21.9, II.26.1,
#    IV.46.37, IV.46.40); Suárez's De concursu, motione et auxilio Dei (I.8.27) and Bellarmine's De summo pontifice (III.42),
#    which the collection does not hold; Coke upon Littleton (II.26.11 margin), not in the collection.
#  - batches: one batch for Claude Sonnet (CITE_PROMPT_HOB.md), work/hobbes/cite/in/c01.txt: Hobbes's context and the candidate
#    passages.
#  - write: each verdict "row" becomes a row of step C in editions/hobbes-leviathan-1651/passes/<text id>.json, ids 12000 + n.
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = 'hobbes-leviathan-1651'
D = os.path.join(WORK, 'hobbes', 'cite')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'CITE_PROMPT_HOB.md')
BASE = 12000
# (key, unit, words of Hobbes that name the source, text id, [(work, locus)] candidate places)
CITES = [
    ('C1', 'I.5.7', 'Cicero sayth of them somewhere', 'cicero-latin', [('De divinatione', '2.119'), ('Lucullus', '36')]),
    ('C2', 'IV.46.11', 'as Cicero saith, who was one of them', 'cicero-latin', [('De divinatione', '2.119'), ('Lucullus', '36')]),
    ('C3', 'I.16.3', 'Cicero useth it where he saies', 'cicero-latin', [('De oratore', '2.102')]),
    ('C4', 'II.24.5', 'even Cicero', 'cicero-latin', [('Pro Caecina', '73'), ('Pro Caecina', '74'), ('Pro Caecina', '70')]),
    ('C5', 'II.28.21', 'And Cicero sayes', 'cicero-latin', [('Pro Caecina', '100')]),
    ('C6', 'II.26.29', 'In the Institutions of Justinian', 'institutes-latin',
     [('Institutes', 'Inst. 1.2.4'), ('Institutes', 'Inst. 1.2.5'), ('Institutes', 'Inst. 1.2.6'), ('Institutes', 'Inst. 1.2.7'),
      ('Institutes', 'Inst. 1.2.8'), ('Institutes', 'Inst. 1.2.9')]),
]
# rows the reader names in a reason but could not give (one verdict a citation): C4 has two quotations; the second renders Pro Caecina 70
EXTRA_ROWS = [('C4b', 'II.24.5', 'And again', 'cicero-latin', 'Pro Caecina 70',
               'Take away the Civill Law, and no man knows what is his own, and what another mans.',
               'etenim hoc sublato nihil est qua re exploratum cuiquam possit esse quid suum aut quid alienum sit',
               'translation', 1.0, "The second quotation in the place: Cicero's words on the civil law taken away (the reader of C4).")]
WORKN = {'cicero-latin': 'Cicero', 'institutes-latin': 'Justinian, Institutiones'}
LINK = {'De divinatione': 'phi0474.phi053', 'De oratore': 'phi0474.phi037', 'Pro Caecina': 'phi0474.phi011', 'Lucullus': 'phi0474.phi045'}


def segs():
    s = json.load(open(os.path.join(WORK, 'latlib', 'segments.json'), encoding='utf-8'))
    j = json.load(open(os.path.join(WORK, 'latlib', 'justinian.json'), encoding='utf-8'))
    return {(x['work'], x['locus']): x['text'] for x in s + j}


def batches():
    T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
    S = segs(); os.makedirs(os.path.join(D, 'in'), exist_ok=True); os.makedirs(os.path.join(D, 'out'), exist_ok=True)
    lines = ['# Batch c01: %d citations' % len(CITES), '']
    for key, uid, words, tid, cands in CITES:
        t = T[uid]['text']; i = t.find(words); assert i >= 0, (key, words)
        lines += ['## %s' % key, 'Leviathan %s; Hobbes names: "%s"' % (uid, words),
                  'HOBBES: ' + t[max(0, i - 500):i] + '[[' + words + ']]' + t[i + len(words):i + len(words) + 900], '']
        for w, l in cands:
            lines += ['CANDIDATE %s %s %s: %s' % (WORKN[tid], w, l, S[(w, l)][:2500]), '']
    open(os.path.join(D, 'in', 'c01.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
    jobs = [{'task': 'Leviathan 1651: read the citations of Cicero and Justinian against the candidate places (c01, %d citations)' % len(CITES),
             'model': 'Claude Sonnet', 'prompt': 'Read %s and follow it. Input: %s. Output: %s.' % (PROMPT, os.path.join(D, 'in', 'c01.txt'), os.path.join(D, 'out', 'c01.json'))}]
    json.dump(jobs, open(os.path.join(D, 'jobs_cite.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('citations', len(CITES), 'jobs', len(jobs))


def write(date):
    T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
    S = segs()
    V = {x['key']: x for x in json.load(open(os.path.join(D, 'out', 'c01.json'), encoding='utf-8'))['items']}
    by = collections.defaultdict(list); n = 0
    cites = list(CITES)
    for key, uid, words, tid, loc, pas, src, lab, conf, why in EXTRA_ROWS:
        V[key] = {'verdict': 'row', 'locus': loc, 'passage': pas, 'source': src, 'label': lab, 'confidence': conf, 'reason': why}
        cites.append((key, uid, words, tid, []))
    for key, uid, words, tid, cands in cites:
        v = V.get(key)
        if not v or v.get('verdict') != 'row': continue
        t = T[uid]['text']; i = t.find(v['passage'])
        if i < 0: print('passage not found', key); continue
        w, l = v['locus'].rsplit(' ', 1) if tid == 'cicero-latin' else ('Institutes', v['locus'])
        if (w, l) not in S or v['source'] not in S[(w, l)]: print('source not found', key, v['locus']); continue
        links = [['Perseus', 'https://scaife.perseus.org/reader/urn:cts:latinLit:%s.perseus-lat2:%s/' % (LINK[w], l)]] if w in LINK else []
        by[tid].append({'id': BASE + n, 'unit': uid, 'at': [['t', i, i + len(v['passage'])]], 'family': 'C',
                        'work': ('Cicero, ' + w) if tid == 'cicero-latin' else WORKN[tid], 'locus': l, 'page': '', 'inNote': False,
                        'label': v.get('label', 'citation'), 'confidence': v.get('confidence', 0.8), 'status': 'match', 'step': 'C',
                        'passage': v['passage'], 'source': v['source'], 'reason': v.get('reason', ''), 'links': links,
                        'citation': words})
        n += 1
    for tid, rows in by.items():
        p = os.path.join(ROOT, 'editions', ED, 'passes', tid + '.json')
        P = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {
            'format': 'nle-pass/1', 'edition': ED, 'text': tid, 'date': date, 'textLayer': '',
            'table': {'pass': 'editions/%s/passes/%s.json' % (ED, tid), 'steps': {}, 'description': '', 'sourceLabel': 'source'}, 'rows': []}
        P['rows'] = [r for r in P['rows'] if r.get('step') != 'C'] + rows
        P['table']['steps']['C'] = ("Hobbes's citations of %s by name, each read against the candidate places by Claude Sonnet "
                                    "(tools/transcription/hob_cite.py, CITE_PROMPT_HOB.md): his English and the Latin it renders" % WORKN[tid])
        if not P['table']['description']:
            P['table']['description'] = "Hobbes's quotations of %s in English, where he names the author (Leviathan, 1651)." % WORKN[tid]
        if not P['textLayer']:
            P['textLayer'] = ('Perseus Digital Library (TEI, CC BY-SA 4.0); De legibus from The Latin Library (tools/transcription/latin_sources.py).'
                              if tid == 'cicero-latin' else 'The Latin Library (thelatinlibrary.com/justinian.html), cut by paragraph (tools/transcription/justinian_sources.py).')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        json.dump(P, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(tid, len(rows))


if __name__ == '__main__':
    batches() if sys.argv[1] == 'batches' else write(sys.argv[2])
