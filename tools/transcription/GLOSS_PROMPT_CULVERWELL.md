# English translations of the Latin, Greek and Hebrew in Culverwell, *A Discourse of the Light of Nature* (1652)

Culverwell writes in English. He quotes Latin authors (Cicero, Seneca, the Schoolmen, Suárez, Grotius), the Greek of the New Testament, Plato, Aristotle and the Stoics, and the Hebrew Bible and the Rabbis, and uses Latin and Greek terms of the Schools. The reader of the edition may read none of these languages. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, and its language; BEFORE: the text before it; LATIN, GREEK or HEBREW: the passage; AFTER: the text after it (Culverwell often Englishes the passage there).

## Each translation

- Translate the passage as it stands into plain, accurate English. A term of the Schools: its usual English sense ("lex aeterna": "the eternal law"). A single word or phrase: its meaning in context. Where the AFTER text gives Culverwell's own English for it, your translation may follow his sense, in modern words.
- The Greek and Hebrew were read from the scans by a machine and may hold wrong letters or accents. Translate the reading you have. If it is plainly a corrupt form of a known word or text, translate what it must be and say so in `note` ("read as ἀσκοί").
- The run was found by script. It may start or end inside a quotation: translate the part you have. It may hold an English word at an edge: translate the foreign words and leave the English out.
- A run that is not Latin, Greek or Hebrew (an English phrase, a list of names, a book title used as a title only): give `"skip": true` and no translation.
- A Hebrew-letter run that is Aramaic or Arabic: translate it and give `"lang": "arc"` or `"lang": "ar"`.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Seneca, Epistle 41"), or the passage is a Bible verse you know (e.g. "Romans 2:14"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip", "lang"}]}`, one per run, `id` copied exactly; `source`, `note`, `skip` and `lang` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
