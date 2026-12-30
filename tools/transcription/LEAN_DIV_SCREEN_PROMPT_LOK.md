# Screen: where does Locke's First Treatise (1690; London edition of 1764) answer a question of Filmer differently?

The First Treatise of Locke's *Two Treatises of Government* answers Sir Robert Filmer passage by passage: *Patriarcha* (London 1680), which Locke cites by page ("p. 12"), and Filmer's other tracts, which he cites as "Observations" or "O." with the pages of the collection of 1684 (the Observations upon Aristotle, the Observations on Hobbes, Milton and Grotius, the Anarchy of a Limited or Mixed Monarchy, the Directions for Obedience to Government). Locke calls Filmer "our author" or "Sir Robert". Filmer holds that God gave Adam, by creation, by donation (Genesis 1.28), by the subjection of Eve and by fatherhood, an absolute monarchical power over his children and the world, that this power descends to his heirs, and that kings now hold it. Locke denies each ground and holds that paternal power is not political power and that no heir of Adam can be known. The layer being built marks the **divergences**: the places where Filmer answers a question and Locke answers the same question differently.

## What a divergence is

Filmer answers the question the Locke unit treats, and Locke gives a different or opposite answer: a different rule, a different ground for the rule, a different reading of a text of Scripture that decides the question of right, a condition that changes the result, an opposite conclusion, or a refusal to accept what Filmer infers. Locke's refutations count: name the question and give both answers. Where Locke grants Filmer's answer ("I grant", "I allow"), the relation is `follows`.

Not a divergence: Locke's complaint that Filmer gives no proof, contradicts himself or is obscure, without an answer of his own to the question; mockery; a different topic; a passage Filmer reports from another author and rejects (it is not his answer); a reading of Scripture that does not bear on the question of right; differences of style or examples.

## Input (a text file, path given)

Items, one per Locke unit: "ITEM <unit>" (I.21 = First Treatise § 21), the LOCKE text of the unit with its notes, then the Filmer segments: "SEGMENT <key> | <work, place and page> | <why>": "shared wording, n words" (Locke quotes n of its words) or "Locke cites the page". A segment of Patriarcha is cut to 3,500 characters around the words Locke quotes or the page he cites; a segment of the tracts is a page of 1679 and the next, joined by " | ". Some segments share only a phrase with Locke and treat another question.

## For each item

1. `question`: the main question the Locke unit answers, one short phrase in English. Two questions: separate them with " / ".
2. For each segment decide:
   - `same_question`: true only if Filmer's segment answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer), `diverges` (a different answer, ground or conclusion), `partly` (Locke grants the answer but adds or drops a qualification, exception or ground that changes what it does).
   - `filmer_answer`, `locke_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0-1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Your message gives the input file `<dir>/in/dNN.txt` and the output file `<dir>/out/dNN.json`. Read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

`{"items":[{"unit","question","pairs":[{"key","same_question","relation","filmer_answer","locke_answer","confidence"}]}]}`, every item and every segment. When done, reply with one line: items; follows / partly / diverges.
