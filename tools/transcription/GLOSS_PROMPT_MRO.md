# English translations of the Latin, French and Greek in Millar, *The Origin of the Distinction of Ranks* (4th ed., Edinburgh 1806)

Millar writes in English. His notes quote Latin authors (Tacitus's Germania, Caesar's Gallic War, Lucan, Ovid, Juvenal, Horace,
Plautus, Suetonius), Roman and early medieval law (the Digest, the Twelve Tables, the Burgundian and Salic laws, the formulas of
Marculf, church councils), French travel books and historians (Lafitau, the Histoire générale des voyages, Velly, Boulainvilliers,
an old French chronicle in the spelling of its time), and two passages of Greek (Herodotus, Aristotle, Homer). John Craig's Account
of Millar uses a Latin term or two. The reader of the edition may not read these languages. You give each passage a plain English
translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; then
LATIN:, FRENCH: or GREEK: the passage; AFTER: the text after it.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation that Millar breaks with
  his own words ("says Tacitus", "says he") or with a dash: translate the run, using BEFORE and AFTER for the sense, and do not
  translate text outside it.
- Verse is run on in the text, with " / " or with no space between lines ("moresIntulit"): translate it as prose.
- A Latin term in the English text ("Patria Potestas", "actio furti", "Obtorto collo"): translate it all the same, briefly.
- Old French ("diray", "ouy", "celluy", "estoit") and the spelling of French books of the time ("paroît", "avoit", "loix"): translate
  the sense; do not report the spelling.
- The Greek is printed without some accents and with a few odd letters: translate the sense, and say in `note` where a reading is
  doubtful.
- A run that is not Latin, French or Greek to translate (an English phrase, a name, a book title or a reference used as a title
  only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Tacitus, Germania 19"); otherwise leave it out. Do
  not guess.
- `note`: a doubtful reading, briefly (for example a word the print or the transcription seems to have wrong, such as "conditio
  furtiva" for the Roman "condictio furtiva").

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each
batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the
output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you
wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`,
`note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
