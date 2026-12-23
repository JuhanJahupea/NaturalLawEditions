# Translation check: Pufendorf, Jus feciale divinum, sive de consensu et dissensu Protestantium (Lübeck 1695) vs The Divine Feudal Law (London 1703)

Input JSON (one file per batch): a list of items, one per unit:
{"sid": "S.25", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the unit: S.25 = § 25; F.7 = § 13, article 7 of the union formula; Epit = the Epitome (the list of the 94 §§, one entry a pair). In each pair, "fr" holds one or more LATIN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. The alignment was made by sentence length, helped by shared numbers and word stems, and can be off by one sentence; judge the meaning across neighbouring pairs before calling something an omission. "<163>" in the English is a page break of the 1703 print: ignore it.

The Latin is the first edition (Lübeck 1695), printed after Pufendorf's death from his manuscript, transcribed as printed: accents ("à", "quò", "prorsùs"), "q;" for "que", tildes ("hominũ"), "æ", "&", misprints. "[?]" and "[word?]" mark letters lost under blots. The Latin of each § begins with its number ("§. 25."). § 13 quotes a union formula of 1683, "Methodus reducendae unionis ecclesiasticae inter Romanenses et Protestantes", written by two court divines; each of its articles (F.1–F.24) is followed by Pufendorf's own note on it, which often contradicts the article. Keep the two voices apart: an English that makes the divines say what Pufendorf says, or the reverse, is a problem.

The English is Theophilus Dorrington's translation (London 1703), an Anglican divine's, as Liberty Fund reprints it (ed. Simone Zurbuchen, 2002), without her notes. Dorrington is an early eighteenth-century translator: archaic spelling and idiom ("tho'", "Humane", "Vertue", "Divines" for theologi, "Papists" for Pontificii, "Romanists" for Romanenses) are not problems; he often expands one Latin sentence into two, adds doublets ("Hatred and Persecutions") and smooths Pufendorf's irony. Do not flag a doublet that adds no content.

Task: flag only translation problems that matter to an intellectual historian reading Pufendorf in English. Do not flag style, word order, punctuation, archaic idiom, spelling of names, the form of Bible references, or normal free rendering.

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "fere" or "forte" dropped; a qualification lost; a concession read as an assertion; irony read as a plain statement).
- omission: a clause or phrase with content is missing in English.
- addition: the English adds content not in the Latin (an argument, an example, a judgement of Dorrington's own, an Anglican gloss).
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: jus feciale, pactum, foedus (the covenants of God with man: primaevum, Adamiticum, Abrahamiticum, Mosaicum, novum), testamentum, mediator, satisfactio, religio (solida, superficiaria), dogmata, emolumenta, tolerantia (politica, ecclesiastica; omnimoda, restricta), conciliatio, syncretismus, unio, communio, Ecclesia, hierarchia, Pontificii, Romanenses, Protestantes, Lutherani, Reformati, Evangelici, articuli fundamentales, systema (theologicum), confessio (Augustana), symbolum, gratia (universalis, irresistibilis), praedestinatio, decretum (absolutum), electio, reprobatio, particularismus, praescientia, voluntas (antecedens, consequens, legislatoria, decretoria, conditionalis), fides, justificatio, regeneratio, sanctificatio, sacramentum, baptismus, coena Domini, eucharistia, praesentia (realis), unio personalis, communicatio idiomatum, natura (humana, divina), logomachia, imperium, princeps, magistratus, civitas, respublica, status.
- false friend: an English word whose modern sense misleads (e.g. "Toleration", "Communion", "Confession", "Divinity" for theology, "Religion", "Sect", "State", "Commonwealth", "Interest", "Indifferent", "Nice").

For every flag give:
- sid, k (pair number)
- fr: the exact Latin words concerned, copied from "fr" (short, the problem phrase only)
- en: the exact English words concerned, copied from "en" ("" for an omission)
- type: one of mistranslation, shift, omission, addition, terminology, false friend
- severity: 1 (minor but worth knowing), 2 (changes the sense of the sentence), 3 (changes the doctrine or an argument)
- note: one sentence in plain English giving a literal rendering of the Latin and saying what the English changes.

Most pairs have no flag. Expect on average under one flag per ten pairs. Do not invent problems.

## How to work

Your message lists the batches: for each, an input file `work/jus_feciale_en/flags/batch_NN.json` and an output file `work/jus_feciale_en/flags/out_NN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy phrases exactly, with their accents and abbreviations: the merge tool keeps only flags whose phrases stand in their pair.

Output per batch: `{"flags": [...], "checked": ["sid", ...]}`, each flag `{"sid", "k", "fr", "en", "type", "severity", "note"}`. Work through every item. When all batches are done, reply with one line per batch: items, flags by type.
