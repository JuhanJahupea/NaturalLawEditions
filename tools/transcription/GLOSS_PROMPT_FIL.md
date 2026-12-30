# English translations of the Latin and Greek in Filmer, *Patriarcha* (London 1680)

Filmer writes in English. He quotes Aristotle and the Greek of the New Testament in Greek, the canonists, Bracton and the records of Parliament in Latin, and uses Latin terms of law and of the schools ("Arcana Imperii", "individuum vagum"). The reader of the edition may not read Latin or Greek. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN or GREEK: the passage; AFTER: the text after it. " / " is a paragraph break.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a comma or a name: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- Filmer often gives his own English right before or after: translate the passage all the same, briefly, in your own words.
- A run cut short of a word that completes it ("apud" before "Scotos"): translate the run with the word AFTER gives, and say so in `note`.
- A run that is not Latin or Greek (an English phrase, a name, a book title or a reference used as a title only), or a term that has become English ("Magna Charta"): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Aristotle, Politics III.16"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
