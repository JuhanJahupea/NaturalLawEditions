# Verify and write up: where Heineccius's *Elementa iuris naturae et gentium* (1738) answers a question of Grotius or Pufendorf differently

Input (one text file, path given): flagged pairs. Each ITEM gives the Heineccius § (id; the Latin text and its notes), Turnbull's English of it (1741; to help you read the Latin; never quote it), the source SEGMENT (whole up to 15000 characters) and the FIRST READER's judgement (question, relation, the two answers).

Sources: `JBP46` Grotius, *De iure belli ac pacis* (Amsterdam 1646, Latin); `OFF73` Pufendorf, *De officio hominis et civis* (Lund 1673, Latin); `PUF34` Pufendorf, *De iure naturae et gentium* in Barbeyrac's French (1734; the Latin text of 1688).

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where the source answers the question the Heineccius § treats, and Heineccius gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. The same answer in other words, a different topic, a citation for a fact or further reading, an omission that changes nothing, or a difference of style, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if the source answers the question Heineccius answers and his answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what the source holds, cited as "Grotius, DIBP II.8.1", "Pufendorf, DOHC I.12.7" or "Pufendorf, DNG II.3.10 (1688)". Second: what Heineccius holds instead. Third (optional): the exact point of difference, and whether Heineccius names the source he rejects. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of the source's answer, copied from the segment, one clause or sentence.
- `heineccius_passage`: the exact Latin words of Heineccius's answer, copied from the § or its notes, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/vNNN.txt` and an output file `<dir>/out/vNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","source_ref","verdict","relation","severity","question","comment","source_passage","heineccius_passage","confidence","reject_reason"}]}`, one per item (`source_ref` = the segment key). When all batches are done, reply with one line per batch: items; kept by relation and rejected.
