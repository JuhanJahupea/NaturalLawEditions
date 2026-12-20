# Verify and write up: where Hutcheson's *Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense* (1728) answers a question of Pufendorf or Cumberland differently

Input (one text file, path given): flagged pairs. Each ITEM gives the section of the *Essay* (id: III.2.3 = Treatise III, Section II, article III; IV.1.5 = Treatise IV, Section I, paragraph 5; IV.0.3 = the introduction to Treatise IV, paragraph 3; IV.6.4 = Treatise IV, Section VI, article IV; Pref.7 = the preface, paragraph 7; the English text of the first edition, 1728), the source SEGMENT (whole up to 15000 characters) and the FIRST READER's judgement (question, relation, the two answers).

Sources: `OFF73` Pufendorf, *De officio hominis et civis* (Lund 1673, Latin), by book, chapter and §. `CUM72` Richard Cumberland, *De legibus naturae* (London 1672, Latin), by chapter and § (Prol = the Prolegomena). Hutcheson names both once: virtue has been shown to be the agent's interest "by Dr. Cumberland, Puffendorf, Grotius, Shaftesbury" (IV.4.2). He takes up obligation from a superior through Barbeyrac's note on Grotius (IV.1.28) and the rules of speech through Barbeyrac's note on Pufendorf (IV.3.8). Treatise III is a theory of the passions; Treatise IV answers the rationalists (Clarke, Wollaston, Burnet), who are not in the collection.

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where the source answers the question the *Essay* section treats, and the *Essay* gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. The same answer in other words, a different topic, a citation for a fact or further reading, an omission that changes nothing, or a difference of style, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if the source answers the question the *Essay* answers and the *Essay*'s answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what the source holds, cited as "Pufendorf, De officio I.2.5" or "Cumberland, De legibus naturae V.27". Second: what the Essay holds instead. Third (optional): the exact point of difference, and whether Hutcheson names the source. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of the source's answer, copied from the segment, one clause or sentence.
- `hutcheson_passage`: the exact English words of the *Essay*'s answer, copied from the section, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.
## How to work

Your message lists the batches: for each, an input file `<dir>/in/vNNN.txt` and an output file `<dir>/out/vNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","source_ref","verdict","relation","severity","question","comment","source_passage","hutcheson_passage","confidence","reject_reason"}]}`, one per item (`source_ref` = the segment key). When all batches are done, reply with one line per batch: items; kept by relation and rejected.
