# Screen: where does Pufendorf's *Jus feciale divinum* (1695) answer a question of Grotius or of Thomasius differently?

Samuel Pufendorf's *Jus feciale divinum, sive de consensu et dissensu Protestantium* (Lübeck 1695, posthumous) asks whether Lutherans and Reformed can be united: toleration, political and ecclesiastical; disputes over doctrine and over interests; the union formula of 1683, which § 13 quotes in its own §§ I–XXIV with Pufendorf's notes; then the whole of religion as a covenant between God and men (the covenant of nature, of grace, the mediator, the person of Christ, the sacraments, the Eucharist), and the points of dispute: the Eucharist, predestination, universal grace, Jurieu's proposal for peace among Protestants. Pufendorf cites Grotius once and Thomasius never. The layer being built marks the **divergences**: the places where Pufendorf answers a question that a source answers, and answers it differently.

Sources: `JBP46` Grotius, *De iure belli ac pacis* (Amsterdam 1646, Latin); `THO88` Christian Thomasius, *Institutiones jurisprudentiae divinae* (1688), which builds on Pufendorf's natural law and sets divine positive universal law apart from it. The confessions, Jurieu, Calixtus and the theologians are not in the collection: a difference from them alone does not count.

## What a divergence is

The source answers the question the Pufendorf unit treats, and Pufendorf gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Count a silent difference too.

Not a divergence: the same answer in other words; a different topic; a citation for a fact, an example or further reading; a point the source makes and Pufendorf omits, unless the omission changes the rule; differences of style, length, examples or authorities.

## Input (a text file, path given)

Items, one per Pufendorf unit: "ITEM n: <unit>" (S.12 = § 12; F.3 = § III of the union formula quoted in § 13, with Pufendorf's note: judge Pufendorf's note, not the formula), the LATIN text, then the candidate source sections: "SEGMENT <key>" (JBP46:II.20.44 = Grotius II.20.44; JBP46:Prol.52 = his Prolegomena § 52; THO88:II.1.12 = Thomasius, book II, ch. 1, § 12; THO88:Diss.40 = his Dissertatio prooemialis § 40), with why it is a candidate: "vocabulary" (the section shares many words with the unit) or "topic" (Grotius's sections on religion and the state). Most candidates treat different questions.

## For each item

1. `question`: the question the Pufendorf unit answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the source answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `pufendorf_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","pufendorf_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
