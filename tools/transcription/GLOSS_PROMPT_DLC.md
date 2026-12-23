# English translations of the Latin and Greek in De Lolme, *The Constitution of England* (4th ed., London 1784)

De Lolme writes in English. His notes quote Latin authors (Livy, Cicero, Tacitus, Sallust, Quintilian), the Roman law (the Twelve Tables, the Praetor's edict, the formulas of actions), Magna Charta and English statutes and writs in Latin, and Latin terms of English and Roman law ("durante bene placito", "de medietate linguae", "Actiones legis"). One note has two Greek words. The reader of the edition may not read Latin or Greek. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN (or GREEK): the passage; AFTER: the text after it.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a comma, a semicolon or a quotation mark: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- A run may hold a few English words between Latin terms ("Nobiles and Nobilitas", "decem or octo tales", "Actionis postulationes & editiones, their inficiationes …"): translate the Latin and keep the English as it is.
- A term of law: translate it literally, and add its legal sense in a few words where the literal sense alone would mislead ("durante bene placito": during [the King's] good pleasure, that is, removable at will).
- A Latin term glossed in English right before or after it: translate it all the same, briefly.
- The spelling is that of the print: ae for æ, j for consonant i, accents on ablatives (causâ, totâ). "Tetiam" is De Lolme's form of the Lex Titia.
- Greek: translate the words and give them in Latin letters in `note` (εὖ, eu).
- A run that is not Latin or Greek (an English phrase, a name, a book title or a reference used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Livy, book II, 1"; "Magna Charta, chap. 29"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
