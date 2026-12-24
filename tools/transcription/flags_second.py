# flags_second.py: a second reading of the translation flags of the English layers (editions/<id>/layers/english.json).
# The first reading (en_flags.py, psi_flags.py, suarez_en_flags.py, ken_flags.py, jfd_flags.py) put flags {k, fr, en, type, sev,
# note} on the aligned pairs of a layer. Pair k of a unit holds the original sentences of align group k (the spans "fr" cut from
# the unit's text in text.json), joined by spaces, and the English sentences of the group ("sents"), joined by spaces.
#
#   python3 -I tools/transcription/flags_second.py batches [--ed <id> ...] [--skip <id> ...] [--jobs <file>] [--force] [--root <dir>]
#       For each edition whose layer has flags: one item a flag, with the flag as it stands, its pair, and the pair before and the
#       pair after it (across unit boundaries, in the order of text.json), the language of the original and the translator.
#       Written to <root>/<edition>/in/bNNN.json: at most MAX_FLAGS flags and about MAX_CHARS characters a batch, one edition a
#       batch, the flags of one pair in one batch. Then the tasks for the batches of these editions that have no output yet, two
#       batches a task, each with its prompt line, in <root>/jobs.json or in the file --jobs names. An edition whose out/ holds
#       files is left alone unless --force. Default root: work/flags2.
#   python3 -I tools/transcription/flags_second.py merge [--ed <id> ...] [--write] [--date YYYY-MM-DD] [--strict] [--show]
#                                                        [--root <dir>] [--editions <dir>]
#       Reads <root>/<edition>/out/bNNN.json (the readers' verdicts, FLAGS_SECOND_PROMPT.md) and checks them: every item has a
#       verdict; a kept or revised flag's original phrase stands in its pair, and its English phrase in the pair or, as in the first
#       merge, in the pair before or after (--strict: in the pair only). A flag that fails is dropped and counted. A flag with a
#       severity outside 1 to 3 cannot be kept as it is: the reader gives 1 to 3 or drops it. Then each flag of the batches is kept,
#       revised (type, sev and note as the reader gives them) or dropped. Flags and units not in the batches stay as they are.
#       Without --write: counts per edition only (--show: also each revised and dropped flag).
#       With --write, for each edition whose items all have a valid verdict and whose layer changes (date: --date, else today):
#         layers/english.json: the flags, and a sentence on the two readings at the end of the description (DESC_FIX first);
#         edition.json: MINOR raised, changed set to the date;
#         CHANGELOG.md: an entry at the top with the counts and the readers;
#         provenance/PLAN.md (README.md where there is none): the counts, and the script that rebuilds the layer (REBUILD);
#         <root>/<edition>/summary.json: every verdict with the old flag. An edition with a summary.json is not written again.
#       --editions: read and write another copy of the editions (a test); the default is editions/.
#
# Key of a flag: "<edition>|<unit>|<k>|<h>", h the first 8 hex digits of the SHA-1 of [k, fr, en, type, sev, note]. A flag changed
# in the layer after the batches were made no longer matches its key: merge counts it as stale and leaves it as it is. So does a
# flag whose pair changed. A reader's drop begins its reason with adequate, slip, misquote or repeat; merge counts drops by it.
# A flag whose fr is "" or a dash has no original phrase; one whose en is "" has no English phrase.
import collections, datetime, glob, hashlib, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROMPT = os.path.join(ROOT, 'tools', 'transcription', 'FLAGS_SECOND_PROMPT.md')
MAX_FLAGS = 40
MAX_CHARS = 60000
NEIGHBOUR_MAX = 1500        # a neighbouring pair's text longer than this is cut to NEIGHBOUR_KEEP characters next to the pair
NEIGHBOUR_KEEP = 1200
PIECE = 1800                # a text longer than PIECE + 100 characters is written as a list of pieces of at most PIECE characters
TYPES = ['mistranslation', 'shift', 'omission', 'addition', 'terminology', 'false friend']
DROP_REASONS = ['adequate', 'slip', 'misquote', 'repeat']
LANG = {'la': 'Latin', 'fr': 'French', 'de': 'German'}
SECOND = 'Claude Opus'
NO_PHRASE = {'', '\u2014', '\u2013', '-'}   # empty, or a dash (the four Bellarmine additions)

# The first reading of each edition as the edition records it (layer description, CHANGELOG.md, provenance/PLAN.md): Claude Sonnet
# unless named here. (kind, words): kind 'model' a Claude reader, 'opus' a first reading by Claude Opus, 'script' flags set by a
# script, 'unnamed' a reading whose model the edition does not name.
FIRST = {
    'vattel-essai-1747': ('opus', 'Claude Opus'),
    'bellarmine-de-laicis-1620': ('script', "set by tools/transcription/en_align_bel.py from the translator's notes"),
    'vattel-1773': ('unnamed', 'a machine reader the edition does not name'),
}

# What rebuilds layers/english.json and its description (Markdown), and what a rebuild does to the flags. Written into the
# edition's provenance/PLAN.md (provenance/README.md where there is no PLAN.md) by merge --write.
KEEPS = 'it keeps the flags of a unit whose alignment does not change but writes its own description, without the sentence on the second reading'
EMPTY = 'it writes the layer with no flags and no description'
REBUILD = {
    'bellarmine-de-laicis-1620': ('`tools/transcription/en_align_bel.py`', KEEPS + ", and it sets the addition flags again from the translator's notes"),
    'burlamaqui-1747': ('`tools/transcription/en_align.py`', EMPTY),
    'burlamaqui-droit-politique-1751': ('`tools/transcription/en_align_pdp.py` with `tools/transcription/pdp_english_layer.py`', KEEPS),
    'carmichael-supplementa-1724': ('`tools/transcription/en_align_car.py`', KEEPS + "; the flags of Pufendorf's text it takes again from the layer of pufendorf-de-officio-1673"),
    'cumberland-de-legibus-1672': ('`tools/transcription/en_align_cum.py`', KEEPS),
    'grotius-de-jure-belli-1646': ('`tools/transcription/en_align_jbp.py`', KEEPS),
    'grotius-de-jure-praedae-1605': ('`tools/transcription/en_align_praedae.py`', KEEPS),
    'grotius-mare-liberum-1609': ('`tools/transcription/en_align_mare.py`', KEEPS),
    'heineccius-elementa-1738': ('`tools/transcription/en_align_hei.py`', KEEPS),
    'hutcheson-institutio-1745': ('`tools/transcription/en_align_hut.py`', KEEPS),
    'pufendorf-de-habitu-1687': ('`tools/transcription/en_align_habitu.py`', KEEPS),
    'pufendorf-de-jure-naturae-1688': ('`tools/transcription/ken_align.py`', KEEPS),
    'pufendorf-de-officio-1673': ('`tools/transcription/en_align_off.py`', KEEPS),
    'pufendorf-de-statu-imperii-1667': ('`tools/transcription/psi_en_align.py`', KEEPS),
    'pufendorf-elementorum-1672': ('`tools/transcription/en_align_ele.py`', KEEPS),
    'pufendorf-jus-feciale-1695': ('`tools/convert_pufendorf_jus_feciale_1695.py`, which builds the edition with `tools/transcription/jfd_en_align.py`,', KEEPS),
    'suarez-de-legibus-1612': ('`tools/suarez_convert.py`, which builds the edition with `tools/transcription/suarez_en_align.py`,', KEEPS),
    'suarez-defensio-fidei-1613': ('`tools/suarez_convert.py`, which builds the edition with `tools/transcription/suarez_en_align.py`,', KEEPS),
    'suarez-de-triplici-virtute-1621': ('`tools/suarez_convert.py`, which builds the edition with `tools/transcription/suarez_en_align.py`,', KEEPS),
    'thomasius-institutiones-1688': ('`tools/transcription/en_align_tho.py`', KEEPS),
    'vattel-1773': ('`tools/convert_vattel_1773.py`', 'it takes the flags again from `edition_data/flags.json` of the working edition, outside '
                    'this repository, and writes its own description'),
    'vattel-essai-1747': ('`tools/transcription/en_align_essai.py`', EMPTY),
    'wolff-jus-gentium-1749': ('`tools/transcription/en_align_jg.py`', EMPTY),
}

