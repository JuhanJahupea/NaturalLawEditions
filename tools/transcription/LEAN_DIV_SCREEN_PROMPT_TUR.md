# Screen: where does Turnbull's *Principles of Moral and Christian Philosophy* (1740) answer a question of Hutcheson differently?

George Turnbull's *Principles of Moral and Christian Philosophy* (London 1740) has two volumes. Vol. I, *The Principles of Moral Philosophy*, argues from experience that the human mind is governed by good general laws (of knowledge, association, habit, the moral sense, society, religion) and answers the objections to providence. Vol. II, *Christian Philosophy*, sets the same doctrine beside Scripture. Turnbull calls Francis Hutcheson "the writer from whom I have borrowed most" and copies long passages of his *Inquiry into the Original of our Ideas of Beauty and Virtue* (1725; second edition 1726) and his *Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense* (1728), often with a note "whose words I here use". The layer being built marks the **divergences**: the places where Hutcheson answers a question that the Turnbull paragraph treats, and Turnbull answers it differently.

Sources: `HUT26` the *Inquiry* (Pref.6 = the preface, paragraph 6; I.1.3 = Treatise I, Section I, article III; II.7.1 = Treatise II, Section VII, article I). `HUT28` the *Essay* (III.6.3 = Treatise III, the *Essay on the Passions*, Section VI, article 3; IV.4.1 = Treatise IV, the *Illustrations upon the Moral Sense*, Section IV, article 1).

## What a divergence is

Hutcheson answers the question the Turnbull paragraph treats, and Turnbull gives a different or opposite answer: a different rule, a different ground for the rule, a condition or exception that changes the result, an opposite conclusion, or a refusal to decide what Hutcheson decides. Where Turnbull copies Hutcheson's words, look at what he changes, adds or leaves out: a changed word that changes the claim, an added ground (the general laws, final causes, the perfection of the system, reason, revelation) that Hutcheson does not give, a qualification dropped. Count a silent difference too.

Not a divergence: the same answer in Hutcheson's words or in other words; a different topic; a citation for further reading; a point Hutcheson makes and Turnbull omits, unless the omission changes the rule; Turnbull applying Hutcheson's answer to a new case; differences of style, length, examples or authorities.

## Input (a text file, path given)

Items, one per Turnbull paragraph: "ITEM n: <unit>" (M1.4.29 = vol. I, Part I, chapter IV, paragraph 29; M2.2.25 = Part II, chapter II, paragraph 25; MC = the Conclusion; Pref = the preface; C1–C4 = vol. II, Sections I–IV; [note a] = Turnbull's note), the TURNBULL paragraph (a long one cut around the place), then the candidate Hutcheson segments: "SEGMENT <key>", with why it is a candidate: "copied" (Turnbull takes n words of this section), "named" (Turnbull names Hutcheson in the paragraph, and the segment is the section of the work he names most like the paragraph), or "vocabulary" (the section most like the paragraph). Most "named" and "vocabulary" pairs treat different questions.

## For each item

1. `question`: the question the Turnbull paragraph answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate decide:
   - `same_question`: true only if Hutcheson's segment answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `hutcheson_answer`, `turnbull_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment or the paragraph is cut and the rest may hold the answer, say so with a lower confidence.

## How to work

Your message gives the input file `<dir>/in/dNN.txt` and the output file `<dir>/out/dNN.json`. Read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

`{"items":[{"unit","question","pairs":[{"key","same_question","relation","hutcheson_answer","turnbull_answer","confidence"}]}]}`, every item and every candidate. When done, reply with one line: items; follows / partly / diverges.
