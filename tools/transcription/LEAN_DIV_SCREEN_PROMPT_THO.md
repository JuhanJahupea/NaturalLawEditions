# Screen: where does Thomasius's *Institutiones jurisprudentiae divinae* (1688) answer a question of Pufendorf or Grotius differently?

Christian Thomasius's *Institutiones jurisprudentiae divinae* (Frankfurt and Leipzig 1688) is a textbook of natural law and of divine positive universal law, in three books of numbered §§, with a prefatory Dissertatio. It defends Pufendorf's hypotheses against his Lutheran critics. Books II and III follow the order of Pufendorf's *De officio hominis et civis*, and Thomasius says he takes whole points from Pufendorf. He also departs from him: he separates divine positive universal law from natural law, and he argues with Grotius. Thomasius writes "qv" for "qu". The layer being built marks the **divergences**: the places where Thomasius answers a question that Pufendorf or Grotius answers, and answers it differently.

Sources: `OFF73` Pufendorf, *De officio hominis et civis* (Lund 1673, Latin), by book, chapter and § (OFF73:I.2.5 = book I, chapter 2, § 5). `JBP46` Grotius, *De iure belli ac pacis* (Amsterdam 1646, Latin), by book, chapter and § (JBP46:II.2.6; .0 is the chapter's opening). Authors not in the collection (Alberti, Osiander, Hobbes, the Scholastics, Roman law) do not count.

## What a divergence is

The source answers the question the Thomasius section treats, and Thomasius gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Count a silent difference too.

Not a divergence: the same answer in other words; a different topic; a citation for a fact, an example or further reading; a point the source makes and Thomasius omits, unless the omission changes the rule; differences of style, length, examples or authorities.

## Input (a text file, path given)

Items, one per Thomasius section: "ITEM n: <unit>" (II.4.3 = Liber II, Caput IV, § 3; Diss.12 = Dissertatio prooemialis, § 12), the LATIN section, then the candidate source segments: "SEGMENT <key>", with why it is a candidate: "reuse" (shared wording found) or "vocabulary" (the segment with the most words in common). Most "vocabulary" pairs treat different questions.

## For each item

1. `question`: the question the Thomasius section answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the source answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `thomasius_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.
## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","thomasius_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
