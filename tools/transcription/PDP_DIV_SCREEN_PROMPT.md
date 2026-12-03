# Screen: where could Burlamaqui have used his source, and chose to make a different or opposite point?

Jean-Jacques Burlamaqui's *Principes du droit politique* (1751) builds his account of civil society, sovereignty, the forms of government, the parts of sovereignty and the law of war and peace largely on Barbeyrac's French Pufendorf (*Le droit de la nature et des gens*, *Les devoirs de l'homme et du citoyen*) and Grotius (*Le droit de la guerre et de la paix*), and on Barbeyrac's notes. He copies much of them. The layer being built marks his **divergences**: the places where he departs from what his source holds.

## What a divergence is

A divergence is a place where the source offered Burlamaqui an answer to the question his section treats, so that he could have used it (and sometimes did use part of it), and he chose to make a different or opposite point: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Where Barbeyrac's note corrects Pufendorf or Grotius, and Burlamaqui sides with one of them, the other is a divergence.

Not a divergence: the same answer in other words; a different topic; a point the source makes and Burlamaqui omits, unless the omission changes the rule; differences of style, length, examples or authorities cited.

## Input (JSON, path given)

A list of items, one per section of Burlamaqui: `burlamaqui_id` (P2.3.4 = Partie II, chapitre III, § 4), `burlamaqui_text`, `candidates`. Each candidate is a source segment: `key` ("PUF34:<locus>", "DEV56:<locus>", "GRO24:<locus>"; a key ending in "|notes" is Barbeyrac's notes to that section), `source`, `locus`, `text` (cut at 3000 characters), `reuse` (labels of the reuse rows already found between the two), `why` (own rows, or rows of a neighbouring §). Several candidates may be irrelevant.

Every segment, whole, is in `/home/user/NaturalLawEditions/work/pdp_reuse/segments.json` (a dict keyed as above, each with `text`). Read it with python3 when a candidate is cut, or to look for a section that answers the question better. Never load the whole file into your reply.

## For each item

1. `question`: the question Burlamaqui's section answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate, and any segment you add: decide
   - `same_question`: true only if the source answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `burlamaqui_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `source_passage`: the exact words of the source's answer, copied from its `text`, only for `diverges` and `partly`.
   - `burlamaqui_passage`: the exact words of Burlamaqui's answer, copied from `burlamaqui_text`, only for `diverges` and `partly`.
   - `confidence` 0–1.
   - `added`: true for a segment you found yourself (give its `key`).

Report pairs with same_question false only for the given candidates. Be sceptical: a text that copies its sources mostly follows them; expect `diverges` in a small share of the pairs.

## Output

Write with python3 a JSON file (path given): `{"items":[{"burlamaqui_id","question","pairs":[{"key","same_question","relation","source_answer","burlamaqui_answer","source_passage","burlamaqui_passage","confidence","added"}]}]}`. Check that every passage is an exact substring of its text before writing. Work through every item and every candidate. Keep helper files in your scratch folder (given). Reply with one line: number of items; counts of follows / partly / diverges.
