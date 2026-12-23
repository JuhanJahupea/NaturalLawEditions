# English translations of the Latin, French and Italian in Kames, *Sketches of the History of Man* (3rd ed., Edinburgh 1788)

Kames writes in English. Many passages and notes quote Latin authors (Tacitus, Caesar, Cicero, Livy, Pliny, Vegetius, Petronius, Lucretius, Lucan, Virgil, Horace, Ovid, Plautus, Valerius Maximus, Arnobius, Minucius Felix, Lactantius, the Roman law and the Theodosian Code), French authors (Montesquieu, Rousseau, Buffon, Raynal, Marshal Saxe and others) and one Italian author (Tassoni). There are also Latin terms of law and of the schools ("patria potestas", "versans in illicito", "petitio principii"), and in Reid's account of Aristotle's logic the scholastic mnemonic verses ("Barbara, Celarent ..."). The reader of the edition may not read these languages. You give each passage a plain English translation.

The 1788 edition often adds its own English version after a quotation, in square brackets ("[In English thus: ...]"); you may see it in AFTER. Translate the run all the same, in your own words, and do not copy that version.

## Input (plain text, path given)

RUN blocks, each with: its id, the unit, whether it stands in the text or a note, and its language (Latin, French or Italian); BEFORE: the text before it; then the passage, labelled LATIN, FRENCH or ITALIAN; AFTER: the text after it. " / " marks a paragraph or verse-line break of the text.

## Each translation

- Translate the passage as it stands into plain, accurate English. A run may be part of a longer quotation cut at a comma, a semicolon or a quotation mark: translate the run, using BEFORE and AFTER for the sense, and do not translate text outside it.
- Verse is run on in the text: translate it as prose.
- The text keeps the spelling of 1788 (French "loix", "étoit", "connoître"; Latin "foeminarum", "caeteri"). A misprint you can read through ("impossible est" for "impossibile est"): translate the sense and say so in `note`.
- A Latin term glossed in English right before or after it: translate it all the same, briefly. A run of Latin words joined by English "and" ("prius, simul, motus, and habere"): translate the Latin words.
- The scholastic mnemonic verses: translate the Latin words that carry sense ("dato primae", "grande sonans recitat") and say in `note` that the other words are names of the moods of the syllogism.
- A run that is not Latin, French or Italian (an English phrase, a name, a book title or a reference used as a title only): give `"skip": true` and no translation.
- `source`: only where the BEFORE or AFTER text names the author or work (e.g. "Tacitus, Germania", "Rousseau, Emile, liv. 5"); otherwise leave it out. Do not guess.
- `note`: a doubtful reading, briefly.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/gNNN.txt` and an output file `<dir>/out/gNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), translate every run, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"glosses": [{"id", "translation", "source", "note", "skip"}]}`, one per run, `id` copied exactly; `source`, `note` and `skip` only where needed. When all batches are done, reply with one line per batch: runs, translated, skipped.

The main session then merges the translations: `python3 tools/transcription/sys_gloss.py merge work/kames_sketches/gloss <date> --ed kames-sketches-1788`, and reruns the converter.
