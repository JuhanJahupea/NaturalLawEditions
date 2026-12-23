# mhv_gloss_prep.py: edit the gloss batches of Millar's Historical View after `sys_gloss.py batches work/millar_view/gloss --ed
# millar-historical-view-1803`. Usage: python3 tools/transcription/mhv_gloss_prep.py
# The finder cuts a Latin quotation at words it cannot tell from English ("fore", "et", "in"). Runs of one unit and part are joined
# where the text between them is short and holds no quotation mark and no English word. Runs that are not Latin to translate are
# dropped: titles of books and statutes, names, English legal terms ("habeas corpus", "Magna Charta"), and a run that mixes English
# words in ("proceres or the optimates"). The batch files (<dir>/in/gNNN.json and .txt) are written again in sys_gloss.py's form.
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT

D = os.path.join(ROOT, 'work', 'millar_view', 'gloss')
ED = 'millar-historical-view-1803'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
R = [r for f in sorted(glob.glob(D + '/in/g*.json')) for r in json.load(open(f))]
ENG = set('the of and to is was says which that see by as he it his her their this these those or are be been mentioned with from '
          'an also ibid called who whom said'.split())
DROP = {'Magna Charta', 'magna charta', 'Janus Anglorum ab Antiquo', 'Xiphilinus in Nerone', 'Aevi, tom', 'Laudibus Legum Angliae',
        'Nova Scotia', 'habeas corpus', 'quia emptores', 'donis conditionalibus', 'curia quatuor', 'proceres or the optimates',
        'Seneschallus Angliae, et quid ejus'}


def part_text(u, p): return U[u]['text'] if p == 't' else U[u]['notes'][int(p[1:])]['text']


out = []; joined = dropped = 0
for r in R:
    if r['text'] in DROP: dropped += 1; continue
    if out and out[-1]['unit'] == r['unit'] and out[-1]['part'] == r['part']:
        t = part_text(r['unit'], r['part']); gap = t[out[-1]['at'][1]:r['at'][0]]
        if len(gap) <= 40 and not re.search(r'[“”"\[\]()]', gap) and not ({w.lower() for w in re.findall(r'[A-Za-z]+', gap)} & ENG):
            out[-1]['at'][1] = r['at'][1]; joined += 1
            continue
    out.append(dict(r, at=list(r['at'])))
def latin(s): return not ({w.lower() for w in re.findall(r'[A-Za-z]+', s)} & ENG) and not re.search(r'[\[\]()]|\d', s)


extended = 0
for r in out:   # a run cut short of its quotation marks: back to the opening mark, on to the closing one, over Latin words only
    t = part_text(r['unit'], r['part']); a, b = r['at']
    i = t.rfind('“', max(0, a - 30), a)
    if i >= 0 and latin(t[i + 1:a]) and t[i + 1:a].strip(): r['at'][0] = i + 1; extended += 1
    j = t.find('”', b, b + 30)
    if j >= 0 and latin(t[b:j]) and t[b:j].strip(' .,;:'): r['at'][1] = len(t[:j].rstrip(' .,;:')); extended += 1
for r in out:
    t = part_text(r['unit'], r['part']); a, b = r['at']
    r['text'] = t[a:b]; r['before'] = t[max(0, a - 150):a]; r['after'] = t[b:b + 300]
for f in glob.glob(D + '/in/g*'): os.remove(f)
B = [[]]; size = 0
for r in out:
    if len(B[-1]) >= 100 or size > 45000: B.append([]); size = 0
    B[-1].append(r); size += len(r['text']) + 450
for k, part in enumerate(B):
    txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', 'Latin' if r['lang'] == 'la' else 'Greek',
           r['before'], 'LATIN' if r['lang'] == 'la' else 'GREEK', r['text'], r['after']) for r in part]
    open('%s/in/g%03d.txt' % (D, k), 'w').write('\n'.join(txt)); json.dump(part, open('%s/in/g%03d.json' % (D, k), 'w'), ensure_ascii=False)
print(len(R), 'runs found;', joined, 'joined to the run before;', dropped, 'dropped;', extended, 'ends carried to a quotation mark;', len(out), 'runs in', len(B), 'batches')
