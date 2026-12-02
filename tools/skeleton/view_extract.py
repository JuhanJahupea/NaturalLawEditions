# view_extract.py [<a>__<b> ...]: the part of each skeleton map the viewer reads, skeleton/<a>__<b>.view.json:
#   bOrder: the earlier text's section ids in order; bLabel: their labels (the French rendering for a Latin text);
#   aligned: {later text's section id: [earlier text's id, "a" (an anchor of a block) or "i" (placed between two anchors), block]};
#   best: {later text's section id: [its nearest earlier section, cosine]}; blocks: [[first a, last a, first b, last b]].
# The aligned place of a section between two anchors of a block is interpolated, as in tools/reports/skeleton_report.py.
import sys, os, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
maps = sys.argv[1:] or [os.path.basename(f)[:-5] for f in glob.glob(os.path.join(ROOT, 'skeleton', '*__*.json')) if not f.endswith('.view.json')]
# the later text's skeleton ids as the unit ids of its edition, where they differ
def wolff_jg(i):
    n = int(i[2:]); return 'Prol.%d' % n if n <= 26 else 'JG.%d' % n
UID = {'wolff-jus-gentium-1749': wolff_jg}
for name in maps:
    M = json.load(open(os.path.join(ROOT, 'skeleton', name + '.json')))
    uid = UID.get(M['a'], lambda i: i)
    SA = [n for n in json.load(open(os.path.join(ROOT, 'skeleton', M['a'] + '.json')))['nodes'] if n['level'] == 3]
    SB = [n for n in json.load(open(os.path.join(ROOT, 'skeleton', M['b'] + '.json')))['nodes'] if n['level'] == 3]
    ia = {n['id']: i for i, n in enumerate(SA)}; ib = {n['id']: i for i, n in enumerate(SB)}
    aligned = {}
    for k, bl in enumerate(M['blocks']):
        pts = sorted((ia[a], ib[b]) for a, b, _ in bl['pairs'])
        own = {p[0] for p in pts}
        for (a0, b0), (a1, b1) in zip(pts, pts[1:] + [pts[-1]]):
            for a in range(a0, (a1 if a1 > a0 else a0) + 1):
                if uid(SA[a]['id']) in aligned: continue
                b = round(b0 + (b1 - b0) * (a - a0) / (a1 - a0)) if a1 > a0 else b0
                aligned[uid(SA[a]['id'])] = [SB[b]['id'], 'a' if a in own else 'i', k]
    best = {}
    for a, b, s in M['anchors']:
        a = uid(a)
        if a not in best or s > best[a][1]: best[a] = [b, s]
    out = {'format': 'nle-skeleton-view/1', 'a': M['a'], 'b': M['b'], 'bOrder': [n['id'] for n in SB],
           'bLabel': {n['id']: (n.get('labelFr') or n['label'])[:140] for n in SB}, 'aligned': aligned, 'best': best,
           'blocks': [[b['a'][0], b['a'][1], b['b'][0], b['b'][1]] for b in M['blocks']]}
    json.dump(out, open(os.path.join(ROOT, 'skeleton', name + '.view.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(name, len(aligned), 'aligned;', os.path.getsize(os.path.join(ROOT, 'skeleton', name + '.view.json')) // 1024, 'KB')
