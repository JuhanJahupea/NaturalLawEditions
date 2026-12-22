# Verify and write up: where *De veritate* answers a question of *De iure belli ac pacis* differently

Input (one text file, path given): flagged pairs. Each ITEM gives the section of the later text (Grotius, *De veritate religionis christianae*, 1627, with his annotations of 1640 and Le Clerc's notes, in Le Clerc's edition of 1724; the Latin with its notes), the SEGMENT of the earlier text (*De iure belli ac pacis*, 1625, in the Amsterdam edition of 1646; whole up to 15000 characters) and the FIRST READER's judgement (question, relation, the two answers).

Texts: *De veritate* by book and § (I.7). *De iure belli ac pacis* (JBP) by book, chapter and § (II.20.45; Prol.12 = Prolegomena, § 12; .0 is a chapter's opening). Le Clerc's notes end "Clericus" or "Idem"; a point that stands only in them is Le Clerc's, and the comment must say so.

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where the earlier text answers the question the later section treats, and the later section gives a different or opposite answer: a different rule, a different ground for the rule, a condition or exception that changes the result, an opposite conclusion, or a refusal to decide what the earlier text decides. A stricter or looser rule in the defence of the faith than in the treatise of law counts. The same answer in other words, a different topic, a sentence copied with small changes, an omission that changes nothing, or a difference of style, order, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if the earlier text answers the question the later section answers and the later answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what the earlier text holds, cited as "De iure belli ac pacis II.20.45". Second: what the later text holds instead. Third (optional): the exact point of difference. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of the earlier text's answer, copied from the segment, one clause or sentence.
- `later_passage`: the exact Latin words of the later section's answer, copied from the section, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/vNNN.txt` and an output file `<dir>/out/vNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","source_ref","verdict","relation","severity","question","comment","source_passage","later_passage","confidence","reject_reason"}]}`, one per item (`source_ref` = the segment key). When all batches are done, reply with one line per batch: items; kept by relation and rejected.
