# English translations of the Latin in Kames, *Principles of Equity* (3rd ed., Edinburgh 1778)

Kames writes in English. He quotes the Roman law at length (Justinian's Digest, Code and Institutes: Ulpian, Paulus, Papinian, Celsus, Labeo, Proculus), Bacon's Latin aphorisms on courts of equity (*De augmentis scientiarum*), Voet and the Scottish lawyers, and he uses the Latin terms and maxims of the law of his day ("bona fide", "mala fide", "pari passu", "cessio bonorum", "pluris petitio", "actio quanti minoris", "Nemo debet locupletari aliena jactura", "certantes de damno vitando", "Quod alii per alium non acquiritur obligatio", "extra territorium", "locus contractus"). The Preliminary Discourse of 1767 quotes the Digest on the lex Aquilia. The reader of the edition may not read Latin. You give each passage a plain English translation.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language; BEFORE: the text before it; LATIN: the passage; AFTER: the text after it. A " / " marks a paragraph break of the text.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a name or a word in English: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- Law terms and maxims: give the sense a lawyer would give ("bona fide": "in good faith"; "pari passu": "on an equal footing"; "cessio bonorum": "surrender of goods [to creditors]"; "pluris petitio": "claiming more than is due"; "Nemo debet locupletari aliena jactura": "No one ought to be enriched by another's loss"). A term Kames explains in English right before or after it: translate it all the same, briefly. A term that recurs gets the same translation each time; "in bona fide" and "in mala fide" as Kames uses them mean "in good faith" and "in bad faith".
- Roman law texts: translate the whole passage, the names of the jurists as they stand ("Labeo writes", "Pomponius says"), the sums and the formulas of the will as they stand ("ex besse": "to two thirds", "ex asse": "to the whole estate"). Names of persons in the cases (Titius, Pactumeius Androsthenes) stay as printed.
- A run that mixes English and Latin ("bonae fidei and stricti juris", "bona fide possessor is locupletior"): translate the whole run into English.
- A word that looks misprinted: translate the right reading, and say so in `note`.
- A run that is not Latin (an English phrase, a Scots law term, a name, a book title or a reference used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text, or the note of the unit, names the author or work (e.g. "Digest 9.2.29.3", "Bacon, De augmentis scientiarum 8.3, aphorism 32", "Institutes 2.1.35"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.
