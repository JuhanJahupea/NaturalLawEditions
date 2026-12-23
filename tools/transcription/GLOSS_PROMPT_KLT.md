# English translations of the Latin and French in Kames, *Historical Law-Tracts* (4th ed., Edinburgh 1792)

Kames writes in English. He quotes the Roman law (Justinian's Digest, Code and Institutes), Tacitus and Caesar on the Germans and the Gauls, Cicero, Virgil, Horace and Lucan, Bacon's Latin, English and Scottish law books and statutes, and the Latin terms and maxims of the law of his day ("bona fide", "eadem persona cum defuncto", "Quod mortuus sasit vivum", "Capias ad satisfaciendum"). The Appendix prints Scottish charters, a notarial instrument, an indenture of 1326, a royal confirmation and two letters of apprising in medieval Latin. One passage of Tract I is French: Racine, *Andromaque*. The reader of the edition may not read Latin or French. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN (or FRENCH): the passage; AFTER: the text after it. A " / " marks a line break of the text: a new line of verse, or a new line of a document.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a name or a word in English: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- Verse is set line by line: translate it as prose.
- Law terms and maxims: give the sense a lawyer would give ("bona fide": "in good faith"; "eadem persona cum defuncto": "the same person as the deceased"; "Capias ad satisfaciendum": "that you take [him] to satisfy [the debt]", the name of a writ). A term Kames explains in English right before or after it: translate it all the same, briefly. A term that recurs gets the same translation each time.
- Medieval Latin of the charters and writs: its spellings are those of the documents ("e" for "ae", "michi", "presint", "haeredes" and "heredes", abbreviations such as "dilect.", "Com.", "fact.", "tenen. et haben."). Translate the abbreviations in full where the sense is plain. Keep the names of persons and places as printed ("Willielmus de Lindesay", "Selkrig"); sums as printed ("L. 10", "20 merks", "centum solidos": "a hundred shillings"). Translate a long document in full, in order, as one translation.
- A word that looks misprinted: translate the right reading, and say so in `note`.
- A run that is not Latin or French (an English phrase, a Scots phrase, a name, a book title or a reference used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Tacitus, Germania 21", "Digest 5.1.73", "Horace, Odes 1.28"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
