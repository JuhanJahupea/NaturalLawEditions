# Verify and write up: where Locke's First Treatise answers a question of Filmer differently (*Two Treatises of Government*, London 1764)

Input (one text file, path given): flagged pairs, grouped by the Locke section. Each UNIT gives the whole Locke section (I.21 = First Treatise § 21; the text of 1764 with Locke's notes). Under it, each ITEM gives one passage of Filmer that the section quotes or cites: *Patriarcha* (London 1680, by chapter and section: I.3 = chapter I, section 3, with the page), or a page of Filmer's tracts in the volume of 1679 and the next page (the Observations upon Aristotle, the Observations on Hobbes, Milton and Grotius, the Anarchy of a Limited or Mixed Monarchy, the Directions for Obedience; Locke cites them as "O." with the pages of 1684). Then the FIRST READER's judgement: question, relation, the two answers, confidence.

The first reader's judgement is to be checked against the texts. Do not trust it.

## What the layer records

A divergence is a place where Filmer, in the passage, answers a question and Locke gives a different or opposite answer: a different rule, a different ground for the rule, a different reading of a text of Scripture that decides the question of right, a condition or exception that changes the result, an opposite conclusion, or a rejection of Filmer's inference. These do not count: Locke's complaint that Filmer gives no proof, contradicts himself or is obscure, where Locke gives no answer of his own to the question; mockery; a passage Filmer reports from another author and rejects; a different topic; agreement.

Most sections of the First Treatise refute Filmer. Keep a pair only where the Filmer passage itself states the answer Locke rejects, and Locke states his own answer in this section. Where Locke answers several passages of Filmer on the same question in the same section, keep the pair whose passage states Filmer's answer most fully, and reject the others as repeats.

## For each item decide

- `verdict`: `keep` or `reject`.
- `relation` (if keep): `diverges` or `partly` (Locke grants the answer but adds or drops a qualification or ground that changes what it does).
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground, or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what Filmer holds, cited as "Filmer, Patriarcha I.3 (p. 12)" or "Filmer, Observations on Grotius (1684, p. 223)". Second: what Locke holds instead. Third (optional): the exact point of difference (the text of Scripture, the ground, the inference). Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of Filmer's answer, copied from the FILMER text of the item, one clause or sentence.
- `locke_passage`: the exact words of Locke's answer, copied from the LOCKE section (its text, not a note), one clause or sentence. Not a sentence in which Locke quotes Filmer.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Your message gives the input file `<dir>/in/vNN.txt` and the output file `<dir>/out/vNN.json`. Read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file, spelling, capitals and stops included: the merge tool places it in the text and rejects what it cannot find.

## Output

`{"items":[{"key","unit","verdict","relation","severity","question","comment","source_passage","locke_passage","confidence","reject_reason"}]}`, one per ITEM (`key` copied from the ITEM line, e.g. "I.21.s1"). When done, reply with one line: items; kept by relation and rejected.
