# sys_sources.py: the source segments of the reuse pass of Hutcheson's System (1755) (tools/transcription/sys_shared.py, sys_merge.py);
# a row's seg indexes the list.
#  - HUT26: An Inquiry into the Original of our Ideas of Beauty and Virtue, 2nd ed. (London 1726), archive.org inquiryintoorigi1726hutc.
#  - HUT30: An Essay on the Nature and Conduct of the Passions and Affections, 2nd ed. (London 1730), archive.org
#    bim_eighteenth-century_an-essay-on-the-nature-a_hutcheson-francis_1730.
#    One segment a printed page: the archive.org hOCR text (work/sys/src/<inq|ess>.st.txt.gz), cut by its page index
#    (<inq|ess>.pi.json.gz) and numbered by its page numbers (<inq|ess>.pn.json); words broken at a line end are joined.
#  - The Latin segments of the Institutio pass (tools/transcription/hut_segments.py): Cicero, Seneca, Carmichael's own words,
#    De officio 1673, Grotius 1646, Cumberland 1672.
import os, re, json, gzip
from paths import ROOT, WORK
from hut_segments import segments as latin_segments
EN = [('HUT26', 'inq', 'inquiryintoorigi1726hutc', 'Hutcheson, Inquiry (1726)'),
      ('HUT30', 'ess', 'bim_eighteenth-century_an-essay-on-the-nature-a_hutcheson-francis_1730', 'Hutcheson, Essay on the Passions (1730)')]


def english():
    seg = []
    for src, k, item, work in EN:
        d = os.path.join(WORK, 'sys', 'src')
        st = gzip.open(os.path.join(d, k + '.st.txt.gz')).read().decode()
        pi = json.load(gzip.open(os.path.join(d, k + '.pi.json.gz')))
        num = {p['leafNum']: p['pageNumber'] for p in json.load(open(os.path.join(d, k + '.pn.json')))['pages']}
        for leaf, (a, b) in enumerate(x[:2] for x in pi):
            t = re.sub(r'(\w)[-¬]\s+(\w)', r'\1\2', st[a:b])
            t = re.sub(r'\s+', ' ', t).strip()
            if len(t) < 200: continue
            p = num.get(leaf, '')
            seg.append({'src': src, 'work': work, 'locus': ('p. %s' % p) if p else 'leaf %d' % leaf, 'page': '%s.%s' % (src, ('p' + p) if p else 'leaf%d' % leaf),
                        'leaf': leaf, 'url': 'https://archive.org/details/%s/page/n%d/mode/1up' % (item, leaf), 'text': t})
    return seg


def segments():
    """The source segments; sys_merge.py builds the same list (a row's seg indexes it)."""
    return english() + latin_segments()
