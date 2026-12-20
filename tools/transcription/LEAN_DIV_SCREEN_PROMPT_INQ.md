# Screen: where does Hutcheson's *Inquiry into the Original of our Ideas of Beauty and Virtue* (1726) answer a question of Pufendorf or Cumberland differently?

Francis Hutcheson's *Inquiry* (London 1725; second edition, corrected and enlarged, 1726) has a preface and two treatises. Treatise I, on beauty, order, harmony and design, argues for an internal sense of beauty. Treatise II, on moral good and evil, argues for a moral sense that approves benevolence without regard to the spectator's interest, and ends (Section VII) with the ideas of obligation, right, property and law. Hutcheson names Pufendorf and Cumberland four times: Pufendorf deduces all duties from the single principle of sociableness (I.3.5); a man need not have the reflection of Cumberland or Pufendorf to admire generosity (II.1.4); interest proves benevolence the best course, "as Cumberland and Puffendorf have prov'd" (II.7.1, II.7.12). The layer being built marks the **divergences**: the places where Hutcheson answers a question that Pufendorf or Cumberland answers, and answers it differently.

Sources: `OFF73` Pufendorf, *De officio hominis et civis* (Lund 1673, Latin), by book, chapter and § (OFF73:I.2.5 = book I, chapter 2, § 5). `CUM72` Richard Cumberland, *De legibus naturae* (London 1672, Latin), by chapter and § (CUM72:V.27 = chapter V, § 27; CUM72:Prol.13 = the Prolegomena, § 13). Authors not in the collection (Shaftesbury, Mandeville, Locke, Clarke, Wollaston, Hobbes, Leibniz) do not count.

## What a divergence is

The source answers the question the Inquiry section treats, and Hutcheson gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Count a silent difference too.

Not a divergence: the same answer in other words; a different topic; a citation for a fact, an example or further reading; a point the source makes and Hutcheson omits, unless the omission changes the rule; differences of style, length, examples or authorities.

## Input (a text file, path given)

Items, one per Inquiry section: "ITEM n: <unit>" (II.7.1 = Treatise II, Section VII, article I; I.3.5 = Treatise I, Section III, article V; II.0.0 = the introduction to Treatise II; Pref.7 = the preface, paragraph 7), the ENGLISH section, then the candidate source segments in Latin: "SEGMENT <key>", with why it is a candidate: "named" (Hutcheson names the author in the section, and the segment holds the doctrine he names him for), or "vocabulary" (the segment whose English translation shares the most words with the section). Most "vocabulary" pairs treat different questions.

## For each item

1. `question`: the question the Inquiry section answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the source answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `hutcheson_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.
## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","hutcheson_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
