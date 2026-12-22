# Screen: where does Bellarmine answer a question of Aquinas, or of his own earlier work, differently?

Robert Bellarmine SJ wrote *De laicis sive saecularibus* (*Controversiae*, first printed 1588; here the Paris print of 1620): civil power, its origin, war, the magistrate's care of religion, the punishment of heretics. In the *Tractatus de potestate summi pontificis in rebus temporalibus* (Rome 1610) he defends the Pope's indirect power over kings against William Barclay. He builds on Aquinas's *Summa theologiae* (II-II qq. 10–12 on unbelief, heresy and apostasy; q. 40 on war) and, in the *Tractatus*, on his own *De laicis*. The layer being built marks the **divergences**: the places where Bellarmine answers a question that the earlier text answers, and answers it differently. The Bellarmine section is given first in each item. The earlier text is the candidate segment: an article of Aquinas, or a unit of *De laicis*.

Keys: STH:II-II q. 11 a. 3 = Aquinas, Summa theologiae II-II, question 11, article 3 (its arguments [arg.], sed contra [s. c.], body [co.] and replies [ad]). LAI:XXI.4 = De laicis, chapter XXI, paragraph unit 4. Bellarmine's units: the same pattern (chapter, unit); in the *Tractatus* also Praef (the preface) and S1–S6 (the testimonies of writers by nation and of the councils). Aquinas's answer is in the body (co.) and the replies (ad); the arguments (arg.) are the positions he rejects. A difference of authorities does not count.

## What a divergence is

The earlier text answers the question the Bellarmine section treats, and Bellarmine gives a different or opposite answer: a different rule, a different ground for the rule, a different definition, a condition or exception that changes the result, an opposite conclusion, or a refusal to decide what the earlier text decides. Bellarmine often reports Aquinas and then interprets him: count it when the interpretation changes what Aquinas holds, or when Bellarmine says plainly that he holds otherwise. Bellarmine reports opinions of others and rejects them: his own answer is what counts.

Not a divergence: the same answer in other words; Bellarmine explaining or extending Aquinas without changing his answer; a different topic; an argument Bellarmine reports and rejects; differences of style, length, examples, order or authorities.

## Input (a text file, path given)

Items, one per Bellarmine section: "ITEM n: <unit>", the Latin section, then the candidate segments: "SEGMENT <key>", with why it is a candidate: "reuse" (shared wording found) or "vocabulary" (the segment with the most words in common). Most "vocabulary" pairs treat different questions. Shared wording often means a quotation, which Bellarmine may then interpret differently.

## For each item

1. `question`: the question the Bellarmine section answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the earlier segment answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer` (the earlier text's answer), `later_answer` (Bellarmine's): one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","later_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
