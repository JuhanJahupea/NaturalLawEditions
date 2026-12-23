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
if mode == 'batches':
    L = json.load(open(LAYER))['units']; T = json.load(open(TEXT))['units']; TT = {u['id']: u['text'] for u in T}
    order = [u['id'] for u in T if u['id'] in L and u['id'] not in SKIP]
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
    M = os.path.join(ROOT, 'work', 'djng_en', 'flags_merge')
    shutil.rmtree(M, ignore_errors=True); os.makedirs(os.path.join(M, 'in')); os.makedirs(os.path.join(M, 'out'))
    missing = []
    for f in sorted(glob.glob(os.path.join(D, 'batch_*.json'))):
        n = int(re.search(r'batch_(\d+)', f).group(1))
        o = os.path.join(D, 'out_%03d.json' % n)
        if not os.path.exists(o): missing.append(n); continue
        shutil.copy(f, os.path.join(M, 'in', 't%03d.json' % n))
        shutil.copy(o, os.path.join(M, 'out', 't%03d.json' % n))
    if missing: print('no reader output for batches', missing, '(their units keep their flags)')
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'transcription', 'en_flags.py'), 'merge', LAYER, M], check=True)
else:
    sys.exit('usage: ken_flags.py batches | merge')
