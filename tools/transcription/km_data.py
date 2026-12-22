# Build the data of the Kames edition from Mary Catherine Moran's text in the Liberty Fund XML (OLL title 1352).
# Usage: python3 tools/transcription/km_data.py <out dir>
# Reads work/kames/oll/Home_0995.xml. Writes <out>/data.json (sections, titles), <out>/marks.json (the places of Moran's variant
# marks) and <out>/report.json.
# The text is Edinburgh 1779, the third edition (editions/kames-essays-1779/provenance/PLAN.md). Kept: the title page, the two
# prefaces, the contents, Parts I and II with Kames's notes (*, †, ‡). Left out: Moran's introduction, note on the text, notes
# (arabic numbers), her additions in square brackets in Kames's notes, the appendix of variant readings (it becomes the variants
# layer: tools/transcription/km_variants.py), the bibliography and the index. The XML has no 1779 page breaks.
import collections, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work', 'kames')
OUT = sys.argv[1]
report = collections.defaultdict(list)
XML = 'Home_0995.xml'; PRE = 'lf0995'
MIN = 300   # a paragraph under MIN characters joins the next

# div id -> (book, chap, title). Books: Tit, PrefA, PrefB, Cn; I1-I4 and IA (Part I); II1-II8 (Part II).
MAP = {'011': ('PrefA', '0', None), '012': ('PrefB', '0', None), '013': ('Cn', '0', None),
       '015': ('I1', '0', None), '016': ('I2', '0', 'Introduction'),
       '018': ('I2', '1', 'Chapter I. Foundation of Morality'), '019': ('I2', '2', 'Chapter II. Moral Sense'),
       '020': ('I2', '3', 'Chapter III. Duty and Obligation'), '021': ('I2', '4', 'Chapter IV. Different Ranks of Moral Virtues'),
       '022': ('I2', '5', 'Chapter V. Principles of Action'), '023': ('I2', '6', 'Chapter VI. Justice and Injustice'),
       '024': ('I2', '7', 'Chapter VII. Primary Laws of Nature'), '025': ('I2', '8', 'Chapter VIII. Law of Nations'),
       '026': ('I2', '9', 'Chapter IX. Various Opinions concerning the Foundation of Morality'),
       '027': ('I3', '0', None), '028': ('I4', '0', None), '029': ('IA', '0', None),
       '031': ('II1', '0', None), '032': ('II2', '0', 'Introduction'),
       '033': ('II2', '1', 'Section I. Perceptions of External Sense'), '034': ('II2', '2', 'Section II. Substance and Quality'),
       '035': ('II2', '3', 'Section III. Primary and Secondary Qualities'), '036': ('II2', '4', 'Section IV. Veracity of the External Senses'),
       '037': ('II3', '0', None), '038': ('II4', '0', None), '039': ('II5', '0', None), '040': ('II6', '0', None),
       '041': ('II7', '0', None), '042': ('II8', '0', 'Introduction'),
       '043': ('II8', '1', 'Unity of the Deity'), '044': ('II8', '2', 'Power and Intelligence of the Deity'),
       '045': ('II8', '3', 'Benevolence of the Deity'), '046': ('II8', '4', 'Recapitulation')}
TITLES = {'Tit': 'Title page', 'PrefA': 'Preface to the former editions', 'PrefB': 'Preface to the present edition', 'Cn': 'Contents',
          'I1': 'Part I, Essay I. Our Attachment to Objects of Distress', 'I2': 'Part I, Essay II. Foundation and Principles of Morality',
          'I3': 'Part I, Essay III. Liberty and Necessity', 'I4': 'Part I, Essay IV. Personal Identity',
          'IA': 'Part I, Appendix. Containing the Substance of a Pamphlet wrote in Defence of the Third Essay',
          'II1': 'Part II, Essay I. Belief', 'II2': 'Part II, Essay II. External Senses', 'II3': 'Part II, Essay III. Different Theories of Vision',
          'II4': 'Part II, Essay IV. Matter and Spirit', 'II5': 'Part II, Essay V. Power, Cause and Effect',
          'II6': 'Part II, Essay VI. Knowledge of Future Events', 'II7': 'Part II, Essay VII. Dread of Supernatural Powers in the Dark',
          'II8': 'Part II, Essay VIII. Knowledge of the Deity'}
