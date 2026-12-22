# English translations of the Latin in Kames, *Essays on the Principles of Morality and Natural Religion* (3rd ed., Edinburgh 1779)

Kames writes in English. A few notes and passages quote Latin authors (Livy, Terence, Cicero, Horace, Petronius, Lucretius) and a few Latin terms of the schools ("vis inertiae", "ignava ratio"). The reader of the edition may not read Latin. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN: the passage; AFTER: the text after it.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a comma, a semicolon or a quotation mark: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- Verse is run on in the text: translate it as prose.
- A Latin term glossed in English right before or after it: translate it all the same, briefly. A run cut short of a word that completes it ("cogito, ergo" before "sum"): translate the run with the word AFTER gives, and say so in `note`.
- A run that is not Latin (an English phrase, a name, a book title or a reference used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Cicero, De officiis I.4"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
