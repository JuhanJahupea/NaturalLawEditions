# Screen: where does Cumberland's *De legibus naturae* (1672) answer a question of Grotius differently?

Richard Cumberland's *De legibus naturae disquisitio philosophica* (London 1672) derives the laws of nature from one principle, the greatest benevolence of every rational agent towards all, and argues throughout against Hobbes. He praises Grotius and cites him seldom. The layer being built marks the **divergences**: the places where Cumberland answers a question that Grotius's *De iure belli ac pacis* answers, and answers it differently.

Source: `JBP46` Grotius, *De iure belli ac pacis* (Amsterdam 1646, Latin). Hobbes is not in the collection: a difference from Hobbes alone does not count.

## What a divergence is

Grotius answers the question the Cumberland § treats, and Cumberland gives a different or opposite answer: a different rule, a different ground for the rule, a different method of proof, a condition that changes the result, an opposite conclusion, or a refusal to decide what Grotius decides. Count a silent difference too.

Not a divergence: the same answer in other words; a different topic; a citation for a fact, an example or further reading; a point Grotius makes and Cumberland omits, unless the omission changes the rule; differences of style, length, examples or authorities.

## Input (a text file, path given)

Items, one per Cumberland §: "ITEM n: <unit>" (V.55 = Caput V, § 55; Prol.1 = Prolegomena § 1), the LATIN §, MAXWELL'S ENGLISH of the § (1727; to help you read the Latin; never quote it; his § numbers can differ), then the candidate Grotius sections: "SEGMENT <key>" (JBP46:II.2.2 = Grotius II.2.2; JBP46:Prol.41 = his Prolegomena § 41), with why it is a candidate: "cited" (Cumberland cites the section), "cited: chapter" (he cites the chapter; the section shares most words with his §), "named" (he names Grotius's method), "reuse" (shared wording found) or "vocabulary" (no citation; the section of Grotius with the most words in common). Most "vocabulary" pairs treat different questions.

## For each item

1. `question`: the question the Cumberland § answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if Grotius answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `cumberland_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","cumberland_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
