# pas_gloss.py batches <dir>: the Latin and Greek passages of Hutcheson's Essay on the Passions (1728), listed by hand (the runs of
# tools/transcription/sys_gloss.py --ed hutcheson-passions-1728, joined where they cut a quotation: the verse of Horace, Virgil,
# Lucretius, Juvenal, Persius and Homer), in the batch format of sys_gloss.py. Prompt: GLOSS_PROMPT_PAS.md. Merge with
# sys_gloss.py merge <dir> <date> --ed hutcheson-passions-1728, then pas_gloss.py fix <dir>: the sources, checked by hand
# (SOURCE below), replace the reader's; where Hutcheson does not name the source, the note says so.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = 'hutcheson-passions-1728'
U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ED, 'text.json')))['units']}
P = [  # unit, language, first words, last words
    ('Pref.12', 'la', 'Vita secundum', 'secundum naturam'), ('Pref.13', 'la', 'Quid sumus', 'victuri gignimur'),
    ('Pref.15', 'la', 'Sensus Decori', '& Honesti'), ('Pref.15', 'grc', 'Δύναμις', 'αγαθοειδὴς'),
    ('III.1.1', 'grc', 'Κοινονοημοσύνη', 'Κοινονοημοσύνη'), ('III.1.1', 'la', 'Sensus Communis', 'Sensus Communis'),
    ('III.1.2', 'la', 'Hic onus horret', 'experiens Vir'), ('III.1.2', 'la', 'Sic leve', 'aut reficit'),
    ('III.2.2', 'la', 'Appetitus rationalis', 'Appetitus Sensitivus'), ('III.2.3', 'la', 'Bonum simpliciter', 'secundum quid'),
    ('III.2.6', 'grc', 'τα μέσα', 'τα μέσα'), ('III.2.6', 'grc', 'τα πρῶτα', 'τα ἔσχατα'), ('III.2.6', 'grc', 'Στοργὴ', 'Στοργὴ'),
    ('III.2.6', 'la', 'Insani Leonis', 'apposuisse nostro'),
    ('III.3.1', 'la', 'Libido & Latitia', 'Libido & Latitia'), ('III.3.1', 'la', 'Metus & Ægritudo', 'Metus & Ægritudo'),
    ('III.3.5', 'grc', 'Αλλ', 'ὄλεθρον'), ('III.3.5', 'la', 'Sed non Augurio', 'ictum Invaluit'), ('III.3.7', 'la', 'Aestuat ingens', 'conscia Virtus'),
    ('III.4.3', 'la', 'Ut locuples', 'vivere fato'), ('III.4.3', 'la', 'Nil actum reputat', 'superesset agendum'),
    ('III.4.3', 'la', 'Ac veluti pueri', 'metuenda magis'), ('III.4.3', 'la', 'Leporem sectatus', 'bene leniet'),
    ('III.4.4', 'la', 'Cui si vitiosa', 'horam durare probantes'), ('III.4.5', 'grc', 'ἐκ τῶν', 'ὴμιν'),
    ('III.4.5', 'la', 'Est quoddam prodire', 'datur ultra'), ('III.5.7', 'la', 'Fiat Justitia', 'ruat Caelum'),
    ('III.5.11', 'la', 'Gemmas, Marmor', 'curat habere'), ('III.6.0', 'la', 'Non est melius', 'inimicis Risus'),
    ('III.6.2', 'la', 'Deterius Lybicis', 'usque recurret'), ('III.6.2', 'la', 'Re veraque Metus', 'rationis egestas'),
    ('III.6.6', 'la', 'Quid asper', 'elargiri decet'), ('III.6.6', 'la', 'Qui nulla exempla', 'cuncta videbis'),
    ('III.6.6', 'la', 'Ut assidens', 'plus praesentibus'), ('IV.1.7', 'la', 'Justificae', 'Suasoriae'),
    ('IV.3.3', 'la', 'Thema Complexum', 'Thema Complexum'), ('IV.6.5', 'la', 'Compos Mentis', 'Compos Mentis'),
    ('IV.6.5', 'la', 'Ex Aristotele', 'Ex Aristotele'), ('IV.6.9', 'grc', 'τὸ πᾶν', 'τὸ πᾶν')]