CHAPTERED = {'I2', 'II2', 'II8'}
SINGLE = {'Tit', 'Cn'}
KIND = {'Tit': 'title', 'Cn': 'contents'}
# Moran's variant marks: the essay (as her appendix names it) for each div
VKEY = {'I2': 'I.ii', 'I3': 'I.iii', 'I4': 'I.iv', 'IA': 'I.appendix', 'II2': 'II.ii', 'II3': 'II.iii', 'II4': 'II.iv', 'II8': 'II.viii'}
# Slips of the XML (provenance/PLAN.md, step 1): (unit, old, new). Word divisions and letters that leave a non-word or nonsense, found
# by reading (tools/transcription/SLIPS_PROMPT_KM.md) and by tools/transcription/km_slips.py and km_qc.py, checked against 1751 and
# 1758 where they print the passage; "sub-stance" keeps a line-end hyphen. A division that gives two real words is corrected only
# where 1751 and 1758 both join it. Moran's "promp[t]ed" is read "prompted"; the title page reads "improved" (ESTC, and Moran's list
# of editions). The note on II3.2: "displicere I" is the exclamation mark.
FIX = [
    ('PrefB.1', 'discovered for tunately that', 'discovered fortunately that'),
    ('PrefB.2', 'rejoice with memy good reader', 'rejoice with me my good reader'),
    ('I1.1', 'those of them ostlively sorrow', 'those of the most lively sorrow'),
    ('I1.14', 'after havin gun folded those', 'after having unfolded those'),
    ('I1.14', 'We par take the afflictions', 'We partake the afflictions'),
    ('I1.15', 'single in habitant of', 'single inhabitant of'),
    ('I1.15', 'of adesert island', 'of a desert island'),
    ('I1.20', 'accompanied with a version, some', 'accompanied with aversion, some'),
    ('I1.23', 'aversion to in action.', 'aversion to inaction.'),
    ('I1.23', 'with them in the irafflictions', 'with them in their afflictions'),
    ('I1.26', 'reason to condemnthe English', 'reason to condemn the English'),
    ('I1.26', 'sort deserveen couragement from', 'sort deserve encouragement from'),
    ('I1.28', 'them. Instriving for fame', 'them. In striving for fame'),
    ('I2.1.1', 'peculiar to eachspecies.', 'peculiar to each species.'),
    ('I2.2.4', 'end orany designing', 'end or any designing'),
    ('I2.2.12', 'one thinge xtremely remarkable', 'one thing extremely remarkable'),
    ('I2.2.12', 'mentioned, sounding the well known', 'mentioned, founding the well known'),
    ('I2.3.3', 'is in titled to', 'is intitled to'),
    ('I2.3.4', 'makes no destinction betwixt', 'makes no distinction betwixt'),
    ('I2.3.5', 'too fainta principle', 'too faint a principle'),
    ('I2.3.5', 'from in croaching upon', 'from incroaching upon'),
    ('I2.3.9', 'a disapprobation or reflection is', 'a disapprobation of reflection is'),
    ('I2.3.11', 'inflicte dupon him', 'inflicted upon him'),
    ('I2.3.11', '“Andthey said', '“And they said'),
    ('I2.3.13', 'These sentiment shave in', 'These sentiments have in'),
    ('I2.4.2', 'to the selaws of', 'to these laws of'),
    ('I2.4.5', 'an in consistency in', 'an inconsistency in'),
    ('I2.5.10', 'sympathy comes to it said;', 'sympathy comes to its aid;'),
    ('I2.6.12', 'where in justice is committed', 'where injustice is committed'),
    ('I2.7.1', 'as well as met a physical reasonings', 'as well as metaphysical reasonings'),
    ('I2.8.2', 'over balance them oral sense', 'over balance the moral sense'),
    ('I2.8.5', 'chiefly by out passions', 'chiefly by our passions'),
    ('I2.9.17', 'I beg in with marking', 'I begin with marking'),
    ('I2.9.17', 'sake of arigorous creditor', 'sake of a rigorous creditor'),
    ('I2.9.24', 'there are in stances without', 'there are instances without'),
    ('I2.9.24', 'These are subborn facts', 'These are stubborn facts'),
    ('I2.9.29', 'readily be for seen;', 'readily be foreseen;'),
    ('I2.9.47', 'or in grateful to his', 'or ingrateful to his'),
    ('I3.9', 'come to are solution', 'come to a resolution'),
    ('I3.12', 'opposite motives counter balance and work', 'opposite motives counterbalance and work'),
    ('I3.12', 'work a gains teach other', 'work against each other'),
    ('I3.18', 'It is not other ways discoverable', 'It is not otherways discoverable'),
    ('I3.18', 'It is there fore known', 'It is therefore known'),
    ('I3.18', 'agreeableness are in separable', 'agreeableness are inseparable'),
    ('I3.21', 'a rotten car case smell', 'a rotten carcase smell'),
    ('I3.26', 'the notion of are straining power. From', 'the notion of a restraining power. From'),
    ('I3.26', 'no notion of are straining power', 'no notion of a restraining power'),
    ('I3.26', 'Agentleman, directing', 'A gentleman, directing'),
    ('I3.26', 'applicable to the by standers.', 'applicable to the bystanders.'),
    ('I3.27', 'a most importants peculation', 'a most important speculation'),
    ('I3.28', 'is totally over turned', 'is totally overturned'),
    ('I3.38', 'to counter balance an', 'to counterbalance an'),
    ('I3.39', 'Conceiving no thing to', 'Conceiving nothing to'),
    ('IA.1', 'liberty of in difference', 'liberty of indifference'),
    ('IA.2', 'hath fore ordained whatever', 'hath foreordained whatever'),
    ('IA.2', 'but like ways in', 'but likeways in'),
    ('IA.5', 'so far from over throwing', 'so far from overthrowing'),
    ('II1.1', 'separate actor perception', 'separate act or perception'),
    ('II2.3.4', 'conceive a scence with', 'conceive a scene with'),
    ('II2.4.2', 'is so on corrected', 'is soon corrected'),
    ('II2.4.12', 'some inter mediate means', 'some intermediate means'),
    ('II3.4', 'the mind of the be holder a phantasm', 'the mind of the beholder a phantasm'),
    ('II3.10', 'founded on a stuborn fact', 'founded on a stubborn fact'),
    ('II3.21', 'when our eyes are found, an object', 'when our eyes are sound, an object'),
    ('II4.2', 'Magnitism, electricity', 'Magnetism, electricity'),
    ('II5.1', 'barely are petition of', 'barely a repetition of'),
    ('II6.1', 'It is like ways necessary', 'It is likeways necessary'),
    ('II7.7', 'a phaenomen on that', 'a phaenomenon that'),
    ('II8.0.6', 'and intricates peculations into', 'and intricate speculations into'),
    ('II8.0.12', 'to as certain that there', 'to ascertain that there'),
    ('II8.0.23', 'it is much form an to grasp', 'it is too much for man to grasp'),   # "too": 1751 and 1758
    ('II8.0.26', 'we must find are a son for every thing', 'we must find a reason for every thing'),
    ('II8.0.27', 'supernatural powers a rose from fear', 'supernatural powers arose from fear'),
    ('II8.3.14', 'are reduced with in a small compass', 'are reduced within a small compass'),
    ('II8.4.2', 'This law in joins the primary virtues', 'This law injoins the primary virtues'),
    ('II2.2.5', 'sub-stance', 'substance'),
    ('II2.2.9', 'sub-stance', 'substance'),
    ('II3.14', 'sub-stance', 'substance'),
    ('II8.0.2', 'the very out setting', 'the very outsetting'),
    ('II3.2', 'displicere I Cic.', 'displicere! Cic.'),
    ('I2.5.4', 'promp[t]ed', 'prompted'),
    ('Tit', 'CORRECTED AND APPROVED', 'CORRECTED AND IMPROVED'),
    # the second reading (Claude Opus), checked against 1751 and 1758
    ('I1.2', 'often gives, which', 'often give us, which'),
    ('I2.9.18', 'thing.”(', 'thing.” ('),
    ('I2.9.41', 'pompuous', 'pompous'),
    ('I3.24', 'Dieu fait l’assujétir', 'Dieu sait l’assujétir'),   # long s: Voltaire, Henriade VII
    ('I3.36', 'preceptions', 'perceptions'),
    ('I3.36', 'to happen other ways than', 'to happen otherways than'),
    ('I3.28', 'self condemnation', 'self-condemnation'),
    ('I3.29', 'built our notion of', 'built our notions of'),
]

