# Translation check: Pufendorf (Severinus de Monzambano), De statu imperii Germanici (1667) vs The Present State of Germany (London 1690/1696)

Input JSON (one file per batch): a list of items, one per unit:
{"sid": "V.12", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the unit: V.12 = chapter V, § 12. In each pair, "fr" holds one or more LATIN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. The alignment was made by sentence length and can be off by one sentence; judge the meaning across neighbouring pairs before calling something an omission. "<163>" in the English is a page break of the 1696 print: ignore it.

The Latin is a printing of 1667 with the imprint "Veronae, apud Franciscum Giulium", transcribed as printed (accents, "ę", tildes such as "Nã" for "Nam", "ij", "Vv" for W in German names). The English is Edmund Bohun's translation (London 1690, reissued 1696), the text Liberty Fund reprints (ed. Michael J. Seidler, 2007), without Seidler's notes and bracketed corrections. Bohun is a late seventeenth-century translator: archaic spelling and idiom are not problems; he often expands one Latin sentence into two or adds doublets ("Power and Authority"). He sometimes adds a clause or a sentence of his own. Do not flag a doublet that adds no content.

Task: flag only translation problems that matter to an intellectual historian reading Pufendorf in English. Do not flag style, word order, punctuation, archaic idiom, spelling of names, or normal free rendering.

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "fere" dropped; a qualification lost; irony read as a plain statement).
- omission: a clause or phrase with content is missing in English.
- addition: the English adds content not in the Latin (an argument, an example, a judgement of Bohun's own).
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: status (the state of the Empire, its constitution, or an Estate), status imperii, ordines, respublica, civitas, imperium, summum imperium, majestas, superioritas, jus territoriale, regnum, monarchia (limitata), aristocratia, systema, foedus, respublica irregularis, corpus irregulare, monstrum, princeps, electores, capitulatio, comitia, recessus, camera (imperialis), consilium aulicum, feudum, vasallus, dominium, libertas (Germanica), ratio status, religio, sacra, jus reformandi, pax (Westphalica), instrumentum pacis.
- false friend: an English word whose modern sense misleads (e.g. "state", "estates", "constitution", "commonwealth", "league", "civil", "government", "sovereign", "prince").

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
