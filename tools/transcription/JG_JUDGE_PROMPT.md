# Reuse of Grotius and Pufendorf in Wolff's *Jus gentium* (1749)

Christian Wolff's *Jus gentium methodo scientifica pertractatum* (Halle 1749) derives the law of nations from his *Jus naturae* and from the fiction of a *civitas maxima* of all nations. He names Grotius often, mostly to correct him; he never names Pufendorf. You read a batch of his sections with candidate passages of Grotius's *De jure belli ac pacis* and Pufendorf's *De jure naturae et gentium*, and list every place where Wolff takes something from them or takes them up.

Wolff read both works in Latin. The collection holds them in Jean Barbeyrac's French (Grotius 1724, Pufendorf 1734), which renders the Latin closely in sense, not in words. Compare by sense: a Latin sentence of Wolff that says what Barbeyrac's French says, clause by clause, in the same order, is a close rendering of the same Latin.

## Input (JSON, path given)

- `items`: Wolff's sections. `unit` (Prol.n = Prolegomena § n; JG.n = § n; Praef.1 = the Praefatio), `margin` (Wolff's marginal summary), `text` (Latin; his references to his own works stand in parentheses, "(§. 642. part. 8. Jur. nat.)"). `candidates`: segment ids to read. `cited`: the candidates Wolff cites himself, resolved from his references ("lib. 2. c. 4. §. 15.", "l. c. §. 22."). `why`: how each candidate was found: `cited`; `bridge` (Vattel's *Droit des gens* reuses this section of the source where he also reuses this § of Wolff); `skeleton` (the summaries are close).
- `segments`: {id: {src, locus, text}}. One section of the source, the author's text only: Barbeyrac's notes and the marginal citations are left out. `GRO24:<locus>`: Grotius ("Discours préliminaire § n" = the Prolegomena). `PUF34:<locus>`: Pufendorf.

Read every candidate of every item in full. Most `bridge` and `skeleton` candidates are false positives: Vattel used Wolff and Grotius side by side, and the law of nations has a common stock of topics.

You may search beyond the candidates with python3 on `<DIR>/segments.json` (all sections, same form) and the indexes `<DIR>/GRO24_index.tsv`, `<DIR>/PUF34_index.tsv` (segment id, marginal summary): when Wolff names Grotius and the cited segment does not hold what he refers to (his references are sometimes misprinted or name only a chapter); and when Wolff gives a historical example or a Roman-law case that a source also gives. Do not read the whole file into your reply.

## What counts

- Wolff names Grotius or cites a passage of either work: always a row (`citation`, `quotation` or `open disagreement`).
- Wolff takes a specific definition, distinction, division, example, historical case, or argument with its steps from the source, named or not.
- Not enough: the same topic; doctrine every writer on the law of nations states; a Roman-law maxim or a classical passage both quote (if both quote the same third text, give it in `quoting` and rate the row by what else they share).

## Each row

- `unit`; `passage`: Wolff's words, copied exactly from the item's `text`. The stretch that takes or names the source: a clause to a few sentences. One row per continuous stretch.
- `seg`: the segment id; `source_passage`: copied exactly from that segment's `text`, one continuous stretch.
- `label`: `quotation` (Wolff gives the source's words and marks them: "ait", "dicit", "vocat", a reference), `close paraphrase` (the same content, clause by clause, unmarked), `loose paraphrase`, `shared argument` (the same specific argument in other words), `citation` (Wolff names or cites the passage without taking its words), `open disagreement` (Wolff takes the passage up to reject it: "Fallitur Grotius", "minus recte").
- `stance`: `rejects`, `adopts` or `neutral`.
- `confidence`: 0.3–1 (0.5 or more: a match you would defend).
- `named`: if Wolff names the source for this passage in the same sentence or the next: {"form": "quotation" or "reference", "cue": his words that name it, copied exactly from `text`, e.g. "Grotius de J. B. & P. lib. 2. c. 4. §. 12."}; else omit.
- `quoting`: the third author both quote, if any; else "".
- `reason`: one sentence.

## Output

Write with python3 a JSON file (path given): `{"rows": [...], "units": [{"unit", "searched": "one line: candidates read, what you found"}]}`. Before writing, check that every `passage` occurs in its item's `text` and every `source_passage` in its segment's `text`, as exact substrings; fix any that do not. Keep helper files in your scratch folder (given). Reply with one line: units, rows by source and label.
