# thoess_fix.py [--write]: corrections to the page transcriptions of the six Thomasius essays (texts/<edition>/<VOL>.json),
# each read on the page image. Without --write it lists them. A correction already made is skipped. Misprints of the print stay.
# After --write, rebuild the edition (provenance/PLAN.md of thomasius-historie-naturrecht-1707, build order); a correction that
# keeps the length of the line moves no span of a layer, pass or table, but a row whose passage or source holds the word must take
# the new wording: --check lists such rows.
#  - FIXES: (VOL, scan, field, line, old, new, why). field: "body", "note<k>" or "margin<k>" of the page file; line: the 0-based
#    line of that field; old: the word as transcribed, replaced once, as a whole word, in that line.
#  - J27 (2026-12-31), open problem 25.7: the words in "I" of the Fraktur essays (tools/transcription/thoess_ij.py), read by Claude
#    Opus on crops of the page images (tools/transcription/IJ_PROMPT_THOESS.md). "I" becomes "J" where the print sets the Fraktur
#    capital, by the transcription rule ("J" for the one I/J capital of Fraktur); roman and italic capitals stay as printed.
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
WRITE = '--write' in sys.argv; CHECK = '--check' in sys.argv
ED = {'HNR07': 'thomasius-historie-naturrecht-1707', 'MIT05': 'thomasius-mitteldingen-1705', 'KIR25': 'thomasius-kirchengehen-1725',
      'REL24': 'thomasius-religionssachen-1724', 'HAE97': 'thomasius-an-haeresis-1697', 'MAG01': 'thomasius-de-crimine-magiae-1701'}
FIXES = [   # (VOL, scan, field, line, old, new, why)
    ('HNR07', 37, 'body', 35, 'Italien', 'Jtalien', 'image read: the Fraktur capital I/J (crop re-cut a line higher, read in J27)'),
    ('HNR07', 38, 'body', 2, 'Italien', 'Jtalien', 'image read: the Fraktur capital I/J (Claude Opus)'),
    ('MIT05', 80, 'body', 7, 'Inhalt', 'Jnhalt', 'image read: the Fraktur capital I/J (Claude Opus); large Fraktur heading, not a decorated initial'),
    ('KIR25', 196, 'body', 10, 'Ich', 'Jch', 'image read: the Fraktur capital I/J (Claude Opus)'),
    ('KIR25', 199, 'body', 22, 'In', 'Jn', 'image read: the Fraktur capital I/J (Claude Opus)'),
    ('KIR25', 202, 'body', 16, 'In', 'Jn', 'image read: the Fraktur capital I/J (Claude Opus)'),
    ('KIR25', 202, 'body', 31, 'Ihr', 'Jhr', 'image read: the Fraktur capital I/J (Claude Opus)'),
    ('KIR25', 215, 'body', 27, 'Ich', 'Jch', 'image read: the Fraktur capital I/J (Claude Opus)'),
    ('KIR25', 216, 'body', 26, 'Ich', 'Jch', 'image read: the Fraktur capital I/J (Claude Opus)'),
    ('KIR25', 217, 'body', 21, 'Ich', 'Jch', 'image read: the Fraktur capital I/J (Claude Opus)'),
    ('KIR25', 218, 'body', 2, 'Inſiegel', 'Jnſiegel', 'image read: the Fraktur capital I/J (Claude Opus)'),
]
def field(p, f):
    if f == 'body': return p.get('body', ''), lambda t: p.__setitem__('body', t)
    k = int(re.sub(r'\D', '', f)); key = 'notes' if f.startswith('note') else 'margin'
    return p[key][k]['text'], lambda t: p[key][k].__setitem__('text', t)
if not CHECK:
    done = todo = 0; changed = set()
    for vol in sorted({f[0] for f in FIXES}):
        path = os.path.join(ROOT, 'texts', ED[vol], vol + '.json'); doc = json.load(open(path))
        P = {p['scan']: p for p in doc['pages']}
        for v, scan, fl, li, old, new, why in [f for f in FIXES if f[0] == vol]:
            text, put = field(P[scan], fl); lines = text.split('\n')
            rx = re.compile(r'(?<![\wſ])' + re.escape(old) + r'(?![\wſ])'); rn = re.compile(r'(?<![\wſ])' + re.escape(new) + r'(?![\wſ])')
            if rx.search(lines[li]):
                lines[li] = rx.sub(new, lines[li], count=1); put('\n'.join(lines)); todo += 1; changed.add(vol)
                print('fix  %s scan %d %s line %d: %s -> %s (%s)' % (vol, scan, fl, li, old, new, why))
            elif rn.search(lines[li]): done += 1
            else: sys.exit('%s scan %d %s line %d: "%s" not found: %s' % (vol, scan, fl, li, old, lines[li]))
        if WRITE and vol in changed:
            with open(path, 'w', encoding='utf-8') as f: f.write(json.dumps(doc, ensure_ascii=False, separators=(',', ':')) + '\n')
    print('corrections', len(FIXES), 'to make', todo, 'already made', done, 'volumes', sorted(changed), '(written)' if WRITE else '(not written: --write)')
else:   # rows whose passage or source no longer stands in the text
    def parts(u): return {'t': u.get('text', ''), **{'n%d' % k: n.get('text', '') for k, n in enumerate(u.get('notes', []))}}
    TX = {ed: {u['id']: parts(u) for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']} for ed in ED.values()}
    bad = 0
    for ed in ED.values():
        for f in sorted(glob.glob(os.path.join(ROOT, 'editions', ed, 'passes', '*.json'))):
            for r in json.load(open(f)).get('rows', []):
                for at in r.get('at', [])[:1]:
                    if TX[ed][r['unit']][at[0]][at[1]:at[2]] != r['passage']: bad += 1; print('passage differs:', f, r['id'])
    for f in sorted(glob.glob(os.path.join(ROOT, 'reuse', '*__thomasius-*.json'))):
        tb = json.load(open(f)); to = tb['to']
        if to not in TX: continue
        for r in tb['rows']:
            u = TX[to].get(r.get('toUnit') or '')
            if u and r.get('source') and not any(r['source'] in t for t in u.values()): bad += 1; print('source not in the cited unit:', f, r['id'])
    print('rows to see', bad)
