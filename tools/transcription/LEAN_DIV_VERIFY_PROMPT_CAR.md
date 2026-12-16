# Verify and write up: where Carmichael's observation answers the question of Pufendorf's section differently (*De officio*, Edinburgh 1724)

Input (one text file, path given): flagged observations. Each ITEM gives the Pufendorf section (id; the Latin text as Carmichael printed it), one OBSERVATION of Carmichael on it (its index nK and mark), and the FIRST READER's judgement (question, relation, the two answers). Letters in braces were supplied from another copy.

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where Pufendorf, in the section, answers a question and the observation gives a different or opposite answer: a different rule, a different ground for the rule, a definition that changes what falls under it, a condition or exception that changes the result, an opposite conclusion, or a rejection of Pufendorf's reasoning. An explanation, an example, references, a point the section does not treat, agreement, or a correction of another author (Barbeyrac, Titius, Grotius, Hobbes) that leaves Pufendorf's view in this section standing does not count.

## For each item decide

- `verdict`: `keep` if the section states an answer and the observation's answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what Pufendorf holds, cited as "Pufendorf, De officio I.9.13" (the section id; "Pufendorf, Praefatio" for AP units). Second: what Carmichael holds instead. Third (optional): the exact point of difference, and whom Carmichael follows or names (Barbeyrac, Grotius, Cumberland, Locke). Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact Latin words of Pufendorf's answer, copied from the section, one clause or sentence.
- `carmichael_passage`: the exact Latin words of Carmichael's answer, copied from the observation, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/vNNN.txt` and an output file `<dir>/out/vNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file, braces and accents included: the merge tool places it in the text and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","note","verdict","relation","severity","question","comment","source_passage","carmichael_passage","confidence","reject_reason"}]}`, one per item (`note` = "n0", "n1" … as in the ITEM line). When all batches are done, reply with one line per batch: items; kept by relation and rejected.
