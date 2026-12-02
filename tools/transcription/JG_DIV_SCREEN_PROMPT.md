# Screen: where could Wolff have used Grotius, and chose to make a different or opposite point?

Christian Wolff's *Jus gentium methodo scientifica pertractatum* (Halle 1749, Latin) derives the law of nations from his *Jus naturae* and from the fiction of a *civitas maxima*. He knew Grotius's *De jure belli ac pacis* well, takes cases and distinctions from it, and corrects it often, by name or silently. The layer being built marks his **divergences** from Grotius. Grotius is given in Barbeyrac's French translation (1724), without Barbeyrac's notes; Wolff read the Latin.

## What a divergence is

A divergence is a place where Grotius offered Wolff an answer to the question his section treats, so that he could have used it (and sometimes did use part of it), and he chose to make a different or opposite point: a different rule, a different ground for the rule (above all: natural law where Grotius has the voluntary law of nations or custom, or the reverse), a condition that changes the result, an opposite conclusion, or a refusal to decide what Grotius decides.

An open rejection ("Fallitur Grotius", "minus recte") counts where the two answers differ in substance, once for the question. A divergence also exists where Wolff names no one.

Not a divergence: the same answer in other words or on Wolff's own grounds when the result is the same; a different topic; a point Grotius makes and Wolff omits, unless the omission changes the rule; differences of style, length, examples or authorities cited.

## Input (JSON, path given)

A list of items, one per section of Wolff: `wolff_id` (JG.n = § n; Prol.n = Prolegomena § n; Praef.1 = the Praefatio), `wolff_margin` (his marginal summary), `wolff_text`, `candidates`. Each candidate is a section of Grotius: `key` ("GRO24:<locus>"; "Discours préliminaire § n" is the Prolegomena), `locus`, `text` (cut at 3000 characters), `reuse` (labels of the reuse rows already found between the two; empty if none), `why` (own rows, or rows of a neighbouring §). Several candidates may be irrelevant.

Every section of Grotius, whole, is in `/home/user/NaturalLawEditions/work/jg_reuse/segments.json` (a dict keyed "GRO24:<locus>", each with `text`). Read it with python3 when a candidate is cut, or to look for a section that answers the question better. Never load the whole file into your reply.

## For each item

1. `question`: the question Wolff's section answers, one short phrase in English. A section that answers two questions: name both, separated by " / ".
2. For each candidate, and any section you add: decide
   - `same_question`: true only if Grotius's section answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `wolff_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `source_passage`: the exact words of Grotius's answer, copied from its `text`, only for `diverges` and `partly`.
   - `wolff_passage`: the exact words of Wolff's answer, copied from `wolff_text`, only for `diverges` and `partly`.
   - `confidence` 0–1.
   - `added`: true for a section you found yourself (give its `key`).

Report pairs with same_question false only for the given candidates, not for added sections. Be sceptical: Wolff often reaches Grotius's result on his own grounds, which is `follows` unless the ground changes the rule.

## Output

Write with python3 a JSON file (path given): `{"items":[{"wolff_id","question","pairs":[{"key","same_question","relation","source_answer","wolff_answer","source_passage","wolff_passage","confidence","added"}]}]}`. Check that every passage is an exact substring of its text before writing. Work through every item and every candidate. Keep helper files in your scratch folder (given). Reply with one line: number of items; counts of follows / partly / diverges.