# Corrections to a layer description that merge --write makes with the sentence on the second reading: (old, new).
DESC_FIX = {
    'wolff-jus-gentium-1749': [('flags: translation problems keyed by group (k); none yet.', 'flags: translation problems keyed by group (k).')],
}

# The original, the translation and what a reader must know of both: from the layer's source and the first reading's prompt
# (TRANSLATE_CHECK_PROMPT_*.md). "parts": units with another translator, by unit id prefix or by the layer's page field.
INFO = {
    'bellarmine-de-laicis-1620': {
        'original': 'Bellarmine, De laicis sive saecularibus (Paris 1620)',
        'translator': 'Stefania Tutino', 'date': '2012',
        'translation': 'On Laymen or Secular People, in On Temporal and Spiritual Authority (Liberty Fund 2012)',
        'remarks': ['The Latin is transcribed as printed: tildes for m and n, & for et, u and v as printed.',
                    'Tutino translates the Vivès edition of the Opera omnia (Paris 1870-1874), not the print of 1620.',
                    'The Vivès text has passages Bellarmine added by hand to his copy of the Venice edition of 1599. The Latin of 1620 '
                    'lacks them. Each such passage is flagged as an addition, with a dash for the Latin phrase.',
                    "Square brackets in the English are the translator's."]},
    'burlamaqui-1747': {
        'original': 'Burlamaqui, Principes du droit naturel (Geneva 1747)',
        'translator': 'Thomas Nugent', 'date': '1748',
        'translation': 'The Principles of Natural and Politic Law, 2nd ed. (London 1763), in the Liberty Fund edition (2006)',
        'remarks': ['The French keeps the spelling of the print (loix, prémier, &).',
                    'Nugent translated the edition of 1747.']},
    'burlamaqui-droit-politique-1751': {
        'original': 'Burlamaqui, Principes du droit politique (Amsterdam 1751)',
        'translator': 'Thomas Nugent', 'date': '1752',
        'translation': 'The Principles of Politic Law, text of the London edition of 1763 (Liberty Fund 2006)',
        'remarks': ['The French keeps the spelling of the print (loix, &) and the printed "§. XIV." at the head of each §, which the English drops.',
                    'Nugent translated the Geneva printing of 1751. The London edition of 1763 changed the opening of the volume to join it '
                    'to the Principles of Natural Law: English with no French at the start of Part I may come from that.']},
    'carmichael-supplementa-1724': {
        'original': "Carmichael's edition of Pufendorf's De officio hominis et civis, with his supplements and observations (Edinburgh 1724)",
        'translator': 'Michael Silverthorne', 'date': '2002',
        'translation': 'Natural Rights on the Threshold of the Scottish Enlightenment: The Writings of Gershom Carmichael (Liberty Fund 2002)',
        'parts': [{'page': 'Whole Duty', 'translator': 'Andrew Tooke', 'date': '1691; text of 1716'}],
        'remarks': ["Two translations. Carmichael's own text (units Ded, Praef, S1 to S4, App): Silverthorne's English (2002). Pufendorf's "
                    "text (units I, II, AP): Andrew Tooke's English, The Whole Duty of Man (1691), in the text of the fourth edition (London 1716).",
                    'The Latin keeps the spelling of the print (&, æ, accents). Letters in braces {} are supplied from the Basel reprint of 1739. '
                    '<<P>> marks a new paragraph.',
                    "Square brackets in Silverthorne's English are his supplements. Carmichael's references to his own pages and notes are "
                    "given as pages and chapters of the 2002 edition.",
                    'The 2002 edition leaves out the end of Praef.15 and Praef.17 on purpose.',
                    "The 1716 English of Pufendorf follows a later Latin text and the order of Barbeyrac's French (1707): content the Latin "
                    "of the pair lacks, or lacks content it has, may come from that text."]},
    'cumberland-de-legibus-1672': {
        'original': 'Cumberland, De legibus naturae disquisitio philosophica (London 1672)',
        'translator': 'John Maxwell', 'date': '1727',
        'translation': 'A Treatise of the Laws of Nature (London 1727)',
        'remarks': ['The Latin keeps the spelling of the print and the numeral at the head of each §.',
                    'Maxwell numbers some §§ otherwise (II §§ 28-30, VIII §§ 12-17, IX §§ 10-23): there a pair can join two Latin §§ or split one.',
                    "Maxwell's notes, introduction and appendices are not given. A missing quotation, Greek passage or reference is not an omission."]},
    'grotius-de-jure-belli-1646': {
        'original': 'Grotius, De iure belli ac pacis (Amsterdam 1646)',
        'translator': "not named; translated from Jean Barbeyrac's French of 1724", 'date': '1738',
        'translation': 'The Rights of War and Peace (London 1738), ed. Richard Tuck (Liberty Fund 2005)',
        'remarks': ["The English was made from Barbeyrac's French translation (1724), not from the Latin, and follows Barbeyrac's renderings.",
                    "Barbeyrac moved many of Grotius's quotations of ancient authors into his notes, which are not given. A missing quotation, "
                    "Greek passage, list of authorities or reference is not an omission.",
                    "A \"*\" in the Latin marks one of Grotius's annotations, which are not given."]},
    'grotius-de-jure-praedae-1605': {
        'original': "Grotius, De jure praedae commentarius, H. G. Hamaker's print of the manuscript (The Hague 1868)",
        'translator': 'Gwladys L. Williams with Walter H. Zeydel, revised by Martine Julia van Ittersum', 'date': '1950; revised 2006',
        'translation': 'Commentary on the Law of Prize and Booty (Liberty Fund 2006)',
        'remarks': ["Williams translated from Grotius's manuscript, not from Hamaker's print: where the manuscript has a reading Hamaker "
                    "lacks, the English may follow it.",
                    "Square brackets in the English are the editors' additions for sense."]},
    'grotius-mare-liberum-1609': {
        'original': 'Grotius, Mare liberum (Leiden 1609), with its errata applied',
        'translator': 'Richard Hakluyt', 'date': 'about 1609-1616',
        'translation': 'The Free Sea, ed. David Armitage, spelling modernized (Liberty Fund 2004)',
        'remarks': ['Hakluyt is an early seventeenth-century translator: archaic idiom is not a problem.',
                    'Hakluyt may follow the uncorrected first printing, as at III.2.']},
    'heineccius-elementa-1738': {
        'original': 'Heineccius, Elementa iuris naturae et gentium (Halle 1738)',
        'translator': 'George Turnbull', 'date': '1741',
        'translation': 'A Methodical System of Universal Law (London 1741), ed. Thomas Ahnert and Peter Schröder (Liberty Fund 2008)',
        'remarks': ['The Latin keeps the spelling of the print and the numeral at the head of each §. A "*" or a letter in parentheses '
                    'calls a note, which is not given.',
                    'Turnbull moved many references and quotations into notes and added remarks of his own; neither is given. A missing '
                    'quotation, Greek passage, list of authorities or reference is not an omission.']},
    'hutcheson-institutio-1745': {
        'original': 'Hutcheson, Philosophiae moralis institutio compendiaria, 2nd ed. (Glasgow 1745)',
        'translator': 'not named', 'date': '1747',
        'translation': 'A Short Introduction to Moral Philosophy (Glasgow: Foulis 1747), ed. Luigi Turco (Liberty Fund 2007)',
        'remarks': ['The translator renders freely: he expands, adds a clause or an example, drops a phrase, and sometimes follows the Latin of 1742.']},
    'pufendorf-de-habitu-1687': {
        'original': 'Pufendorf, De habitu religionis christianae ad vitam civilem (Bremen 1687)',
        'translator': 'Jodocus Crull', 'date': '1698',
        'translation': 'Of the Nature and Qualification of Religion, in Reference to Civil Society (London 1698), as keyed by EEBO-TCP',
        'remarks': ['The Latin is transcribed as printed.',
                    'Crull is a late seventeenth-century translator: archaic spelling and idiom are not problems. He often makes two sentences '
                    'of one and adds doublets ("Power and Authority"). A doublet that adds no content is no flag.',
                    '"[?]" in the English marks a letter of the print that could not be read.']},
    'pufendorf-de-jure-naturae-1688': {
        'original': 'Pufendorf, De jure naturae et gentium libri octo (Amsterdam 1688)',
        'translator': 'Basil Kennett', 'date': '1703; text of the fifth edition, 1749',
        'translation': 'Of the Law of Nature and Nations, 5th ed. (London 1749)',
        'parts': [{'prefix': 'V.', 'translator': 'Mr. Percivale, for Kennett', 'date': '1703; text of the fifth edition, 1749'},
                  {'prefix': 'VIII.', 'translator': 'Mr. Itchiner, for Kennett', 'date': '1703; text of the fifth edition, 1749'}],
        'remarks': ['The Latin is the Amsterdam edition of 1688, transcribed as printed ("q;" for que, accents, æ, &, misprints).',
                    'Books V and VIII were translated by Percivale and Itchiner, as Kennett says.',
                    '"<241>" in the English is a page break of the 1749 print; "[a]" and "[1]" are calls of footnotes. Ignore them.',
                    "Kennett moves most of Pufendorf's references and many quotations into footnotes, which are not given. Latin that holds "
                    "only a reference or a quotation, with no English, is not an omission.",
                    'Kennett writes the English of about 1700: archaic idiom ("Propriety" for property, "tho\'", "hath") is not a problem. He '
                    'often makes two sentences of one and adds doublets.',
                    'Kennett may have used another Latin edition than 1688 (1684, 1694 or 1698).']},
    'pufendorf-de-officio-1673': {
        'original': 'Pufendorf, De officio hominis et civis (Lund 1673)',
        'translator': 'Andrew Tooke', 'date': '1691; text of the fourth edition, 1716',
        'translation': 'The Whole Duty of Man, According to the Law of Nature (London 1716), ed. Ian Hunter and David Saunders (Liberty Fund 2003)',
        'remarks': ['The Latin keeps the spelling of the print and the printed "§. 3." at the head of each §, which the English drops.',
                    "The 1716 editors revised Tooke from Barbeyrac's French (1707), which follows a later Latin text. English content the 1673 "
                    "Latin lacks, or Latin content the English lacks, may come from that text."]},
    'pufendorf-de-statu-imperii-1667': {
        'original': 'Pufendorf (Severinus de Monzambano), De statu imperii Germanici ("Verona" 1667)',
        'translator': 'Edmund Bohun', 'date': '1690; text of 1696',
        'translation': 'The Present State of Germany (London 1696), ed. Michael J. Seidler (Liberty Fund 2007)',
        'remarks': ['The Latin is transcribed as printed (accents, "ę", tildes).',
                    '"<163>" in the English is a page break of the 1696 print. Ignore it.',
                    'Bohun is a late seventeenth-century translator: archaic idiom is not a problem. He often makes two sentences of one, adds '
                    'doublets, and sometimes adds a clause of his own.']},
    'pufendorf-elementorum-1672': {
        'original': 'Pufendorf, Elementorum jurisprudentiae universalis libri II (Cambridge 1672)',
        'translator': 'William Abbott Oldfather, revised by Thomas Behme', 'date': '1931; revised 2009',
        'translation': 'Two Books of the Elements of Universal Jurisprudence (Liberty Fund 2009)',
        'remarks': ['The Latin keeps the spelling of the print and the printed "§. 3.", which the English drops. Letters in braces {} are '
                    'supplied from the sense.',
                    'Behme made the terms consistent: potestas "authority", imperium "sovereignty", potentia "power". Where a word departs from '
                    'this he adds the Latin in square brackets. These brackets are part of the English.',
                    'The preface (Praef.n) is cut at the page breaks of the Latin print: a pair at the start or end of such a unit can hold half a sentence.']},
    'pufendorf-jus-feciale-1695': {
        'original': 'Pufendorf, Jus feciale divinum (Lübeck 1695)',
        'translator': 'Theophilus Dorrington', 'date': '1703',
        'translation': 'The Divine Feudal Law (London 1703), ed. Simone Zurbuchen (Liberty Fund 2002)',
        'remarks': ['The Latin is transcribed as printed. "[?]" marks letters lost under blots.',
                    '"<163>" in the English is a page break of the 1703 print. Ignore it.',
                    "§ 13 quotes a union formula of 1683. Each article (F.1 to F.24) is followed by Pufendorf's note on it, which often "
                    "contradicts it. English that gives one voice the other's words is a problem.",
                    'Dorrington writes the English of about 1700: archaic idiom ("Divines", "Papists", "Romanists") is not a problem. He adds '
                    "doublets and smooths Pufendorf's irony."]},
    'suarez-de-legibus-1612': {
        'original': 'Suárez, De legibus ac Deo legislatore (Coimbra 1612), selections',
        'translator': 'Gwladys L. Williams, Ammi Brown and John Waldron, revised by Henry Davis', 'date': '1944',
        'translation': 'Selections from Three Works (Carnegie Endowment 1944), ed. Thomas Pink (Liberty Fund 2015)',
        'remarks': 'SUAREZ'},
    'suarez-defensio-fidei-1613': {
        'original': 'Suárez, Defensio fidei catholicae (Coimbra 1613), selections',
        'translator': 'Gwladys L. Williams, Ammi Brown and John Waldron, revised by Henry Davis', 'date': '1944',
        'translation': 'Selections from Three Works (Carnegie Endowment 1944), ed. Thomas Pink (Liberty Fund 2015)',
        'remarks': 'SUAREZ'},
    'suarez-de-triplici-virtute-1621': {
        'original': 'Suárez, De triplici virtute theologica (Lyon 1621), selections',
        'translator': 'Gwladys L. Williams, Ammi Brown and John Waldron, revised by Henry Davis', 'date': '1944',
        'translation': 'Selections from Three Works (Carnegie Endowment 1944), ed. Thomas Pink (Liberty Fund 2015)',
        'remarks': 'SUAREZ', 'more': ['The translators used the Coimbra print of 1621, which can differ by a word from this Lyon print.']},
    'thomasius-institutiones-1688': {
        'original': 'Thomasius, Institutiones jurisprudentiae divinae (Frankfurt and Leipzig 1688)',
        'translator': 'Thomas Ahnert', 'date': '2011',
        'translation': 'Institutes of Divine Jurisprudence (Liberty Fund 2011)',
        'remarks': ['The Latin is transcribed as printed ("qv" for "qu", accents) and has a few misprints.',
                    'Ahnert translates the Latin of 1688, checked against the edition of 1730. He sometimes follows a later edition. Bracketed '
                    'words in the English are his additions for sense or the Latin words he renders.']},
    'vattel-1773': {
        'original': 'Vattel, Le droit des gens (Neuchâtel 1773)',
        'translator': 'not named', 'date': '1797',
        'translation': 'The Law of Nations (London 1797), ed. Béla Kapossy and Richard Whatmore (Liberty Fund 2008)',
        'remarks': ['The French keeps the spelling of the print (loix, &).',
                    'The Préface (Pref.n) is cut by printed pages: a sentence can run over two units.']},
    'vattel-essai-1747': {
        'original': "Vattel, Essai sur le fondement du droit naturel and Dissertation (Le loisir philosophique, Dresden 1747); Dialogue "
                    "entre le Prince de **** et son Confident (Amusemens de littérature, de morale et de politique, The Hague 1765)",
        'translator': 'T. J. Hochstrasser', 'date': '2008',
        'translation': 'in Vattel, The Law of Nations, ed. Béla Kapossy and Richard Whatmore (Liberty Fund 2008)',
        'parts': [{'prefix': 'Dial.', 'translator': 'Kenneth Goodwin', 'date': '2008'}],
        'remarks': ['The French keeps the spelling of the print (loix, prémier, &).',
                    "Hochstrasser (units E.n, Diss.n) translates the text reprinted in Pradier-Fodéré's edition of Le droit des gens (Paris "
                    "1863), not the print of 1747: English words the 1747 French lacks may follow the 1863 text.",
                    "The Dialogue (units Dial.n, Goodwin's English) is cut by the printed pages of 1765: a sentence can run over two units. Its "
                    "French speeches open with the speaker (LE PRINCE., LE COMTE.); the English drops these names. Square brackets in "
                    "Goodwin's English are his glosses."]},
    'wolff-jus-gentium-1749': {
        'original': 'Wolff, Jus gentium methodo scientifica pertractatum (Halle 1749)',
        'translator': 'Joseph H. Drake, revised by Thomas Ahnert', 'date': '1934; revised 2017',
        'translation': 'The Law of Nations Treated According to the Scientific Method (Liberty Fund 2017)',
        'remarks': ['The Latin keeps the spelling of the print (æ, œ, &, accents).',
                    'Drake translated the second edition (Frankfurt and Leipzig 1764). Where the English has words the 1749 Latin lacks, or '
                    'lacks words it has, the 1764 text may differ.',
                    "Wolff's references to his own works in parentheses stand in the margin of the English, which is left out: a missing "
                    "reference is never an omission."]},
}
SUAREZ = ['The Latin is transcribed as printed: tildes for m and n ("cõmunis"), "q;" for que, "ę" for ae, & for et, u and v as printed, '
          'abbreviated references.',
          'Square brackets in the English are words the translators supply. A bracket is never an addition. It is a problem only if it '
          'reads the Latin in a sense it cannot have.',
          'References in parentheses are set out in modern form, often completed or corrected by the translators. A different, completed, '
          'moved or dropped reference is no flag.',
          'Latin terms kept in the English (ius, lex, ius gentium, epieikeia) are not problems.',
          'Where the Latin has an evident misprint and the English follows the sense, there is no flag.']


