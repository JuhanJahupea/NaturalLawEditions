# Verify and write up: where Turnbull's *Principles of Moral and Christian Philosophy* (1740) answers a question of Hutcheson differently

Input (one text file, path given): flagged pairs. Each ITEM gives a paragraph of Turnbull's *Principles of Moral and Christian Philosophy* (London 1740; M1.4.29 = vol. I, Part I, chapter IV, paragraph 29; M2 = Part II; MC = the Conclusion; Pref = the preface; C1–C4 = vol. II, Sections I–IV; [note a] = Turnbull's note; a long paragraph is cut around the place), the Hutcheson SEGMENT (cut around the place) and the FIRST READER's judgement (question, relation, the two answers).

Sources: `HUT26` Hutcheson's *Inquiry into the Original of our Ideas of Beauty and Virtue* (second edition, 1726; I.1.3 = Treatise I, Section I, article III; Pref = the preface). `HUT28` his *Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense* (1728; III = the *Essay on the Passions*, IV = the *Illustrations*; III.6.3 = Treatise III, Section VI, article 3). Turnbull calls Hutcheson "the writer from whom I have borrowed most" and copies him at length, often with a note "whose words I here use". He sets Hutcheson's account of the passions and the moral sense inside his own doctrine of good general laws.

The first reader's judgement is to be checked against the texts. Do not trust it. Most items come with the relation "follows" (the first reader found that Turnbull gives Hutcheson's answer); some with "partly". Keep an item only where you find a difference in substance yourself.

## What the layer records

A divergence is a place where Hutcheson answers the question the Turnbull paragraph treats, and Turnbull gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what Hutcheson decides. Where Turnbull copies Hutcheson, a change of a word, an added ground or a dropped qualification counts only if it changes the claim. The same answer in other words, a different topic, a citation for further reading, an application of Hutcheson's answer to a new case, an omission that changes nothing, or a difference of style, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if Hutcheson answers the question the paragraph answers and Turnbull's answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what Hutcheson holds, cited as "Hutcheson, Inquiry II.7.1" or "Hutcheson, Essay on the Passions III.6.3" (Treatise IV: "Hutcheson, Illustrations upon the Moral Sense IV.4.1"). Second: what Turnbull holds instead. Third (optional): the exact point of difference, and whether Turnbull names Hutcheson or copies his words here. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of Hutcheson's answer, copied from the segment, one clause or sentence.
- `turnbull_passage`: the exact words of Turnbull's answer, copied from the paragraph (its text or its note), one clause or sentence. Not words Turnbull copies unchanged from Hutcheson, unless the change is in them.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Your message gives the input file `<dir>/in/vNN.txt` and the output file `<dir>/out/vNN.json`. Read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file, spelling, capitals and stops included: the merge tool places it in the text and rejects what it cannot find.

## Output

`{"items":[{"unit","source_ref","verdict","relation","severity","question","comment","source_passage","turnbull_passage","confidence","reject_reason"}]}`, one per ITEM (`source_ref` = the segment key, e.g. "HUT28:III.6.3"). When done, reply with one line: items; kept by relation and rejected.
