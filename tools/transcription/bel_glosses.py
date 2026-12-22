# bel_glosses.py <date>: the glosses layer of the two Bellarmine editions. The Greek and Hebrew words of the Latin, the first
# time each stands in a unit, translated by Claude Opus. The Hebrew of De laicis, coll. 507-508, is set left to right in the
# print of 1620; the transcription gives it in Hebrew order.
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
DATE = sys.argv[1]
LTR = 'The print sets the Hebrew letters left to right.'
G = {'bellarmine-de-laicis-1620': [
        ('III.3', 'נשקו בר', 'he', 'kiss the son', 'Psalm 2:12, the Hebrew of the Vulgate\'s "apprehendite disciplinam". ' + LTR),
        ('III.11', 'אדוני', 'he', 'my Lord (adoni)', 'Psalm 16:2 (Vulgate 15:2), "Dominus meus es tu". ' + LTR),
        ('III.11', 'יהוה', 'he', 'the proper name of God (the Tetragrammaton, YHWH)', 'The Septuagint renders it kyrios (Lord), Jerome Dominus.'),
        ('III.11', 'κύριος', 'grc', 'lord (kyrios)', 'The Septuagint\'s word for the name of God.'),
        ('XII.4', 'ἥττημα', 'grc', 'a defeat, a loss; a falling short', '1 Corinthians 6:7, the Greek of the Vulgate\'s "delictum". After Theodoret, Bellarmine reads it as an imperfection, not a sin.'),
        ('XIII.6', 'ἐκδικοῦντες', 'grc', 'avenging (yourselves)', 'Romans 12:19, the Greek of the Vulgate\'s "Non vos defendentes".'),
        ('XIX.6', 'ὁμοούσιον', 'grc', 'of the same substance (homoousion)', 'The word of the Council of Nicaea (325) for the Son\'s relation to the Father.'),
        ('XIX.6', 'ὁμοιούσιον', 'grc', 'of like substance (homoiousion)', 'The word the Arians at Rimini (359) asked the Catholics to accept: one letter more.'),
        ('XIX.6', 'ἑτερούσιον', 'grc', 'of another substance (heteroousion)', ''),
        ('XIX.7', 'ὁμοούσιον', 'grc', 'of the same substance (homoousion)', 'The Nicene word.')],
     'bellarmine-de-potestate-1610': [
        ('XII.11', 'κατακυριεύουσιν', 'grc', 'they lord it over, rule by force', 'Matthew 20:25 and Mark 10:42. The word is not clear in the scan; the reading is that of the Gospel.'),
        ('XIII.14', 'οὐσία', 'grc', 'essence, being (ousia)', ''),
        ('XV.7', 'לְמַלֵּא', 'he', 'to fulfil', '1 Kings 2:27 (Vulgate 3 Kings 2:27): "to fulfil the word of the Lord", an active verb.')]}
for ed, items in G.items():
    U = {u['id']: u for u in json.load(open(os.path.join(ROOT, 'editions', ed, 'text.json')))['units']}
    out = []
    for k, (uid, w, lang, tr, note) in enumerate(items):
        i = U[uid]['text'].find(w); assert i >= 0, (ed, uid, w)
        g = {'id': 'g%d' % (k + 1), 'unit': uid, 'at': [['t', i, i + len(w)]], 'lang': lang, 'text': w, 'translation': tr}
        if note: g['note'] = note
        out.append(g)
    json.dump({'format': 'nle-layer/1', 'edition': ed, 'layer': 'glosses', 'kind': 'glosses', 'date': DATE,
               'description': 'English translations of the Greek and Hebrew in the Latin. at: the passage in the unit (part, start, end); lang: ISO 639 code; '
                              'text: the passage; translation: English; note: the source or a doubtful reading. Found by script; translated by Claude Opus.',
               'items': out}, open(os.path.join(ROOT, 'editions', ed, 'layers', 'glosses.json'), 'w'), ensure_ascii=False, indent=0)
    p = os.path.join(ROOT, 'editions', ed, 'edition.json'); E = json.load(open(p))
    E['layers'] = [l for l in E['layers'] if l['id'] != 'glosses'] + [{'id': 'glosses', 'file': 'layers/glosses.json', 'kind': 'glosses', 'label': 'Translations',
        'default': True, 'tooltip': 'English translations of the Greek and Hebrew in the Latin. Dotted underline in the text: hover to read; the list follows each section.'}]
    json.dump(E, open(p, 'w'), ensure_ascii=False, indent=1)
    print(ed, len(out))
