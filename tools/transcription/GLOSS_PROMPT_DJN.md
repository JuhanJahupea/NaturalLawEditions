# English translations of the Greek in Pufendorf, De jure naturae et gentium (Amsterdam 1688)

Pufendorf quotes Greek authors often: Aristotle, Plato, Plutarch, the tragedians, Homer, Hesiod, the Greek Fathers, the New Testament and the Byzantine law books. He usually gives a Latin version after the quotation, and sometimes explains a single Greek word in Latin. A few marks of doubt in square brackets stand where the print is blotted. The reader of the edition may read Latin but not Greek. You give each Greek passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id and the unit (II.4.12 = Book II, chapter 4, § 12); BEFORE: the Latin before it (often the author's name and work); GREEK: the passage, as transcribed from the 1688 print; AFTER: the text after it (often a Latin version, which helps you).

## Each translation

- Translate the Greek as it stands into plain, accurate English. Where a Latin version follows, use it to check your sense, but translate the Greek, not the Latin.
- A run may be a single word: give its meaning in context.
- A run may be part of a quotation cut by a Latin word ("inquit", "&"): translate the part you have.
- The transcription has errors (a wrong accent, a broken ligature, a misread letter). Translate the evident sense; where a reading is doubtful, say so in `note`, and give the reading you think the print intends.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Sophocles, Antigone"); otherwise leave it out. Do not guess.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note"}]}`, one per run, `id` copied exactly; `source` and `note` only where needed. When all batches are done, reply with one line per batch: runs, translated.
