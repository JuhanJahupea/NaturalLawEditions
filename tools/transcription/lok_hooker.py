# lok_hooker.py: the source text hooker-laws-1888 for the reuse rows of locke-two-treatises-1764: Richard Hooker, Of the Laws of
# Ecclesiastical Polity, the First and the Third Book, as John Keble's edition prints them (The Works of Richard Hooker, 7th ed.,
# revised by R. W. Church and F. Paget, vol. 1, Oxford 1888), from the Online Library of Liberty XML (title 921,
# work/locke/hooker/Hooker_0172-01.xml). Locke quotes Book I (chapters 8, 10, 15, 16) and Book III (chapter 9) in the notes to the
# Second Treatise, citing them "Eccl. Pol. l. i. sect. 10": the "sect." of the old editions is Keble's chapter.
# Segments: one for each numbered section of a chapter (Keble's [2.], [3.] ...), id "<book>.<chapter>.<section>" (I.10.4), with
# the page of 1888 it begins on. Left out: Keble's notes, the marginal summaries and references, his additions in square brackets
# and the lists of contents.
# The source text (--text): the sections Locke quotes, as nle-sections/1 in texts/hooker-laws-1888/HOO88.json, each linked to
# the leaf of the archive.org scan of the 1888 volume where it begins (worksofthatlearn0000hook_i4b6): the leaf whose OCR holds
# most of the section's first fifteen words of four letters or more.
# Usage: python3 -I tools/transcription/lok_hooker.py [--text]  -> work/locke/hooker/segments.json [texts/hooker-laws-1888/HOO88.json]
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lok_shared as S

SRC = os.path.join(S.W, 'hooker', 'Hooker_0172-01.xml')
OUTF = os.path.join(S.W, 'hooker', 'segments.json')
BOOKS = [('I', 'lf0172-01_head_034', 'lf0172-01_head_036'), ('III', 'lf0172-01_head_038', 'lf0172-01_head_040')]
ROMAN = {r: k for k, r in enumerate(['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV',
                                     'XVI'])}


def strip_notes(x):
    """Notes (footnotes and margin notes) may hold <p>s but no other notes: cut each from <note to its </note>."""
    out = []; i = 0
    while True:
        a = x.find('<note', i)
        if a < 0: out.append(x[i:]); break
        out.append(x[i:a]); b = x.find('</note>', a); i = b + len('</note>')
    return ''.join(out)


def main():
    x = open(SRC, encoding='ascii').read()
    segs = []
    for book, h0, h1 in BOOKS:
        a = x.index('id="%s"' % h0); b = x.index('id="%s"' % h1)
        t = x[a:b]
        t = t[t.index('</list>') + 7:]                       # the contents of the book
        t = strip_notes(t)
        # a few section numbers stand as text at the head of their paragraph, without the 1888 marker
        t = re.sub(r'(<p[^>]*>\s*)&#x005B;(\d+)\.?&#x005D;', r'\1<pb ed="1888" n="\2.">x</pb>', t)
        t = re.sub(r'<ref[^>]*>.*?</ref>', '', t, flags=re.S)
        page = None; chap = 0; sect = 1; buf = []; start = None

        def flush():
            s = html.unescape(re.sub(r'<[^>]+>', ' ', ''.join(buf)))
            s = re.sub(r'\[[^\]]*\]', ' ', s)                 # Keble's additions in square brackets
            s = re.sub(r'\s+', ' ', s).strip()
            s = re.sub(r'\s+([,.;:?!)])', r'\1', s)
            if chap and s: segs.append({'id': '%s.%d.%d' % (book, chap, sect), 'book': book, 'chap': chap, 'sect': sect,
                                        'page': start, 'text': s})
        for m in re.finditer(r'<pb ed="current" n="(\d+)"/>|<pb ed="1888" n="(\d+)\.?">[^<]*</pb>|<label[^>]*>([IVX]+)\.</label>|<[^>]+>|[^<]+', t):
            g = m.group()
            if m.group(1): page = int(m.group(1)); continue
            if m.group(2):
                flush(); buf = []; sect = int(m.group(2)); start = page; continue
            if m.group(3):
                flush(); buf = []; chap = ROMAN[m.group(3)]; sect = 1; start = page; continue
            buf.append(' ' if g.startswith('<') and re.match(r'</?(p|div|head|l|lg)\b', g[1:].lstrip('/')) else ('' if g.startswith('<') else g))
        flush()
    S.dump(segs, OUTF)
    from collections import Counter
    print(len(segs), 'segments', dict(Counter(s['book'] for s in segs)), 'chapters', sorted({(s['book'], s['chap']) for s in segs})[-1])