TOK = re.compile(r'<!--.*?-->|<[^>]+>|[^<]+', re.S)


def norm(t):
    t = unicodedata.normalize('NFC', t)
    return t.replace('\u200a', '').replace('\u2009', ' ').replace('\xa0', ' ').replace('\u2002', ' ').replace('\u2003', ' ')


class Para:
    def __init__(self, target):
        self.target = target; self.items = []; self.notes = []

    def text(self): return ''.join(x[1] for x in self.items if x[0] == 'c')


def cut_moran(nh):
    """Moran's additions in a note of Kames: a closing [ … ] is cut, a bracketed word inside a quotation is dropped."""
    m = re.search(r'\s*\[[^\[\]]*\]\s*$', nh)
    if m: nh = nh[:m.start()]; report['Moran additions cut from notes'].append(1)
    for m in re.finditer(r'\s*\[([^\[\]]*)\]', nh): report['Moran bracket inside a note dropped'].append(m.group(1))
    nh = re.sub(r'\s*\[[^\[\]]*\]', '', nh)
    return nh.strip()


def parse():
    s = open(os.path.join(W, 'oll', XML), encoding='utf-8').read()
    a = s.find('<pb ed="current" n="1"/>'); b = s.find('<div type="appendix" id="%s_div_047"' % PRE)
    x = s[a:b]
    paras = []; cur = [None]; target = [('Tit', '0', None)]; ital = [0]; sc = [0]; divstack = []
    note = [None]; in_head = [None]; histack = []; verse = [False]; tsc = []
    toks = TOK.findall(x); k = 0
    marks = []   # (para index, item index, key, roman) of Moran's variant marks; heading marks have item None

    def para():
        if note[0] is not None:
            p = Para(None); note[0]['paras'].append(p); return p
        p = Para(target[0]); paras.append(p); cur[0] = p; return p

    def close():
        if note[0] is not None: note[0]['cur'] = None; return
        cur[0] = None

    def emit(ch):
        if note[0] is not None:
            p = note[0]['cur'] or para(); note[0]['cur'] = p
            p.items.append(('c', ch, bool(ital[0]))); return
        if in_head[0] is not None: in_head[0].append(ch); return
        if cur[0] is None:
            if not ch.strip(): return
            para()
        cur[0].items.append(('c', ch, bool(ital[0])))

    while k < len(toks):
        t = toks[k]; k += 1
        if t == '<!--endnote-->':
            ital[0], sc[0] = note[0]['saved']; note[0] = None; continue
        if t.startswith('<!--'): continue
        if not t.startswith('<'):
            txt = norm(html.unescape(t)).replace('\n', ' ')
            if sc[0]: txt = txt.upper()
            for ch in txt: emit(ch)
            continue
        m = re.match(r'<(/?)(\w+)([^>]*?)(/?)>', t, re.S)
        cl, tag, attrs = m.group(1), m.group(2), m.group(3)
        at = dict(re.findall(r'(\w+)\s*="([^"]*)"', attrs))
        if tag in ('pb',): continue
        if tag == 'titlepage':
            if not cl: close(); target[0] = ('Tit', '0', None)
            else: close()
            continue
        if tag == 'div':
            if cl:
                if divstack: divstack.pop()
                continue
            did = at.get('id', '')[-3:] if at.get('id', '').startswith(PRE + '_div_') else None
            divstack.append(did)
            if did in MAP: close(); target[0] = MAP[did]
            continue
        if tag == 'note' and not cl:
            depth = 1; j = k; body = []
            while depth:
                y = toks[j]; j += 1
                if re.match(r'<note\b', y): depth += 1
                elif y.startswith('</note'): depth -= 1
                if depth: body.append(y)
            k = j; inner = ''.join(body)
            lab = re.search(r'<label[^>]*>(.*?)</label>', inner, re.S)
            lab = html.unescape(re.sub(r'<[^>]+>', '', lab.group(1))).strip().rstrip('.') if lab else ''
            if re.fullmatch(r'\d+', lab): report['Moran notes dropped'].append(lab); continue
            if lab not in ('*', '†', '‡'): report['note with an odd label'].append(lab)
            inner = re.sub(r'<label[^>]*>.*?</label>', '', inner, count=1, flags=re.S)
            n = {'mark': lab, 'paras': [], 'cur': None}
            if in_head[0] is not None: report['note in a heading'].append(lab)
            if cur[0] is None: para()
            cur[0].notes.append(n); cur[0].items.append(('note', len(cur[0].notes) - 1))
            n['saved'] = (ital[0], sc[0]); ital[0] = sc[0] = 0; note[0] = n
            toks[k:k] = TOK.findall(inner) + ['<!--endnote-->']
            continue
        if tag == 'ref':
            if at.get('type') in ('footnote', 'tocpage'):
                while not toks[k].startswith('</ref'): k += 1
                k += 1
            continue
        if tag == 'hi':
            if cl:
                r = histack.pop()
                if r == 'ital': ital[0] -= 1
                elif r == 'sc': sc[0] -= 1
                continue
            r = at.get('rend', 'other')
            if r == 'sup':
                body = []
                while not toks[k].startswith('</hi'): body.append(toks[k]); k += 1
                k += 1
                rn = ''.join(body).strip()
                assert re.fullmatch(r'[ivx]+', rn), rn
                key = VKEY.get(target[0][0])
                assert key, (target[0], rn)
                if note[0] is not None: report['variant mark in a note'].append(rn)
                if in_head[0] is not None or cur[0] is None or not cur[0].text().strip():
                    marks.append({'book': target[0][0], 'chap': target[0][1], 'key': key, 'n': rn, 'head': True, 'para': None})
                else:
                    marks.append({'book': target[0][0], 'chap': target[0][1], 'key': key, 'n': rn, 'head': False, 'para': len(paras) - 1})
                    cur[0].items.append(('var', len(marks) - 1))
                continue
            histack.append(r)
            if r == 'ital': ital[0] += 1
            elif r == 'sc': sc[0] += 1
            continue
        if tag == 'label':
            body = []
            while not toks[k].startswith('</label'): body.append(toks[k]); k += 1
            k += 1
            inner = ''.join(body)
            for mm in re.finditer(r'<hi rend="sup">([ivx]+)</hi>', inner):
                key = VKEY.get(target[0][0]); assert key, target[0]
                marks.append({'book': target[0][0], 'chap': target[0][1], 'key': key, 'n': mm.group(1), 'head': True, 'para': None})
            lt = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<hi rend="sup">.*?</hi>', '', inner))).strip()
            if target[0][0] == 'Cn':
                for ch in norm(lt).upper() + ' ': emit(ch)
            continue
        if tag == 'trailer':   # FINIS
            if not cl:
                while not toks[k].startswith('</trailer'): k += 1
                k += 1
            continue
        if tag == 'subhead': continue   # the appendix's subtitle, inside its head
        if tag == 'head':
            if note[0] is not None: continue
            if not cl: close(); in_head[0] = []; continue
            ht = re.sub(r'\s+', ' ', ''.join(in_head[0])).strip(); in_head[0] = None
            report['heads'].append(ht); close(); continue
        if tag == 'br':
            if note[0] is None and cur[0] is not None: cur[0].items.append(('br',))
            continue
        if tag == 'l':
            if cl: continue
            if note[0] is not None:
                if note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'].items.append(('br',))
                continue
            if verse[0] and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
            elif note[0] is None: close()
            verse[0] = True; continue
        if tag == 'lg':
            if note[0] is None: close()
            verse[0] = not cl; continue
        if target[0][0] == 'Tit' and tag in ('titlepart', 'docedition', 'pubplace', 'docdate', 'docimprint', 'doctitle', 'publisher'):
            # the title page: an element in small capitals is set in capitals; a line ends with each element but the place
            if not cl and at.get('rend') == 'sc': sc[0] += 1; tsc.append(tag)
            if cl and tsc and tsc[-1] == tag: sc[0] -= 1; tsc.pop()
            if cl and tag in ('titlepart', 'docedition', 'docdate') and cur[0] is not None: cur[0].items.append(('br',))
            if cl and tag == 'pubplace': emit(' ')
            continue
        if tag in ('signed', 'dateline'):
            if note[0] is None: close()
            continue
        if tag in ('p', 'item', 'closer', 'cit', 'list', 'doctitle', 'docedition', 'titlepart', 'docimprint', 'docdate', 'publisher', 'pubplace', 'bibl'):
            if note[0] is not None:
                if tag == 'p' and not cl and note[0]['cur'] is not None and note[0]['cur'].text().strip(): note[0]['cur'] = None
                continue
            if target[0][0] == 'Tit':
                if cl and tag in ('titlepart', 'docedition', 'docimprint', 'doctitle') and cur[0] is not None: cur[0].items.append(('br',))
                continue
            if target[0][0] == 'Cn':
                if tag == 'item' and not cl and cur[0] is not None and cur[0].text().strip(): cur[0].items.append(('br',))
                continue
            if tag == 'p' and verse[0]: continue
            if not cl or tag in ('p', 'item', 'closer'): close()
            continue
        if tag in ('figure', 'resource', 'figcaption', 'quote', 'date'): continue
        report['tag'].append(tag)
    close()
    return paras, marks


