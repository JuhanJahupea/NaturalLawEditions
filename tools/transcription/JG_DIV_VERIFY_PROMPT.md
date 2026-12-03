# Verify and write up: where Wolff's *Jus gentium* answers Grotius's question differently

Input JSON (path given): a list of flagged pairs. Each item:
{"wolff_sec": "JG.909", "wolff_margin", "wolff_text", "source_ref": "GRO24:Liv. III ch. XVIII § 1", "source_text", "screen": {"question", "relation", "source_answer", "wolff_answer", "source_passage", "wolff_passage"}}

Wolff's text is the *Jus gentium methodo scientifica pertractatum* (Halle 1749), Latin. `source_text` is the whole section of Grotius's *De jure belli ac pacis* in Barbeyrac's French (1724), without Barbeyrac's notes (cut at 15000 characters); "Discours préliminaire § n" is the Prolegomena (Barbeyrac's numbering, one above the Latin editions'). Wolff read the Latin.

The "screen" is a first reader's judgement. Check it against the texts. Do not trust it.

## What the layer records

A divergence is a place where Grotius offered Wolff an answer to the question his section treats, so that he could have used it (and sometimes did use part of it), and he chose to make a different or opposite point: a different rule, a different ground for the rule (natural law where Grotius has the voluntary law of nations or custom, or the reverse), a condition that changes the result, an opposite conclusion, or a refusal to decide what Grotius decides. An open rejection counts where the two answers differ in substance. The same answer on Wolff's own grounds, a different topic, an omission that changes nothing, or a difference of style, examples or authorities does not count.

## For each item decide

- `verdict`: `keep` if Grotius's section answers the question Wolff's section answers and Wolff's answer differs in substance; `reject` otherwise.
- `relation` (if keep): `diverges` (different rule, ground or conclusion) or `partly` (same rule, but a qualification, exception or ground added or dropped that changes what the rule does).
- `severity` (if keep): 3 opposite or incompatible answers; 2 a different ground or a condition that changes cases; 1 a qualification worth a footnote.
- `question` (if keep): the question both answer, one short phrase in English.
- `comment` (if keep): two to four short sentences in English for a footnote in a scholarly edition. First: what Grotius holds, cited as "Grotius, DJBP II.2.17" or "Grotius, DJBP Prol. 17" (Latin numbering of the Prolegomena: Barbeyrac's § minus one). Second: what Wolff holds instead. Third (optional): the exact point of difference, and whether Wolff names Grotius or uses part of his section. Plain declarative sentences. No transition words, no em-dashes, no rhetorical questions, no "notably", no "interestingly".
- `source_passage`: the exact words of Grotius's answer, copied from `source_text`, one clause or sentence.
- `wolff_passage`: the exact words of Wolff's answer, copied from `wolff_text`, one clause or sentence.
- `confidence` 0–1.
- `reject_reason` (if reject): one sentence.

## Output

Write with python3 a JSON file (path given): `{"items":[{"wolff_sec","source_ref","verdict","relation","severity","question","comment","source_passage","wolff_passage","confidence","reject_reason"}]}`. Check that each passage is an exact substring of its text before writing. Work through every item. Keep helper files in your scratch folder (given). Reply with two lines: number of items; kept by relation and rejected.
