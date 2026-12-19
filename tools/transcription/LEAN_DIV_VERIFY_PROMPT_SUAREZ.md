# Verify and write up: where Suárez answers a question of Aquinas, or of his own earlier work, differently

Input (one text file, path given): flagged pairs. Each ITEM gives the Suárez section (De legibus, Coimbra 1612; Defensio fidei, Coimbra 1613; or De triplici virtute theologica, 1621; the Latin), the SEGMENT of the earlier text (whole up to 15000 characters) and the FIRST READER's judgement (question, relation, the two answers).

Texts: `STH` Aquinas, *Summa theologiae*, Leonine text, by article (STH:I-II q. 94 a. 2: its arguments [arg.], sed contra [s. c.], body [co.] and replies [ad]; Aquinas's answer is in the body and the replies). `LEG` Suárez, *De legibus* (1612), by book, chapter and § (LEG:I.5.12; LEG:II.0.1 = the introduction of book II). `DFI` *Defensio fidei* (1613), the same (DFI:III.5.7). In *De triplici virtute*, XVIII.2.3 = De fide, disputation XVIII, section 2, § 3; XIII.4.2 = De charitate, disputation XIII (on war), section 4, § 2.

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where the earlier text answers the question the later section treats, and the later section gives a different or opposite answer: a different rule, a different ground for the rule, a condition or exception that changes the result, an opposite conclusion, or a refusal to decide what the earlier text decides. Suárez's departures from Aquinas count, and so do his revisions of his own earlier argument; Suárez's interpretation of Aquinas counts when it changes what Aquinas holds. An opinion Suárez reports and rejects is not his answer. The same answer in other words, a different topic, a sentence copied with small changes, an omission that changes nothing, or a difference of style, order, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if the earlier text answers the question the later section answers and the later answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what the earlier text holds, cited as "Aquinas, ST I-II q. 94 a. 2" or "De legibus III.2.4". Second: what the later text holds instead. Third (optional): the exact point of difference. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of the earlier text's answer, copied from the segment, one clause or sentence.
- `later_passage`: the exact Latin words of the later section's answer, copied from the section, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/vNNN.txt` and an output file `<dir>/out/vNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","source_ref","verdict","relation","severity","question","comment","source_passage","later_passage","confidence","reject_reason"}]}`, one per item (`source_ref` = the segment key). When all batches are done, reply with one line per batch: items; kept by relation and rejected.
