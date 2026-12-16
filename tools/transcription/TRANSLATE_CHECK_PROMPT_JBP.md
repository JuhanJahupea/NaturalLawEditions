# Translation check: Grotius, De iure belli ac pacis (Amsterdam 1646) vs The Rights of War and Peace (London 1738)

Input JSON (one file per batch): a list of items, one per §:
{"sid": "II.20.6", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the § (II.20.6 = Liber II, caput 20, § 6; Prol.11 = Prolegomena § 11; Ded = the dedication). In each pair, "fr" holds one or more LATIN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. An empty "en" or "fr" means the aligner found no counterpart. The alignment was made by sentence length and can be off by one sentence; judge the meaning across neighbouring pairs before calling something an omission.

The Latin is Grotius's last text, Amsterdam 1646; the transcription keeps its spelling (æ, &, quum) and the printed numeral at the head of each §. A "*" in the Latin marks one of Grotius's annotations; the annotations are not in the input. The English of 1738 was translated from Jean Barbeyrac's French (1724), not from the Latin: it follows Barbeyrac's renderings, and Barbeyrac moved many of Grotius's quotations of ancient authors (Greek and Latin) from the text into his notes, which are not in the input. Do not flag a missing quotation, a missing Greek passage, a missing list of authorities or a missing reference: flag an omission only where an argument, a condition or a claim of Grotius's own is missing. Where the English changes the sense in a way that looks like Barbeyrac's reading, say so in the note.

Task: flag only translation problems that matter to an intellectual historian reading Grotius in English. Do not flag style, word order, punctuation, spelling, or normal free rendering. The 1738 English paraphrases; flag a free rendering only where it changes the sense.

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "semper" dropped; a qualification lost).
- omission: a clause with argument content is missing in English (not a quotation; see above).
- addition: the English adds content not in the Latin (often Barbeyrac's explanation).
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: jus (as a moral quality or faculty of a person, as law, as what is just); facultas, aptitudo, qualitas moralis; jus naturale, jus gentium, jus voluntarium, jus divinum, jus civile; justum, licitum, honestum, debitum; justitia expletrix / attributrix; jus perfectum / imperfectum; appetitus societatis, socialitas; bellum publicum, privatum, solenne; summa potestas, imperium, majestas; civitas, populus, respublica; dominium, proprietas, possessio, occupatio; pactum, promissum, fides, conventio, fœdus, sponsio; pœna, culpa, dolus; consensus gentium; utilitas.
- false friend: an English word whose 18th-century or modern sense misleads (e.g. "honest", "commerce", "humanity", "constitution", "civil", "politick", "property").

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