paras, marks = parse()

units = []; titles = dict(TITLES); sections = []
bytarget = collections.OrderedDict()
for pi, p in enumerate(paras):
    if p.target is None: report['paragraph outside the map'].append(p.text()[:60]); continue
    if not p.text().strip() and not p.notes: continue
    bytarget.setdefault(p.target[:2], []).append((pi, p))
for (book, chap), ps in bytarget.items():
    tl = next((MAP[d][2] for d in MAP if MAP[d][:2] == (book, chap) and MAP[d][2]), None)
    if tl: titles['%s.%s' % (book, chap)] = tl
    if book in SINGLE: groups = [ps]
    else:
        groups = []; pend = []
        for p in ps:
            pend.append(p)
            if sum(len(q[1].text().strip()) for q in pend) >= MIN: groups.append(pend); pend = []
        if pend:
            if groups: groups[-1] += pend
            else: groups.append(pend)
    for n, g in enumerate(groups, 1):
        if book in SINGLE: uid = book
        elif book in CHAPTERED: uid = '%s.%s.%d' % (book, chap, n)
        else: uid = '%s.%d' % (book, n)
        units.append({'id': uid, 'book': book, 'chap': chap, 'para': '0' if book in SINGLE else str(n), 'kind': KIND.get(book, 'section'), 'paras': g})

