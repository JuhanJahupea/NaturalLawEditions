# km_edition.py <data.json>: write editions/kames-essays-1779/edition.json for Kames's Essays on the Principles of Morality and
# Natural Religion (Edinburgh 1779, the third edition): the fixed fields below, the divisions and the go-to patterns. An existing file
# keeps its version, date, layers and reuse block. data.json comes from tools/transcription/km_data.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
D = json.load(open(sys.argv[1])); T = D['titles']
ED = 'kames-essays-1779'
PREFIX = 'Kames, Essays on the Principles of Morality and Natural Religion (3rd ed., Edinburgh 1779), ed. Moran (Liberty Fund 2005)'
E = {'id': ED, 'author': 'Henry Home, Lord Kames',
     'title': 'Essays on the Principles of Morality and Natural Religion. Corrected and improved, in a third edition. Several Essays added concerning the Proof of a Deity',
     'short': 'Essays on Morality and Natural Religion · 1779',
     'imprint': 'Edinburgh: John Bell; London: John Murray, 1779',
     'date': '1779', 'lang': 'en',
     'witness': {'copy': 'No scan of 1779 was found (archive.org, OLL). The earlier editions: Edinburgh 1751 in the keyed text of '
                         'ECCO-TCP (K059833.000) and its ECCO film on archive.org '
                         '(bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1751); London 1758, ECCO film '
                         '(bim_eighteenth-century_essays-on-the-principles_kames-henry-home-lord_1758).',
                 'contents': 'The title page; the preface to the former editions and the preface to the present edition (1779); the '
                             'contents; Part I, Essays I–IV and the Appendix in defence of the third essay; Part II, Essays I–VIII.',
                 'note': "The text is Mary Catherine Moran's (Liberty Fund, 2005): the third edition of 1779, Kames's last revision. "
                         "Her appendix of significant variant readings of 1751 and 1758 is the variants layer. 90 slips of her XML are "
                         "corrected (provenance/PLAN.md). Left out: Moran's introduction, note on the text, notes, bracketed additions, "
                         "bibliography and index. The XML has no 1779 page numbers, so the edition has no page breaks."},
     'transcription': "Moran's text in the Online Library of Liberty XML (title 1352). Small capitals as capitals. Checked word by word "
                      "against 1751 (ECCO-TCP) and the OCR of the 1758 film (tools/transcription/km_qc.py); read for slips of the XML "
                      "by two readers (tools/transcription/SLIPS_PROMPT_KM.md)."}
VIEW = {'brand': 'Kames, Essays on the Principles of Morality and Natural Religion · 1779', 'start': 'I1.1',
        'searchPlaceholder': 'Search, or go to I.2.3.4, I.3.12, II.8.1.2, pref 1',
        'unitsWord': 'paragraphs', 'chapterWord': 'chap.', 'unnumberedLabel': 'no number in the print',
        'unnumberedTitle': 'A unit is a paragraph of the print (a short one joined to the next). The number counts the units of the essay or chapter.',
        'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': '',
        'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>', 'volumes': {}}
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX']
p = os.path.join(ROOT, 'editions', ED, 'edition.json')
old = json.load(open(p)) if os.path.exists(p) else {}
div = [{'key': 'Tit', 'label': 'Title page', 'chapterTitle': 'Title page', 'unitLabel': 'Title page', 'unitMark': '', 'cite': '{prefix}, title page.'},
       {'key': 'PrefA', 'label': 'Preface to the former editions', 'chapterTitle': 'Preface to the former editions', 'unitLabel': 'Pref. A ¶ {n}',
        'unitMark': '¶', 'cite': '{prefix}, preface to the former editions, ¶ {n}.', 'railUnits': True},
       {'key': 'PrefB', 'label': 'Preface to the present edition', 'chapterTitle': 'Preface to the present edition', 'unitLabel': 'Pref. B ¶ {n}',
        'unitMark': '¶', 'cite': '{prefix}, preface to the present edition, ¶ {n}.', 'railUnits': True},
       {'key': 'Cn', 'label': 'Contents', 'chapterTitle': 'Contents', 'unitLabel': 'Contents', 'unitMark': '', 'cite': '{prefix}, contents.'}]
