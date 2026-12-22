# Screen: where does *De veritate* answer a question of *De iure belli ac pacis* differently?

Hugo Grotius published *De iure belli ac pacis* (JBP) in 1625; the text here is the Amsterdam edition of 1646. In 1627 he published *De veritate religionis christianae* (the Latin version of his Dutch poem of 1622), a defence of the Christian religion in six books, with his own annotations from 1640. The text here is Le Clerc's edition of 1724: Grotius's sections with Grotius's notes and Le Clerc's (ending "Clericus" or "Idem"). Both works treat some of the same questions: the existence and providence of God, the immortality of the soul, the law of nature and the Gospel's precepts, revenge, war, oaths, marriage, the use of force in religion. The layer being built marks the **divergences**: the places where *De veritate* answers a question that JBP answers, and answers it differently. The later text is the section given first in each item (*De veritate*). The earlier text is the candidate segment (JBP).

Keys: De veritate units: I.7 = book I, § 7. JBP units: JBP:II.20.45 = book II, chapter 20, § 45; JBP:Prol.12 = Prolegomena, § 12; .0 is a chapter's opening. Grotius cites authorities in both texts; a difference of authorities does not count. A point made only in Le Clerc's note is Le Clerc's, not Grotius's: say so in your answer.

## What a divergence is

The earlier text answers the question the later section treats, and the later section gives a different or opposite answer: a different rule, a different ground for the rule, a condition or exception that changes the result, an opposite conclusion, or a refusal to decide what the earlier text decides. Count a silent change too. A stricter or looser rule in the defence of the faith than in the treatise of law counts.

Not a divergence: the same answer in other words; a different topic; a sentence copied with small changes of wording; a point the earlier text makes and the later omits, unless the omission changes the rule; differences of style, length, examples, order or authorities.

## Input (a text file, path given)

Items, one per section of the later text: "ITEM n: <unit>", the LATIN section of *De veritate* (with its notes), then the candidate segments of the earlier text: "SEGMENT <key>", with why it is a candidate: "reuse" (shared wording found) or "vocabulary" (the segment with the most words in common). Most "vocabulary" pairs treat different questions. Shared wording often means the same answer.

## For each item

1. `question`: the question the later section answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the earlier segment answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer` (the earlier text's answer), `later_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","later_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
