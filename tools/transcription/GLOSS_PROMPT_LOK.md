# English translations of the Latin and French in Locke, *Two Treatises of Government* (London 1764)

Locke writes in English. A few places quote Latin (the motto of the title page, Cicero's "Salus populi suprema lex", Grotius as Filmer quotes him, Juvenal, Horace, Ovid) or use Latin and French phrases ("jure divino", "arcana imperii", "en passant"). The reader of the edition may not read Latin. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN or FRENCH: the passage; AFTER: the text after it.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer sentence: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- Verse is run on in the text (a colon or comma with no space after it marks the end of a verse line): translate it as prose.
- A Latin phrase Locke explains in English right before or after it: translate it all the same, briefly.
- `source`: the author and work, where BEFORE or AFTER names them (e.g. "Juvenal, Satires 3"), or where the passage is a well-known quotation you can name with certainty (e.g. "Cicero, De legibus 3.8"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message names the input file `<dir>/in/g001.txt` and the output file `<dir>/out/g001.json`. Read the input file with the Read tool, translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed (`skip: true` for a run that is not Latin or French). When done, reply with one line: runs, translated, skipped.
