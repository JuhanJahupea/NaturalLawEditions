# Screen: where does Tyrrell's *Patriarcha non monarcha* (1681) answer a question of Filmer differently?

James Tyrrell's *Patriarcha non monarcha. The Patriarch Unmonarch'd* (London 1681) answers Sir Robert Filmer passage by passage: *Patriarcha* (London 1680) and the tracts of the collected volume of 1679 (the Free-holders Grand Inquest, the Observations upon Aristotle, the Directions for Obedience to Government, the Observations on Hobbes, Milton and Grotius, the Anarchy of a Limited or Mixed Monarchy). He quotes or sums up "the Author" and answers him. Filmer holds that kings have by descent the absolute, fatherly power that God gave Adam over his children and the world, that the people are not by nature free to choose their government, and that a limited or mixed monarchy is no government. Tyrrell holds that paternal power is limited and is not political power, that government rests on consent, and that monarchy may be limited. The layer being built marks the **divergences**: the places where Filmer answers a question and Tyrrell answers the same question differently.

## What a divergence is

Filmer answers the question the Tyrrell unit treats, and Tyrrell gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to accept what Filmer infers. Tyrrell's refutations count: name the question and give both answers. Where Tyrrell agrees with Filmer ("I agree with him, that ..."), the relation is `follows`.

Not a divergence: Tyrrell's objection to Filmer's reading of a text or a fact of history without a different answer to the question of right (count it only where the history decides the question, as whether the first kings were fathers of families); Tyrrell's mockery; a different topic; a passage Filmer reports and rejects (it is not his answer); differences of style or examples.

## Input (a text file, path given)

Items, one per Tyrrell unit: "ITEM <unit>" (C2.14 = chapter II, unit 14), the TYRRELL text of the unit with its side-notes, then the Filmer segments: "SEGMENT <key> | <work, place and page> | <why>": "shared wording, n words" (Tyrrell takes n of its words) or "Tyrrell cites p. n" (the page he cites). A segment is cut to 3,500 characters around the words Tyrrell takes. Some segments share only a phrase with Tyrrell and treat another question.

## For each item

1. `question`: the main question the Tyrrell unit answers, one short phrase in English. Two questions: separate them with " / ".
2. For each segment decide:
   - `same_question`: true only if Filmer's segment answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer), `diverges` (a different answer, ground or conclusion), `partly` (Tyrrell grants the answer but adds or drops a qualification, exception or ground that changes what it does).
   - `filmer_answer`, `tyrrell_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0-1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Your message gives the input file `<dir>/in/dNN.txt` and the output file `<dir>/out/dNN.json`. Read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

`{"items":[{"unit","question","pairs":[{"key","same_question","relation","filmer_answer","tyrrell_answer","confidence"}]}]}`, every item and every segment. When done, reply with one line: items; follows / partly / diverges.
