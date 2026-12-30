# English translations of the French in De Lolme, *The Constitution of England* (London 1784)

De Lolme writes in English. A few passages are in French: formulas of the English Parliament in Law French ("le Roy le veut"), a declaration of the nobility under Richard II from the Rolls of Parliament, a term of French law, and quotations from Mezeray and Mme de Sévigné. The reader of the edition may not read French. You give each passage a plain English translation, unless De Lolme translates it himself.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note; BEFORE: the text before it; FRENCH: the passage; AFTER: the text after it.

## Each run

- If BEFORE or AFTER gives the passage in English (a translation of it, "viz. ...", a quotation in English of the same words, or a paraphrase that renders it in full), give `"skip": true` and no translation. A short explanation of the sense ("which is a mild way of giving a refusal") is not a translation: translate the run.
- Otherwise translate the passage as it stands into plain, accurate English. Law French is the French of the English courts and Parliament: translate it literally, and add its sense in a few words where the literal sense alone would mislead.
- The spelling is that of the print (old French: "Roy", "étoit", "Seignior"). Do not correct it.
- `source`: only where BEFORE or AFTER names the author or the record (e.g. "Mezeray"; "Rolls of Parliament, 2 Richard II"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Read the input file with the Read tool. Write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When done, reply with one line: runs, translated, skipped.
