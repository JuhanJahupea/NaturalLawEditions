# tel_edition.py [edition ...]: write editions/<id>/edition.json for the editions made from Education for Life (Turnbull, ed. Stewart
# and Wood, Liberty Fund 2014): the fixed fields below, the divisions and the go-to patterns. An existing file keeps its version, date,
# layers and reuse block. The data come from tools/transcription/tel_data.py (work/turnbull_life/<key>/data.json). Default: all eight.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tel_common import EDS, ROOT, LF, SHORTKEY, ia_link, data_path

COR, RS, MIR, CHR, IMP, TD, JUS, PAI = list(EDS)
VERSIONS = {MIR: ('1.1', '2026-12-30')}   # the version steps (CHANGELOG.md of each edition): 1.1 of the Miracles adds the changes layer
TR = ("Stewart and Wood's text in the Online Library of Liberty XML (title 2830, Turnbull_1640.xml), with the original page breaks they "
      "mark. Small capitals as capitals. A word divided at a page break is joined, and the break follows it. ")
LEFT = ("Left out: the editors' introduction, notes and additions in square brackets to Turnbull's notes, and the other pieces of the "
        "volume (editions/turnbull-correspondence-1718/provenance/PLAN.md).")
QC = "Checked word by word against the OCR of the scan (tools/transcription/tel_qc.py); slips of the XML corrected (tel_data.py, FIX)."
INFO = {
    COR: {'witness': {'copy': 'No scan: the letters are in the British Library (Add. MS 4465, 6190, 4319), Edinburgh University Library '
                              '(La. II. 91) and the National Library of Ireland (microfilm n. 4082). The source of each letter is in its title.',
                      'contents': 'Twenty letters of Turnbull, 1718–1741: to John Toland (1), Viscount Molesworth (2–4), Charles Mackie (5–13), '
                                  'Alexander Gordon (14) and Thomas Birch (15–20), with Andrew Millar\'s postscript to letter 15 (Education '
                                  'for Life, pp. 3–41).',
                      'note': "The text is Stewart and Wood's transcription (Liberty Fund, 2014), its first printing. They keep Turnbull's "
                              "spelling and punctuation, expand contractions, print superscripts on the line, and put their supplements of "
                              "letters, words and punctuation in angle brackets; these are kept as printed. The address, the place and "
                              "date (the date in the editors' standard form) and the salutation stand as the editors print them at the head "
                              "of each letter. " + LEFT + " The editors' conjectures in square brackets (an addressee, a place) are left out "
                              "of the text and kept in the letter's title."},
          'transcription': "Stewart and Wood's text in the Online Library of Liberty XML (title 2830, Turnbull_1640.xml). No scan to check "
                           "it against; read for slips (tools/transcription/SLIPS_PROMPT_TEL.md)."},
    RS: {'witness': {'copy': 'No scan: Aberdeen University Library, MS 3107/6/14. The first leaf (pp. 1–2) is lost.',
                     'contents': '"The Religion of the State" (pp. 3–17 of the manuscript) and the Postscript (pp. 17–19). The title is the '
                                 'editors\'.',
                     'note': "The text is Stewart and Wood's transcription (Liberty Fund, 2014), its first printing, with the manuscript's "
                             "pagination they mark. Their supplements in angle brackets are kept as printed. " + LEFT},
         'transcription': "Stewart and Wood's text in the Online Library of Liberty XML (title 2830, Turnbull_1640.xml), with the "
                          "manuscript's page breaks they mark. No scan to check it against; read for slips "
                          "(tools/transcription/SLIPS_PROMPT_TEL.md)."},
    MIR: {'witness': {'copy': 'Eighteenth Century Collections Online film, archive.org bim_eighteenth-century_a-philosophical-enquiry-_turnbull-george_1739 '
                              '(page links). Checked against the films of the second edition (1732, _1732), whose text of pp. 1–86 the third '
                              'repeats, and of the first (1731, _1731).',
                      'contents': 'The title, the advertisement, the preface, the advertisement to this edition (pp. ii–iv), the Enquiry: '
                                  'introduction and sections I–IV, part II (sections I–X), part III (sections I–IX), the eight queries '
                                  '(pp. 1–89), the appendix (pp. 89–98).',
                      'note': "The text is Stewart and Wood's (Liberty Fund, 2014): London 1739, the spelling kept, misprints corrected "
                              "silently. The 1739 print heads p. 11 \"PART II.\" and p. 39 \"PART II.\" again; some section numbers are out "
                              "of sequence. The parts and sections are numbered as Liberty Fund numbers them. " + LEFT},
          'transcription': TR + QC},
    CHR: {'witness': {'copy': 'Eighteenth Century Collections Online film, archive.org bim_eighteenth-century_christianity-neither-fal_turnbull-george_1732 '
                              '(page links). No second copy was found.',
                      'contents': 'The title, the preface (pp. v–viii), the essay (pp. 1–56).',
                      'note': "The text is Stewart and Wood's (Liberty Fund, 2014): London 1732, the only edition. " + LEFT},
          'transcription': TR + QC + " The OCR of this film is poor (two words in three matched)."},
    IMP: {'witness': {'copy': 'Eighteenth Century Collections Online film, archive.org bim_eighteenth-century_an-impartial-enquiry-int_turnbull-george_1740 '
                              '(page links). No second copy was found.',
                      'contents': 'The title and the letter (pp. 1–64), signed Philalethes.',
                      'note': "The text is Stewart and Wood's (Liberty Fund, 2014): London 1740. " + LEFT},
          'transcription': TR + QC},
    TD: {'witness': {'copy': 'Eighteenth Century Collections Online film, archive.org bim_eighteenth-century_three-dissertations-one_turnbull-george_1740 '
                             '(page links). Checked against the University of Michigan copy (threedissertati00turngoog).',
                     'contents': 'Turnbull\'s parts of the book: the title, the dedication to Richard Mead (pp. iii–xi), the preface to the '
                                 'reader (pp. xiii–xxiii). The three French dissertations he translated, the reflections of Shaftesbury and '
                                 'the plates are not in Liberty Fund\'s volume.',
                     'note': "The text is Stewart and Wood's (Liberty Fund, 2014): London 1740, the only edition. " + LEFT},
         'transcription': TR + QC},
    JUS: {'witness': {'copy': 'Eighteenth Century Collections Online film, archive.org bim_eighteenth-century_the-history-of-the-world_justinus-marcus-junianu_1746 '
                              '(page links). Checked against the film of the first edition (London: T. Harris, 1742, '
                              'bim_eighteenth-century_justins-history-of-the-_justinus-marcus-junianu_1742), whose discourse is the same '
                              'setting: each page begins and ends with the same words.',
                      'contents': 'Turnbull\'s part of the book: the title and the Prefatory Discourse (pp. iii–xxiv). The translation of '
                                  'Justin, its notes and the chronological table are not in Liberty Fund\'s volume.',
                      'note': "The text is Stewart and Wood's (Liberty Fund, 2014): London 1746, the second edition. " + LEFT},
          'transcription': TR + QC},
    PAI: {'witness': {'copy': 'Getty Research Institute copy, archive.org gri_33125008696383 (page links). No second copy was used.',
                      'contents': 'Turnbull\'s introductory pieces and the last chapter: the title, the dedication to Lord Lonsdale, the epistle '
                                  'to him (pp. v–xv), the preface (pp. xv–xxvi) and chapter VII (pp. 129–152), with Turnbull\'s notes and his '
                                  'marginal summaries. Chapters I–VI, the plates and their descriptions are not in Liberty Fund\'s volume.',
                      'note': "The text is Stewart and Wood's (Liberty Fund, 2014): London 1740, the only edition. The marginal summaries "
                              "of chapter VII stand in the margin of their paragraph. " + LEFT},
          'transcription': TR + QC},
}


