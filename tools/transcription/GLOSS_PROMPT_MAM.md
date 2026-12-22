# English translations of the Latin and Greek in Hutcheson and Moor's translation of *The Meditations of the Emperor Marcus Aurelius Antoninus* (Glasgow 1742)

The book is in English. The translators' notes quote Latin poets and prose writers (Virgil, Horace, Persius, Lucan, Juvenal, Cicero) and give a few Greek words of Marcus's text (συμβαίνειν, φιλει, Φιλειν, Φιλια). The reader of the edition may not read Latin or Greek. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN or GREEK: the passage; AFTER: the text after it.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a comma, a semicolon or a quotation mark: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- Verse is run on in the text, its lines divided by " / ": translate it as prose.
- A Greek word the note explains ("φιλει in Greek as amat in Latin for solet"): give its plain meaning and the sense the note gives it, briefly.
- A run that is not Latin or Greek (an English phrase, a name, a book title or a reference used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Virgil, Georgics IV.220", "Persius, Satire 2", "Lucan, book IX"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
