# fil_gloss.py batches | merge <date>: the gloss batches of Patriarcha (1680). tools/transcription/sys_gloss.py makes work/filmer/gloss/in/g000
# (the Latin and Greek of the text; it leaves out the title page); this adds g001: the Latin of the frontispiece and of the two
# mottoes of the title page (Lucan, Claudian), which sys_gloss.py does not read. Prompt: GLOSS_PROMPT_FIL.md. Merge with
# `fil_gloss.py merge <date>`: sys_gloss.py merge, then the layer's description names Filmer and this script, and the Greek misprint
# of II.17 gets its note.
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = os.path.join(ROOT, 'work', 'filmer', 'gloss'); ED = 'filmer-patriarcha-1680'
if sys.argv[1] == 'merge':
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'transcription', 'sys_gloss.py'), 'merge', D, sys.argv[2], '--ed', ED], check=True)
    p = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'); L = json.load(open(p, encoding='utf-8'))
    L['description'] = L['description'].replace('where Hutcheson names them', 'where Filmer names them').replace(
        'Found by script (tools/transcription/sys_gloss.py)', 'Found by script (tools/transcription/sys_gloss.py; the title page added by tools/transcription/fil_gloss.py)')
    for g in L['items']:
        if 'χειταὶ' in g['text']: g['note'] = 'The print has \u201cχειταὶ\u201d, a misprint for \u201cκριταὶ\u201d (judges): Aristotle, Politics III.9, 1280a15.'
    json.dump(L, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(L['items']), 'glosses'); sys.exit()
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'transcription', 'sys_gloss.py'), 'batches', D, '--ed', ED], check=True)
T = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json'), encoding='utf-8'))['units']}
t = T['Tit']['text']; runs = []
for k, s in enumerate(['CAROLUS Secundus Dei Gratia, Angliae, Scotiae, Franciae, et Hiberniae Rex, Fidei Defensor etc.',
                       'Libertas—Populi, quem regna coercentLibertate perit—', 'Fallitur, egregio quisquis sub Principe oreditServitium; nusquam Libertas gratior extatQuam sub Rege pio—.']):
    a = t.index(s); b = a + len(s)
    runs.append({'id': 't%d' % k, 'unit': 'Tit', 'part': 't', 'at': [a, b], 'lang': 'la', 'text': s, 'before': t[max(0, a - 150):a], 'after': t[b:b + 300]})
def slash(x, off):
    for p in sorted((p for p in T['Tit']['para'] if off < p < off + len(x)), reverse=True): x = x[:p - off] + ' / ' + x[p - off:]
    return x
txt = ['RUN %s | Tit text | Latin\nBEFORE: ...%s\nLATIN: %s\nAFTER: %s...\n' % (r['id'], slash(r['before'], r['at'][0] - len(r['before'])), slash(r['text'], r['at'][0]),
       slash(r['after'], r['at'][1])) for r in runs]
open(os.path.join(D, 'in', 'g001.txt'), 'w', encoding='utf-8').write('\n'.join(txt))
json.dump(runs, open(os.path.join(D, 'in', 'g001.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(len(runs), 'title page runs')
