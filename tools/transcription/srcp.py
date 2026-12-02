# srcp.py <text id> <SIGLUM>: a Latin source transcription (texts/<text id>/<SIGLUM>.json, nle-transcription/1, with <<§ n>>
# markers) in the reading form the reuse and divergence readers search: <WORK>/srcp/<SIGLUM>.json
#   {"pages": [{id "<SIGLUM>.pdf<scan>", page (printed), text, starts [[offset, §]], carried (the § in force at the top of the
#   page), margin ["§. n. summary"]}], "first_page_of": {"118": page id}}
# and <WORK>/srcp/<SIGLUM>_margins.tsv: Wolff's marginal summaries, one per line (§, page id, printed page, summary).
# Reading form: long s as s, line-end hyphens joined, line breaks as spaces, tags dropped.
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT, WORK
tid, sig = sys.argv[1], sys.argv[2]
D = json.load(open(os.path.join(ROOT, 'texts', tid, sig + '.json')))
def reading(s):
    s = re.sub(r'</?i>', '', s).replace('ſ', 's')
    s = re.sub(r'(\w)-\n(?=\w)', r'\1', s)
    return re.sub(r'  +', ' ', re.sub(r'[ \t]*\n[ \t]*', ' ', s))
pages, first, carried, tsv = [], {}, None, []
for p in D['pages']:
    pid = '%s.pdf%s' % (sig, p['scan']); text = ''; starts = []
    for k, part in enumerate(re.split(r'<<§ ?(\d+)>>\n?', p.get('body', ''))):
        if k % 2: starts.append([len(text), int(part)]); first.setdefault(part, pid); continue
        text += reading(part)
    text = text.rstrip()   # offsets in starts stay valid
    # margin entries as the older working files had them: "§. 36. Definitio …"
    mg = [('%s %s' % (m.get('para', ''), reading(m.get('text', '')).strip())).strip() for m in (p.get('margin') or []) if isinstance(m, dict)]
    pages.append({'id': pid, 'page': p.get('page', ''), 'text': text, 'starts': starts, 'carried': carried, 'margin': mg})
    for m in (p.get('margin') or []):
        if isinstance(m, dict): tsv.append('%s\t%s\t%s\t%s' % (re.sub(r'\D', '', m.get('para', '')), pid, p.get('page', ''), reading(m.get('text', '')).strip()))
    if starts: carried = starts[-1][1]
os.makedirs(os.path.join(WORK, 'srcp'), exist_ok=True)
json.dump({'pages': pages, 'first_page_of': first}, open(os.path.join(WORK, 'srcp', sig + '.json'), 'w'), ensure_ascii=False)
open(os.path.join(WORK, 'srcp', sig + '_margins.tsv'), 'w').write('\n'.join(tsv) + '\n')
print(sig, len(pages), 'pages', len(first), '§§', len(tsv), 'margins')