ESC = {'&': '&amp;', '<': '&lt;', '>': '&gt;'}


def build(items):
    out = []; run = None

    def flush():
        if run:
            h = ''.join(ESC.get(c, c) for c in run[1])
            out.append('<i>%s</i>' % h if run[0] else h)
    for x in items:
        if x[0] == 'c':
            if run and run[0] == x[2]: run[1].append(x[1])
            else: flush(); run = [x[2], [x[1]]]
        else:
            flush(); run = None
            if x[0] in ('br', 'para'): out.append('\x00P\x00')
            elif x[0] == 'note': out.append('\x00N%d\x00' % x[1])
            elif x[0] == 'var': out.append('\x00V%d\x00' % x[1])
    flush()
    return ''.join(out)


first_unit = {}
for u in units:
    items = []; notes = []
    for i, (pi, p) in enumerate(u['paras']):
        if i: items.append(('para',))
        base = len(notes)
        for x in p.items: items.append(('note', x[1] + base) if x[0] == 'note' else x)
        notes += p.notes
        for mk in marks:
            if mk['para'] == pi: mk['unit'] = u['id']
        first_unit.setdefault((u['book'], u['chap']), u['id']); first_unit.setdefault((u['book'],), u['id'])
    while items and items[-1][0] == 'c' and not items[-1][1].strip(): items.pop()
    while items and items[0][0] == 'c' and not items[0][1].strip(): items.pop(0)
    h = build(items)
    h = re.sub(r' *\x00P\x00 *', '\x00P\x00', h); h = re.sub(r'(\x00P\x00)+', '\x00P\x00', h)
    h = re.sub(r'  +', ' ', h)
    nrecs = []
    for n in notes:
        nitems = []
        for i, q in enumerate(n['paras']):
            if i: nitems.append(('c', ' ', False))
            nitems += q.items
        nh = re.sub(r'\s+', ' ', build(nitems)).replace('\x00P\x00', ' / ').strip()
        nh = re.sub(r'\s*<i>\s*</i>\s*$', '', nh).strip()
        nrecs.append({'mark': n['mark'], 'html': cut_moran(nh)})
    h = re.sub(r'\x00N\d+\x00', '', h)
    # a variant mark: the paragraph it ends (from the paragraph break before it) is the span of the variant
    segs = h.split('\x00P\x00')
    for si, sg in enumerate(segs):
        vm = re.findall(r'\x00V(\d+)\x00', sg)
        if vm:
            sg = re.sub(r'\s*\x00V\d+\x00', '', sg)
            assert '<span' not in sg
            lead = re.match(r'\s*', sg).group(); trail = re.search(r'\s*$', sg).group()
            core = sg[len(lead):len(sg) - len(trail)]
            ids = ['%s~%s' % (marks[int(v)]['key'], marks[int(v)]['n']) for v in vm]
            for v, vid in zip(vm, ids): marks[int(v)]['id'] = vid
            # the viewer's form: an italic run is a span of its own
            pieces = [x for x in re.split(r'(<i>.*?</i>)', core) if x]
            segs[si] = lead + ''.join('<span class="v73" data-v="%s">%s</span>' % (ids[0], x) for x in pieces) + trail
            if len(ids) > 1: report['two marks in one paragraph'].append(ids)
    h = '\x00P\x00'.join(segs)
    h = h.replace('\x00P\x00', '<span class="para"></span>')
    h = re.sub(r'\s*(<span class="para"></span>)\s*', r'\1', h).strip()
    h = re.sub(r'^(<span class="para"></span>)+', '', h); h = re.sub(r'(<span class="para"></span>)+$', '', h)
    for kk, old, new in FIX:
        if kk == u['id']:
            where = [k for k, x in enumerate([h] + [n['html'] for n in nrecs]) if old in x]
            assert len(where) == 1 and ([h] + [n['html'] for n in nrecs])[where[0]].count(old) == 1, (kk, old)
            if where[0] == 0: h = h.replace(old, new)
            else: nrecs[where[0] - 1]['html'] = nrecs[where[0] - 1]['html'].replace(old, new)
            report['slip of the XML corrected'].append((kk, old, new))
    sections.append({'id': u['id'], 'book': u['book'], 'chap': u['chap'], 'para': u['para'], 'kind': u['kind'], 'html': h, 'notes': nrecs,
                     'pages': [], 'margin': '', 'citedBy': []})