def load(p): return json.load(open(p, encoding='utf-8'))


EDITIONS = os.path.join(ROOT, 'editions')     # --editions <dir>: another copy of the editions, for a test of merge --write


def ed_path(ed, *parts): return os.path.join(EDITIONS, ed, *parts)


def layer_path(ed): return ed_path(ed, 'layers', 'english.json')


def norm(s):
    """for finding a phrase: page marks <N> out, white space as one space"""
    return re.sub(r'\s+', ' ', re.sub(r'<\d+>', ' ', s)).strip()


def has_phrase(p): return (p or '').strip() not in NO_PHRASE


def flag_key(ed, uid, f):
    h = hashlib.sha1(json.dumps([f.get('k'), f.get('fr'), f.get('en'), f.get('type'), f.get('sev'), f.get('note')],
                                ensure_ascii=False).encode('utf-8')).hexdigest()[:8]
    return '%s|%s|%s|%s' % (ed, uid, f.get('k'), h)


def remarks(ed):
    r = INFO[ed]['remarks']
    return (SUAREZ if r == 'SUAREZ' else r) + INFO[ed].get('more', [])


def translator(ed, uid, unit):
    """translator and date of a unit"""
    for p in INFO[ed].get('parts', []):
        if ('prefix' in p and uid.startswith(p['prefix'])) or ('page' in p and p['page'] in str(unit.get('page', ''))):
            return p['translator'], p['date']
    return INFO[ed]['translator'], INFO[ed]['date']


