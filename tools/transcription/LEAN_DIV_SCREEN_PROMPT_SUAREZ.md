# Screen: where does Suárez answer a question of Aquinas, or of his own earlier work, differently?

Francisco Suárez SJ published *De legibus ac Deo legislatore* (Coimbra 1612), the *Defensio fidei* (Coimbra 1613) and, after his death, *De triplici virtute theologica* (1621). He builds on Aquinas's *Summa theologiae* (I-II qq. 90–97 on law; II-II qq. 10–12 on unbelief and apostasy, 40–42 on war, strife and sedition) and often departs from it. The layer being built marks the **divergences**: the places where Suárez answers a question that the earlier text answers, and answers it differently. The Suárez section is given first in each item. The earlier text is the candidate segment: an article of Aquinas, or a unit of Suárez's own earlier work.

Keys: STH:I-II q. 90 a. 1 = Aquinas, Summa theologiae I-II, question 90, article 1 (its arguments [arg.], sed contra [s. c.], body [co.] and replies [ad]). LEG:I.5.12 = De legibus, book I, chapter 5, § 12 (LEG:II.0.1 = the introduction of book II). DFI:III.5.7 = Defensio fidei, book III, chapter 5, § 7. Suárez's units: the same pattern; in De triplici virtute XVIII.2.3 = De fide, disputation XVIII, section 2, § 3, and XIII.4.2 = De charitate, disputation XIII (on war), section 4, § 2. Aquinas's answer is in the body (co.) and the replies (ad); the arguments (arg.) are the positions he rejects. A difference of authorities does not count.

## What a divergence is

The earlier text answers the question the Suárez section treats, and Suárez gives a different or opposite answer: a different rule, a different ground for the rule, a different definition, a condition or exception that changes the result, an opposite conclusion, or a refusal to decide what the earlier text decides. Suárez often reports Aquinas and then interprets him: count it when the interpretation changes what Aquinas holds, or when Suárez says plainly that he holds otherwise. Suárez reports opinions of others and rejects them: his own answer is what counts.

Not a divergence: the same answer in other words; Suárez explaining or extending Aquinas without changing his answer; a different topic; an argument Suárez reports and rejects; differences of style, length, examples, order or authorities.

## Input (a text file, path given)

Items, one per Suárez section: "ITEM n: <unit>", the Latin section, then the candidate segments: "SEGMENT <key>", with why it is a candidate: "reuse" (shared wording found) or "vocabulary" (the segment with the most words in common). Most "vocabulary" pairs treat different questions. Shared wording often means a quotation, which Suárez may then interpret differently.

## For each item

1. `question`: the question the Suárez section answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the earlier segment answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer` (the earlier text's answer), `later_answer` (Suárez's): one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","later_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
