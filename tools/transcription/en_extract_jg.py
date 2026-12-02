# en_extract_jg.py <pdf> <out>: Wolff, The Law of Nations Treated According to the Scientific Method, Joseph H. Drake's translation
# (Carnegie, 1934) revised by Thomas Ahnert (Liberty Fund, 2017), from Liberty Fund's PDF -> {unit id: {page, heading, text}}.
# Units: Praef.1 (the Preface, PDF pages 35-39), Prol.1-26 and JG.27-1068 by the § headings (12 pt). The English follows the
# edition of 1764, which numbers § 393 where 1749 prints § 392 a second time: English § 393 is JG.392bis.
# The text is the 11 pt proposition and the 10.5 pt note; running heads, page numbers, Wolff's references (7.5 pt, in the
# margin), the editors' footnotes (9.5 pt) and note calls (small type inside a line) are left out. Ligatures the PDF splits
# with a space ("deﬁ nition") are joined; line-end hyphens are joined before a lower-case letter.
import sys, re, json
import pymupdf as fitz
pdf, out = sys.argv[1:3]
d = fitz.open(pdf)
LIG = {'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff', 'ﬃ': 'ffi', 'ﬄ': 'ffl'}
ENDS_FF = {'off', 'staff', 'wolff', 'sheriff', 'plaintiff', 'stiff', 'cliff', 'chaff', 'scoff', 'tariff', 'bailiff', 'cuff'}
def unlig(t):
    def rep(m):
        before = re.search(r'[A-Za-z]*$', t[:m.start()]).group(0); lig = LIG[m.group(1)]
        after = re.match(r'[a-z]*', t[m.end():]).group(0)
        # "off" is a word, but "off ensive" is "offensive"
        if (before + lig).lower() in ENDS_FF and not re.match(r'(?:ens|enc|end|er|ic|ect|ort|spring|set|al)', after): return lig + ' '
        return lig
    return re.sub(r'([ﬁﬂﬀﬃﬄ])\s+(?=[a-z])', rep, t).replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('ﬀ', 'ff').replace('ﬃ', 'ffi').replace('ﬄ', 'ffl')
units, cur = {}, None
def add(u, t):
    if u['text'].endswith('-') and t[:1].islower(): u['text'] = u['text'][:-1] + t
    else: u['text'] += (' ' if u['text'] else '') + t
for pi in range(34, 802):
    pg = d[pi]; H = pg.rect.height; printed = str(pi + 1 - 28)
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans']; y = l['bbox'][1]; size = sp[0]['size']
            if y < 48 or y > H - 70: continue                        # running head, page number
            if abs(size - 12.0) < 0.3:
                t = ''.join(s['text'] for s in sp).strip(); m = re.match(r'§\s*(\d+)\.\s*(.*)', t)
                if m:
                    n = int(m.group(1)); uid = 'Prol.%d' % n if n <= 26 else ('JG.392bis' if n == 393 else 'JG.%d' % n)
                    cur = units.setdefault(uid, {'page': printed, 'heading': unlig(m.group(2)), 'text': ''}); continue
                if cur is not None and not cur['text']: cur['heading'] += ' ' + unlig(t); continue
            if not (10.2 < size < 11.3): continue                     # side references 7.5, footnotes 9.5, titles 14
            if pi + 1 < 40 and cur is None: cur = units.setdefault('Praef.1', {'page': printed, 'heading': 'Preface', 'text': ''})
            if cur is None: continue
            t = unlig(''.join(s['text'] for s in sp if s['size'] > 9).strip())
            if t: add(cur, t)
def fix(t):
    t = re.sub(r'\b(\w*(?:fi|ffi|fl)) (?=[a-z])', r'\1', t)       # "defi nite": no English word ends in fi or fl here
    return re.sub(r'\boff (ensive|ensively)\b', r'off\1', t)
for u in units.values(): u['text'] = fix(re.sub(r'\s*the end of the law of nations\s*$', '', re.sub(r'\s+', ' ', u['text'])).strip())
json.dump({'units': units}, open(out, 'w'), ensure_ascii=False, indent=1)
print(len(units), 'units', sum(len(u['text']) for u in units.values()), 'chars;', 'empty', [k for k, u in units.items() if not u['text']][:10])
