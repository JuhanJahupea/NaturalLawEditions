# Translation check: Pufendorf, De habitu religionis christianae ad vitam civilem (Bremen 1687) vs Of the Nature and Qualification of Religion (London 1698)

Input JSON (one file per batch): a list of items, one per unit:
{"sid": "S.12", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the unit: S.12 = § 12; S.0 = the opening before § 1; Epit = the Epitome, the list of the §§ (Crull's table of contents); App.3 = paragraph 3 of the appendix against Adriaan Houtuyn's Politica contracta generalis. In each pair, "fr" holds one or more LATIN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. The alignment was made by sentence length and can be off by one sentence; judge the meaning across neighbouring pairs before calling something an omission.

The Latin is the first edition (Bremen 1687), transcribed as printed (long s, "q́;" for -que, "qv" for "qu"). The English is Jodocus Crull's translation (London 1698), the text Liberty Fund reprints (2002), as keyed by EEBO-TCP. Crull is a late seventeenth-century translator: archaic spelling and idiom are not problems, and he often expands one Latin sentence into two or adds a doublet ("Power and Authority"). Do not flag a doublet that adds no content. "[?]" in the English marks a letter of the 1698 print that could not be read.

Task: flag only translation problems that matter to an intellectual historian reading Pufendorf in English. Do not flag style, word order, punctuation, archaic idiom, or normal free rendering.

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "semper" dropped; a qualification lost).
- omission: a clause or phrase with content is missing in English.
- addition: the English adds content not in the Latin (an argument, an example, a judgement of Crull's own).
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: religio, cultus divinus, ecclesia, collegium, systema, sacra, sacerdotium, ministerium, clerus, laici, potestas (ecclesiastica, civilis), imperium, summum imperium, jus circa sacra, jus in sacra, jurisdictio, claves, excommunicatio, synodus, concilium, doctor, pastor, episcopus, regnum Christi, civitas, respublica, status naturalis, lex (naturalis, divina positiva, civilis), conscientia, tolerantia, reformatio, haeresis, schisma.
- false friend: an English word whose modern sense misleads (e.g. "civil", "church", "state", "toleration", "reformation", "discipline", "society").

For every flag give:
- sid, k (pair number)
- fr: the exact Latin words concerned, copied from "fr" (short, the problem phrase only)
- en: the exact English words concerned, copied from "en" ("" for an omission)
- type: one of mistranslation, shift, omission, addition, terminology, false friend
- severity: 1 (minor but worth knowing), 2 (changes the sense of the sentence), 3 (changes the doctrine or an argument)
- note: one sentence in plain English giving a literal rendering of the Latin and saying what the English changes.

Most units have no flag. Expect on average well under one flag per unit. Do not invent problems.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/tNNN.json` and an output file `<dir>/out/tNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy phrases exactly: the merge tool keeps only flags whose phrases stand in their pair.

Output per batch: `{"flags": [...], "checked": ["sid", ...]}`. Work through every item. When all batches are done, reply with one line per batch: items, flags by type.