for part, essays in (('I', range(1, 5)), ('II', range(1, 9))):
    for e in essays:
        k = '%s%d' % (part, e); pe = 'part %s, essay %s' % (part, ROMAN[e])
        d = {'key': k, 'label': 'Part %s, Essay %s' % (part, ROMAN[e])}
        if k in ('I2', 'II2', 'II8'):
            w = {'I2': 'chap.', 'II2': 'sect.', 'II8': 'sect.'}[k]
            d.update({'chapters': True, 'chapterNumbers': False, 'chapterWord': w, 'introWord': '', 'unitMark': '¶',
                      'unitLabel': '%s.%d.{chap} ¶ {n}' % (part, e), 'introLabel': '%s.%d.0 ¶ {n}' % (part, e),
                      'cite': '{prefix}, %s, %s {chap}, ¶ {n}.' % (pe, w), 'citeIntro': '{prefix}, %s, introduction, ¶ {n}.' % pe})
            if k == 'II8': d['cite'] = '{prefix}, %s, part {chap}, ¶ {n}.' % pe
        else:
            d.update({'chapterTitle': T[k].split('. ', 1)[1], 'unitLabel': '%s.%d ¶ {n}' % (part, e), 'unitMark': '¶',
                      'cite': '{prefix}, %s, ¶ {n}.' % pe, 'railUnits': True})
        div.append(d)
        if k == 'I4':
            div.append({'key': 'IA', 'label': 'Part I, Appendix', 'chapterTitle': T['IA'].split('. ', 1)[1], 'unitLabel': 'I.App. ¶ {n}',
                        'unitMark': '¶', 'cite': '{prefix}, part I, appendix, ¶ {n}.', 'railUnits': True})
P = {'I': '(?:p(?:art)?\\.?\\s*)?(?:1|I)[\\s.,]+(?:e(?:ssay)?\\.?\\s*)?', 'II': '(?:p(?:art)?\\.?\\s*)?(?:2|II)[\\s.,]+(?:e(?:ssay)?\\.?\\s*)?'}
goto = []
for part, e in (('I', 2), ('II', 2), ('II', 8)):
    goto += [{'re': '^%s%d[\\s.,]+(?:(?:c(?:hap)?|s(?:ect)?)\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$' % (P[part], e), 'id': '%s%d.{1}.{2}' % (part, e)},
             {'re': '^%s%d[\\s.,]+(?:(?:c(?:hap)?|s(?:ect)?)\\.?\\s*)?(\\d+)$' % (P[part], e), 'id': '%s%d.{1}.1' % (part, e)}]
goto += [{'re': '^%s([1-4])[\\s.,¶]+(\\d+)$' % P['I'], 'id': 'I{1}.{2}'}, {'re': '^%s([1-8])[\\s.,¶]+(\\d+)$' % P['II'], 'id': 'II{1}.{2}'},
         {'re': '^%s(?:app(?:endix)?)\\.?[\\s.,¶]*(\\d+)$' % P['I'].replace('(?:e(?:ssay)?\\.?\\s*)?', ''), 'id': 'IA.{1}'},
         {'re': '^app(?:endix)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'IA.{1}'},
         {'re': '^pref(?:ace)?\\.?\\s*a?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'PrefA.{1}'}, {'re': '^pref(?:ace)?\\.?\\s*b\\s*(?:¶\\s*)?(\\d+)$', 'id': 'PrefB.{1}'},
         {'re': '^tit(?:le)?$', 'id': 'Tit'}, {'re': '^cont(?:ents)?$', 'id': 'Cn'}]
VIEW['goto'] = goto
out = {'format': 'nle-edition/1', 'id': ED, 'version': old.get('version', '1.0'), 'changed': old.get('changed', '2026-12-22')}
out.update({k: E[k] for k in ('author', 'title', 'short', 'imprint', 'date', 'lang', 'witness', 'transcription')})
out.update({'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])})
if 'reuse' in old: out['reuse'] = old['reuse']
out['viewer'] = VIEW
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
print(p, len(div), 'divisions', len(goto), 'go-to patterns')
