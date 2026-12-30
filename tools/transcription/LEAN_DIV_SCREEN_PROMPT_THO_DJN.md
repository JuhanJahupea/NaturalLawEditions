# Screen: where does Thomasius's *Institutiones jurisprudentiae divinae* (1688) answer a question of Pufendorf's *De iure naturae et gentium* differently?

Christian Thomasius's *Institutiones jurisprudentiae divinae* (Frankfurt and Leipzig 1688) is a textbook of natural law and of divine positive universal law, in three books of numbered §§, with a prefatory Dissertatio. It defends Pufendorf's hypotheses against his Lutheran critics, and it takes whole passages from Pufendorf's *De iure naturae et gentium*. It also departs from him: it separates divine positive universal law from natural law, and it disagrees on single points. Thomasius writes "qv" for "qu". The layer being built marks the **divergences**: the places where Thomasius answers a question that Pufendorf answers, and answers it differently.

Source: `DJN88` Pufendorf, *De iure naturae et gentium libri octo* (Amsterdam 1688, Latin; the text of Frankfurt 1684), the collection's transcription, by book, chapter and § (DJN88:II.3.10 = book II, chapter 3, § 10). Authors not in the collection (Alberti, Osiander, Hobbes, the Scholastics, Roman law) do not count.

## What a divergence is

The source answers the question the Thomasius section treats, and Thomasius gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Count a silent difference too.

Not a divergence: the same answer in other words; a different topic; a citation for a fact, an example or further reading; a point the source makes and Thomasius omits, unless the omission changes the rule; differences of style, length, examples or authorities.

## Input (a text file, path given)

Items, one per Thomasius section: "ITEM n: <unit>" (II.4.3 = Liber II, Caput IV, § 3; Diss.12 = Dissertatio prooemialis, § 12), the LATIN section, then the candidate source sections: "SEGMENT <key>", with why it is a candidate: "reuse" (shared wording found; most of these pairs follow) or "vocabulary" (the section with the most words in common; most of these treat different questions). A long section is cut to about 3000 characters around the shared wording, marked "[cut ...]".

*De officio hominis et civis* (1673) abridges *De iure naturae*. Where the layer already has a divergence of the section from *De officio*, the item shows it ("DE OFFICIO DIVERGENCE ALREADY IN THE LAYER").

## For each item

1. `question`: the question the Thomasius section answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the source answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `thomasius_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `as_off`: true when the item shows a De officio divergence and this pair is the same disagreement (the same question, and *De iure naturae* answers it as *De officio* does). Otherwise false.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

`{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","thomasius_answer","as_off","confidence"}]}]}`, every item and every candidate (`key` = the segment key, as DJN88:II.3.10). Reply with one line: items; follows / partly / diverges; as_off.
