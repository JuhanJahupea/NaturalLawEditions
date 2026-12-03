# Verify and write up: where Burlamaqui's *Principes du droit politique* answers a source's question differently

Input JSON (path given): a list of flagged pairs. Each item:
{"burlamaqui_sec": "P2.3.4", "burlamaqui_text", "source_ref": "PUF34:Liv. VII ch. VI § 10", "source_text", "screen": {"question", "relation", "source_answer", "burlamaqui_answer", "source_passage", "burlamaqui_passage"}}

Burlamaqui's text is the *Principes du droit politique* (Amsterdam 1751). `source_text` is the whole source segment (cut at 15000 characters): `PUF34` Pufendorf, *Le droit de la nature et des gens*, trad. Barbeyrac (1734); `DEV56` Pufendorf, *Les devoirs de l'homme et du citoyen*, trad. Barbeyrac (1756 printing); `GRO24` Grotius, *Le droit de la guerre et de la paix*, trad. Barbeyrac (1724). A `source_ref` ending in "|notes" is Barbeyrac's notes to the section, each opening with its mark.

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

## Output

Write with python3 a JSON file (path given): `{"items":[{"burlamaqui_sec","source_ref","verdict","relation","severity","question","comment","source_passage","burlamaqui_passage","confidence","reject_reason"}]}`. Check that each passage is an exact substring of its text before writing. Work through every item. Keep helper files in your scratch folder (given). Reply with two lines: number of items; kept by relation and rejected.
