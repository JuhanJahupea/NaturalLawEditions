# Verify and write up: where Burlamaqui's *Principes du droit politique* answers a source's question differently

Input (a text file, path given): flagged pairs. Each ITEM gives Burlamaqui's section (id and text), the source SEGMENT (whole up to 15000 characters) and the FIRST READER's judgement (question, relation, the two answers).

Burlamaqui's text is the *Principes du droit politique* (Amsterdam 1751). Sources: `PUF34` Pufendorf, *Le droit de la nature et des gens*, trad. Barbeyrac (1734); `DEV56` Pufendorf, *Les devoirs de l'homme et du citoyen*, trad. Barbeyrac (1756 printing); `GRO24` Grotius, *Le droit de la guerre et de la paix*, trad. Barbeyrac (1724). A segment key ending in "|notes" is Barbeyrac's notes to the section, each opening with its mark.

The "screen" is a first reader's judgement. Check it against the texts. Do not trust it.

## What the layer records

A divergence is a place where the source offered Burlamaqui an answer to the question his section treats, so that he could have used it (and sometimes did use part of it), and he chose to make a different or opposite point: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. The same answer in other words, a different topic, an omission that changes nothing, or a difference of style, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if the source answers the question Burlamaqui's section answers and his answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` or `partly`.
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what the source holds, cited as "Pufendorf, DNG VII.6.10", "Barbeyrac, DNG VII.6.10 n. 2", "Pufendorf, Devoirs II.9.4", "Grotius, DGP I.3.8", "Barbeyrac, DGP I.3.8 n. 1". Second: what Burlamaqui holds instead. Third (optional): the exact point of difference, and whether he uses part of the source. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of the source's answer, copied from `source_text`, one clause or sentence.
- `burlamaqui_passage`: the exact words of Burlamaqui's answer, copied from `burlamaqui_text`, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## How to work

Work in as few steps as you can. Read the input file with the Read tool (in parts with offset and limit if it is long). Decide. Then write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file (long s, accents, spaces before punctuation): the merge tool places it in the text and rejects what it cannot find. When done, reply with one line: the counts asked for below.

## Output

`{"items":[{"burlamaqui_sec","source_ref","verdict","relation","severity","question","comment","source_passage","burlamaqui_passage","confidence","reject_reason"}]}`, one per item (`source_ref` = the segment key). Reply: number of items; kept by relation and rejected.
