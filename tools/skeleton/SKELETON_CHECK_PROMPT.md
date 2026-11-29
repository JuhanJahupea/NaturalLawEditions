# Check of aligned section pairs (skeleton comparison)

A skeleton map pairs sections of a later text (A) with sections of an earlier text (B) by their printed summaries and first sentences only. You judge a sample of its pairs.

Input JSON (path given): `items` [{`key`, `a`: {`text`, `id`, `chapter`, `label` (the summary printed beside the section, or its first sentence), `lead` (its first sentence)}, `b`: {`text`, `id`, `chapter`, `label`, `labelFr` (for a Latin text, a French rendering by a model), `lead`}}]. The texts: Vattel, *Le droit des gens* (1773); Burlamaqui, *Principes du droit naturel* (1747); Wolff, *Jus gentium* (1749) and *Institutiones* (1750), Latin; Pufendorf, *Le droit de la nature et des gens* and *Les devoirs de l'homme*, trad. Barbeyrac; Grotius, *Le droit de la guerre et de la paix*, trad. Barbeyrac.

For each pair decide what the two sections are about, from the labels, the leads and the chapter titles, and give a verdict:
- `same`: the same topic or question;
- `narrower` / `broader`: A's section treats a part of B's topic / B's section a part of A's;
- `related`: a neighbouring topic of the same subject;
- `different`: another topic.
Also say whether `labelFr`, where present, misrenders the Latin in a way that matters (`frWrong`: true / false).

Write with python3 a JSON file (path given): {"verdicts": [{"key", "verdict", "frWrong", "reason"}]}, `reason` one short sentence. Reply with one line: counts per verdict; frWrong count.
