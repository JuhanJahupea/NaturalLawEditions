# Translation check: Thomasius, Institutiones jurisprudentiae divinae (Frankfurt and Leipzig 1688) vs Institutes of Divine Jurisprudence (Ahnert, 2011)

Input JSON (one file per batch): a list of items, one per unit:
{"sid": "II.4.3", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the unit: Diss.12 = Dissertatio prooemialis, § 12; I.1.75 = Liber I, Caput I, § 75; Tit2 and Tit3 = the mottoes of Books II and III; Ded3 = the dedication of Book III. In each pair, "fr" holds one or more LATIN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. The alignment was made by sentence length and can be off by one sentence; judge the meaning across neighbouring pairs before calling something an omission.

The Latin is the first edition (1688), transcribed from the print: it keeps the spelling ("qv" for "qu", accents such as "à", "verò", "quàm") and has a few misprints. The English is Thomas Ahnert's modern translation (Liberty Fund, 2011), made from the 1688 text and checked against the edition of 1730. Ahnert sometimes follows a later edition and says so in a note (as at I.1.75); his notes are not given here. He renders closely; bracketed words in the English are his additions for sense.

Task: flag only translation problems that matter to an intellectual historian reading Thomasius in English. Do not flag style, word order, punctuation, modern idiom, or normal free rendering.

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "semper" dropped; a qualification lost).
- omission: a clause or phrase with content is missing in English.
- addition: the English adds content not in the Latin (beyond Ahnert's bracketed glosses).
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: jus naturale, jus divinum positivum universale, jus gentium, jus civile, lex, norma, obligatio, officium, imperium, consilium, pactum, promissum; justitia (universalis, particularis), honestum, decorum, aequitas; ratio recta, intellectus, voluntas, conscientia, imputatio, actio moralis, persona moralis, status, entia moralia; dominium, proprietas, occupatio; socialitas, pax, bellum, poena; Deus, numen, revelatio, Scriptura sacra.
- false friend: an English word whose modern sense misleads (e.g. "honest", "civil", "economic", "constitution", "moral").

For every flag give:
- sid, k (pair number)
- fr: the exact Latin words concerned, copied from "fr" (short, the problem phrase only)
- en: the exact English words concerned, copied from "en" ("" for an omission)
- type: one of mistranslation, shift, omission, addition, terminology, false friend
- severity: 1 (minor but worth knowing), 2 (changes the sense of the sentence), 3 (changes the doctrine or an argument)
- note: one sentence in plain English giving a literal rendering of the Latin and saying what the English changes.

Most sections have no flag. Expect on average well under one flag per section. Do not invent problems.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/tNNN.json` and an output file `<dir>/out/tNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy phrases exactly: the merge tool keeps only flags whose phrases stand in their pair.

Output per batch: `{"flags": [...], "checked": ["sid", ...]}`. Work through every item. When all batches are done, reply with one line per batch: items, flags by type.
