# Translation check: Cumberland, De legibus naturae (London 1672) vs A Treatise of the Laws of Nature (London 1727)

Input JSON (one file per batch): a list of items, one per §:
{"sid": "V.25", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the § (V.25 = Caput V, § 25; Prol.3 = Prolegomena § 3). In each pair, "fr" holds one or more LATIN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. An empty "en" or "fr" means the aligner found no counterpart. The alignment was made by sentence length and can be off by one sentence; judge the meaning across neighbouring pairs before calling something an omission.

The Latin is the first edition, London 1672; the transcription keeps its spelling (ſ, æ, &, quum, accents) and the printed numeral at the head of each §. The English of 1727 is John Maxwell's translation. Maxwell numbers some §§ differently from the Latin (Caput II §§ 28-30, VIII §§ 12-17, IX §§ 10-23): there a pair can join two Latin §§ or split one. Maxwell added his own notes, an introduction and appendices; none is in the input. Do not flag a missing quotation, a missing Greek passage or a missing reference: flag an omission only where an argument, a condition or a claim of Cumberland's own is missing. Where the English bends the sense toward Maxwell's own views (he writes against Hobbes and the deists, and stresses the sanction of the law), say so in the note.

Task: flag only translation problems that matter to an intellectual historian reading Cumberland in English. Do not flag style, word order, punctuation, spelling, or normal free rendering. The 1727 English paraphrases; flag a free rendering only where it changes the sense.

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "semper" dropped; a qualification lost).
- omission: a clause with argument content is missing in English (not a quotation; see above).
- addition: the English adds content not in the Latin (often Maxwell's explanation).
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: benevolentia (maxima, universalis), bonum commune, finis, media; lex naturae, propositio practica, dictamen rectae rationis, obligatio, sanctio, praemium, poena; ius, dominium, proprietas, imperium; agentes rationales, prima causa, voluntas divina, rector; prudentia, felicitas, perfectio; homo homini lupus, status naturae, bellum omnium in omnes (Hobbes's terms, which Cumberland quotes to refute).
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
