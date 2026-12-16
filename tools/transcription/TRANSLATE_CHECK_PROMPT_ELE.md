# Translation check: Pufendorf, Elementorum jurisprudentiae universalis libri II (Cambridge 1672) vs Oldfather's English (1931), revised by Behme (2009)

Input JSON (one file per batch): a list of items, one per unit:
{"sid": "Def.12.21", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the unit: Def.12.21 = Definition XII, § 21; Ax.1.3 = Axiom I, § 3; Obs.4.30 = Observation IV, § 30; Def.12.0 = the statement of Definition XII and its summary (one item a pair); App.0 = the appendix on the moral sphere; Ded = the dedication; Praef.1 to Praef.6 = the preface, cut at the page breaks of the Latin print, so a pair at the start or end of a Praef unit can hold half a Latin sentence (and even half a word). In each pair, "fr" holds one or more LATIN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. An empty "en" means a Latin piece whose English stands in the next or the previous unit. The alignment was made by sentence length and can be off by one sentence; judge the meaning across neighbouring pairs before calling something an omission.

The Latin is the Cambridge edition of 1672; the transcription keeps its spelling (q;, &, æ, accents, ũ for um) and the printed "§. 3." at the head of each §, which the English drops. Letters in braces {} are letters the print does not show, supplied from the sense. The English is William Abbott Oldfather's translation of 1931, made from this same Cambridge text, as revised by Thomas Behme (Liberty Fund 2009), who checked it against the Latin of 1672 and made the terms consistent: potestas is "authority", imperium "sovereignty" (or "command [imperium]"), potentia "power"; where a word departs from this, Behme adds the Latin in square brackets ("authority [autoritatem]", "power [potestas]"). Those brackets are part of the English: do not flag them. The statements of definitions, axioms and observations were put in sentence case by the editors of this layer.

Task: flag only translation problems that matter to an intellectual historian reading Pufendorf in English. Do not flag style, word order, punctuation, spelling, or normal free rendering. Oldfather translates closely; flag a free rendering only where it changes the sense.

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "semper" dropped; a qualification lost).
- omission: a clause or phrase with content is missing in English.
- addition: the English adds content not in the Latin.
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: entia moralia, impositio; status; persona moralis, persona composita; res moralis; titulus; potestas, imperium, autoritas, potentia, facultas; jus (as law, as a faculty of a person), lex, norma; jus perfectum / imperfectum, aptitudo; existimatio (esteem), pretium (worth), meritum, demeritum; obligatio (perfecta, imperfecta, mutua), officium, debitum; imputatio, imputativitas; actio moralis, materiale, formale, fundamentale; dominium (eminens, directum, utile), proprietas, possessio, occupatio; pactum, contractus, promissum, sponsio, foedus; jus naturae, lex naturae, jus gentium, jus civile, jus positivum; vita socialis, societas, civitas, respublica, summum imperium, majestas; humanitas; poena, justitia (universalis, particularis, distributiva, commutativa, vindicativa), injuria; bellum, pax; conscientia; intentio, executio.
- false friend: an English word whose modern sense misleads (e.g. "honest", "commerce", "humanity", "constitution", "civil", "economic", "moral").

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
