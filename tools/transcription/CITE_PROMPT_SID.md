# Citations of Grotius in Sidney's *Discourses Concerning Government* (London 1698)

Sidney names Grotius, *De iure belli ac pacis*, in several places ("says Grotius", "as Grotius says"), gives his words in English in the text and often in Latin in a marginal note, with a reference such as "De jur. bel. & pac. l. 2." The references give the book only and are often wrong. The place in Grotius was found by the words Sidney gives. You check each pair and mark the words.

Input (one text file, path given): items C01, C02 ... Each gives the Sidney unit (II.7.5 = chapter II, section 7, unit 5; his notes follow as [note ...]) and the Grotius section (the 1646 Latin text, with Grotius's notes).

## For each item decide

- `row`: true if Sidney gives, in Latin or English, what Grotius says in this section (a quotation, a translation or a close paraphrase of a sentence of it); false otherwise.
- `sidney_passage` (if row): Sidney's words that give Grotius, copied exactly from his text or from his note (the Latin of the note where he gives it, else the English of the text); one clause or sentence; spelling as printed.
- `source_passage` (if row): the Latin words of Grotius that Sidney gives, copied exactly from the section; one clause or sentence.
- `label` (if row): `quotation` (Sidney's Latin is Grotius's words), `translation` (his English renders the Latin sentence), `paraphrase` (the same point in his own words).
- `confidence` 0–1, and `reason`: one short sentence.

## How to work

Read the input file with the Read tool. Do not run scripts or shell commands and do not open other files. Copy every quoted passage character for character from the input file. Write the output file once with the Write tool:

`{"items": [{"id": "C01", "row": true, "sidney_passage": "...", "source_passage": "...", "label": "translation", "confidence": 0.9, "reason": "..."}]}`

When done, reply with one line: the number of items, rows.
