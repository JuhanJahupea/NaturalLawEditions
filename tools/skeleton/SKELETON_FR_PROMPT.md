# French renderings of Wolff's section labels (skeleton comparison)

Input JSON (path given): `items` [{`id` (e.g. "§ 31"), `chapter` (the chapter title, Latin), `label` (the marginal summary Wolff printed beside the §, Latin, often elliptic), `lead` (the first words of the §, Latin)}] from Wolff's *Jus gentium* (1749) or his *Institutiones juris naturae et gentium* (1750).

For each item write:
- `fr`: a plain French rendering of the label, as a complete phrase that says what the § is about. Use the chapter title and the lead to resolve what the label leaves implicit ("Quatenus ad Rectorem civitatis" → "dans quelle mesure cela vaut pour le chef de l'État"). Use the terms of eighteenth-century French natural law where they fit (nation, droit des gens, devoir, obligation parfaite, traité, guerre juste, ambassadeur). At most 20 words.
- `leadFr`: a plain French rendering of the lead, at most 40 words.

Translate. Do not summarise the doctrine from memory, and do not add what the Latin does not say.

Write with python3 a JSON file (path given): `{"labels": [{"id", "fr", "leadFr"}]}`, one entry per item, in order. Reply with one line: items written.