def edition_pairs(ed):
    """the layer, its pairs in the order of text.json [(unit, k, original, English)], their index, and units the text lacks"""
    L = load(layer_path(ed))
    T = load(ed_path(ed, 'text.json'))['units']
    TX = {u['id']: u['text'] for u in T}
    order = [u['id'] for u in T if u['id'] in L['units']]
    seq = []
    for uid in order:
        u = L['units'][uid]; t = TX[uid]; fr = [t[a:b] for a, b in u['fr']]
        for k, g in enumerate(u['align']):
            seq.append((uid, k, ' '.join(fr[i] for i in g[0]), ' '.join(u['sents'][j] for j in g[1])))
    return L, seq, {(s[0], s[1]): n for n, s in enumerate(seq)}, [uid for uid in L['units'] if uid not in TX]


def where(phrase, n, seq, field, neighbours=True):
    """where a phrase stands: 'pair', 'before', 'after' or None; field 2 the original, 3 the English"""
    p = norm(phrase)
    if p in norm(seq[n][field]): return 'pair'
    if neighbours:
        if n > 0 and p in norm(seq[n - 1][field]): return 'before'
        if n + 1 < len(seq) and p in norm(seq[n + 1][field]): return 'after'
    return None


def pieces(s):
    if len(s) <= PIECE + 100: return s
    out, cur = [], ''
    for w in s.split(' '):
        if cur and len(cur) + 1 + len(w) > PIECE: out.append(cur); cur = w
        else: cur = cur + ' ' + w if cur else w
    return out + [cur]


