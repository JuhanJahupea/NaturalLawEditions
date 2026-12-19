# Verify and write up: where Suárez, Grotius or Aquinas answer a question of Culverwell's *Discourse of the Light of Nature* (1652) differently

Input (one text file, path given): pairs. Each ITEM gives the Culverwell unit (VI.12 = chapter VI, unit 12; English, with his Latin, Greek and Hebrew quotations), the source SEGMENT (whole up to 15000 characters) and, where there was one, the FIRST READER's judgement (question, relation, the two answers). A pair with no first reader comes from a quotation of the source in the unit or from Culverwell naming it.

Sources: `LEG` Suárez, *Tractatus de legibus ac Deo legislatore* (Coimbra 1612), by book, chapter and § (LEG:II.6.3). `JBP` Grotius, *De iure belli ac pacis* (1646 text), by book, chapter and § (JBP:I.1.10), with Grotius's notes. `STH` Aquinas, *Summa theologiae*, Leonine text, by article (STH:I-II q. 94 a. 2: its arguments [arg.], sed contra [s. c.], body [co.] and replies [ad]; Aquinas's answer is in the body and the replies). Culverwell (died 1651) knew all three and names each.

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where the source answers the question the Culverwell unit treats, and Culverwell gives a different or opposite answer: a different rule, a different ground for the rule, a condition or exception that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Culverwell's open disagreements count ("I cannot consent to the learned Suarez"), and so do silent changes of a doctrine he takes from the source. An opinion the source reports and rejects is not its answer. The same answer in other words, a quotation used with approval, a different topic, Culverwell's sermon style, his Scripture proofs, an omission that changes nothing, or a difference of order, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if the source answers the question Culverwell answers and his answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what the source holds, cited as "Suárez, De legibus II.6.3", "Grotius, De iure belli ac pacis I.1.10" or "Aquinas, Summa theologiae I-II q. 94 a. 2". Second: what Culverwell holds instead. Third (optional): the exact point of difference, and whether Culverwell names the source. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of the source's answer, copied from the segment, one clause or sentence.
- `culverwell_passage`: the exact words of Culverwell's answer, copied from the unit, one clause or sentence, spelling as printed.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/vNNN.txt` and an output file `<dir>/out/vNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","source_ref","verdict","relation","severity","question","comment","source_passage","culverwell_passage","confidence","reject_reason"}]}`, one per item (`source_ref` = the segment key). When all batches are done, reply with one line per batch: items; kept by relation and rejected.