SOURCE = {  # first words: source, named by Hutcheson, translation (None: keep the reader's), note (None: keep the reader's)
    'Quid sumus': ('Persius, Satires III.67', True, None, ''),
    'Hic onus': ('Horace, Epistles I.17.39-42', True, None, ''), 'Sic leve': ('Horace, Epistles II.1.179-180', True, None, ''),
    'τα μέσα': ('Simplicius, Commentary on the Enchiridion of Epictetus, ch. 34', True, None, ''),
    'τα πρῶτα': ('Simplicius, Commentary on the Enchiridion of Epictetus, ch. 34', True, None, ''),
    'Insani Leonis': ('Horace, Odes I.16.15-16', False, None, ''),
    'Libido &': ('Cicero, Tusculan Disputations IV.11', True, None, 'The print has Latitia for Laetitia.'),
    'Metus &': ('Cicero, Tusculan Disputations IV.11', True, None, ''),
    'Αλλ': ('Homer, Iliad II.859 and II.873', True, None, 'Homer has ἐρύσατο for ἐρύσσατα and τί οἱ for τί ἱ.'),
    'Sed non Augurio': ('Virgil, Aeneid IX.328 and VII.756-757', True, 'But he could not ward off destruction by augury; nor could he heal the wound of the Dardanian spear.', 'Virgil has Dardaniae and evaluit.'),
    'Aestuat': ('Virgil, Aeneid XII.666-668', True, None, ''),
    'Ut locuples': ('Juvenal, Satires XIV.137', True, None, 'Juvenal has moriaris.'),
    'Nil actum': ('Lucan, Pharsalia II.657', True, None, "Lucan: 'nil actum credens, cum quid superesset agendum'."),
    'Ac veluti': ('Lucretius, De rerum natura II.55-58', True, None, 'The same lines stand at III.87-90 and VI.35-38.'),
    'Leporem': ('Horace, Satires II.2.9-18', True, None, ''),
    'Cui si vitiosa': ('Horace, Epistles I.1', True, 'If a perverse whim has given the sign ... Can the same men go on approving the same things for an hour?', ''),
    'ἐκ τῶν': ('Epictetus, Enchiridion 1', False, None, "The Stoic 'things in our power'."),
    'Est quoddam': ('Horace, Epistles I.1.32', True, 'It is something to go so far, if one may not go further.', "Hutcheson cites 'Ep. 13'. Horace has quadam."),
    'Gemmas': ('Horace, Epistles II.2.180-182', True, None, ''), 'Non est melius': ('Horace, Satires II.2.101-107', True, None, ''),
    'Deterius': ('Horace, Epistles I.10.19-24', True, None, 'Horace has Libycis.'),
    'Re veraque': ('Lucretius, De rerum natura II.48-53', True, None, ''),
    'Quid asper': ('Persius, Satires III.69-71', True, None, ''), 'Qui nulla': ('Juvenal, Satires XIV', True, None, ''),
    'Ut assidens': ('Horace, Epodes 1.19-22', True, None, ''),
    'Justificae': ('Grotius, De jure belli ac pacis II.22.1', True, None, ''),
    'Ex Aristotele': ('Cicero, De natura deorum II.95', True, None, ''),
    'Κοινονοημοσύνη': (None, True, None, ''), 'Thema Complexum': (None, True, None, 'A term of the scholastic logic.')}
if sys.argv[1] == 'fix':
    f = os.path.join(ROOT, 'editions', ED, 'layers', 'glosses.json'); L = json.load(open(f, encoding='utf-8')); n = 0
    for g in L['items']:
        g.pop('source', None)
        for k, (src, named, tr, note) in SOURCE.items():
            if g['text'].startswith(k):
                if src: g['source'] = src; n += 1
                if tr: g['translation'] = tr
                if note is not None:
                    note = ' '.join(x for x in (note, '' if named else 'Hutcheson does not name the source.') if x)
                    if note: g['note'] = note
                    else: g.pop('note', None)
    L['description'] = L['description'].replace('source: the author and work, where Hutcheson names them', 'source: the author and work, named by Hutcheson or found by the editors (the note says which)')
    L['description'] = L['description'].replace('Found by script (tools/transcription/sys_gloss.py); translated by Claude Sonnet; not checked by hand.',
        'Listed by hand from the runs of tools/transcription/sys_gloss.py (tools/transcription/pas_gloss.py); translated by Claude Sonnet; sources and three translations set by hand; the rest not checked by hand.')
    json.dump(L, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(n, 'sources of', len(L['items'])); sys.exit()
D = sys.argv[2]; os.makedirs(D + '/in', exist_ok=True); os.makedirs(D + '/out', exist_ok=True); R = []
for uid, lang, a, b in P:
    u = U[uid]; parts = [('t', u['text'])] + [('n%d' % k, n['text']) for k, n in enumerate(u.get('notes', []))]
    hits = [(p, t, t.find(a)) for p, t in parts if a in t]
    assert len(hits) >= 1, (uid, a)
    p, t, i = hits[0]; j = t.find(b, i); assert j >= 0, (uid, b); j += len(b)
    R.append({'id': 'r%d' % len(R), 'unit': uid, 'part': p, 'at': [i, j], 'lang': lang, 'text': t[i:j], 'before': t[max(0, i - 150):i], 'after': t[j:j + 300]})
txt = ['RUN %s | %s %s | %s\nBEFORE: ...%s\n%s: %s\nAFTER: %s...\n' % (r['id'], r['unit'], 'text' if r['part'] == 't' else 'note', 'Latin' if r['lang'] == 'la' else 'Greek',
       r['before'], 'LATIN' if r['lang'] == 'la' else 'GREEK', r['text'], r['after']) for r in R]
open(D + '/in/g000.txt', 'w').write('\n'.join(txt)); json.dump(R, open(D + '/in/g000.json', 'w'), ensure_ascii=False)
for r in R: print(r['id'], r['unit'], r['part'], r['lang'], r['text'][:70])
