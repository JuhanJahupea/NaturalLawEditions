# Verify and write up: where Hutcheson's *Inquiry into the Original of our Ideas of Beauty and Virtue* (1726) answers a question of Pufendorf or Cumberland differently

Input (one text file, path given): flagged pairs. Each ITEM gives the section of the *Inquiry* (id: II.7.1 = Treatise II, Section VII, article I; I.3.5 = Treatise I, Section III, article V; II.0.0 = the introduction to Treatise II; Pref.7 = the preface, paragraph 7; the English text of the second edition, 1726), the source SEGMENT (whole up to 15000 characters) and the FIRST READER's judgement (question, relation, the two answers).

Sources: `OFF73` Pufendorf, *De officio hominis et civis* (Lund 1673, Latin), by book, chapter and §. `CUM72` Richard Cumberland, *De legibus naturae* (London 1672, Latin), by chapter and § (Prol = the Prolegomena). Hutcheson names both four times: Pufendorf's single principle of sociableness (I.3.5); the reflection of Cumberland or Pufendorf (II.1.4); interest proves benevolence the best course, "as Cumberland and Puffendorf have prov'd" (II.7.1, II.7.12). His theory of a moral sense answers Shaftesbury, Mandeville and the egoists, who are not in the collection.

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where the source answers the question the *Inquiry* section treats, and the *Inquiry* gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. The same answer in other words, a different topic, a citation for a fact or further reading, an omission that changes nothing, or a difference of style, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if the source answers the question the *Inquiry* answers and the *Inquiry*'s answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what the source holds, cited as "Pufendorf, De officio I.2.5" or "Cumberland, De legibus naturae V.27". Second: what the Inquiry holds instead. Third (optional): the exact point of difference, and whether Hutcheson names the source. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of the source's answer, copied from the segment, one clause or sentence.
- `hutcheson_passage`: the exact English words of the *Inquiry*'s answer, copied from the section, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.
## How to work

Your message lists the batches: for each, an input file `<dir>/in/vNNN.txt` and an output file `<dir>/out/vNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","source_ref","verdict","relation","severity","question","comment","source_passage","hutcheson_passage","confidence","reject_reason"}]}`, one per item (`source_ref` = the segment key). When all batches are done, reply with one line per batch: items; kept by relation and rejected.
