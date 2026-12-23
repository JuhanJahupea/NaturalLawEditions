# Screen: where does Pufendorf's *De jure naturae et gentium* (Amsterdam 1688) answer a question of Grotius differently?

Samuel Pufendorf's *De jure naturae et gentium libri octo* (Lund 1672; the enlarged text of 1684, here Amsterdam 1688) sets out natural law in eight books of chapters and numbered §§. Each § carries a side title from the chapter's summary. Pufendorf names Grotius often, quotes him, and argues with him: he accepts, corrects or rejects Grotius's rules. He also draws on Hobbes, Cumberland, Selden and many others. The layer being built marks the **divergences**: the places where Pufendorf answers a question that Grotius's *De iure belli ac pacis* answers, and answers it differently.

Source: `JBP46` Grotius, *De iure belli ac pacis* (Amsterdam 1646, Latin). Hobbes is not in the collection in Latin: a difference from Hobbes alone does not count. Many pairs come from shared wording: Pufendorf copying Grotius's words is usually `follows`, unless he changes the rule or its ground. Where Pufendorf reports Grotius's view and then objects ("Enimvero heic non deest quod in dubium revocari possit", "Sed hoc non satis accurate dictum"), the objection is his answer.

## What a divergence is

Grotius answers the question the Pufendorf § treats, and Pufendorf gives a different or opposite answer: a different rule, a different ground for the rule, a different method of proof, a condition or distinction that changes the result, an opposite conclusion, or a refusal to decide what Grotius decides. Count a silent difference too.

Not a divergence: the same answer in other words; a different topic; a citation for a fact, an example or further reading; a point Grotius makes and Pufendorf omits, unless the omission changes the rule; differences of style, length, examples or authorities; a correction of Grotius's reading of an ancient author that leaves the rule as it was.

## Input (a text file, path given)

Items, one per Pufendorf §: "ITEM n: <unit>" (II.6.6 = Book II, chapter 6, § 6; Praef1 = the preface of 1672; Praef2 = the preface of 1684), the side title and the LATIN §, then the candidate Grotius sections: "SEGMENT <key>" (JBP46:II.2.6 = Grotius II.2.6; JBP46:Prol.41 = his Prolegomena § 41), with why it is a candidate: "cited" (Pufendorf cites the section), "cited: chapter" (he cites the chapter; the section shares most words with his §), "reuse" (shared wording found), "named, no place" (he names Grotius without a citation that could be placed; the section shares most words with his §) or "vocabulary" (no citation; the section of Grotius with the most words in common). Most "vocabulary" pairs treat different questions.

## For each item

1. `question`: the question the Pufendorf § answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if Grotius answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception, distinction or ground added or dropped that changes what the rule does).
   - `source_answer`, `pufendorf_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","pufendorf_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
