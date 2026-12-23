# hoc_batches.py: writes work/hutcheson_occasional/batches.json, the batches of the transcription (Claude Sonnet, first
# reading, TRANSCRIBE_PROMPT_HOC.md) and of the second reading (Claude Opus, CHECK_PROMPT_HOC.md) for rank 41 (Hutcheson's
# occasional writings), one block per siglum. HDJ25 leaves out the pieces that hold only news (413-415, 1735, 1774, 1775,
# 1814, 1815; checked by eye). HBL35 leaves out leaf 93 (scan 94, the bookseller's advertisements) and scan 95 (blank).
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK, ROOT
D = os.path.join(WORK, 'hutcheson_occasional')
TP = os.path.join(ROOT, 'tools', 'transcription', 'TRANSCRIBE_PROMPT_HOC.md')
CP = os.path.join(ROOT, 'tools', 'transcription', 'CHECK_PROMPT_HOC.md')
R = lambda a, b: list(range(a, b + 1))
NEWS = {413, 414, 415, 1735, 1774, 1775, 1814, 1815}
clips = json.load(open(os.path.join(D, 'img', 'HDJ25', 'clips.json')))
DJ = {int(k): [p['scan'] for p in v['pieces'] if p['scan'] not in NEWS] for k, v in clips.items()}
BATCHES = {
    'HLC29': [('pilot', R(85, 94), 'No 10, pp. 77-86'), ('t01', [1] + R(95, 115), 'title; No 10-12, pp. 87-107'),
              ('t02', R(378, 396), 'No 45-46, pp. 370-388'), ('t03', R(397, 415), 'No 46-47, pp. 389-407')],
    'HDJ25': [('d10', DJ[31] + DJ[32], 'No X, pp. 37-38'), ('d11', DJ[35] + DJ[36], 'No XI, pp. 41-42'),
              ('d12', DJ[39] + DJ[40] + DJ[41], 'No XII, pp. 45-47'), ('d45', DJ[171] + DJ[172] + DJ[173], 'No XLV, pp. 179-181'),
              ('d46', DJ[175] + DJ[176] + DJ[177], 'No XLVI, pp. 183-185'), ('d47', DJ[179] + DJ[180] + DJ[181], 'No XLVII, pp. 187-189')],
    'HBL35': [('b1', R(1, 20), 'title, preface iii-viii, pp. 1-12'), ('b2', R(21, 39), 'pp. 13-31'), ('b3', R(40, 58), 'pp. 32-50'),
              ('b4', R(59, 76), 'pp. 51-68'), ('b5', R(77, 93), 'pp. 69-85, postscript')],
    'HCP35': [('p1', [1] + R(3, 24), 'title, pp. 3-24')],
}

def scans_text(sc):
    runs, a = [], sc[0]
    for x, y in zip(sc, sc[1:] + [None]):
        if y != x + 1: runs.append((a, x)); a = y
    return ' and '.join('%d to %d' % r if r[0] != r[1] else '%d' % r[0] for r in runs)

out = {}
for vol, bl in BATCHES.items():
    allscans = sorted({s for _, sc, _ in bl for s in sc})
    out[vol] = {
        'siglum': vol, 'images': os.path.join(D, 'img', vol, 'p<NNNN>.jpg'), 'scans': allscans, 'pages': len(allscans),
        'transcription': {'agent': 'lean-reader', 'model': 'sonnet', 'prompt': TP, 'output': os.path.join(D, 'tr', vol, 's<NNNN>.json'),
                          'batches': [{'batch': '%s-%s' % (vol, b), 'scans': sc, 'pages': len(sc), 'what': what,
                                       'task': 'Read %s and follow it. Your range: SIGLUM %s, scans %s.' % (TP, vol, scans_text(sc))}
                                      for b, sc, what in bl]},
        'check': {'agent': 'lean-reader', 'model': 'opus', 'prompt': CP, 'output': os.path.join(D, 'tr', vol + '_check', '<batch>.json'),
                  'batches': [{'batch': '%s-%s-check' % (vol, b), 'scans': sc, 'pages': len(sc), 'what': what,
                               'task': 'Read %s and follow it. Your batch: %s-%s-check, SIGLUM %s, scans %s.' % (CP, vol, b, vol, scans_text(sc))}
                              for b, sc, what in bl]},
    }
json.dump(out, open(os.path.join(D, 'batches.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for vol, v in out.items():
    print(vol, v['pages'], 'pages;', [(b['batch'], b['pages']) for b in v['transcription']['batches']])
