# English translations of the Latin and Greek in Hobbes, *Leviathan* (London 1651)

Hobbes writes in English. He gives Latin and Greek words for the terms he defines ("which the Latines call Sagacitas, and Solertia"; "The Greeks have but one word λόγος"), Latin phrases of the schools and the law ("Meritum congrui", "Responsa Prudentum"), a few Latin quotations (Virgil, the Vulgate, Bellarmine's titles) and the Latin of the engraved title page. The reader of the edition may not read Latin or Greek. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN or GREEK: the passage; AFTER: the text after it. " / " marks a line or paragraph break.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a comma or a semicolon, or may take in an English word or two beside the Latin ("Latine, Credo", "transferre the Militia"): translate the Latin and Greek words of the run, using BEFORE and AFTER for the sense; leave the English words out of the translation.
- Hobbes often gives the sense himself, right before or after: translate all the same, briefly, in the sense he uses.
- The spelling is that of 1651 (u for v, æ, accents such as "gratiâ"). The keyed text may have a slip ("postestas" for "potestas"): translate what is meant and say so in `note`.
- Verse is run on in the text: translate it as prose.
- A run that is not Latin or Greek (an English phrase, a name, a book title used as a title only): give `"skip": true` and no translation. A book title that a reader may want to understand ("De Summo Pontifice"): translate it.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Virgil", "Job 41.24", "Cicero"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
