# Screen: where does Hutcheson's *Philosophiae moralis institutio compendiaria* (1745) answer a question of Pufendorf or Carmichael differently?

Francis Hutcheson's *Philosophiae moralis institutio compendiaria* (Glasgow 1742; here the second edition, 1745) is a compend for students: ethics (Liber I), natural jurisprudence (Liber II), economics and politics (Liber III), in numbered sections. His preface names Pufendorf's *De officio hominis et civis* and Gershom Carmichael's supplements and observations on it as sources, and says Carmichael's notes are worth more than Pufendorf's text. Hutcheson grounds morals in a moral sense and benevolence, where Pufendorf grounds obligation in the command of a superior. The layer being built marks the **divergences**: the places where Hutcheson answers a question that Pufendorf or Carmichael answers, and answers it differently.

Sources: `OFF73` Pufendorf, *De officio hominis et civis* (Lund 1673, Latin), by book, chapter and § (OFF73:I.2.5 = book I, chapter 2, § 5). `CAR24` Carmichael's own words in his edition of *De officio* (Edinburgh 1724): his observations on a § of Pufendorf (CAR24:I.2.5.n0 = the first observation on I.2.5) and his Supplementa (CAR24:S2.3 = Supplementum II, § 3) and preface. Authors not in the collection (Aristotle, Cicero, Locke, Shaftesbury, Hobbes) do not count.

## What a divergence is

The source answers the question the Hutcheson section treats, and Hutcheson gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Count a silent difference too.

Not a divergence: the same answer in other words; a different topic; a citation for a fact, an example or further reading; a point the source makes and Hutcheson omits, unless the omission changes the rule; differences of style, length, examples or authorities.

## Input (a text file, path given)

Items, one per Hutcheson section: "ITEM n: <unit>" (II.4.3 = Liber II, Caput IV, section III), the LATIN section with its notes, then the candidate source segments: "SEGMENT <key>", with why it is a candidate: "reuse" (shared wording found) or "vocabulary" (the segment with the most words in common). Most "vocabulary" pairs treat different questions.

## For each item

1. `question`: the question the Hutcheson section answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the source answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `hutcheson_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.
## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","hutcheson_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
