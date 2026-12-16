# Verify and write up: where Hutcheson's *A System of Moral Philosophy* (1755) answers a question of Pufendorf, Carmichael or his own *Institutio* differently

Input (one text file, path given): flagged pairs. Each ITEM gives the Hutcheson section of the *System* (id, e.g. II.4.3 = Book II, chapter IV, section III; the English text with Hutcheson's notes), the source SEGMENT (whole up to 15000 characters) and the FIRST READER's judgement (question, relation, the two answers).

Sources: `OFF73` Pufendorf, *De officio hominis et civis* (Lund 1673, Latin), by book, chapter and §. `CAR24` Carmichael's own words in his edition of *De officio* (Edinburgh 1724): his observations on a § of Pufendorf (key ending .n0, .n1 ...), his Supplementa (S1–S4) and preface. `INST` Hutcheson's own Latin compend of the same course, *Philosophiae moralis institutio compendiaria* (Glasgow 1742; second edition 1745), by book, chapter and section (INST:II.4.3). The *System* was written in the 1730s, before the compend, and printed after Hutcheson's death in 1755. A difference between the two books is a change or a difference of emphasis in Hutcheson's own teaching, not a reply to the compend.

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where the source answers the question the *System* section treats, and the *System* gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. The same answer in other words, a different topic, a citation for a fact or further reading, an omission that changes nothing, the compend's brevity, or a difference of style, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if the source answers the question the *System* answers and the *System*'s answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what the source holds, cited as "Pufendorf, De officio I.2.5", "Carmichael, observation on De officio I.2.5", "Carmichael, Supplementum II.3" or "Hutcheson, Institutio II.4.3". Second: what the System holds instead. Third (optional): the exact point of difference, and whether Hutcheson names the source. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of the source's answer, copied from the segment, one clause or sentence.
- `hutcheson_passage`: the exact English words of the *System*'s answer, copied from the section, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.
## How to work

Your message lists the batches: for each, an input file `<dir>/in/vNNN.txt` and an output file `<dir>/out/vNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","source_ref","verdict","relation","severity","question","comment","source_passage","hutcheson_passage","confidence","reject_reason"}]}`, one per item (`source_ref` = the segment key). When all batches are done, reply with one line per batch: items; kept by relation and rejected.
