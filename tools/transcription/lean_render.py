# lean_render.py <kind> <in.json> <out.txt>: a reader batch as one plain-text file, for the lean prompts (LEAN_*_PROMPT.md).
# The reader reads this one file and writes its output once; it runs no scripts and opens no other file. Segments are given
# whole up to a cap, so that the reader need not look them up. kind: screen, judge, check, verify (the PDP batch formats of
# pdp_div.py screen, pdp_cand.py, pdp_merge.py check, pdp_div.py verify).
import sys, os, json, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK
KIND, IN, OUT = sys.argv[1:4]
SEG = json.load(open(os.path.join(WORK, 'pdp_reuse', 'segments.json')))
NAME = {'PUF34': 'Pufendorf, Le droit de la nature et des gens (Barbeyrac 1734)', 'DEV56': "Pufendorf, Les devoirs de l'homme et du citoyen (Barbeyrac 1756)",
        'GRO24': 'Grotius, Le droit de la guerre et de la paix (Barbeyrac 1724)'}
def cap(t, n): return t if len(t) <= n else t[:n] + ' [... cut]'
def seg_block(key, n, extra=''):
    s = SEG[key]
    head = '%s, %s%s' % (NAME[s['src']], s['locus'], " — Barbeyrac's notes" if s['notes'] else '')
    return '--- SEGMENT %s ---\n[%s]%s\n%s\n' % (key, head, extra, cap(s['text'], n))
D = json.load(open(IN)); out = []
if KIND == 'screen':
    for k, it in enumerate(D):
        out.append('=============== ITEM %d: %s ===============\nBURLAMAQUI TEXT:\n%s\n' % (k + 1, it['burlamaqui_id'], it['burlamaqui_text']))
        keys = [c['key'] for c in it['candidates']]
        for c in it['candidates']:
            out.append(seg_block(c['key'], 6000, ' reuse rows already found: %s' % (', '.join(c['reuse']) or 'none')))
        # the section a note annotates, which the reader may add (added: true)
        for c in it['candidates']:
            main = c['key'].split(', n.')[0].replace('|notes', '')
            if c['key'].endswith('|notes') and main in SEG and main not in keys:
                keys.append(main); out.append(seg_block(main, 6000, ' (the section this note annotates; not a candidate: report it only if it answers the question, with added: true)'))
elif KIND == 'judge':
    for k, it in enumerate(D['items']):
        out.append('=============== ITEM %d: %s ===============\nBURLAMAQUI TEXT:\n%s\n' % (k + 1, it['unit'], it['text']))
        for n in it.get('notes', []): out.append('BURLAMAQUI NOTE %s:\n%s\n' % (n['mark'], n['text']))
        out.append("KORKMAN'S LOCI (not yet covered): %s\n" % ('; '.join(it['korkman']) or 'none'))
        out.append('ALREADY FOUND (do not repeat):\n%s\n' % ('\n'.join('- %s: %s' % (f['seg'], f['passage']) for f in it['found']) or 'none'))
        out.append('CANDIDATES: %s\n' % ', '.join('%s (%s)' % (c, it['why'][c]) for c in it['candidates']))
    out.append('\n=============== SEGMENTS ===============\n')
    keys = sorted({c for it in D['items'] for c in it['candidates']})
    for c in keys: out.append(seg_block(c, 8000))
elif KIND == 'check':
    out.append('=============== BURLAMAQUI SECTIONS ===============\n')
    for u, t in D['units'].items(): out.append('--- %s ---\n%s\n' % (u, t))
    out.append('=============== SOURCE SEGMENTS ===============\n')
    for s in D['segments']: out.append(seg_block(s, 8000))
    out.append('=============== ITEMS ===============\n')
    for it in D['items']:
        out.append('ITEM %s | step %s | %s | segment %s | label %s | confidence %s\nBURLAMAQUI: %s\nSOURCE: %s\nREASON: %s\n' % (
            it['key'], it['step'], it['unit'], it['seg'], it['label'], it['confidence'], it['passage'], it['source'], it['reason']))
elif KIND == 'verify':
    for k, it in enumerate(D):
        sc = it['screen']
        out.append('=============== ITEM %d: %s × %s ===============\nBURLAMAQUI TEXT:\n%s\n' % (k + 1, it['burlamaqui_sec'], it['source_ref'], it['burlamaqui_text']))
        out.append(seg_block(it['source_ref'], 15000))
        out.append('FIRST READER (check it; do not trust it): question: %s | relation: %s\nsource answer: %s\nBurlamaqui answer: %s\n' % (
            sc.get('question', ''), sc.get('relation', ''), sc.get('source_answer', ''), sc.get('burlamaqui_answer', '')))
# lines of at most 400 characters: the Read tool cuts long lines (a passage copied across a break is still placed: free whitespace)
text = '\n'.join('\n'.join(textwrap.wrap(l, 400, break_long_words=False, break_on_hyphens=False)) if len(l) > 400 else l for l in '\n'.join(out).split('\n'))
open(OUT, 'w').write(text)
print(OUT, len(text), 'characters', text.count('\n') + 1, 'lines')
