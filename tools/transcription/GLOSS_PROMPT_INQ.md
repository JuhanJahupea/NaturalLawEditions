# English translations of the Latin and Greek in Hutcheson, *An Inquiry into the Original of our Ideas of Beauty and Virtue* (1726)

Hutcheson writes in English. His title page has a motto from Cicero; his text quotes Horace, Virgil and Homer, the maxims of the schools (Descartes, the principle of contradiction) and a few Latin and Greek terms. The reader of the edition may read neither language. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN or GREEK: the passage; AFTER: the text after it (Hutcheson sometimes explains the term there).

## Each translation

- Translate the passage as it stands into plain, accurate English. A term of the schools: its usual English sense ("Conatus ad motum": "a tendency to motion"). A single word or phrase: its meaning in context.
- The runs were chosen by hand and hold whole quotations. Verse is run on in the text: translate it as prose.
- A run that is not Latin or Greek (an English phrase, a name, a book title used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Horace, Satires II.6"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
