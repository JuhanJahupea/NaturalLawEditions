# Screen: where could Burlamaqui have used his source, and chose to make a different or opposite point?

Jean-Jacques Burlamaqui's *Principes du droit politique* (1751) builds his account of civil society, sovereignty, the forms of government, the parts of sovereignty and the law of war and peace largely on Barbeyrac's French Pufendorf (*Le droit de la nature et des gens*, *Les devoirs de l'homme et du citoyen*) and Grotius (*Le droit de la guerre et de la paix*), and on Barbeyrac's notes. He copies much of them. The layer being built marks his **divergences**: the places where he departs from what his source holds.

## What a divergence is

A divergence is a place where the source offered Burlamaqui an answer to the question his section treats, so that he could have used it (and sometimes did use part of it), and he chose to make a different or opposite point: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Where Barbeyrac's note corrects Pufendorf or Grotius, and Burlamaqui sides with one of them, the other is a divergence.

Not a divergence: the same answer in other words; a different topic; a point the source makes and Burlamaqui omits, unless the omission changes the rule; differences of style, length, examples or authorities cited.

## Input (a text file, path given)

Items, one per section of Burlamaqui: "ITEM n: <id>" (P2.3.4 = Partie II, chapitre III, § 4), BURLAMAQUI TEXT, then the candidate source segments: "SEGMENT <key>" ("PUF34:<locus>", "DEV56:<locus>", "GRO24:<locus>"; a key ending in "|notes" is Barbeyrac's notes to that section), with the reuse rows already found between the two. A segment marked "the section this note annotates" is not a candidate: report it only if it answers the question, with added: true. Several candidates may be irrelevant.

## For each item

1. `question`: the question Burlamaqui's section answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the source answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `burlamaqui_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `source_passage`: the exact words of the source's answer, only for `diverges` and `partly`.
   - `burlamaqui_passage`: the exact words of Burlamaqui's answer, only for `diverges` and `partly`.
   - `confidence` 0–1.
   - `added`: true for an annotated section you report.

Be sceptical: a text that copies its sources mostly follows them; expect `diverges` in a small share of the pairs.

## How to work

Work in as few steps as you can. Read the input file with the Read tool (in parts with offset and limit if it is long). Decide. Then write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file (long s, accents, spaces before punctuation): the merge tool places it in the text and rejects what it cannot find. When done, reply with one line: the counts asked for below.

## Output

`{"items":[{"burlamaqui_id","question","pairs":[{"key","same_question","relation","source_answer","burlamaqui_answer","source_passage","burlamaqui_passage","confidence","added"}]}]}`, every item and every candidate. Reply: number of items; counts of follows / partly / diverges.
