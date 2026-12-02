# Wolff's *Institutiones* (1750), Pars IV, against his *Jus gentium* (1749)

Wolff's *Institutiones juris naturae et gentium* (Halle 1750) is a textbook that condenses his *Jus naturae* and *Jus gentium*. Its Pars IV (§§ 1088–1246) is the law of nations. Most of its §§ repeat sentences of the *Jus gentium* word for word; those are already in the table. You read the §§ of Pars IV that share no long wording with the *Jus gentium*, each with the four §§ of the *Jus gentium* nearest by vocabulary, and say which § of the *Jus gentium* each one condenses or repeats, if any.

## Input (JSON, path given)

`items`: [{`inst` (the § of the *Institutiones*), `text` (Latin), `candidates`: [{`unit` (Prol.n = Prolegomena § n; JG.n = § n), `margin` (Wolff's marginal summary), `text`, `cos`}]}].

You may search the whole *Jus gentium* with python3 on `/home/user/NaturalLawEditions/editions/wolff-jus-gentium-1749/text.json` (`units`: id, margin, text) when no candidate holds the matter. Do not read the whole file into your reply.

## What counts

The § of the *Institutiones* states the same proposition as a § of the *Jus gentium*, with its definition, its division, or its proof in the same steps, in fewer or other words. The same topic is not enough. A § may draw on two or three §§ of the *Jus gentium*: one row each. A § that states a proposition the *Jus gentium* does not state gets no row.

## Each row

- `inst`; `unit`: the *Jus gentium* §; `passage`: words of the *Jus gentium* §, copied exactly from its `text`, the stretch the *Institutiones* repeats or condenses (a clause to a few sentences); `source_passage`: the corresponding words of the *Institutiones*, copied exactly from the item's `text`.
- `label`: `close paraphrase` (the same proposition, clause by clause), `loose paraphrase` (condensed: the same proposition in fewer or other words), `shared argument` (the same proof or reasoning, in other words).
- `confidence`: 0.3–1 (0.5 or more: a match you would defend).
- `reason`: one sentence.

## Output

Write with python3 a JSON file (path given): `{"rows": [...], "items": [{"inst", "found": "one line"}]}`. Before writing, check that every `passage` occurs in its unit's text and every `source_passage` in the item's text, as exact substrings; fix any that do not. Reply with one line: items, rows by label, items with no row.
