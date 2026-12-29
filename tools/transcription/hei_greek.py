# hei_greek.py [--write]: the Greek of Heineccius, Elementa iuris naturae et gentium (Halle 1738) that the glosses called corrupt,
# and the marks of doubt, as read on the page images (J16, 2026-12-29).
#  - The readings: Claude Opus on crops of the Getty and the Naples copy of each place (tools/transcription/hei_crops.py,
#    GREEK_DOUBT_PROMPT_HEI.md; work/j16/crops/out). The transcription errors are corrected in the page files
#    (tools/transcription/fix_hei38.py, FIXES); misprints of the print stay as printed.
#  - NOTES: the new note of each of the 16 glosses (editions/heineccius-elementa-1738/layers/glosses.json, built by the shared
#    tools/transcription/jbp_gloss.py from work/hei_gloss; run this after it, and after tools/transcription/hei_migrate.py).
#  - provenance/open.json: the list of marks of doubt of tools/transcription/jbp_open.py (run here), with the header of this version.
#    The Greek list: the glosses whose Greek the images leave faulty or unsettled (MISPRINT), misprints of 1738 kept as printed. The
#    other five are settled (the print sound) and leave the list. jbp_open.py alone lists the glosses whose note names a fault.
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import ROOT
ED = 'heineccius-elementa-1738'; E = os.path.join(ROOT, 'editions', ED)
IM = 'Read on the page images of the Getty and Naples copies (2026-12-29): '
NOTES = {
    'g10': IM + 'both print ἀυτεξούσιον and ἀυτοθελῶς, the breathing on α (Simplicius: αὐτεξούσιον αὐτοθελῶς). A misprint of 1738, kept as printed.',
    'g32': IM + 'the Getty copy prints "ὧν, η": the rough breathing slipped to a comma after ὧν, a misprint of that copy. The Naples copy prints "ὧν ἡ". '
                'The text follows the Getty copy.',
    'g45': IM + 'both print Ξήνοντες, a misprint for ξυνόντες (Aristophanes, Wasps 1457-61), and Μετεβάλλοντο for μετεβάλοντο. Kept as printed.',
    'g70': IM + 'the print has περίστασιν. The transcription had the symbol ϱ (U+03F1) for ρ; corrected in version 1.4.',
    'g79': IM + 'the print has ΦΥΛΑΞΑΙ in capitals (φύλαξαι), a sound form, as transcribed. The Athenian warning cry, imperative.',
    'g88': IM + 'the print has ἅς and ὅς with acutes and a lower-case φ in φύσιν; the transcription\'s graves and capital Φ are corrected in version 1.4. '
                'The print\'s ἅς is a misprint for ὅς (Philemon in Stobaeus: οὐδ᾽ ὃς γε), and it divides ὅστις as "ὅς, τις". Kept as printed.',
    'g134': IM + 'both print κλῆσιν, a misprint for κτῆσιν (Epictetus, Dissertationes II.10.27: εἰς κτῆσιν). Kept as printed.',
    'g160': IM + 'the print has τοὺς σφό-δρα, εὐσεβεστάτους (Scymnus). "δρα," at the foot of p. 189 is the catchword; the transcription had taken it into '
                 'the text and read τὰς. Corrected in version 1.4.',
    'g168': IM + 'the print has πολυθρύλλητον, with the λλ ligature, a sound form. The transcription\'s single λ is corrected in version 1.4.',
    'g175': IM + 'both print ὑπερκράμνειν, a misprint for ὑπερκάμνειν (Euripides, Iphigenia in Aulis 918). Kept as printed.',
    'g178': IM + 'the print departs from Homer (Odyssey XVII.78-83): Εἴκεν for εἴ κεν, τάδ\' for τάδε, δάσονται for δάσωνται. In the last line it '
                 'probably has φερεῖν (Homer: φέρειν), not φερῶν as transcribed; the images are too coarse to settle it. Kept as transcribed.',
    'g207': IM + 'the print has προτιμήσεως, a sound form. The transcription read the curly rho as ρε; corrected in version 1.4.',
    'g280': IM + 'both print μάτης, a misprint for μάζης (Xenophon, Oeconomicus 8.9), and διευκρινημένοις, where modern texts read διακεκριμένοις. Kept as printed.',
    'g289': IM + 'both print ἔστη, a misprint for ἔστι. Kept as printed.',
    'g324': IM + 'the first word has rough breathing and circumflex on the capital (Ὁ͂ιος, that is οἷος); the transcription\'s acute is corrected in version 1.4. '
                 'The print departs from Homer (Odyssey IV.689-91): ἡμετέροις for ὑμετέροισι, Ὀυδὲ and οὐδέ for οὔτε, ἀνθρώπων for βασιλήων. '
                 'Heineccius may quote from memory. Kept as printed.',
    'g327': IM + 'both print τότε as one word, a misprint for τό τε (Aristotle, Politics 1259b). Kept as printed.',
}
MISPRINT = {'g10', 'g32', 'g45', 'g88', 'g134', 'g175', 'g178', 'g280', 'g289', 'g324', 'g327'}
fg = os.path.join(E, 'layers', 'glosses.json'); raw = open(fg).read(); G = json.load(open(fg)); n = 0
for g in G['items']:
    if g['id'] in NOTES and g.get('note') != NOTES[g['id']]: g['note'] = NOTES[g['id']]; n += 1
assert {g['id'] for g in G['items']} >= set(NOTES)
print('glosses: notes changed', n, '' if '--write' in sys.argv else '(not written)')
if '--write' not in sys.argv: sys.exit()
with open(fg, 'w', encoding='utf-8') as f:
    json.dump(G, f, ensure_ascii=False, **({'indent': 1} if raw.startswith('{\n') else {'separators': (',', ':')}))
    if raw.endswith('\n'): f.write('\n')
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'transcription', 'jbp_open.py'), ED], cwd=ROOT, check=True)
fo = os.path.join(E, 'provenance', 'open.json'); O = json.load(open(fo))
O['version'], O['date'] = '1.4', '2026-12-29'
O['greek'] = [{'gloss': g['id'], 'unit': g['unit'], 'part': g['at'][0][0], 'text': g['text'], 'note': g['note'],
               'print': 'unsettled on the images' if g['id'] == 'g178' else 'misprint of 1738, kept as printed'} for g in G['items'] if g['id'] in MISPRINT]
O['description'] = ("Cases left open. greek: glosses whose Greek is faulty in the 1738 print (misprints, kept as printed; g32 only in the Getty copy) "
                    "or, in g178, unsettled; the sense was taken from Heineccius's Latin. Each was read on the page images of the Getty and Naples "
                    "copies on 2026-12-29 (tools/transcription/hei_greek.py); the five glosses where the print is sound left the list. doubt: marks of "
                    'doubt the readers left in the transcription ("[?]", "[...]", "[word?]", "[Hebrew]", "[Greek]"); scan: the page of the '
                    "archive.org PDF gottlheineccii00hein (HEI38) or bub_gb_QeiUgZDCT_4C (HEI38N). The six marks of 1.3 were read on the images and resolved.")
json.dump(O, open(fo, 'w'), indent=1, ensure_ascii=False); open(fo, 'a').write('\n')
print('open.json: greek', len(O['greek']), 'doubt', len(O['doubt']))
