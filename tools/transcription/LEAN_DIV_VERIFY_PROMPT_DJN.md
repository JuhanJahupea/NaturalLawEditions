# Verify and write up: where Pufendorf's *De jure naturae et gentium* (Amsterdam 1688) answers a question of Grotius differently

Input (one text file, path given): flagged pairs. Each ITEM gives the Pufendorf § (id, e.g. II.6.6 = Book II, chapter 6, § 6; Praef1 = the preface of 1672; Praef2 = the preface of 1684; the side title and the Latin text), the Grotius SEGMENT (whole up to 15000 characters) and the FIRST READER's judgement (question, relation, the two answers).

Source: `JBP46` Grotius, *De iure belli ac pacis* (Amsterdam 1646, Latin). Pufendorf names Grotius often, quotes him and argues with him. Hobbes is not in the collection in Latin, and a difference from Hobbes alone does not count. Copied wording with the same rule is not a divergence.

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where Grotius answers the question the Pufendorf § treats, and Pufendorf gives a different or opposite answer: a different rule, a different ground for the rule, a different method of proof, a condition or distinction that changes the result, an opposite conclusion, or a refusal to decide what Grotius decides. The same answer in other words, a different topic, a citation for a fact or further reading, an omission that changes nothing, a correction of Grotius's reading of an ancient author that leaves the rule as it was, or a difference of style, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if Grotius answers the question Pufendorf answers and Pufendorf's answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what Grotius holds, cited as "Grotius, DIBP II.2.6" or "Grotius, DIBP Prol. 41". Second: what Pufendorf holds instead. Third (optional): the exact point of difference, and whether Pufendorf names Grotius. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of Grotius's answer, copied from the segment, one clause or sentence.
- `pufendorf_passage`: the exact Latin words of Pufendorf's answer, copied from the §, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/vNNN.txt` and an output file `<dir>/out/vNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","source_ref","verdict","relation","severity","question","comment","source_passage","pufendorf_passage","confidence","reject_reason"}]}`, one per item (`source_ref` = the segment key). When all batches are done, reply with one line per batch: items; kept by relation and rejected.
