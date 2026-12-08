# Translation check: Pufendorf, De officio hominis et civis (Lund 1673) vs Andrew Tooke's English, The Whole Duty of Man (1691; fourth edition, London 1716)

Input JSON (one file per batch): a list of items, one per §:
{"sid": "I.5.3", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the § (I.5.3 = Liber I, caput 5, § 3; Praef = the preface). In each pair, "fr" holds one or more LATIN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. An empty "en" or "fr" means the aligner found no counterpart. The alignment was made by sentence length and can be off by one sentence; judge the meaning across neighbouring pairs before calling something an omission.

The Latin is the first edition, Lund 1673; the transcription keeps its spelling (deniq;, &, æ) and the printed "§. 3." at the head of each §, which the English drops. The English of 1716 follows a later text: Pufendorf revised De officio after 1673, and the 1716 edition takes the order of Barbeyrac's French (1707), which inserts I.5 §§ 3-9 from the De jure naturae et gentium; those English §§ stand unaligned and are not in the input. Where the English has content the 1673 Latin lacks, or lacks content the 1673 Latin has, flag it as addition or omission and say in the note that it may come from the later text.

Task: flag only translation problems that matter to an intellectual historian reading Pufendorf in English. Do not flag style, word order, punctuation, spelling, or normal free rendering. Tooke paraphrases freely; flag a free rendering only where it changes the sense.

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "semper" dropped; a qualification lost).
- omission: a clause or phrase with content is missing in English.
- addition: the English adds content not in the Latin.
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: jus / lex; jus naturale, lex naturalis, jus gentium, jus civile; obligatio, officium, debitum; jus perfectum / imperfectum; imperium, potestas, summum imperium, majestas; civitas, respublica, societas civilis; pactum, conventio, contractus, promissum; socialitas, socialis vita; imputatio; actio moralis, entia moralia, persona moralis; status naturalis; libertas; conscientia; dominium, proprietas; sanctio, poena; honestum, decorum, utile; humanitas; religio.
- false friend: an English word whose 17th- or 18th-century or modern sense misleads (e.g. "honest", "commerce", "humanity", "constitution", "civil", "politick").

For every flag give:
- sid, k (pair number)
- fr: the exact Latin words concerned, copied from "fr" (short, the problem phrase only)
- en: the exact English words concerned, copied from "en" ("" for an omission)
- type: one of mistranslation, shift, omission, addition, terminology, false friend
- severity: 1 (minor but worth knowing), 2 (changes the sense of the sentence), 3 (changes the doctrine or an argument)
- note: one sentence in plain English giving a literal rendering of the Latin and saying what the English changes.

Most §§ have no flag. Expect on average under one flag per §. Do not invent problems.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/tNNN.json` and an output file `<dir>/out/tNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy phrases exactly: the merge tool keeps only flags whose phrases stand in their pair.

Output per batch: `{"flags": [...], "checked": ["sid", ...]}`. Work through every item. When all batches are done, reply with one line per batch: items, flags by type.
