# English translations of the Latin, French and Italian in Kames, *Elements of Criticism* (6th ed., Edinburgh 1785)

Kames writes in English. He quotes much verse and some prose as examples of good and bad writing: in Latin (Virgil, Horace, Lucretius, Ovid, Lucan, Catullus, Martial, Terence, Plautus, Cicero, Livy, Tacitus, Quintilian, Strada), in French (Corneille, Racine, Molière, Boileau, Fénelon, Montesquieu, Rousseau, the epigrams of Maynard and Malleville), and in Italian (Tasso, Guarini's *Pastor Fido*, Berni, Metastasio). Chapter XVIII on versification gives Latin and French lines as examples of metre, with marks of the pauses ("‖", "|") and of long or stressed syllables (â, ô, û). The reader of the edition may not read these languages. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN, FRENCH or ITALIAN: the passage; AFTER: the text after it. A " / " marks a line break of the text: a new line of verse, or a new speech in a play.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a name, a reference or a word in English: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- Verse is set line by line: translate it as prose, in order. A long speech or scene is translated in full, as one translation. Keep the speakers' names as printed, followed by a colon ("Elvire: ...", "Corisca: ...").
- Ignore the pause marks "‖" and "|" and the accents of metre: translate the words. A word divided by a pause mark ("com | mota") is one word.
- Old spellings are those of the print ("oue" and "inuiti" for "ove" and "invita", "sai", "connoît", "toûjours", "medicin"): translate the right sense. A word that looks misprinted: translate the right reading, and say so in `note`.
- A run whose language is not the one named (an Italian line marked French): translate it all the same, and say so in `note`.
- A run that is not Latin, French or Italian (English verse, a name, a title or a reference used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Virgil, Aeneid 4.158", "Racine, Phèdre 5.6", "Tasso, Gerusalemme liberata 7.55"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
