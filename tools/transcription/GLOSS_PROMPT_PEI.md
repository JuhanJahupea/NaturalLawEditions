# English translations of the Latin and French in Pufendorf's Einleitung zu der Historie (1682)

Samuel Pufendorf's *Einleitung zu der Historie der vornehmsten Reiche und Staaten* (Frankfurt am Main 1682) is a German history of the states of Europe. The print sets foreign words in roman type among the German. Most are names, titles and loanwords. Some are Latin or French phrases and sayings: a legal term ("jus contradicendi"), a maxim ("qui dat jus ad finem, dat jus ad media"), a quoted saying ("Vita Conradini, mors Caroli; Mors Conradini, vita Caroli"), a political phrase ("par raison d'Etat", "en souverain"). The reader of the edition may read German but not Latin or French. You give each such passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, and the language the script guessed (Latin or French); BEFORE: the German before it; LATIN or FRENCH: the passage, as printed (long s as s, line-end hyphens joined); AFTER: the German after it.

## Each translation

- Translate the passage as it stands into plain, accurate English, in the sense the German context gives it.
- A run may be a phrase inside a German sentence ("die Monarchiam Europæ"): translate the phrase, not the German around it. Latin case endings follow the German construction; give the plain sense ("Monarchiam Europæ, universale monopolium" → "the monarchy of Europe, a universal monopoly").
- A run may be cut short by the German around it, or mix a foreign word with a German one ("Religion disponi", "positive Disposition"): translate what you have.
- The guessed language may be wrong. Some passages are Spanish, Portuguese or Italian ("El Rey D. Denys, qui fiz …"). Give the right ISO 639-1 code in `lang` where it differs from the guess (`la`, `fr`, `es`, `pt`, `it`, `nl`).
- `skip: true` with no translation for a run that needs none: a name, a list of place names, a title, or a loanword the German uses as German ("alliance", "dessein", "premier Ministre", "Havre de grace").
- The transcription has errors ("fraxerunt", "matrimoniorũ" for "matrimoniorum", "souve rain"). Translate the evident sense. Where a reading is doubtful, or the Latin is deliberately bad (Vargas's "Hæretici fraxerunt templa …" is a famous piece of bad Latin), say so in `note`.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Philipp Melanchthon"; "Antonius Vargas"); otherwise leave it out. Do not guess.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "lang", "skip"}]}`, one per run, `id` copied exactly; `source`, `note`, `lang` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
