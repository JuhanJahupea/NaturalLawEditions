# English translations of the Greek in six essays of Christian Thomasius (1697–1725)

Thomasius's essays are in Latin (An haeresis sit crimen?, 1697; De crimine magiae, 1701) or in German (the Mittel-Dingen of 1705, the Handel on church attendance of 1725, the Handel on a Christian prince in religious matters of 1724). He uses a few Greek words of the New Testament and the Church Fathers (γνησίως, διαθήκη, ὑπόστασις and others) and quotes a few passages; he sometimes explains them in Latin or German. The reader of the edition may read Latin or German but not Greek. You give each Greek passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit and whether it stands in the text or a note; BEFORE: the Latin or German before it (often the author's name); GREEK: the passage, as transcribed from the print; AFTER: the text after it (often a Latin or German version, which helps you).

## Each translation

- Translate the Greek as it stands into plain, accurate English. Where a Latin or German version follows, use it to check your sense, but translate the Greek, not the Latin or German.
- A run may be a single word: give its meaning in context.
- A run may be part of a quotation cut by a Latin word ("inquit"): translate the part you have.
- The transcription has errors (a wrong accent, a misread letter). Translate the evident sense; where a reading is doubtful, say so in `note`.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Hebrews 11:1"); otherwise leave it out. Do not guess.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note"}]}`, one per run, `id` copied exactly; `source` and `note` only where needed. When all batches are done, reply with one line per batch: runs, translated.
