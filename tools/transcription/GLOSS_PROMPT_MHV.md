# English translations of the Latin in Millar, *An Historical View of the English Government* (London 1803)

Millar writes in English. His notes quote the Latin of his sources: Caesar and Tacitus on the Germans, Bede, the Saxon and Norman
chroniclers (William of Malmesbury, Orderic Vitalis, Ingulphus, the Historia Eliensis), the Saxon and Norman laws and charters
(Wilkins, Spelman, Du Cange), Fortescue's *De laudibus legum Angliae*, Cicero, Sallust, Virgil. The text uses a few Latin terms of
English law and history ("aula regis", "pares curiae", "viva voce"). The Latin of the charters and chroniclers is medieval and
sometimes garbled in the print. The reader of the edition may not read Latin. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it;
LATIN (or GREEK): the passage; AFTER: the text after it.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a comma, a
  semicolon or a quotation mark: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- Verse is run on in the text: translate it as prose.
- A Latin term of law or history: translate it briefly ("aula regis": "the king's court"; "pares curiae": "peers of the court").
  The same term comes back many times; give it the same translation each time.
- Medieval Latin and misprints ("antem" for "autem", "tennis" for "tenuis"): translate what is meant, and name the misprint in
  `note`.
- A run cut short of a word that completes it: translate the run with the word AFTER gives, and say so in `note`.
- A run that is not Latin or Greek to translate (an English phrase, a name, a place, a book title or a reference used as a title
  only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Tacitus, Germania 11"); otherwise leave it out.
  Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each
batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the
output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you
wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`,
`note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.

When the outputs are in: if the text was corrected after the batches were made, `python3 -I tools/transcription/mhv_gloss_align.py
<copy of the old text.json> work/millar_view/gloss`; then `python3 tools/transcription/sys_gloss.py merge work/millar_view/gloss
<date> --ed millar-historical-view-1803`, `python3 -I tools/transcription/mhv_gloss_align.py --notes`, and
`python3 convert_millar_view.py ../work/millar_view/data.json` (from `tools/`) to add the layer to `edition.json`.
