# Screen: where does Hutcheson's oration *De naturali hominum socialitate* (1730) answer a question of Pufendorf's *De officio* or of Grotius differently?

Francis Hutcheson's inaugural oration *De naturali hominum socialitate* (Glasgow 1730; the collection's text is the reprint of 1756) asks in what sense social life is natural to man. It denies that sociability springs only from need, weakness and self-interest, and finds it in a natural benevolence, a moral sense and the pleasures of company. The layer being built marks the **divergences**: the places where Hutcheson answers a question that a source answers, and answers it differently.

Sources: `OFF73` Pufendorf, *De officio hominis et civis* (Lund 1673); `JBP46` Grotius, *De iure belli ac pacis* (Amsterdam 1646, Latin), the Prolegomena and Book I ch. 1 only. Hobbes, Cumberland, Shaftesbury and the Epicureans are not sources here: a difference from them alone does not count.

## What a divergence is

The source answers the question the Hutcheson paragraph treats, and Hutcheson gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Count a silent difference too.

Not a divergence: the same answer in other words; a different topic; a citation for a fact, an example or further reading; a point the source makes and Hutcheson omits, unless the omission changes the answer; differences of style, length, examples or authorities.

## Input (a text file, path given)

Items, one per paragraph of the oration: "ITEM n: <unit>" (O.12 = paragraph 12), the LATIN text, then the candidate source sections: "SEGMENT <key>" (OFF73:I.3.7 = De officio I.3.7; OFF73:Praef = its preface; JBP46:Prol.6 = Grotius's Prolegomena § 6; JBP46:I.1.10 = DIBP I.1.10), with why it is a candidate: "vocabulary" (the section shares many words with the paragraph) or "topic" (sections on sociability, the natural state and the origin of states). Most candidates treat different questions.

## For each item

1. `question`: the question the Hutcheson paragraph answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the source answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `hutcheson_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","hutcheson_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
