# English translations of the Latin and Greek in Turnbull, *Observations upon Liberal Education, in All Its Branches* (London 1742)

Turnbull writes in English. He quotes Latin authors at length, most of all the poets in verse (Horace, Persius, Juvenal, Virgil, Tibullus, Lucan) and the prose of Cicero, Seneca, Quintilian, Tacitus and Nepos, in the text and in the notes. A few Greek phrases and words stand in the text, printed without accents or with wrong ones. A few Latin terms stand in English sentences ("caeteris paribus", "viva voce"). The reader of the edition may read neither language. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN or GREEK: the passage; AFTER: the text after it.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a comma, a semicolon or a quotation mark: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- Verse is run on in the text, the lines joined without a space ("rerum,Quid sumus"): translate it as prose. Rows of dashes ("——— ———") mark lines Turnbull leaves out: ignore them.
- Greek is printed without accents and sometimes with wrong letters: read it as the Greek it stands for and translate it. Where the letters do not make sense (for example "πα ουκ"), give the likely reading in `note`.
- A Latin or Greek term glossed in English right before or after it: translate it all the same, briefly.
- A run that is not Latin or Greek (an English phrase, a name, a book title or a reference used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Horace, Epistles I.1", "Cicero, De oratore III"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
