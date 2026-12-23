# English translations of the Latin and Greek in four occasional writings of Francis Hutcheson (1725 to 1735)

The four texts are in English: three letters on laughter and three letters on Mandeville's *Fable of the Bees* (The Dublin Weekly Journal, 1725 and 1726, reprinted Dublin 1729); the letters between Gilbert Burnet and Hutcheson (London 1735); and Hutcheson's *Considerations on Patronages* (London 1735). Each paper of the journal opens with a motto from a Latin poet (Horace, Juvenal), and the text quotes Latin verse (Lucretius, Juvenal, Horace, Ovid, Virgil), a line of Homer and a phrase of Aristotle, and uses Latin terms ("Sensus communis", "Summum Bonum"). The title page of the Burnet letters carries a motto from Cicero. The reader of the edition may read neither Latin nor Greek. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN or GREEK: the passage; AFTER: the text after it. " / " marks a line or paragraph break of the print.

## Each translation

- Translate the passage as it stands into plain, accurate English. Verse is run on in the text: translate it as prose. A single word or phrase: its meaning in context.
- The text keeps the print's spelling and its misquotations ("Rapias" for Horace's "rapies", "Quibus ipse malis liber es" for Lucretius' "quibus ipse malis careas", "Trahat" for Virgil's "trahit"). Translate what is printed; where it differs from the usual text in a way that changes the sense, say so briefly in `note`.
- The Greek of No 10 is set with the ligature ϗ for καί. Read it as καί.
- A passage may be cut by dashes ("———Quis enim bonus——— Ulla aliena ..."): translate it as one sentence.
- A run that is not Latin or Greek (an English phrase, a name, a book title used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work ("HOR.", "JUV.", "Lucr.", "Cicero de Fin. Bon. & Mal."), in the form "Horace", "Juvenal", "Lucretius", "Cicero, De finibus". Do not add a book or line number the text does not give, and do not guess an author the text does not name.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool, translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
