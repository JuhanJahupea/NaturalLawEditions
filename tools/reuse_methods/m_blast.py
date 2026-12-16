# m_blast.py: method B, BLAST on text as in Vesanto et al. (textreuse-blast, University of Turku). Folded letters are mapped
# to amino-acid letters (the 20 commonest letters of the French sources, by frequency; spaces, digits, punctuation and rarer
# letters dropped), the French source segments make a protein database, each query § is a query. NCBI BLAST+ blastp with the
# parameters of textreuse-blast (word size 6, BLOSUM62, threshold 400, e-value 0.001), except the gap costs: their patched BLAST
# runs gap open 3 and extend 11, which stock BLAST+ refuses for BLOSUM62; here 11 and 1, the stock default. Low-complexity
# filter and composition statistics off (text is not protein). A hit is an alignment of 50 letters or more.
import sys, os, time, subprocess, collections, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, save, fold, D
BIN = glob.glob('/tmp/claude-0/tools/ncbi-blast-*/bin')[0]
t0 = time.time()
Q, SRC = load('query.json'), load('sources.json')
FR = [k for k, s in SRC.items() if s['lang'] == 'fr']
FS = {k: fold(SRC[k]['text']) for k in FR}
freq = collections.Counter(c for f, _ in FS.values() for c in f if 'a' <= c <= 'z')
AA = 'LAGSVETKDPIRNQFYMHCW'
MAP = {c: AA[i] for i, (c, _) in enumerate(freq.most_common(20))}
def enc(text):
    f, m = fold(text); s, idx = [], []
    for i, c in enumerate(f):
        if c in MAP: s.append(MAP[c]); idx.append(m[i])
    return ''.join(s), idx
B = os.path.join(D, 'blast'); os.makedirs(B, exist_ok=True)
SI, QI = {}, {}
with open(os.path.join(B, 'db.fa'), 'w') as fa:
    for n, k in enumerate(FR):
        s, idx = enc(SRC[k]['text'])
        if len(s) >= 50: SI['s%d' % n] = (k, idx); fa.write('>s%d\n%s\n' % (n, s))
with open(os.path.join(B, 'q.fa'), 'w') as fa:
    for n, (v, t) in enumerate(Q.items()):
        s, idx = enc(t); QI['q%d' % n] = (v, idx); fa.write('>q%d\n%s\n' % (n, s))
subprocess.run([BIN + '/makeblastdb', '-in', B + '/db.fa', '-dbtype', 'prot', '-out', B + '/db'], check=True, capture_output=True)
t1 = time.time()
CFG = sys.argv[1] if len(sys.argv) > 1 else 'ungapped'
EXTRA = {'ungapped': ['-ungapped'], 'g11': ['-gapopen', '11', '-gapextend', '1'], 'g11x': ['-gapopen', '11', '-gapextend', '1', '-xdrop_gap_final', '8'],
         'g6x': ['-gapopen', '6', '-gapextend', '2', '-xdrop_gap_final', '8'], 'pam30': ['-matrix', 'PAM30'], 'pam30u': ['-matrix', 'PAM30', '-ungapped']}[CFG]
MATRIX = [] if '-matrix' in EXTRA else ['-matrix', 'BLOSUM62']
subprocess.run([BIN + '/blastp', '-db', B + '/db', '-query', B + '/q.fa', '-out', B + '/out.tsv', '-word_size', '6', *EXTRA, *MATRIX, '-threshold', '400', '-evalue', '0.001', '-seg', 'no', '-comp_based_stats', '0',
                '-max_target_seqs', '100', '-num_threads', '4', '-outfmt', '6 qseqid sseqid qstart qend sstart send length pident evalue bitscore'], check=True)
hits = []
for line in open(B + '/out.tsv'):
    q, s, qs, qe, ss, se, ln, pid, ev, bit = line.split('\t')
    if int(ln) < 50: continue
    v, qi = QI[q]; k, si = SI[s]
    hits.append({'v': v, 's': k, 'va': [qi[int(qs) - 1], qi[int(qe) - 1] + 1], 'sa': [si[int(ss) - 1], si[int(se) - 1] + 1],
                 'score': round(float(pid) / 100, 3), 'evalue': float(ev), 'len': int(ln)})
save('hits_B%s.json' % ('' if CFG == 'ungapped' else '_' + CFG), {'method': 'B', 'config': CFG, 'seconds': round(time.time() - t0, 1), 'blast_seconds': round(time.time() - t1, 1), 'map': MAP, 'hits': hits})
print('B:', len(hits), 'hits,', len({(h['v'], h['s']) for h in hits}), 'pairs,', round(time.time() - t0, 1), 's (blastp', round(time.time() - t1, 1), 's)')
