# English translations of the Latin and Greek in Hutcheson, *A System of Moral Philosophy* (1755)

Hutcheson writes in English. His text and notes quote Latin authors (Cicero, Horace, Juvenal, Lucretius), Roman law (maxims, the names of actions and contracts) and Greek authors (Aristotle, Homer), and use Latin and Greek terms. The reader of the edition may read neither language. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN or GREEK: the passage; AFTER: the text after it (Hutcheson sometimes explains the term there).

## Each translation

- Translate the passage as it stands into plain, accurate English. A term of Roman law: its usual English sense ("actio de damno infecto": "the action for threatened damage"). A single word or phrase: its meaning in context.
- The run was found by script. It may start or end inside a quotation: translate the part you have. It may hold an English word at an edge ("maxim, Impossibilium ..."): translate the Latin and leave the English out.
- A run that is not Latin or Greek (an English phrase, a name, a book title used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Cicero, De finibus III"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
