# suarez_en_flags.py: the translation check of the English layers of the three Suárez editions (layers/english.json).
# Usage:
#   python3 -I tools/transcription/suarez_en_flags.py batches [--chars N]
#       work/suarez_en/flags/batch_NN.json: one item a unit, {"sid": "LEG:II.6.19", "pairs": [{"k", "la", "en"}]}, at most 30 units
#       and about N characters a batch (default 60000), in the order of the editions (De legibus, Defensio fidei, De triplici
#       virtute). The readers (prompt: tools/transcription/TRANSLATE_CHECK_PROMPT_SUA.md) write work/suarez_en/flags/out/batch_NN.json.
#       Also work/suarez_en/flags/manifest.json: the batches, their units and characters, and the reader assignments.
#   python3 -I tools/transcription/suarez_en_flags.py merge
#       The flags of work/suarez_en/flags/out/ go into the layers. The readers' files stay as returned; FIX below corrects a
#       copy. A flag is kept when its type is one of the six, its Latin stands in its pair, and its English stands in the pair or
#       in the pair before or after it (the aligner can be one sentence off; also across a unit boundary). The units of a batch that
#       has an output file take its flags in place of their old ones; other units keep theirs. Prints the counts and the dropped flags.
# sid prefixes: LEG suarez-de-legibus-1612, DFI suarez-defensio-fidei-1613, TRV suarez-de-triplici-virtute-1621.
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
ED = {'LEG': 'suarez-de-legibus-1612', 'DFI': 'suarez-defensio-fidei-1613', 'TRV': 'suarez-de-triplici-virtute-1621'}
D = os.path.join(WORK, 'suarez_en', 'flags')
TYPES = {'mistranslation', 'shift', 'omission', 'addition', 'terminology', 'false friend'}
# (sid, k, la, en as returned; the fields as merged): a reader's quotation that differs from the pair in a letter, a quotation mark
# or the pair number. Filled in after the readers' files were read (2026-12-23).
FIX = [
    ('LEG:II.17.3', 7, 'bella, regnorum, dominiorum, rerumque diuisio', '‘wars of kingdoms; division of property and of ownership rights’',
     {'en': 'wars of kingdoms; division of property and of ownership rights'}),
    ('LEG:VII.4.7', 3, 'qui non tenentur illi consuetu dini parere', 'the persons who were obliged to obey it',
     {'la': 'qui nõ tenentur illi consuetu dini parere'}),
    ('LEG:VII.6.10', 6, 'propemodũ decretũ vult esse', 'that it be almost a positive command', {'la': 'propemodum decretũ vult esse'}),
    ('DFI:VI.4.15', 4, 'confuse in hoc puncto loquũtur', 'take a mixed view of this matter', {'la': 'cõfuse in hoc puncto loquũtur'}),
    ('TRV:XIII.7.7', 8, 'nam in bello seruanda est æqualitas, quæ in iusto iudicio',
     'it is necessary to preserve in war the same quality as in a just judgment', {'k': 7}),
]

def layer_path(ed): return os.path.join(ROOT, 'editions', ed, 'layers', 'english.json')

