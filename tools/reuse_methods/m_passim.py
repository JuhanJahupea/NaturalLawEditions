# m_passim.py: method P, passim 2 (David A. Smith, github.com/dasmiq/passim, 2.0.1) in all-pairs mode on the folded texts:
# the query §§ as series V, each French source as its own series; only pairs of a query § and a source segment are aligned.
# Defaults of passim: character 25-grams at word starts (-n 25), at least 5 shared (-m 5), document frequency 2-100, alignments
# of 50 characters or more. A second run, 'sensitive': 15-grams, 3 shared, alignments of 40 characters or more. Runs in the venv /tmp/claude-0/sparkenv (pyspark 4.0.1, Java 21).
import sys, os, json, time, glob, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, save, fold, D
t0 = time.time()
Q, SRC = load('query.json'), load('sources.json')
P = os.path.join(D, 'passim_' + (sys.argv[1] if len(sys.argv) > 1 else 'default')); shutil.rmtree(P, ignore_errors=True); os.makedirs(P)
MAPS = {}
with open(os.path.join(P, 'in.json'), 'w') as f:
    for v, t in Q.items():
        ft, m = fold(t); MAPS[v] = m; f.write(json.dumps({'id': v, 'series': 'V', 'text': ft}, ensure_ascii=False) + '\n')
    for k, s in SRC.items():
        if s['lang'] != 'fr': continue
        ft, m = fold(s['text']); MAPS[k] = m; f.write(json.dumps({'id': k, 'series': s['src'], 'text': ft}, ensure_ascii=False) + '\n')
env = dict(os.environ, PATH='/tmp/claude-0/sparkenv/bin:' + os.environ['PATH'], PYSPARK_PYTHON='/tmp/claude-0/sparkenv/bin/python',
           SPARK_SUBMIT_ARGS='--master local[4] --driver-memory 10g')
CFG = sys.argv[1] if len(sys.argv) > 1 else 'default'
OPT = {'default': [], 'sensitive': ['-n', '15', '-m', '3', '-a', '40']}[CFG]
cmd = ['/tmp/claude-0/sparkenv/bin/seriatim', '--all-pairs', '--pairwise', *OPT, '--fields', 'xxhash64(series) as gid', "series = 'V' as isv",
       '--filterpairs', 'isv AND NOT isv2', os.path.join(P, 'in.json'), os.path.join(P, 'out')]
r = subprocess.run(cmd, env=env, capture_output=True, text=True)
open(os.path.join(P, 'log.txt'), 'w').write(r.stdout + r.stderr)
if r.returncode: print(r.stderr[-3000:]); sys.exit(1)
t1 = time.time()
hits = []
for f in glob.glob(os.path.join(P, 'out', 'align.json', '*.json')):
    for line in open(f):
        a = json.loads(line)
        v, k = a['id'], a['id2']
        b1, e1, b2, e2 = a['begin'], a['end'], a['begin2'], a['end2']
        mv, mk = MAPS[v], MAPS[k]
        hits.append({'v': v, 's': k, 'va': [mv[b1], mv[e1 - 1] + 1], 'sa': [mk[b2], mk[e2 - 1] + 1],
                     'score': round(a.get('matches', 0) / max(1, e1 - b1, e2 - b2), 3), 'matches': a.get('matches')})
save('hits_P_%s.json' % CFG, {'method': 'P', 'config': CFG, 'seconds': round(t1 - t0, 1), 'hits': hits})
print('P:', len(hits), 'hits,', len({(h['v'], h['s']) for h in hits}), 'pairs,', round(t1 - t0, 1), 's')
