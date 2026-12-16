# Translation check: Grotius, De jure praedae commentarius (1604–1605) vs Commentary on the Law of Prize and Booty (2006); Mare liberum (1609) vs The Free Sea (Hakluyt, 2004)

Input JSON (one file per batch): a list of items, one per unit:
{"sid": "XII.3", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the unit: XII.3 = Caput XII, ¶ 3 (the edition's paragraph numbers); Ded.4 = the dedication; App.2 = the appendix of Mare liberum. In each pair, "fr" holds one or more LATIN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. The alignment was made by sentence length and can be off by one sentence; judge the meaning across neighbouring pairs before calling something an omission.

The batch says which work it holds.
- De jure praedae: the Latin is H. G. Hamaker's print of Grotius's manuscript (The Hague 1868). The English is Gwladys L. Williams's translation (1950) of the manuscript, revised by Martine Julia van Ittersum (Liberty Fund, 2006). Williams translated from the manuscript, not from Hamaker; where the manuscript has a reading Hamaker lacks, the English may follow it. Square brackets in the English are the editors' additions for sense.
- Mare liberum: the Latin is the first edition (Leiden 1609), with its errata applied. The English is Richard Hakluyt's translation (about 1609–1616), edited by David Armitage (Liberty Fund, 2004). Hakluyt is an early seventeenth-century translator: archaic spelling and idiom are not problems. Where Hakluyt follows the uncorrected first printing (as at III.2, "interpreters affirmed" for the erratum "intrepide affirmarunt"), flag it as mistranslation with a note that says so.

Task: flag only translation problems that matter to an intellectual historian reading Grotius in English. Do not flag style, word order, punctuation, modern or archaic idiom, or normal free rendering.

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "semper" dropped; a qualification lost).
- omission: a clause or phrase with content is missing in English.
- addition: the English adds content not in the Latin (beyond the editors' bracketed words).
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: ius naturae, ius gentium (primarium, secundarium), ius civile, lex, regula, dominium, proprietas, possessio, occupatio, usus, communis, res nullius, publicus; bellum (iustum, publicum, privatum), praeda, hostis, poena, causa, iurisdictio, imperium, respublica, civitas, subditi; libertas, commercium, navigatio, mare, oceanus; fides, pactum, contractus; aequitas, iustitia.
- false friend: an English word whose modern sense misleads (e.g. "civil", "public", "commerce", "liberty", "nation").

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