def cut(s, side):
    if len(s) <= NEIGHBOUR_MAX: return s
    if side == 'end':
        t = s[-NEIGHBOUR_KEEP:]; return '[…] ' + t[t.find(' ') + 1:]
    t = s[:NEIGHBOUR_KEEP]; return t[:t.rfind(' ')] + ' […]'


def neighbour(seq, n, side):
    if n < 0 or n >= len(seq): return None
    uid, k, o, e = seq[n]
    return {'unit': uid, 'k': k, 'orig': cut(o, side), 'en': cut(e, side)}


def check_note(f, n, seq):
    """the phrases of a flag that do not stand in its pair, and where they stand; a severity outside 1 to 3"""
    out = []
    for name, field, label in (('fr', 2, 'original'), ('en', 3, 'English')):
        if not has_phrase(f.get(name)): continue
        w = where(f[name], n, seq, field)
        if w == 'pair': continue
        out.append('The %s phrase is not in this pair; %s.' % (label, 'it stands in the pair %s' % w if w else 'it is in neither neighbouring pair'))
    bad_sev, no_note = f.get('sev') not in (1, 2, 3), not (f.get('note') or '').strip()
    if bad_sev or no_note:
        has = ['severity %s, outside the scale' % f.get('sev')] * bad_sev + ['no note'] * no_note
        give = ['a severity of 1, 2 or 3'] * bad_sev + ['a note'] * no_note
        out.append('The flag has %s: it cannot be kept as it is. Revise it with %s, or drop it.' % (' and '.join(has), ' and '.join(give)))
    return ' '.join(out)


def edition_items(ed):
    """the items of an edition in text order, and the flags that have no pair"""
    L, seq, idx, lost = edition_pairs(ed)
    cat = {e['id']: e.get('lang', '') for e in load(os.path.join(ROOT, 'catalogue.json'))['editions']}
    lang = LANG.get(cat.get(ed, ''), cat.get(ed, ''))
    items, nopair = [], []
    for uid in list(collections.OrderedDict((s[0], None) for s in seq)) + lost:
        u = L['units'][uid]; fl = u.get('flags', [])
        keys = [flag_key(ed, uid, f) for f in fl]
        assert len(set(keys)) == len(keys), 'two identical flags in ' + uid
        tr, date = translator(ed, uid, u)
        for i in sorted(range(len(fl)), key=lambda i: (fl[i].get('k', -1), i)):
            f = fl[i]; n = idx.get((uid, f.get('k')))
            if n is None: nopair.append((uid, f)); continue
            it = {'key': keys[i], 'unit': uid, 'k': f['k'], 'lang': lang, 'translator': tr, 'date': date,
                  'flag': {x: f.get(x) for x in ('type', 'sev', 'fr', 'en', 'note')}}
            c = check_note(f, n, seq)
            if c: it['check'] = c
            same = [keys[j] for j in range(len(fl)) if j != i and fl[j].get('k') == f['k']]
            if same: it['same_pair'] = same
            it['before'] = neighbour(seq, n - 1, 'end')
            it['pair'] = {'orig': pieces(seq[n][2]), 'en': pieces(seq[n][3])}
            it['after'] = neighbour(seq, n + 1, 'start')
            items.append(it)
    return items, nopair, lang


def header(ed, lang, b):
    I = INFO[ed]
    return {'edition': ed, 'batch': b, 'original': {'language': lang, 'text': I['original']},
            'translation': {'translator': I['translator'], 'date': I['date'], 'text': I['translation']},
            'remarks': remarks(ed), 'items': []}


def dumps(obj): return json.dumps(obj, ensure_ascii=False, indent=1) + '\n'


def split_batches(ed, lang, items, max_flags, max_chars):
    """batches of at most max_flags flags and max_chars characters, the flags of one pair together, as even as the limits allow"""
    h = header(ed, lang, 'b000'); base = len(dumps(dict(h, items=[])))
    groups = []
    for it in items:
        size = len(dumps(dict(h, items=[it]))) - base - 1     # a batch of n items: base + the item sizes - (n - 1) + n - 1
        if groups and (groups[-1][0][0]['unit'], groups[-1][0][0]['k']) == (it['unit'], it['k']): groups[-1][0].append(it); groups[-1][1] += size
        else: groups.append([[it], size])
    def fill(mf, mc):
        B = [[[], 0]]
        for g, size in groups:
            if B[-1][0] and (len(B[-1][0]) + len(g) > mf or base + 1 + B[-1][1] + size > mc): B.append([[], 0])
            B[-1][0].extend(g); B[-1][1] += size
        return [b for b, _ in B]
    B = fill(max_flags, max_chars)
    n = len(B)
    if n > 1:
        tot = sum(sz for _, sz in groups) + n * (base + 1)
        for tc in range(math.ceil(tot / n), max_chars + 1, 500):
            for tf in range(math.ceil(len(items) / n), max_flags + 1):
                E = fill(tf, tc)
                if len(E) == n: return E
    return B


def all_editions():
    eds = []
    for f in sorted(glob.glob(os.path.join(EDITIONS, '*', 'layers', 'english.json'))):
        if any(u.get('flags') for u in load(f)['units'].values()): eds.append(f.split(os.sep)[-3])
    return eds


def opt_list(argv, name):
    """the values after an option, up to the next option; the option may stand more than once"""
    out = []
    for i, a in enumerate(argv):
        if a != name: continue
        for x in argv[i + 1:]:
            if x.startswith('--'): break
            out.append(x)
    return out


