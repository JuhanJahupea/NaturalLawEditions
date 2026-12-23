# Translation check: Pufendorf, De jure naturae et gentium libri octo (Amsterdam 1688) vs Kennett, The Law of Nature and Nations (London 1749)

Input JSON (one file per batch): a list of items, one per unit:
{"sid": "II.3.14", "pairs": [{"k": 0, "fr": "...", "en": "..."}, ...]}
The sid names the unit: II.3.14 = Book II, chapter 3, § 14; II.0.0 = the heading of Book II; II.3.0 = the heading of chapter 3. In each pair, "fr" holds one or more LATIN sentences (the field keeps its old name) and "en" the English sentence(s) aligned to them by machine. The alignment was made by sentence length, helped by shared numbers and word stems, and is often off by one sentence; judge the meaning across neighbouring pairs before calling something an omission or an addition. In the English, "<241>" is a page break of the 1749 print, and "[a]", "[b]" and "[1]", "[2]" are calls of footnotes: ignore them.

The Latin is the Amsterdam edition of 1688, which reprints Pufendorf's revised text of 1684, transcribed as printed: "q;" for "que", accents ("quàm", "planè"), "æ", "&", misprints. Each § begins with its number ("§. 14."). Pufendorf cites his sources inside the text: authors, books, chapters, verses and long quotations in Latin and Greek ("Cicero de Fin. l. 3. Simul atq; natum est ...", "Add. Grotius l. 2 c. 4. §. 9.").

The English is Basil Kennett's translation (Oxford 1703; Books V and VIII by Percivale and Itchiner), in its fifth edition (London 1749), the text Liberty Fund prints. Kennett moves most of Pufendorf's references and many quotations out of the text into lettered footnotes, which are not in your pairs. So a Latin pair that holds only a reference, or a quotation, with no English, or English that skips the "Add. ..." and "Vid. ..." references, is NOT an omission: do not flag it. Kennett is a translator of 1700: archaic spelling and idiom ("Propriety" for property, "Prescription" for usucapio, "Commonwealth", "the Law of Nature", "tho'", "'tis", "hath") are not problems; he often turns one Latin sentence into two, adds doublets ("strengthen and confirm") and smooths Pufendorf's syntax. Do not flag a doublet that adds no content. Kennett may have translated from another Latin edition than 1688 (Frankfurt 1684, 1694 or 1698): where the English has a whole clause that the Latin lacks, flag it as an addition and say that it may come from another edition.

Task: flag only translation problems that matter to an intellectual historian reading Pufendorf in English. Do not flag style, word order, punctuation, archaic idiom, spelling of names, the form of references, or normal free rendering.

Flag:
- mistranslation: the English says something the Latin does not.
- shift: the English weakens, strengthens, narrows or widens a claim (e.g. "debet" rendered "may"; "fere", "forte", "plerumque" dropped; a qualification lost; a concession read as an assertion; Pufendorf's report of another's view read as his own view, or the reverse).
- omission: a clause or phrase with content of Pufendorf's own argument is missing in English (not a reference or a quotation moved to a footnote).
- addition: the English adds content not in the Latin (an argument, an example, a judgement of the translator's own).
- terminology: a key term is rendered inconsistently or by a word that changes the concept. Watch especially: jus naturae, lex naturalis, jus gentium, jus (as right and as law), lex, obligatio, officium, imperium, summum imperium, majestas, potestas, dominium, proprietas, communio (positiva, negativa), occupatio, usucapio, praescriptio, pactum, conventio, promissum, contractus, consensus, socialitas, sociabilitas, status naturalis, status civilis, civitas, respublica, societas, persona moralis, entia moralia, modi, qualitas moralis, imputatio, actio moralis, voluntas, intellectus, conscientia (antecedens, consequens, recta, probabilis, dubia, scrupulosa), honestum, decorum, utile, justitia (universalis, particularis, expletrix, attributrix, commutativa, distributiva), jus perfectum, jus imperfectum, aequitas, humanitas, beneficium, existimatio (simplex, intensiva), pretium (eminens, vulgare), poena, bellum, pax, foedus, legatus, princeps, magistratus, subditus, cives, servus, patria potestas, matrimonium, sanctio, consilium, jussum.
- false friend: an English word whose modern sense misleads (e.g. "Propriety", "Prescription", "Civil", "Society", "State", "Commonwealth", "Empire", "Dominion", "Interest", "Indifferent", "Nice", "Mean", "Prevent", "Discover", "Censure", "Conscience").

For every flag give:
- sid, k (pair number)
- fr: the exact Latin words concerned, copied from "fr" (short, the problem phrase only)
- en: the exact English words concerned, copied from "en" ("" for an omission)
- type: one of mistranslation, shift, omission, addition, terminology, false friend
- severity: 1 (minor but worth knowing), 2 (changes the sense of the sentence), 3 (changes the doctrine or an argument)
- note: one sentence in plain English giving a literal rendering of the Latin and saying what the English changes.

Most pairs have no flag. Expect on average under one flag per ten pairs. Do not invent problems.

## How to work

Your message lists the batches: for each, an input file `work/djng_en/flags/batch_NNN.json` and an output file `work/djng_en/flags/out_NNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy phrases exactly, with their accents, abbreviations, apostrophes and page marks: the merge tool keeps only flags whose phrases stand in their pair.

Output per batch: `{"flags": [...], "checked": ["sid", ...]}`, each flag `{"sid", "k", "fr", "en", "type", "severity", "note"}`. Work through every item. When all batches are done, reply with one line per batch: items, flags by type.
