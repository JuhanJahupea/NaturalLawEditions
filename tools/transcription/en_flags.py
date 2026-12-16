# en_flags.py batches <layer> <plain_fr> <dir> [28] | merge <layer> <dir>: the translation check of an aligned English layer.
# batches: one item per unit with its aligned pairs (French sentences of a group, English sentences of the group) for the agent
# prompt TRANSLATE_CHECK_PROMPT_BURLAMAQUI.md. --chars N: batches of at most N characters (and the unit count), one pair a line.
# --only <json>: only these units, {"sid": null (all its pairs) or [k, ...]}. merge: the flags whose phrases stand in their pair go into
# the layer's units as flags; a unit or pair not in the batches keeps its flags.
import sys, json, glob, collections
mode = sys.argv[1]
if mode == 'batches':
    lf, pf, d = sys.argv[2:5]; bs = int(sys.argv[5]) if len(sys.argv) > 5 else 28
    L = json.load(open(lf))['units']; PL = json.load(open(pf)); items = []
    ONLY = json.load(open(sys.argv[sys.argv.index('--only') + 1])) if '--only' in sys.argv else None
    for sid, u in L.items():
        if ONLY is not None and sid not in ONLY: continue
        t = PL[sid]; fr = [t[a:b] for a, b in u['fr']]
        items.append({'sid': sid, 'pairs': [{'k': k, 'fr': ' '.join(fr[i] for i in g[0]), 'en': ' '.join(u['sents'][j] for j in g[1])}
                                            for k, g in enumerate(u['align']) if ONLY is None or ONLY[sid] is None or k in ONLY[sid]]})
    import os; os.makedirs(d + '/in', exist_ok=True); os.makedirs(d + '/out', exist_ok=True)
    if '--chars' in sys.argv:   # batches by size (at most bs units, about N characters), one pair a line
        N = int(sys.argv[sys.argv.index('--chars') + 1]); B = [[]]
        for it in items:
            if B[-1] and (len(B[-1]) >= bs or len(json.dumps(B[-1] + [it], ensure_ascii=False)) > N): B.append([])
            B[-1].append(it)
        for b, part in enumerate(B): open('%s/in/t%03d.json' % (d, b), 'w').write('[\n' + ',\n'.join(
            '{"sid": %s, "pairs": [\n%s]}' % (json.dumps(it['sid']), ',\n'.join(json.dumps(pr, ensure_ascii=False) for pr in it['pairs'])) for it in part) + '\n]\n')
        print(len(items), 'units', len(B), 'batches'); sys.exit()
    for b in range(0, len(items), bs): json.dump(items[b:b + bs], open('%s/in/t%03d.json' % (d, b // bs), 'w'), ensure_ascii=False)
    print(len(items), 'units', (len(items) + bs - 1) // bs, 'batches')
else:
    lf, d = sys.argv[2:4]; L = json.load(open(lf))
    pairs = {(it['sid'], pr['k']): pr for f in glob.glob(d + '/in/*.json') for it in json.load(open(f)) for pr in it['pairs']}
    ORDER = [(it['sid'], pr['k']) for f in sorted(glob.glob(d + '/in/*.json')) for it in json.load(open(f)) for pr in it['pairs']]
    SEQ = {x: j for j, x in enumerate(ORDER)}
    T = {'mistranslation', 'shift', 'omission', 'addition', 'terminology', 'false friend'}; fl = collections.defaultdict(list); bad = collections.Counter()
    for f in sorted(glob.glob(d + '/out/*.json')):
        for x in json.load(open(f))['flags']:
            pr = pairs.get((x['sid'], x['k']))
            # the English of a pair can stand in the pair before or after it, where the aligner was off by one sentence
            # (also across a unit boundary: the Dialogue's units are pages, and a sentence can run over two)
            i = SEQ.get((x['sid'], x['k']), -9)
            near = lambda e: any(e in (pairs.get(ORDER[j]) or {}).get('en', '') for j in (i, i - 1, i + 1) if 0 <= j < len(ORDER))
            if not pr or (x['fr'] and x['fr'] not in pr['fr']) or (x['en'] and not near(x['en'])) or x['type'] not in T: bad['dropped'] += 1; continue
            if any((f['k'], f['fr'], f['en']) == (x['k'], x['fr'], x['en']) for f in fl[x['sid']]): bad['repeated'] += 1; continue
            fl[x['sid']].append({'k': x['k'], 'fr': x['fr'], 'en': x['en'], 'type': x['type'], 'sev': int(x.get('severity', x.get('sev', 1))), 'note': x['note']})
    for sid, u in L['units'].items():
        ks = {k for (s2, k) in pairs if s2 == sid}
        if ks: u['flags'] = sorted([f for f in u.get('flags', []) if f['k'] not in ks] + fl.get(sid, []), key=lambda f: f['k'])
    with open(lf, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
    print(sum(len(v) for v in fl.values()), 'flags in', len(fl), 'units', dict(bad))