def write_jobs(root, eds, path):
    """the tasks for the batches of these editions that have no output yet, two batches a task"""
    pend = []
    for ed in sorted(eds):
        for f in sorted(glob.glob(os.path.join(root, ed, 'in', 'b*.json'))):
            b = os.path.basename(f); o = os.path.join(root, ed, 'out', b)
            if os.path.exists(o): continue
            B = load(f)
            pend.append({'edition': ed, 'batch': b[:-5], 'in': os.path.relpath(f, ROOT), 'out': os.path.relpath(o, ROOT),
                         'flags': len(B['items']), 'chars': len(open(f, encoding='utf-8').read())})
    tasks = []
    for t in range(0, len(pend), 2):
        bs = pend[t:t + 2]
        lines = ' '.join('Batch %d: read %s and write %s.' % (j + 1, os.path.join(ROOT, b['in']), os.path.join(ROOT, b['out'])) for j, b in enumerate(bs))
        tasks.append({'task': ' + '.join('%s/%s' % (b['edition'], b['batch']) for b in bs), 'batches': bs,
                      'flags': sum(b['flags'] for b in bs), 'chars': sum(b['chars'] for b in bs),
                      'prompt': 'Read %s and follow it. %s' % (PROMPT, lines)})
    with open(path, 'w', encoding='utf-8') as f: f.write(json.dumps(tasks, ensure_ascii=False, indent=1) + '\n')
    return tasks


def batches(argv, root):
    eds = opt_list(argv, '--ed') or all_editions()
    eds = [e for e in eds if e not in opt_list(argv, '--skip')]
    unknown = [e for e in eds if e not in INFO]
    if unknown: sys.exit('no INFO for ' + ', '.join(unknown))
    jobs = os.path.abspath(opt_list(argv, '--jobs')[0]) if opt_list(argv, '--jobs') else os.path.join(root, 'jobs.json')
    rows = []
    for ed in eds:
        d = os.path.join(root, ed)
        if glob.glob(os.path.join(d, 'out', '*.json')) and '--force' not in argv:
            print('%s: out/ holds readers\' files; left alone (--force to rebuild)' % ed); continue
        items, nopair, lang = edition_items(ed)
        B = split_batches(ed, lang, items, MAX_FLAGS, MAX_CHARS)
        os.makedirs(os.path.join(d, 'in'), exist_ok=True); os.makedirs(os.path.join(d, 'out'), exist_ok=True)
        for f in glob.glob(os.path.join(d, 'in', 'b*.json')): os.remove(f)
        sizes = []
        for n, b in enumerate(B):
            s = dumps(dict(header(ed, lang, 'b%03d' % n), items=b)); sizes.append(len(s))
            assert len(s) <= MAX_CHARS or len(b) == len([x for x in b if (x['unit'], x['k']) == (b[0]['unit'], b[0]['k'])]), (ed, n, len(s))
            with open(os.path.join(d, 'in', 'b%03d.json' % n), 'w', encoding='utf-8') as f: f.write(s)
        checks = sum(1 for it in items if 'check' in it)
        rows.append((ed, len(items), len(B), min(sizes) if sizes else 0, max(sizes) if sizes else 0, checks, len(nopair)))
        print('%s: %d flags, %d batches (%s characters), %d with a check note, %d without a pair' % (
            ed, len(items), len(B), '%d-%d' % (min(sizes), max(sizes)) if sizes else '0', checks, len(nopair)))
        for uid, f in nopair: print('   no pair: %s k%s %r' % (uid, f.get('k'), f.get('fr', '')[:60]))
    tasks = write_jobs(root, eds, jobs)
    print('total: %d flags, %d batches; %s: %d tasks, %d batches, %d flags, %d characters' % (
        sum(r[1] for r in rows), sum(r[2] for r in rows), os.path.relpath(jobs, ROOT), len(tasks), sum(len(t['batches']) for t in tasks),
        sum(t['flags'] for t in tasks), sum(t['chars'] for t in tasks)))


def read_outputs(d, items_by_batch, st, bad):
    """verdicts by key from the readers' files; None for the items of a batch with no readable file"""
    V = {}
    known = {it['key'] for its in items_by_batch.values() for it in its}
    for b, its in items_by_batch.items():
        o = os.path.join(d, 'out', b + '.json')
        if not os.path.exists(o): st['no output file'] += len(its); bad.append((b, 'no output file')); V.update((it['key'], None) for it in its); continue
        try: R = load(o)
        except ValueError as e:
            st['unreadable output'] += len(its); bad.append((b, 'unreadable: %s' % e)); V.update((it['key'], None) for it in its); continue
        R = R.get('items', R.get('verdicts', [])) if isinstance(R, dict) else R
        for v in R:
            k = v.get('key') if isinstance(v, dict) else None
            if k not in known: st['unknown key'] += 1; bad.append((b, 'unknown key %r' % k)); continue
            if V.get(k) is not None: st['repeated verdict'] += 1; bad.append((b, 'second verdict for %s' % k)); continue
            V[k] = v
    return V


def valid(v, f):
    """the verdict on flag f, normalised, or None and why. A keep of a flag whose severity is outside 1 to 3, or that has no note,
    is a revise when the reader gives a severity of 1 to 3 and a note, and invalid otherwise."""
    verdict = str(v.get('verdict', '')).strip().lower()
    if verdict not in ('keep', 'revise', 'drop'): return None, 'verdict %r' % v.get('verdict')
    out = {'verdict': verdict, 'reason': str(v.get('reason', '')).strip()}
    try: s = int(v.get('sev'))
    except (TypeError, ValueError): s = None
    if verdict == 'keep' and (f.get('sev') not in (1, 2, 3) or not (f.get('note') or '').strip()):
        if s not in (1, 2, 3) or not str(v.get('note') or '').strip():
            return None, 'kept with severity %r and note %r: give 1 to 3 and a note, or drop' % (f.get('sev'), f.get('note'))
        verdict = out['verdict'] = 'revise'; out['sev0'] = True
    if verdict == 'revise':
        t = str(v.get('type', '') or (f.get('type') if out.get('sev0') else '')).strip().lower()
        note = str(v.get('note', '') or (f.get('note') if out.get('sev0') else '')).strip()
        if t not in TYPES: return None, 'type %r' % v.get('type')
        if s not in (1, 2, 3): return None, 'sev %r' % v.get('sev')
        if not note: return None, 'no note'
        out.update(type=t, sev=s, note=note)
    else:
        out.update({x: v.get(x) for x in ('type', 'sev', 'note')})
    if verdict == 'drop':
        m = re.match(r'\s*([a-z]+)\s*[:.,-]', out['reason'].lower())
        out['why'] = m.group(1) if m and m.group(1) in DROP_REASONS else 'other'
    return out, ''


def num(n): return '{:,}'.format(n)     # 2,069, as the editions write numbers


