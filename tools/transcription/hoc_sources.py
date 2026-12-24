# hoc_sources.py: the outside texts of the reuse screen of rank 41 (tools/transcription/hoc_reuse.py), from downloads kept in
# work/hutcheson_occasional/ (run with python3 -I: the files are downloads). Writes work/hutcheson_occasional/sources/<siglum>.json,
# {"pages": [{"id", "text", "page", "leaf", "url"}]}.
#  MAN25: Mandeville, The Fable of the Bees, the fourth edition (London: J. Tonson, 1725), archive.org
#         bim_eighteenth-century_the-fable-of-the-bees-o_mandeville-bernard_1725: the page OCR of the djvu XML, one record a leaf, with
#         archive.org's page numbers (page_numbers.json). The fourth edition is the one Hutcheson's letters cite: their footnote
#         "P. 89" is the page the Vindication of 1724 (printed in it) gives for the same words. The OCR is not corrected. Leaves
#         476-494 have no page number at archive.org; their pages (the Vindication, pp. 459-477) are the leaf less 17.
#         The 31 leaves of the pages Hutcheson's footnotes cite and of the first paragraph of the Preface (2026-12-24,
#         tools/transcription/hoc_srcpages.py): the reading of the page images (Claude Sonnet, then Claude Opus;
#         work/hutcheson_occasional/tr/MAN25), in place of the OCR: the body and footnotes, without the running head and page
#         number; long s as s, line-end hyphens joined, the quotation marks at the line starts dropped. Such a record has "read": true.
#  HOB84: Hobbes, Humane Nature (London 1684), EEBO-TCP A43995 (keyed text), one record a paragraph (<p>), with the chapter.
import json, os, re, sys, xml.etree.ElementTree as ET
W = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'work', 'hutcheson_occasional')
OUT = os.path.join(W, 'sources'); os.makedirs(OUT, exist_ok=True)

it = 'bim_eighteenth-century_the-fable-of-the-bees-o_mandeville-bernard_1725'
d = os.path.join(W, 'ia', it)
nums = {p['leafNum']: p.get('pageNumber') or '' for p in json.load(open(os.path.join(d, it + '_page_numbers.json')))['pages']}
pages = []; leaf = -1
for ev, el in ET.iterparse(os.path.join(d, it + '_djvu.xml'), events=('end',)):
    if el.tag == 'OBJECT':
        leaf += 1
        lines = []
        for ln in el.iter('LINE'):
            lines.append(' '.join((w.text or '') for w in ln.iter('WORD')))
        t = '\n'.join(lines).replace('ſ', 's')
        t = re.sub(r'(\w)[-¬]\n(\w)', r'\1\2', t); t = re.sub(r'\s+', ' ', t).strip()
        pg = nums.get(leaf, '')
        if not pg and 459 <= leaf <= 494: pg = str(leaf - 17)   # the Vindication (pp. 441-477): archive.org gives no numbers after p. 456
        if not pg and 2 <= leaf <= 9 and 'preface' in t[:40].lower(): pg = 'Preface'
        pages.append({'id': 'MAN25.%d' % leaf, 'text': t, 'page': pg, 'leaf': leaf,
                      'url': 'https://archive.org/details/%s/page/n%d/mode/1up' % (it, leaf)})
        el.clear()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hoc_srcpages import plain
TR = os.path.join(W, 'tr', 'MAN25'); nread = 0
for p in pages:
    f = os.path.join(TR, 's%04d.json' % (p['leaf'] + 1))
    if not os.path.exists(f): continue
    q = json.load(open(f, encoding='utf-8'))
    assert q.get('checked'), f   # the second reading applied (hoc_apply_check.py)
    assert p['page'] == (q['page'] or p['page']) or p['page'] == 'Preface', (p['leaf'], p['page'], q['page'])
    p['text'] = ' '.join([plain(q['body'])] + [plain(n['text']) for n in q.get('notes', [])]); p['read'] = True; nread += 1
json.dump({'note': 'Mandeville, The Fable of the Bees, 4th ed. (London 1725), by leaf: archive.org OCR of %s, uncorrected; the %d leaves '
                   'with "read": true are the reading of the page images (work/hutcheson_occasional/tr/MAN25).' % (it, nread),
           'pages': pages}, open(os.path.join(OUT, 'MAN25.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('MAN25', len(pages), 'leaves', sum(bool(p['page']) for p in pages), 'with page numbers', nread, 'read on the images')

NS = '{http://www.tei-c.org/ns/1.0}'
root = ET.parse(os.path.join(W, 'tcp', 'A43995.xml')).getroot()
recs = []; chap = ''
for div in root.iter(NS + 'div'):
    if div.get('type') != 'chapter': continue
    chap = div.get('n') or str(len({r['chap'] for r in recs}) + 1)
    for k, p in enumerate(div.iter(NS + 'p')):
        t = re.sub(r'\s+', ' ', ''.join(p.itertext())).replace('ſ', 's').strip()
        if t: recs.append({'id': 'HOB84.%s.%d' % (chap, k + 1), 'chap': chap, 'text': t, 'page': '', 'leaf': None,
                           'url': 'https://github.com/textcreationpartnership/A43995'})
json.dump({'note': 'Hobbes, Humane Nature (London 1684), EEBO-TCP A43995, by paragraph.', 'pages': recs},
          open(os.path.join(OUT, 'HOB84.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('HOB84', len(recs), 'paragraphs', sorted({r['chap'] for r in recs}, key=lambda c: (len(c), c)))