ITEM = 'worksofthatlearn0000hook_i4b6'
# the sections Locke quotes (editions/locke-two-treatises-1764/passes/hooker-laws-1888.json): section, Locke's sections
QUOTED = {'I.6.5': 'II.61', 'I.7.4': 'II.60', 'I.8.7': 'II.5', 'I.10.1': 'II.15, II.135 note', 'I.10.4': 'II.74 note, II.91 note',
          'I.10.5': 'II.94 note, II.111 note', 'I.10.7': 'II.136 note', 'I.10.8': 'II.134 note', 'I.10.13': 'II.94 note',
          'I.16.5': 'II.90 note', 'III.9.2': 'II.136 note'}


def text():
    segs = {g['id']: g for g in json.load(open(OUTF))}
    x = open(os.path.join(S.W, 'ia', ITEM, 'djvu.xml'), encoding='utf-8').read()
    objs = [set(re.findall(r'[a-z]{4,}', ' '.join(re.findall(r'<WORD[^>]*>([^<]*)</WORD>', o)).lower())) for o in re.split(r'<OBJECT ', x)[1:]]
    out = []; prev = 0
    for sid, loc in QUOTED.items():
        g = segs[sid]; w = re.findall(r'[a-z]{4,}', g['text'].lower())[:15]
        k = max(range(prev, len(objs)), key=lambda k: (sum(x in objs[k] for x in w), -k))
        assert sum(x in objs[k] for x in w) >= 10, sid
        prev = k
        b, c, n = sid.split('.')
        out.append({'id': sid, 'part': 'Book %s' % b, 'label': 'Book %s, chap. %s, § %s (1888, p. %d)' % (b, c, n, g['page']),
                    'text': g['text'], 'page': str(g['page']), 'quotedIn': loc,
                    'scan': {'item': ITEM, 'leaf': k, 'url': 'https://archive.org/details/%s/page/n%d/mode/1up' % (ITEM, k)}})
    od = os.path.join(S.ROOT, 'texts', 'hooker-laws-1888'); os.makedirs(od, exist_ok=True)
    S.dump({'format': 'nle-sections/1', 'text': 'hooker-laws-1888',
            'source': {'text': 'Online Library of Liberty, title 921 (Hooker_0172-01.xml): The Works of that Learned and Judicious Divine, '
                               'Mr. Richard Hooker, arranged by John Keble, 7th ed., revised by R. W. Church and F. Paget, vol. 1 '
                               '(Oxford: Clarendon Press, 1888)',
                       'scans': 'The same volume: https://archive.org/details/%s' % ITEM},
            'note': 'The sections of Books I and III that Locke quotes in the Second Treatise (quotedIn: the sections of '
                    'locke-two-treatises-1764). id: book, chapter and section of Keble ("the sect." of the old editions Locke cites is '
                    "Keble's chapter). page: the page of 1888 where the section begins. Keble's notes, marginal summaries and bracketed "
                    'additions are left out.',
            'sections': out}, os.path.join(od, 'HOO88.json'))
    print(len(out), 'sections ->', os.path.join(od, 'HOO88.json'))


if __name__ == '__main__':
    main()
    if '--text' in sys.argv: text()