def drops_text(c):
    """the drops by reason, in words: 'adequate 40, slip 3; phrase not in its pair 2'"""
    r = ', '.join('%s %s' % (w, num(c['drop: ' + w])) for w in DROP_REASONS + ['other'] if c['drop: ' + w])
    k = sum(n for x, n in c.items() if x.startswith('drop by check: '))
    return r + ('; ' if r and k else '') + ('phrase not in its pair %s' % num(k) if k else '')


def readings(ed):
    """the readings in words, for the description, the changelog and the plan"""
    kind, words = FIRST.get(ed, ('model', 'Claude Sonnet'))
    if kind == 'opus': return 'a second Claude Opus reader read each flag again'
    if kind == 'script': return 'the flags, %s, were read by %s' % (words, SECOND)
    return 'the flags were read twice, first by %s, then by %s' % (words, SECOND)


def describe(desc, ed, c, date):
    for old, new in DESC_FIX.get(ed, []):
        assert old in desc or new in desc, (ed, old)
        desc = desc.replace(old, new)
    s = ('Second reading of the flags (%s): %s, each flag against its pair and the pairs before and after it '
         '(tools/transcription/flags_second.py, tools/transcription/FLAGS_SECOND_PROMPT.md). Of %s flags read, %s kept, %s revised, '
         '%s dropped.' % ((date, readings(ed)) + tuple(map(num, (c['read'], c['kept'], c['revised'], c['dropped'])))))
    i = desc.find(' Second reading of the flags (')
    if i < 0 and desc.startswith('Second reading of the flags ('): i = 0
    base = desc[:i] if i >= 0 else desc
    return (base.rstrip() + ' ' + s).strip()


def bump(ed, date):
    """edition.json with MINOR raised and changed set, as text in the file's own layout; the old and the new version"""
    p = ed_path(ed, 'edition.json'); t = open(p, encoding='utf-8').read(); E = json.loads(t)
    old = E['version']; major, minor = old.split('.'); new = '%s.%d' % (major, int(minor) + 1)
    t2 = re.sub(r'("version"\s*:\s*)"%s"' % re.escape(old), lambda m: m.group(1) + '"%s"' % new, t, count=1)
    t2 = re.sub(r'("changed"\s*:\s*)"%s"' % re.escape(E.get('changed', '')), lambda m: m.group(1) + '"%s"' % date, t2, count=1)
    E.update(version=new, changed=date)
    assert json.loads(t2) == E, 'edition.json of %s: version or changed not where expected' % ed
    return p, t2, old, new


def changelog_entry(ed, c, version, date, before, after):
    kind, words = FIRST.get(ed, ('model', 'Claude Sonnet'))
    first = {'opus': 'first reading Claude Opus, second reading by a second Claude Opus reader',
             'script': 'no first reading: the flags were %s; read by %s' % (words, SECOND)}.get(kind, 'first reading %s, second %s' % (words, SECOND))
    lines = ['## %s (%s)' % (version, date), '',
             '- Translation flags read a second time (`layers/english.json`): %s (`tools/transcription/flags_second.py`, prompt '
             '`tools/transcription/FLAGS_SECOND_PROMPT.md`), each flag against its pair and the pairs before and after it. Of %s flags '
             'read, %s kept, %s revised (type %s, severity %s, note only %s), %s dropped%s. The layer had %s flags and has %s.' % ((
                 first,) + tuple(map(num, (c['read'], c['kept'], c['revised'], c['revised: type'], c['revised: severity'],
                                           c['revised: note only'], c['dropped']))) + (' (%s)' % drops_text(c) if c['dropped'] else '', num(before), num(after)))]
    if ed in DESC_FIX: lines.append('- The layer description no longer says that the layer has no flags.')
    return '\n'.join(lines) + '\n\n'


def plan_lines(ed, c, date):
    script, what = REBUILD[ed]
    return ('\n## Second reading of the translation flags (%s)\n\n'
            '- %s: %s flags read, %s kept, %s revised, %s dropped (`tools/transcription/flags_second.py`, '
            '`tools/transcription/FLAGS_SECOND_PROMPT.md`; every verdict in `work/flags2/%s/summary.json`, which git does not track).\n'
            '- The second reading stands in `layers/english.json` only. %s rebuilds the layer and its description: %s. A rebuild '
            'would undo the second reading.\n' % ((date, readings(ed)[0].upper() + readings(ed)[1:]) + tuple(map(num, (
                c['read'], c['kept'], c['revised'], c['dropped']))) + (ed, script, what)))


BLOCKING = ('no output file', 'unreadable output', 'repeated verdict', 'no verdict', 'invalid verdict', 'pair changed', 'stale')


def merge_edition(ed, root, strict=False):
    """the layer with the verdicts applied (in memory), the counts and the log of verdicts; None if the edition has no batches"""
    d = os.path.join(root, ed)
    files = sorted(glob.glob(os.path.join(d, 'in', 'b*.json')))
    if not files: return None
    items_by_batch = collections.OrderedDict((os.path.basename(f)[:-5], load(f)['items']) for f in files)
    items = {it['key']: it for its in items_by_batch.values() for it in its}
    st = collections.Counter(); bad = []
    V = read_outputs(d, items_by_batch, st, bad)
    L, seq, idx, _ = edition_pairs(ed)
    seen = set(); log = []; c = collections.Counter()
    for uid, u in L['units'].items():
        fl = u.get('flags', [])
        if not fl: continue
        new = []
        for f in fl:
            key = flag_key(ed, uid, f)
            if key not in items: new.append(f); continue
            seen.add(key)
            n = idx.get((uid, f['k']))
            if n is None or [norm(seq[n][2]), norm(seq[n][3])] != [norm(' '.join(x) if isinstance(x, list) else x)
                                                                   for x in (items[key]['pair']['orig'], items[key]['pair']['en'])]:
                st['pair changed'] += 1; bad.append((key, 'the pair changed since the batch was made')); new.append(f); continue
            if key not in V: st['no verdict'] += 1; bad.append((key, 'no verdict')); new.append(f); continue
            if V[key] is None: new.append(f); continue
            v, why = valid(V[key], f)
            if v is None: st['invalid verdict'] += 1; bad.append((key, why)); new.append(f); continue
            c['read'] += 1; rec = {'key': key, 'verdict': v['verdict'], 'reason': v['reason'], 'old': f}
            if v['verdict'] == 'drop':
                c['dropped'] += 1; c['drop: ' + v['why']] += 1; rec['why'] = v['why']; log.append(rec); continue
            fail = ''
            if has_phrase(f.get('fr')) and where(f['fr'], n, seq, 2, neighbours=False) != 'pair': fail = 'original phrase not in pair'
            elif has_phrase(f.get('en')):
                w = where(f['en'], n, seq, 3, neighbours=not strict)
                if w is None: fail = 'English phrase not in pair' + ('' if strict else ' or its neighbours')
                elif w != 'pair': c['kept or revised with English in a neighbouring pair'] += 1
            if fail:
                c['dropped'] += 1; c['drop by check: ' + fail] += 1
                rec.update(verdict='drop', why='check: ' + fail, reader=v['verdict']); log.append(rec); continue
            if v['verdict'] == 'revise':
                g = dict(f); g.update(type=v['type'], sev=v['sev'], note=v['note'])
                if v.get('sev0'): c['kept with a new severity or note (the old outside the scale or empty)'] += 1; rec['reader'] = 'keep'
                c['revised'] += 1; rec['new'] = g; new.append(g)
                if g == f: c['revised to the same'] += 1
                elif g['type'] != f.get('type'): c['revised: type'] += 1
                elif g['sev'] != f.get('sev'): c['revised: severity'] += 1
                else: c['revised: note only'] += 1
            else:
                if any(v.get(x) is not None and v.get(x) != f.get(x) for x in ('type', 'sev')): c['kept, other type or sev ignored'] += 1
                c['kept'] += 1; new.append(f)
            log.append(rec)
        u['flags'] = new
    stale = [k for k in items if k not in seen]
    st['stale'] = len(stale)
    for k in stale: bad.append((k, 'stale: no flag of the layer matches the key'))
    return {'layer': L, 'counts': c, 'problems': st, 'bad': bad, 'log': log, 'files': files, 'items': items,
            'complete': not any(st[x] for x in BLOCKING)}


