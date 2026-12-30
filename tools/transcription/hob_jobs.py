# hob_jobs.py: the jobs file of a reader stop of Leviathan (1651): the jobs of each pass in one list, work/hobbes/jobs_stop1.json.
# Each job: {task, model, prompt}, with absolute paths. Passes: the readers of the places (hob_readers.py batches: two readings by
# Claude Sonnet, the Greek and the whole parts by Claude Opus), the glosses (sys_gloss.py batches; Claude Sonnet), the shared-wording
# candidates (hob_reuse.py screen; Claude Opus), the parallels with Humane Nature (hob_reuse.py parallel; Claude Sonnet) and the
# citations (hob_cite.py batches; Claude Sonnet).
import json, os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
W = os.path.join(WORK, 'hobbes')
jobs = []
for f in ('read/jobs_read.json', 'reuse/jobs_reuse.json', 'cite/jobs_cite.json', 'parallel/jobs_parallel.json'):
    p = os.path.join(W, f)
    if os.path.exists(p): jobs += json.load(open(p, encoding='utf-8'))
    else: print('missing', f)
G = os.path.join(W, 'gloss')
gl = sorted(glob.glob(os.path.join(G, 'in', 'g*.txt')))
if gl:
    jobs.append({'task': 'Leviathan 1651: English translations of the Latin and Greek (%d batches)' % len(gl), 'model': 'Claude Sonnet',
                 'prompt': 'Read %s and follow it. Batches: %s.' % (os.path.join(ROOT, 'tools', 'transcription', 'GLOSS_PROMPT_HOB.md'),
                           '; '.join('input %s, output %s' % (f, os.path.join(G, 'out', os.path.basename(f)[:-4] + '.json')) for f in gl))})
out = os.path.join(W, 'jobs_stop1.json')
json.dump(jobs, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
import collections
print(out, len(jobs), dict(collections.Counter(j['model'] for j in jobs)))
