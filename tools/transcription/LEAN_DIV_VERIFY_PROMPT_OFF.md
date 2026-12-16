# Verify and write up: where Pufendorf's *De officio* (1673) answers a source's question differently

Input (one text file, path given): flagged pairs. Each ITEM gives the Latin unit of *De officio hominis et civis* (Lund 1673; id and text), Barbeyrac's French of it (to help you read the Latin; never quote it), the source SEGMENT (whole up to 15000 characters) and the FIRST READER's judgement (question, relation, the two answers).

Sources, both in Barbeyrac's French: `PUF34` Pufendorf, *Le droit de la nature et des gens* (1734), which translates the second edition of the *De jure naturae et gentium* (1688), revised after *De officio*; `GRO24` Grotius, *Le droit de la guerre et de la paix* (1724). *De officio* condenses the DNG.

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where the source answers the question the Latin § treats, and the Latin gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. The same answer in fewer words, a different topic, an omission that changes nothing, or a difference of style, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if the source answers the question the Latin answers and the Latin answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what the source holds, cited as "Pufendorf, DNG VII.6.10 (1688)" or "Grotius, DGP I.3.8". Second: what *De officio* holds instead. Third (optional): the exact point of difference, and whether the DNG text of 1688 may be a later revision. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of the source's answer, copied from the segment, one clause or sentence.
- `pufendorf_passage`: the exact Latin words of the answer, copied from the Latin text, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/vNNN.txt` and an output file `<dir>/out/vNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","source_ref","verdict","relation","severity","question","comment","source_passage","pufendorf_passage","confidence","reject_reason"}]}`, one per item (`source_ref` = the segment key). When all batches are done, reply with one line per batch: items; kept by relation and rejected.