def write_text(p, t):
    with open(p, 'w', encoding='utf-8') as f: f.write(t)


def merge(argv, root):
    eds = opt_list(argv, '--ed') or sorted(os.path.basename(os.path.dirname(d)) for d in glob.glob(os.path.join(root, '*', 'in')))
    write, strict, show = '--write' in argv, '--strict' in argv, '--show' in argv
    today = opt_list(argv, '--date')[0] if opt_list(argv, '--date') else datetime.date.today().isoformat()
    for ed in eds:
        sp = os.path.join(root, ed, 'summary.json')
        if os.path.exists(sp):
            print('%s: merged on %s (%s); the layer holds the second reading' % (ed, load(sp).get('date'), os.path.relpath(sp, ROOT))); continue
        M = merge_edition(ed, root, strict)
        if M is None: print('%s: no batches' % ed); continue
        c, st = M['counts'], M['problems']
        drops = {k[6:] if k.startswith('drop: ') else k[5:]: n for k, n in sorted(c.items()) if k.startswith(('drop: ', 'drop by check: '))}
        print('%s: %d flags in %d batches; read %d: kept %d, revised %d, dropped %d %s' % (
            ed, len(M['items']), len(M['files']), c['read'], c['kept'], c['revised'], c['dropped'], json.dumps(drops, ensure_ascii=False)))
        extra = {k: n for k, n in c.items() if k.startswith('revised: ') or k in (
            'kept or revised with English in a neighbouring pair', 'revised to the same', 'kept, other type or sev ignored',
            'kept with a new severity or note (the old outside the scale or empty)')}
        if extra: print('   ' + json.dumps(extra, ensure_ascii=False))
        problems = {k: n for k, n in st.items() if n}
        print('   ' + ('complete: every item has a valid verdict' if M['complete'] else 'not complete') +
              ('; ' + json.dumps(problems, ensure_ascii=False) if problems else ''))
        for b, why in M['bad'][:20]: print('   %s: %s' % (b, why))
        if len(M['bad']) > 20: print('   ... %d more' % (len(M['bad']) - 20))
        if show:
            for r in M['log']:
                if r['verdict'] == 'revise':
                    print('   revise %s: %s %s -> %s %s | %s' % (r['key'], r['old']['type'], r['old']['sev'], r['new']['type'], r['new']['sev'], r['new']['note']))
                elif r['verdict'] == 'drop':
                    print('   drop (%s) %s: %s | %s' % (r['why'], r['key'], r['old']['type'], r['reason']))
        if not write: continue
        if not M['complete']: print('   not written: every item needs a valid verdict, and every flag of the batches its pair as it was'); continue
        # the layer, the edition's version, its changelog and its plan
        p = layer_path(ed); old_text = open(p, encoding='utf-8').read(); OLD = json.loads(old_text)
        L = M['layer']; L['description'] = describe(L.get('description', ''), ed, c, today)
        new_text = json.dumps(L, ensure_ascii=False, separators=(',', ':')) + ('\n' if old_text.endswith('\n') else '')
        if new_text == old_text: print('   not written: the layer does not change'); continue
        before = sum(len(u.get('flags', [])) for u in OLD['units'].values()); after = sum(len(u.get('flags', [])) for u in L['units'].values())
        ep, etext, v0, v1 = bump(ed, today)
        cp = ed_path(ed, 'CHANGELOG.md'); ct = open(cp, encoding='utf-8').read()
        at = ct.find('\n## ') + 1
        assert at > 0, 'no version heading in ' + cp
        ct = ct[:at] + changelog_entry(ed, c, v1, today, before, after) + ct[at:]
        pp = ed_path(ed, 'provenance', 'PLAN.md')
        if not os.path.exists(pp): pp = ed_path(ed, 'provenance', 'README.md')
        pt = open(pp, encoding='utf-8').read()
        pt = pt.rstrip('\n') + '\n' + plan_lines(ed, c, today)
        S = {'edition': ed, 'date': today, 'first': FIRST.get(ed, ('model', 'Claude Sonnet'))[1], 'second': SECOND,
             'prompt': os.path.relpath(PROMPT, ROOT), 'strict': strict, 'batches': len(M['files']), 'flags': len(M['items']),
             'version': [v0, v1], 'flags_before': before, 'flags_after': after,
             'counts': dict({x: c[x] for x in ('read', 'kept', 'revised', 'dropped')}, **c), 'items': M['log']}
        write_text(p, new_text); write_text(ep, etext); write_text(cp, ct); write_text(pp, pt)
        write_text(sp, json.dumps(S, ensure_ascii=False, indent=1) + '\n')
        print('   written: %s; version %s -> %s; %s; %s; %s' % (os.path.relpath(p, ROOT), v0, v1, os.path.relpath(cp, ROOT),
                                                              os.path.relpath(pp, ROOT), os.path.relpath(sp, ROOT)))


if __name__ == '__main__':
    argv = sys.argv[1:]
    root = os.path.abspath(opt_list(argv, '--root')[0]) if opt_list(argv, '--root') else os.path.join(ROOT, 'work', 'flags2')
    if opt_list(argv, '--editions'): EDITIONS = os.path.abspath(opt_list(argv, '--editions')[0])
    if argv[:1] == ['batches']: batches(argv, root)
    elif argv[:1] == ['merge']: merge(argv, root)
    else: sys.exit('usage: flags_second.py batches [--ed <id> ...] [--skip <id> ...] [--jobs <file>] [--force] [--root <dir>] | '
                   'merge [--ed <id> ...] [--write] [--date YYYY-MM-DD] [--strict] [--show] [--root <dir>] [--editions <dir>]')
