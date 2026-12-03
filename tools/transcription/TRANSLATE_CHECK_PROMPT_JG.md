# Translation check: Wolff, *Jus gentium* (1749), against the Liberty Fund English (2017)

Christian Wolff, *Jus gentium methodo scientifica pertractatum* (Halle 1749), Latin, against *The Law of Nations Treated According to the Scientific Method*, Joseph H. Drake's translation (Carnegie Classics, 1934) as revised by Thomas Ahnert (Liberty Fund, 2017). Drake translated the second edition (Frankfurt and Leipzig 1764). Where the English has words the 1749 Latin lacks, or lacks words it has, the 1764 text may differ: flag it only if it changes the sense, and say in the note that it may follow 1764.

Input JSON (path given): list of items, one per section (sid: Praef.1 = the Praefatio; Prol.n = Prolegomena § n; JG.n = § n):
{"sid": "JG.8", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
"fr" holds the LATIN (the field name is shared with the French editions). Each pair holds one or two Latin sentences and the English sentence(s) aligned to them by machine. An empty "en" or "fr" means the aligner found no counterpart. The alignment was made by sentence length within each section and can be off by one sentence: judge the meaning across neighbouring pairs before calling something an omission.

The Latin keeps the print's spelling (æ, œ, & for et, accents such as "à", "è"). Wolff's references to his own works stand in parentheses in the Latin, "(§. 642. part. 8. Jur. nat.)", "(§. 23.)"; the English prints them in the margin and they are left out here: never flag a missing reference.

Task: flag only translation problems that matter to an intellectual historian reading Wolff in English. Do not flag style, word order, punctuation, the English's own paragraphing, or normal free rendering of Wolff's demonstrative Latin ("Quod erat demonstrandum", "consequenter", "adeoque" rendered freely).

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "nonnisi" or "semper" dropped; a qualification lost; "licet" rendered "must").
- omission: a clause or phrase with content is missing in English.
- addition: the English adds content not in the Latin.
- terminology: a key term rendered inconsistently or by a word that changes the concept. Watch especially: jus / lex; jus naturae / jus gentium; jus Gentium necessarium, voluntarium, pactitium, consuetudinarium, naturale; civitas maxima, Rector civitatis maximae; Gens, civitas, populus; Rector civitatis, potestas summa, imperium, majestas; dominium, dominium eminens, territorium, proprietas; obligatio (perfecta / imperfecta), officium, jus perfectum / imperfectum, jus innoxiae utilitatis; injuria, laesio, damnum; bellum justum / injustum, bellum offensivum / defensivum / punitivum, causa justifica / suasoria; pactum, foedus, sponsio, pactio pacis; aequilibrium; perfectio, felicitas, salus.
- false friend: an English word whose 18th-century or modern sense misleads (e.g. "commerce", "humanity", "constitution", "nation" for "civitas").

For every flag give:
- sid, k (pair number)
- fr: the exact Latin words concerned, copied from "fr" (short, the problem phrase only)
- en: the exact English words concerned, copied from "en" ("" for an omission)
- type: one of mistranslation, shift, omission, addition, terminology, false friend
- severity: 1 (minor but worth knowing), 2 (changes the sense of the sentence), 3 (changes the doctrine or an argument)
- note: one sentence in plain English giving a literal rendering of the Latin and saying what the English changes.

Check every pair with care and flag every real problem. Do not invent problems, and do not flag free but faithful rendering.

Output: write with python3 a JSON file (path given): {"flags":[...], "checked":["sid", ...]}. Copy phrases exactly. Work through every item. Keep helper files in your own scratch folder (given). Reply with: number of items, number of flags by type.
