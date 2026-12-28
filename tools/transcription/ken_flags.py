# ken_flags.py: the translation check of the English layer of De jure naturae et gentium (editions/pufendorf-de-jure-naturae-1688,
# layers/english.json, ken_align.py): Kennett's The Law of Nature and Nations (1749) against the Latin of 1688.
#   python3 -I tools/transcription/ken_flags.py batches   writes work/djng_en/flags/batch_NNN.json: one item per unit with its
#       aligned pairs ({"sid", "pairs": [{"k", "fr": Latin sentences of a group, "en": English sentences of the group}]}), about
#       CHARS characters a batch, one pair a line, and work/djng_en/flags/jobs.json, the task lines for the readers (Claude Sonnet,
#       tools/transcription/TRANSLATE_CHECK_PROMPT_KEN.md, BATCHES_PER_TASK batches a task), who write out_NNN.json.
#       Left out: the groups with no Latin (Kennett's chapter CONTENTS) and the title page (Tit).
#   python3 -I tools/transcription/ken_flags.py merge     copies the batches and the readers' files to work/djng_en/flags_merge/
#       (in/tNNN.json, out/tNNN.json) and merges them into the layer with tools/transcription/en_flags.py. The merge keeps a flag
#       whose Latin stands in its pair and whose English stands in the pair or in the pair before or after it.
#   --units A,B,C --dir DIR (batches and merge): only these units, batches and outputs in DIR (the units ken_align.py left without
#       flags because their English changed: VI.2.10-12 in 2026-12-28, work/djng_en/flags_vi2). The merge then touches only them.
#   python3 -I tools/transcription/ken_flags.py second --units A,B,C --dir DIR   the second reading of those units' flags (Claude Opus,
#       tools/transcription/FLAGS_SECOND_PROMPT.md, the items of tools/transcription/flags_second.py): DIR/second/<ed>/in/b000.json
#       and the task line in DIR/second/jobs.json.
#   python3 -I tools/transcription/ken_flags.py second-merge --units A,B,C --dir DIR   applies the verdicts (flags_second.merge_edition:
#       keep, revise or drop) to those flags and writes the layer; a sentence on the reading goes at the end of its description.
import glob, json, os, re, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = 'pufendorf-de-jure-naturae-1688'
D = os.path.join(ROOT, 'work', 'djng_en', 'flags')
LAYER = os.path.join(ROOT, 'editions', ED, 'layers', 'english.json')
TEXT = os.path.join(ROOT, 'editions', ED, 'text.json')
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'TRANSLATE_CHECK_PROMPT_KEN.md')
CHARS = 60000
BATCHES_PER_TASK = 2
SKIP = {'Tit'}
mode = sys.argv[1] if len(sys.argv) > 1 else ''
def opt(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None
ONLY = opt('--units').split(',') if opt('--units') else None
if opt('--dir'): D = os.path.abspath(opt('--dir'))
if mode == 'batches':
    L = json.load(open(LAYER))['units']; T = json.load(open(TEXT))['units']; TT = {u['id']: u['text'] for u in T}
    order = [u['id'] for u in T if u['id'] in L and u['id'] not in SKIP and (ONLY is None or u['id'] in ONLY)]
    items = []
    for sid in order:
        u = L[sid]; fr = [TT[sid][a:b] for a, b in u['fr']]
        pairs = [{'k': k, 'fr': ' '.join(fr[i] for i in g[0]), 'en': ' '.join(u['sents'][j] for j in g[1])}
                 for k, g in enumerate(u['align']) if g[0]]
        if pairs: items.append({'sid': sid, 'pairs': pairs})
    B = [[]]
    for it in items:
        if B[-1] and len(json.dumps(B[-1] + [it], ensure_ascii=False)) > CHARS: B.append([])
        B[-1].append(it)
    os.makedirs(D, exist_ok=True)
    for f in glob.glob(os.path.join(D, 'batch_*.json')): os.remove(f)
    for b, part in enumerate(B):
        with open(os.path.join(D, 'batch_%03d.json' % b), 'w', encoding='utf-8') as f:
            f.write('[\n' + ',\n'.join('{"sid": %s, "pairs": [\n%s]}' % (json.dumps(it['sid']), ',\n'.join(json.dumps(pr, ensure_ascii=False) for pr in it['pairs']))
                                       for it in part) + '\n]\n')
    jobs = []
    for t in range(0, len(B), BATCHES_PER_TASK):
        nums = list(range(t, min(len(B), t + BATCHES_PER_TASK)))
        lines = '; '.join('input %s, output %s' % (os.path.join(D, 'batch_%03d.json' % n), os.path.join(D, 'out_%03d.json' % n)) for n in nums)
        jobs.append({'task': 'KF%02d' % (t // BATCHES_PER_TASK + 1), 'batches': nums,
                     'first': B[nums[0]][0]['sid'], 'last': B[nums[-1]][-1]['sid'],
                     'units': sum(len(B[n]) for n in nums), 'pairs': sum(len(it['pairs']) for n in nums for it in B[n]),
                     'prompt': 'Read %s and follow it. Your batches: %s.' % (PROMPT, lines),
                     'out': [os.path.join(D, 'out_%03d.json' % n) for n in nums]})
    json.dump({'reader': 'Claude Sonnet', 'jobs': jobs}, open(os.path.join(D, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(items), 'units', sum(len(it['pairs']) for it in items), 'pairs', len(B), 'batches', len(jobs), 'tasks',
          'chars min %d max %d' % (min(os.path.getsize(os.path.join(D, 'batch_%03d.json' % b)) for b in range(len(B))),
                                   max(os.path.getsize(os.path.join(D, 'batch_%03d.json' % b)) for b in range(len(B)))))
elif mode == 'merge':
    M = os.path.join(ROOT, 'work', 'djng_en', 'flags_merge') if ONLY is None else os.path.join(D, 'merge')
    shutil.rmtree(M, ignore_errors=True); os.makedirs(os.path.join(M, 'in')); os.makedirs(os.path.join(M, 'out'))
    missing = []
    for f in sorted(glob.glob(os.path.join(D, 'batch_*.json'))):
        n = int(re.search(r'batch_(\d+)', f).group(1))
        o = os.path.join(D, 'out_%03d.json' % n)
        if not os.path.exists(o): missing.append(n); continue
        shutil.copy(f, os.path.join(M, 'in', 't%03d.json' % n))
        # a flag whose Latin phrase is not in its pair but stands in one pair only of its unit goes to that pair (a reader's
        # miscounted k), when its English phrase stands there or in the pair before or after
        pairs = {it['sid']: it['pairs'] for it in json.load(open(f))}; out = json.load(open(o)); moved = 0
        for fl in out.get('flags', []) if isinstance(out, dict) else out:
            P = pairs.get(fl.get('sid')); fr = (fl.get('fr') or '').strip(); en = (fl.get('en') or '').strip()
            if not P or not fr or any(x['k'] == fl.get('k') and fr in x['fr'] for x in P): continue
            ks = [i for i, x in enumerate(P) if fr in x['fr'] and (not en or any(en in P[j]['en'] for j in (i - 1, i, i + 1) if 0 <= j < len(P)))]
            if len(ks) == 1: fl['k'] = P[ks[0]]['k']; moved += 1
        if moved: print('batch %d: %d flag(s) moved to the pair that holds their Latin' % (n, moved))
        json.dump(out, open(os.path.join(M, 'out', 't%03d.json' % n), 'w'), ensure_ascii=False, indent=0)
    if missing: print('no reader output for batches', missing, '(their units keep their flags)')
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'transcription', 'en_flags.py'), 'merge', LAYER, M], check=True)
elif mode in ('second', 'second-merge'):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import flags_second as F2
    R = os.path.join(D, 'second'); E = os.path.join(R, ED)
    if mode == 'second':
        items, nopair, lang = F2.edition_items(ED)
        items = [it for it in items if it['unit'] in ONLY]
        # Kennett moves many of Pufendorf's references and quotations into his footnotes: an omission flag gets the unit's notes
        LU = json.load(open(LAYER))['units']
        SCAN = [('VI.2.10', 'his Nature and Institution', 'The 1749 print reads "Nature" here (checked on the page image, p. 608): not a slip of the transcription.'),
                ('VI.2.11', 'many Parents of civil Society', 'The 1749 print reads "Parents" here (checked on the page image, p. 605): not a slip of the transcription.')]
        for it in items:
            for u, w, t in SCAN:
                if it['unit'] == u and w in (it['flag'].get('en') or ''): it['check'] = ((it['check'] + ' ') if it.get('check') else '') + t
            if it['flag'].get('type') == 'omission':
                ns = ' | '.join(n if len(n) < 600 else n[:600] + ' [...]' for n in LU[it['unit']]['notes'])
                it['check'] = ((it['check'] + ' ') if it.get('check') else '') + (
                    "The omitted matter may stand in Kennett's footnotes, which are not in the pairs. The footnotes of this unit: " + ns)
        os.makedirs(os.path.join(E, 'in'), exist_ok=True); os.makedirs(os.path.join(E, 'out'), exist_ok=True)
        for f in glob.glob(os.path.join(E, 'in', '*.json')): os.remove(f)
        parts = F2.split_batches(ED, lang, items, F2.MAX_FLAGS, F2.MAX_CHARS)
        names = []
        for b, part in enumerate(parts):
            fn = os.path.join(E, 'in', 'b%03d.json' % b); names.append(fn)
            with open(fn, 'w', encoding='utf-8') as f: f.write(F2.dumps(dict(F2.header(ED, lang, 'b%03d' % b), items=part)))
        lines = '; '.join('input %s, output %s' % (fn, fn.replace(os.sep + 'in' + os.sep, os.sep + 'out' + os.sep)) for fn in names)
        json.dump({'reader': 'Claude Opus', 'jobs': [{'task': 'KS01', 'units': ONLY, 'flags': len(items),
                   'prompt': 'Read %s and follow it. Your batches: %s.' % (F2.PROMPT, lines)}]},
                  open(os.path.join(R, 'jobs.json'), 'w'), ensure_ascii=False, indent=1)
        print(len(items), 'flags of', ONLY, 'in', len(names), 'batch(es) ->', os.path.join(R, 'jobs.json'))
    else:
        res = F2.merge_edition(ED, R)
        print(dict(res['counts']), dict(res['problems']))
        for k, why in res['bad']: print('  problem:', k, why)
        if not res['complete']: sys.exit('not all verdicts valid: the layer is not written')
        L = res['layer']; c = res['counts']
        L['description'] += (' The flags of %s, whose English was paired anew (2026-12-28), were read twice in the same way: %d read, '
                             '%d kept, %d revised, %d dropped.' % (', '.join(ONLY), c['read'], c['kept'], c['revised'], c['dropped']))
        with open(LAYER, 'w', encoding='utf-8') as f: json.dump(L, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
        json.dump(res['log'], open(os.path.join(E, 'summary.json'), 'w'), ensure_ascii=False, indent=1)
        print('layer written:', LAYER)
else:
    sys.exit('usage: ken_flags.py batches | merge | second | second-merge [--units A,B --dir DIR]')