for mk in marks:
    if mk['head']:
        mk['unit'] = first_unit.get((mk['book'], mk['chap'])) if mk['chap'] != '0' else first_unit.get((mk['book'],))
        mk['id'] = '%s~%s' % (mk['key'], mk['n'])
assert len(report['slip of the XML corrected']) == len(FIX)
ids = [s['id'] for s in sections]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dup, dup
os.makedirs(OUT, exist_ok=True)
json.dump({'sections': sections, 'titles': titles, 'rows': []}, open(os.path.join(OUT, 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump([{k: m[k] for k in ('id', 'unit', 'head', 'key', 'n')} for m in marks], open(os.path.join(OUT, 'marks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rep = {k: v for k, v in report.items()}
for k in ('Moran additions cut from notes', 'Moran notes dropped'): rep[k] = len(report[k])
json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LN = sorted(len(re.sub(r'<[^>]+>', '', x['html'])) for x in sections)
print(len(sections), 'units', dict(collections.Counter(x['book'] for x in sections)), 'notes', sum(len(x['notes']) for x in sections),
      'variant marks', len(marks))
print('length min/median/max', LN[0], LN[len(LN) // 2], LN[-1])
for k, v in rep.items():
    print(' ', k, len(v) if isinstance(v, (list, dict)) else v, (v[:12] if isinstance(v, list) else ''))
