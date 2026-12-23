# pei_batches.py [--write] [--size 20]: the batches of PEI82 (Pufendorf, Einleitung zu der Historie, 1682) for the agents, and
# their state. The scans with text are 7, 9-925 and 927-940 (the rest are covers and blank leaves). They go in runs of --size
# consecutive scans, batches pei01, pei02, ... With --write the list goes to work/pufendorf_einleitung/batches.json, each batch
# with the task line for each of the three steps:
#   check      Claude Sonnet, agent lean-reader, CHECK_PROMPT_PEI82.md      -> work/pufendorf_einleitung/tr/PEI82_check/<batch>.json
#   verify     Claude Opus,   agent lean-reader, VERIFY_PROMPT_PEI82.md     -> work/pufendorf_einleitung/tr/PEI82_verify/<batch>.json
#   transcribe Claude Sonnet, agent lean-reader, TRANSCRIBE_PROMPT_PEI82.md -> work/pufendorf_einleitung/tr/PEI82V/s<NNNN>.json
#              (the fallback: a fresh transcription, only if the DTA text is not used)
# Without --write it prints the state: which logs and files exist.
import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'pufendorf_einleitung'); T = os.path.join(ROOT, 'tools', 'transcription')
size = int(sys.argv[sys.argv.index('--size') + 1]) if '--size' in sys.argv else 20
scans = [7] + list(range(9, 926)) + list(range(927, 941))
def runs(xs):
    out, a = [], xs[0]
    for p, q in zip(xs, xs[1:] + [None]):
        if q != p + 1: out.append('%d' % a if a == p else '%d-%d' % (a, p)); a = q
    return ', '.join(out)
B = []
for k in range(0, len(scans), size):
    S = scans[k:k + size]; b = 'pei%02d' % (k // size + 1); r = runs(S)
    B.append({'batch': b, 'scans': S, 'range': r,
              'check': 'Read %s/CHECK_PROMPT_PEI82.md and follow it. Batch %s: scans %s.' % (T, b, r),
              'verify': 'Read %s/VERIFY_PROMPT_PEI82.md and follow it. Batch %s: the log %s/tr/PEI82_check/%s.json.' % (T, b, W, b),
              'transcribe': 'Read %s/TRANSCRIBE_PROMPT_PEI82.md and follow it. Scans %s.' % (T, r)})
if '--write' in sys.argv:
    json.dump({'vol': 'PEI82', 'size': size, 'pages': len(scans), 'batches': B}, open(os.path.join(W, 'batches.json'), 'w'), ensure_ascii=False, indent=1)
    print('wrote %d batches of up to %d scans (%d scans) to %s' % (len(B), size, len(scans), os.path.join(W, 'batches.json')))
else:
    ex = lambda *p: os.path.exists(os.path.join(W, 'tr', *p))
    for name, d in (('check', 'PEI82_check'), ('verify', 'PEI82_verify')):
        done = [b['batch'] for b in B if ex(d, b['batch'] + '.json')]
        print('%s: %d of %d batches done; to do: %s' % (name, len(done), len(B), ' '.join(b['batch'] for b in B if b['batch'] not in done)))
    v = sum(ex('PEI82V', 's%04d.json' % s) for s in scans)
    print('transcribe (fallback): %d of %d page files in tr/PEI82V' % (v, len(scans)))