def build(ed):
    info = EDS[ed]; key = SHORTKEY[ed]
    D = json.load(open(data_path(ed), encoding='utf-8')); T = D['titles']
    PREFIX = info['cite']
    div = []

    def one(k, label, cite):
        div.append({'key': k, 'label': label, 'chapterTitle': T.get(k, label), 'unitLabel': label, 'unitMark': '', 'cite': cite})

    def paras(k, label, ulabel, cite):
        div.append({'key': k, 'label': label, 'chapterTitle': T.get(k, label), 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶', 'cite': cite,
                    'railUnits': True})

    def chaptered(k, label, ulabel, cite, cite0=None):
        d = {'key': k, 'label': label, 'chapters': True, 'chapterNumbers': False, 'unitLabel': ulabel + ' ¶ {n}', 'unitMark': '¶',
             'cite': cite, 'introWord': '', 'introLabel': '%s.0 ¶ {n}' % k, 'citeIntro': cite0 or cite}
        div.append(d)

    goto = []
    if ed == COR:
        chaptered('L', 'Letters', 'L.{chap}', '{prefix}, letter {chap}, ¶ {n}.')
        goto = [{'re': '^(?:l(?:etter)?\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$', 'id': 'L.{1}.{2}'},
                {'re': '^(?:l(?:etter)?\\.?\\s*)?(\\d+)$', 'id': 'L.{1}.1'}]
        start = 'L.1.1'; ph = 'Search, or go to letter 5, 15.2'
    elif ed == RS:
        paras('RS', 'The Religion of the State', 'RS', '{prefix}, ¶ {n}{page}.')
        paras('PS', 'Postscript', 'PS', '{prefix}, postscript, ¶ {n}{page}.')
        goto = [{'re': '^(?:rs\\.?\\s*)?(?:¶\\s*)?(\\d+)$', 'id': 'RS.{1}'}, {'re': '^p(?:ost)?s(?:cript)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'PS.{1}'}]
        start = 'RS.1'; ph = 'Search, or go to 5, ps 2'
    elif ed == MIR:
        one('Tit', 'Title page', '{prefix}, title page{page}.')
        paras('Adv', 'Advertisement', 'Adv.', '{prefix}, advertisement{page}.')
        paras('Pref', 'The Preface', 'Pref.', '{prefix}, preface{page}.')
        paras('Adv3', 'Advertisement to this Edition', 'Adv. 3', '{prefix}, advertisement to this edition, ¶ {n}{page}.')
        chaptered('P1', 'An Enquiry, &c.', 'I.{chap}', '{prefix}, section {chap}, ¶ {n}{page}.', '{prefix}, introduction, ¶ {n}{page}.')
        chaptered('P2', 'Part II', 'II.{chap}', '{prefix}, part II, section {chap}, ¶ {n}{page}.')
        chaptered('P3', 'Part III', 'III.{chap}', '{prefix}, part III, section {chap}, ¶ {n}{page}.')
        chaptered('Q', 'Queries', 'Q.{chap}', '{prefix}, query {chap}, ¶ {n}{page}.')
        paras('App', 'Appendix', 'App.', '{prefix}, appendix, ¶ {n}{page}.')
        for k, a in (('P1', '(?:1|i)'), ('P2', '(?:2|ii)'), ('P3', '(?:3|iii)')):
            goto += [{'re': '^(?:p(?:art)?\\.?\\s*)?%s[\\s.,]+(?:s(?:ect)?\\.?\\s*)?(\\d+)[\\s.,¶]+(\\d+)$' % a, 'id': '%s.{1}.{2}' % k},
                     {'re': '^(?:p(?:art)?\\.?\\s*)?%s[\\s.,]+(?:s(?:ect)?\\.?\\s*)?(\\d+)$' % a, 'id': '%s.{1}.1' % k}]
        goto += [{'re': '^intr(?:o(?:duction)?)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'P1.0.{1}'},
                 {'re': '^q(?:uery)?\\.?\\s*(\\d+)[\\s.,¶]+(\\d+)$', 'id': 'Q.{1}.{2}'}, {'re': '^q(?:uery)?\\.?\\s*(\\d+)$', 'id': 'Q.{1}.1'},
                 {'re': '^app(?:endix)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'App.{1}'}, {'re': '^pref(?:ace)?\\.?$', 'id': 'Pref.1'},
                 {'re': '^tit(?:le)?$', 'id': 'Tit'}]
        start = 'P1.0.1'; ph = 'Search, or go to II.3, III.4.2, q 5, app 3, intr 2'
    elif ed in (CHR, IMP):
        one('Tit', 'Title page', '{prefix}, title page{page}.')
        if ed == CHR: paras('Pref', 'The Preface', 'Pref.', '{prefix}, preface, ¶ {n}{page}.')
        paras('E', 'The Essay' if ed == CHR else 'The Letter', 'E', '{prefix}, ¶ {n}{page}.')
        goto = [{'re': '^(?:¶\\s*)?(\\d+)$', 'id': 'E.{1}'}, {'re': '^pref(?:ace)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Pref.{1}'},
                {'re': '^tit(?:le)?$', 'id': 'Tit'}]
        start = 'E.1'; ph = 'Search, or go to 12' + (', pref 3' if ed == CHR else '')
    elif ed == TD:
        one('Tit', 'Title page', '{prefix}, title page{page}.')
        paras('Ded', 'Dedication to Richard Mead', 'Ded.', '{prefix}, dedication, ¶ {n}{page}.')
        paras('Pref', 'Preface to the Reader', 'Pref.', '{prefix}, preface to the reader, ¶ {n}{page}.')
        goto = [{'re': '^ded(?:ication)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Ded.{1}'}, {'re': '^(?:pref(?:ace)?\\.?\\s*)?(?:¶\\s*)?(\\d+)$', 'id': 'Pref.{1}'},
                {'re': '^tit(?:le)?$', 'id': 'Tit'}]
        start = 'Ded.1'; ph = 'Search, or go to ded 3, pref 5'
    elif ed == JUS:
        one('Tit', 'Title page', '{prefix}, title page{page}.')
        paras('Disc', 'A Prefatory Discourse', 'Disc.', '{prefix}, prefatory discourse, ¶ {n}{page}.')
        goto = [{'re': '^(?:disc(?:ourse)?\\.?\\s*)?(?:¶\\s*)?(\\d+)$', 'id': 'Disc.{1}'}, {'re': '^tit(?:le)?$', 'id': 'Tit'}]
        start = 'Disc.1'; ph = 'Search, or go to 11'
    elif ed == PAI:
        one('Tit', 'Title page', '{prefix}, title page{page}.')
        one('Ded', 'Dedication', '{prefix}, dedication{page}.')
        paras('Ep', 'An Epistle to Lord Lonsdale', 'Ep.', '{prefix}, epistle, ¶ {n}{page}.')
        paras('Pref', 'A Preface', 'Pref.', '{prefix}, preface, ¶ {n}{page}.')
        paras('C7', 'Chapter VII', 'VII', '{prefix}, chap. VII, ¶ {n}{page}.')
        goto = [{'re': '^ep(?:istle)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Ep.{1}'}, {'re': '^pref(?:ace)?\\.?\\s*(?:¶\\s*)?(\\d+)$', 'id': 'Pref.{1}'},
                {'re': '^(?:c(?:hap)?\\.?\\s*(?:7|vii)[\\s.,¶]+)?(\\d+)$', 'id': 'C7.{1}'}, {'re': '^ded(?:ication)?$', 'id': 'Ded'},
                {'re': '^tit(?:le)?$', 'id': 'Tit'}]
        start = 'Ep.1'; ph = 'Search, or go to ep 4, pref 10, VII 25'
    VIEW = {'brand': 'Turnbull, %s' % info['short'], 'start': start, 'searchPlaceholder': ph,
            'unitsWord': 'paragraphs', 'chapterWord': 'letter' if ed == COR else 'sect.', 'unnumberedLabel': 'no number in the print',
            'unnumberedTitle': 'A unit is a paragraph of the text (a short one joined to the next). The number counts the units of the division'
                               + (' or letter.' if ed == COR else ' or section.' if ed == MIR else '.'),
            'citeUnnumbered': '', 'citePrefix': PREFIX, 'citePage': '' if ed == COR else ', MS p. {printed}' if ed == RS else ', p. {printed}',
            'pageBreak': '<span class="pb" data-pg="{vol}:{scan}"> p. {printed} </span>', 'goto': goto}
    if info['ia']:
        VIEW['pageLink'] = {'url': ia_link(info['ia']), 'title': 'Open the scan of the same page (p. {printed})'}
        VIEW['volumes'] = {info['vol']: {'label': '', 'pageMark': '', 'pageLink': ia_link(info['ia'])}}
    elif ed == RS:
        VIEW['volumes'] = {'MS': {'label': 'manuscript', 'pageMark': 'MS', 'pageLink': ''}}
    else:
        VIEW['volumes'] = {}
    p = os.path.join(ROOT, 'editions', ed, 'edition.json')
    old = json.load(open(p)) if os.path.exists(p) else {}
    ver, day = VERSIONS.get(ed, (old.get('version', '1.0'), old.get('changed', '2026-12-22')))
    out = {'format': 'nle-edition/1', 'id': ed, 'version': ver, 'changed': day,
           'author': 'George Turnbull', 'title': info['title'], 'short': info['short'], 'imprint': info['imprint'], 'date': info['date'],
           'lang': 'en', 'witness': INFO[ed]['witness'], 'transcription': INFO[ed]['transcription'],
           'text': 'text.json', 'aliases': {}, 'divisions': div, 'layers': old.get('layers', [])}
    if 'reuse' in old: out['reuse'] = old['reuse']
    out['viewer'] = VIEW
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1); f.write('\n')
    print(p, len(div), 'divisions', len(goto), 'go-to patterns')


for ed in (sys.argv[1:] or list(EDS)): build(ed)
