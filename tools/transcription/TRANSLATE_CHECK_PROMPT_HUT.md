# Translation check: Hutcheson, Philosophiae moralis institutio compendiaria (Glasgow 1745) vs A Short Introduction to Moral Philosophy (Glasgow 1747)

Input JSON (one file per batch): a list of items, one per unit:
{"sid": "II.4.3", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the unit: II.4.3 = Liber II, Caput IV, section III; Praef.1 to Praef.5 = the paragraphs of the preface; Mot = the mottos (Greek, with the English versions). In each pair, "fr" holds one or more LATIN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. The alignment was made by sentence length and can be off by one sentence; judge the meaning across neighbouring pairs before calling something an omission.

The Latin is the second edition (1745) in Luigi Turco's text (Liberty Fund 2007). The English is the anonymous translation printed by Foulis in 1747, in Turco's text. The 1747 translator renders freely: he expands, adds a clause or an example, drops a phrase, and sometimes follows the 1742 Latin. Flag a free rendering only where it changes the sense.

Task: flag only translation problems that matter to an intellectual historian reading Hutcheson in English. Do not flag style, word order, punctuation, eighteenth-century spelling ("publick", "shew"), or normal free rendering.

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "semper" dropped; a qualification lost).
- omission: a clause or phrase with content is missing in English.
- addition: the English adds content not in the Latin.
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: sensus (internus, moralis, honesti, decori), conscientia, affectus, appetitus, cupiditas, benevolentia, amor, honestum, decorum, utile, virtus, vitium, laus, felicitas, summum bonum; officium, obligatio, jus (perfectum, imperfectum, externum, adventitium), lex, lex naturae, jus naturae, jus gentium, jus civile; dominium, proprietas, occupatio, pactum, contractus, promissum, foedus; civitas, respublica, imperium (summum), majestas; poena, injuria, damnum, bellum.
- false friend: an English word whose modern sense misleads (e.g. "honest", "commerce", "humanity", "constitution", "civil", "economic", "moral").

For every flag give:
- sid, k (pair number)
- fr: the exact Latin words concerned, copied from "fr" (short, the problem phrase only)
- en: the exact English words concerned, copied from "en" ("" for an omission)
- type: one of mistranslation, shift, omission, addition, terminology, false friend
- severity: 1 (minor but worth knowing), 2 (changes the sense of the sentence), 3 (changes the doctrine or an argument)
- note: one sentence in plain English giving a literal rendering of the Latin and saying what the English changes.

Most sections have no flag. Expect on average under one flag per section. Do not invent problems.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/tNNN.json` and an output file `<dir>/out/tNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy phrases exactly: the merge tool keeps only flags whose phrases stand in their pair.

Output per batch: `{"flags": [...], "checked": ["sid", ...]}`. Work through every item. When all batches are done, reply with one line per batch: items, flags by type.