def items():
    out = []
    for pf, ed in ED.items():
        L = json.load(open(layer_path(ed), encoding='utf-8'))['units']
        T = {u['id']: u['text'] for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json'), encoding='utf-8'))['units']}
        for uid, u in L.items():
            la = [T[uid][a:b] for a, b in u['fr']]
            out.append({'sid': '%s:%s' % (pf, uid), 'pairs': [{'k': k, 'la': ' '.join(la[i] for i in g[0]), 'en': ' '.join(u['sents'][j] for j in g[1])}
                                                            for k, g in enumerate(u['align'])]})
    return out

def norm(s): return re.sub(r'\s+', ' ', s).strip()

if __name__ == '__main__' and sys.argv[1:2] == ['batches']:
    N = int(sys.argv[sys.argv.index('--chars') + 1]) if '--chars' in sys.argv else 60000
    os.makedirs(os.path.join(D, 'out'), exist_ok=True)
    for f in glob.glob(os.path.join(D, 'batch_*.json')): os.remove(f)
    B = [[]]
    for it in items():
        if B[-1] and (len(B[-1]) >= 30 or len(json.dumps(B[-1] + [it], ensure_ascii=False)) > N): B.append([])
        B[-1].append(it)
    man = []
    for b, part in enumerate(B):
        name = 'batch_%02d.json' % b
        with open(os.path.join(D, name), 'w', encoding='utf-8') as f:
            f.write('[\n' + ',\n'.join('{"sid": %s, "pairs": [\n%s]}' % (json.dumps(it['sid']), ',\n'.join(json.dumps(p, ensure_ascii=False) for p in it['pairs']))
                                       for it in part) + '\n]\n')
        man.append({'batch': name, 'in': 'work/suarez_en/flags/' + name, 'out': 'work/suarez_en/flags/out/' + name, 'units': len(part),
                    'pairs': sum(len(it['pairs']) for it in part), 'chars': len(json.dumps(part, ensure_ascii=False)),
                    'first': part[0]['sid'], 'last': part[-1]['sid']})
    # readers: about 240,000 characters of input each
    R = [[]]; n = 0
    for m in man:
        if R[-1] and n + m['chars'] > 240000: R.append([]); n = 0
        R[-1].append(m['batch']); n += m['chars']
    json.dump({'prompt': 'tools/transcription/TRANSLATE_CHECK_PROMPT_SUA.md', 'batches': man, 'readers': R},
              open(os.path.join(D, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(man), 'batches', sum(m['units'] for m in man), 'units', sum(m['pairs'] for m in man), 'pairs', sum(m['chars'] for m in man), 'chars;',
          len(R), 'readers')

elif __name__ == '__main__' and sys.argv[1:2] == ['merge']:
    order = []; pairs = {}
    for f in sorted(glob.glob(os.path.join(D, 'batch_*.json'))):
        for it in json.load(open(f, encoding='utf-8')):
            for p in it['pairs']: order.append((it['sid'], p['k'])); pairs[(it['sid'], p['k'])] = p
    seq = {x: j for j, x in enumerate(order)}
    done_units = set(); fl = collections.defaultdict(list); bad = collections.Counter(); dropped = []; fixed = 0
    for f in sorted(glob.glob(os.path.join(D, 'out', 'batch_*.json'))):
        src = json.load(open(os.path.join(D, os.path.basename(f)), encoding='utf-8'))
        done_units |= {it['sid'] for it in src}
        for x in json.load(open(f, encoding='utf-8'))['flags']:
            x = dict(x)
            for sid, k, la, en, new in FIX:
                if (x.get('sid'), x.get('k'), x.get('la'), x.get('en')) == (sid, k, la, en): x.update(new); fixed += 1
            key = (x.get('sid'), x.get('k')); p = pairs.get(key); i = seq.get(key, -9)
            near = lambda e: any(norm(e) in norm(pairs[order[j]]['en']) for j in (i, i - 1, i + 1) if 0 <= j < len(order))
            why = ('no pair' if not p else 'type' if x.get('type') not in TYPES else
                   'Latin not in pair' if x.get('la') and norm(x['la']) not in norm(p['la']) else
                   'English not in pair' if x.get('en') and not near(x['en']) else '')
            if why: bad[why] += 1; dropped.append((why, x)); continue
            if any((g['k'], g['fr'], g['en']) == (x['k'], x['la'], x['en']) for g in fl[x['sid']]): bad['repeated'] += 1; continue
            fl[x['sid']].append({'k': x['k'], 'fr': x['la'], 'en': x['en'], 'type': x['type'], 'sev': int(x.get('severity', x.get('sev', 1))), 'note': x['note']})
    assert fixed == len(FIX), (fixed, len(FIX))
    st = collections.Counter()
    for pf, ed in ED.items():
        p = layer_path(ed); L = json.load(open(p, encoding='utf-8'))
        for uid, u in L['units'].items():
            sid = '%s:%s' % (pf, uid)
            if sid in done_units: u['flags'] = sorted(fl.get(sid, []), key=lambda g: g['k'])
            st[pf + ' units'] += 1; st[pf + ' flags'] += len(u['flags']); st[pf + ' units with flags'] += bool(u['flags'])
        with open(p, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
    print(dict(st)); print('dropped', dict(bad))
    for why, x in dropped: print('  %s: %s k%s %r / %r' % (why, x.get('sid'), x.get('k'), x.get('la', '')[:60], x.get('en', '')[:60]))
    types = collections.Counter(g['type'] for v in fl.values() for g in v); sev = collections.Counter(g['sev'] for v in fl.values() for g in v)
    print('types', dict(types), 'severity', dict(sev))
else:
    print(__doc__ if __doc__ else open(__file__).read().split('\nimport ')[0])
