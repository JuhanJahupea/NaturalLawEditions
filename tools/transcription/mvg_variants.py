# mvg_variants.py: the additions of the third edition of the Discourse (1800) that Winch quotes in his notes ("Footnote omitted in
# son's edition", "The following note was omitted ...") -> work/mackintosh/ds/variants.json, for the "1800 edition" layer of
# mackintosh-discourse-1799 (tools/convert_mackintosh.py places each item at the words before Winch's note mark).
# Kept: Mackintosh's words inside Winch's quotation marks. Left out: Winch's lead words, his additions in square brackets, his
# translations and his references ("This carries the following note: ..." gives Winch's full reference for Mackintosh's own short
# one, which is not quoted). Each quotation is compared with the OCR of the 1800 film
# (bim_eighteenth-century_a-discourse-on-the-study_mackintosh-james-sir_1800): the share of its word pairs found in the film.
import html, json, os, re, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'mackintosh')
FILM = 'bim_eighteenth-century_a-discourse-on-the-study_mackintosh-james-sir_1800'
# Winch's note number -> the kind of addition
KIND = {'2': 'note', '3': 'note', '4': 'note', '7': 'note', '10': 'note', '12': 'note', '13': 'passage', '17': 'note', '18': 'note',
        '19': 'note', '22': 'sentences', '23': 'note', '26': 'note', '27': 'note', '28': 'sentence in a note', '15': 'paragraph'}
# Winch's note 15 (on Calvus) quotes two paragraphs of 1800 after its translation: "In the third edition an extra paragraph appears at
# this point that is omitted in the son's edition: "..." Later on the same page after "perpetuate the race" a further additional
# paragraph appears: "..."". They are items 15a (at Winch's mark) and 15b (after "perpetuate the race").
# where Winch's words follow the quotation
TAIL = ['” This carries the following note', '” Presumed to be', '” Mackintosh begins', '” (“In other respects']


def fold(t):
    t = ''.join(c for c in unicodedata.normalize('NFKD', t) if not unicodedata.combining(c))
    t = t.lower().replace('ſ', 's').replace('s', 'f').replace('æ', 'ae').replace('œ', 'oe')
    return re.findall(r'[a-z]+', re.sub(r'(\w)-\s+(\w)', r'\1\2', t))


def clean(t):
    t = re.sub(r'\s*\[[^\[\]]*\]', '', t)   # Winch's additions and translations
    return re.sub(r'\s+', ' ', t).strip()


s = open(os.path.join(W, 'oll', 'Mackintosh_1301.xml'), encoding='utf-8').read()
x = s[s.find('id="lfGallicae_div_043"'):s.find('id="lfGallicae_div_044"')]
film = open(os.path.join(W, 'ia', FILM + '_djvu.xml'), encoding='utf-8', errors='replace').read()
fw = fold(' '.join(html.unescape(w) for w in re.findall(r'<WORD[^>]*>([^<]*)</WORD>', film)))
fpairs = set(zip(fw, fw[1:]))
items = []
for m in re.finditer(r'<note type="footnote"[^>]*>(.*?)</note>', x, re.S):
    n = m.group(1)
    lab = re.sub(r'<[^>]+>', '', re.search(r'<label[^>]*>(.*?)</label>', n, re.S).group(1)).strip().rstrip('.')
    if lab not in KIND: continue
    pre = re.sub(r'<note.*?</note>', '', x[max(0, m.start() - 3000):m.start()], flags=re.S)
    pre = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', pre)))
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<label.*?</label>', '', n, flags=re.S)))).strip()
    i = re.search(r'(omitted in (?:the )?son’s edition(?: along with its footnotes)?|son’s edition omits the following sentences):\s*', t)
    lead, body = t[:i.end()].strip().rstrip(':'), t[i.end():]
    if lab == '15':
        a, b = re.match(r'“(.*?)” Later on the same page after “perpetuate the race” a further additional paragraph appears: “(.*)”$', body).groups()
        post = re.sub(r'<note.*?</note>', '', x[m.end():m.end() + 6000], flags=re.S)
        post = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', post)))
        post = post[:post.index('perpetuate the race') + len('perpetuate the race')]
        lead = lead[lead.index('In the third edition'):]
        for lab2, q, ctx, ld in (('15a', a, pre, lead), ('15b', b, post, 'a further additional paragraph appears')):
            qw = fold(q); qp = list(zip(qw, qw[1:]))
            items.append({'n': lab2, 'kind': KIND[lab], 'context': re.sub(r'\d+$', '', ctx[-160:].strip()), 'lead': ld, 'quoted': clean(q),
                          'film': round(sum(1 for p in qp if p in fpairs) / len(qp), 2)})
        continue
    for tl in TAIL:
        if tl in body: body = body[:body.index(tl) + 1]
    if lab == '13':
        # the passage and the two notes Winch reports on it
        a, rest = body.split('” After “the happiness of mankind”', 1)
        n1 = re.search(r'which reads: “(.*?)” \[', rest).group(1)
        n2 = re.search(r'to produce general happiness” a footnote is inserted which reads: “(.*?)” \[', rest).group(1)
        quoted = a.lstrip('“') + ' [note after “the happiness of mankind”:] ' + clean(n1) + ' [note after “general happiness”:] ' + clean(n2)
        quoted = quoted.replace(' [note', ' ⟨note').replace(':] ', ':⟩ ')
    else:
        quoted = clean(body)
        if quoted.startswith('“') and quoted.endswith('”') and quoted.count('“') == quoted.count('”'): quoted = quoted[1:-1]
        elif quoted.startswith('“') and quoted.endswith('”'): quoted = quoted[1:-1]
    quoted = re.sub(r'\s*⟨', ' ⟨', quoted).strip()
    if re.search('[\u0370-\u03ff\u1f00-\u1fff]', quoted):
        # Winch's Greek font: a Latin ì, ò for ὶ, ὸ, a combining inverted breve for the circumflex, a capital Φ for φ
        quoted = re.sub(r'(?<=[\u0370-\u03ff\u1f00-\u1fff])ì|ì(?=[\u0370-\u03ff\u1f00-\u1fff])', 'ὶ', quoted)
        quoted = re.sub(r'(?<=[\u0370-\u03ff\u1f00-\u1fff])ò|ò(?=[\u0370-\u03ff\u1f00-\u1fff])', 'ὸ', quoted)
        quoted = unicodedata.normalize('NFC', quoted.replace('\u0311', '\u0342')).replace('Φ', 'φ')
        quoted = re.sub(r'(?<=[.·])(?=[\u0370-\u03ff\u1f00-\u1fff“])', ' ', quoted).replace(' “In the first', ' In the first')
    qw = fold(quoted); qp = list(zip(qw, qw[1:]))
    sim = round(sum(1 for p in qp if p in fpairs) / len(qp), 2) if qp else None
    items.append({'n': lab, 'kind': KIND[lab], 'context': re.sub(r'\d+$', '', pre[-160:].strip()), 'lead': lead.split(':')[0][-80:], 'quoted': quoted, 'film': sim})
os.makedirs(os.path.join(W, 'ds'), exist_ok=True)
json.dump(items, open(os.path.join(W, 'ds', 'variants.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for it in items: print(it['n'], it['kind'], it['film'], it['quoted'][:90])
print(len(items), 'items')
