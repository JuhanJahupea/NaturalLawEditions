# Screen: where does Thomasius, in six essays on church and state (1697–1725), answer a question of Pufendorf, Grotius or his own *Institutiones* differently?

Christian Thomasius (1655–1728), jurist at Halle. The six texts, each an edition of the collection:
- `HNR07` the preface to the German Grotius (Leipzig 1707): the history of natural law before Grotius, and the confusion of reason and revelation (German, 31 numbered paragraphs, S.1–S.31).
- `MIT05` the right of Protestant princes in indifferent matters or church ceremonies (German, Halle 1705; the disputation of 1695): H.c.0 the contents of chapter c, H.c.n its § n; E.n Thomasius's letter to the respondent; Z.n the corollaries.
- `KIR25` the power of secular government to command church attendance (German, Halle 1725): S.1–S.8.
- `REL24` short theses on the right of a Christian prince in religious matters (German, Halle 1724): S.0 the foreword, S.1–S.98 the theses with Thomasius's notes. Theses 19–51 restate Pufendorf's *De habitu religionis* section by section, with corrections; the notes say where.
- `HAE97` is heresy a punishable crime? (Latin dialogue, Halle 1697): S.1–S.12, Sum the summary.
- `MAG01` theses on the crime of sorcery (Latin, Halle 1701): S.1–S.56.

The layer being built marks the **divergences**: the places where Thomasius answers a question that a source answers, and answers it differently.

Sources: `HAB87` Pufendorf, *De habitu religionis christianae ad vitam civilem* (Bremen 1687; HAB87:S.21 = § 21); `JBP46` Grotius, *De iure belli ac pacis* (Amsterdam 1646, Latin; JBP46:II.20.44 = II.20.44, JBP46:Prol.52 = Prolegomena § 52); `THO88` Thomasius, *Institutiones jurisprudentiae divinae* (1688; THO88:II.1.12 = book II, ch. 1, § 12; THO88:Diss.40 = the Dissertatio prooemialis § 40), his earlier natural law. Theologians, jurists and confessions outside these three do not count.

## What a divergence is

The source answers the question the Thomasius unit treats, and Thomasius gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Count a silent difference too. Where Thomasius restates a section of *De habitu*, a correction, a limit or an added ground counts; a faithful restatement is `follows`.

Not a divergence: the same answer in other words; a different topic; a citation for a fact, an example or further reading; a point the source makes and Thomasius omits, unless the omission changes the rule; differences of style, length, examples or authorities.

## Input (a text file, path given)

Items, one per Thomasius unit: "ITEM n: <essay>:<unit>", the German or Latin text with Thomasius's notes ("[note k)] ..."), then the candidate source sections: "SEGMENT <key>", with why it is a candidate: "cited in Thomasius's note" or "vocabulary of the English" (the English translations of the two share many words). Most vocabulary candidates treat different questions.

## For each item

1. `question`: the question the Thomasius unit answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the source answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `thomasius_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","thomasius_answer","confidence"}]}]}`, every item and every candidate (`unit` as in the ITEM line, e.g. "REL24:S.21"). When all batches are done, reply with one line per batch: items; follows / partly / diverges.
