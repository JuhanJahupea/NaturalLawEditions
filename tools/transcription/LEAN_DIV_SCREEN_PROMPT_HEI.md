# Screen: where does Heineccius's *Elementa iuris naturae et gentium* (1738) answer a question of Grotius or Pufendorf differently?

Johann Gottlieb Heineccius's *Elementa iuris naturae et gentium* (Halle 1738) is a textbook of natural law in numbered §§, each with notes. He cites Grotius and Pufendorf often, to follow them, to correct them, or to reject them: he denies that sociality is the principle of natural law and puts love, ruled by God's will, in its place. The layer being built marks the **divergences**: the places where Heineccius answers a question that Grotius or Pufendorf answers, and answers it differently.

Sources: `JBP46` Grotius, *De iure belli ac pacis* (Amsterdam 1646, Latin); `OFF73` Pufendorf, *De officio hominis et civis* (Lund 1673, Latin); `PUF34` Pufendorf, *De iure naturae et gentium* in Barbeyrac's French (1734; the Latin text of 1688). The collection holds no Latin of the *De iure naturae et gentium*.

## What a divergence is

The source answers the question the Heineccius § treats, and Heineccius gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Heineccius often says so himself ("Grotii sententiam euertit", "contra Grotium", "parum verosimilis"); also count a silent difference.

Not a divergence: the same answer in other words; a different topic; a citation for a fact, an example or further reading; a point the source makes and Heineccius omits, unless the omission changes the rule; differences of style, length, examples or authorities.

## Input (a text file, path given)

Items, one per Heineccius §: "ITEM n: <unit>" (I.75 = Liber I, § 75), the LATIN § with its notes, TURNBULL'S ENGLISH of the § (to help you read the Latin; never quote it), then the candidate source sections: "SEGMENT <key>" (JBP46:II.8.1 = Grotius II.8.1; JBP46:Prol.12 = his Prolegomena § 12; OFF73:I.12.7; PUF34:Liv. II ch. III § 10), with why it is a candidate: "cited" (Heineccius cites the section) or "reuse" (shared wording found).

## For each item

1. `question`: the question the Heineccius § answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the source answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `heineccius_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

Heineccius cites a section mostly to send the reader to it; expect `follows` in most pairs.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","heineccius_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
