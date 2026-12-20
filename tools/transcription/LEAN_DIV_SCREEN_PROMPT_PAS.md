# Screen: where does Hutcheson's *Essay on the Nature and Conduct of the Passions and Affections, with Illustrations on the Moral Sense* (1728) answer a question of Pufendorf or Cumberland differently?

Francis Hutcheson's *Essay* (London 1728) continues his *Inquiry* (Treatises I and II) as Treatises III and IV. Treatise III, the *Essay on the Passions*, divides the desires (selfish and public, calm and turbulent), gives the natural laws of calm desire, compares the pleasures of the several senses, and draws rules for managing the desires toward happiness. Treatise IV, the *Illustrations upon the Moral Sense*, argues against accounts of virtue by conformity to reason, fitness, or the significancy of truth (Clarke, Wollaston), shows the use of reason once the moral sense is granted, treats merit, and asks how far regard to the Deity is needed for virtue. Hutcheson names Cumberland and Pufendorf once: virtue has been shown to be the agent's interest "by Dr. Cumberland, Puffendorf, Grotius, Shaftesbury" (IV.4.2). He takes up Pufendorf's doctrine of obligation from a superior through Barbeyrac's note on Grotius (IV.1.28), and the rules of speech through Barbeyrac's note on Pufendorf (IV.3.8). The layer being built marks the **divergences**: the places where Hutcheson answers a question that Pufendorf or Cumberland answers, and answers it differently.

Sources: `OFF73` Pufendorf, *De officio hominis et civis* (Lund 1673, Latin), by book, chapter and § (OFF73:I.2.5 = book I, chapter 2, § 5). `CUM72` Richard Cumberland, *De legibus naturae* (London 1672, Latin), by chapter and § (CUM72:V.27 = chapter V, § 27; CUM72:Prol.13 = the Prolegomena, § 13). Authors not in the collection (Shaftesbury, Mandeville, Locke, Clarke, Wollaston, Burnet, Hobbes, King) do not count.

## What a divergence is

The source answers the question the Essay section treats, and Hutcheson gives a different or opposite answer: a different rule, a different ground for the rule, a condition that changes the result, an opposite conclusion, or a refusal to decide what the source decides. Count a silent difference too.

Not a divergence: the same answer in other words; a different topic; a citation for a fact, an example or further reading; a point the source makes and Hutcheson omits, unless the omission changes the rule; differences of style, length, examples or authorities.

## Input (a text file, path given)

Items, one per Essay section: "ITEM n: <unit>" (III.2.3 = Treatise III, Section II, article III; IV.1.5 = Treatise IV, Section I, paragraph 5; IV.0.3 = the introduction to Treatise IV, paragraph 3; IV.6.4 = Treatise IV, Section VI, article IV; Pref.7 = the preface, paragraph 7), the ENGLISH section, then the candidate source segments in Latin: "SEGMENT <key>", with why it is a candidate: "named" (Hutcheson names the author, or Barbeyrac's notes on the doctrine, in the section, and the segment holds the doctrine), or "vocabulary" (the segment whose English translation shares the most words with the section). Most "vocabulary" pairs treat different questions.

## For each item

1. `question`: the question the Essay section answers, one short phrase in English. Two questions: separate them with " / ".
2. For each candidate: decide
   - `same_question`: true only if the source answers that question or an immediate part of it. Same topic is not the same question.
   - `relation` (only when same_question): `follows` (same answer, same ground; wording may differ), `diverges` (a different answer, ground or conclusion), `partly` (same answer, but a qualification, exception or ground added or dropped that changes what the rule does).
   - `source_answer`, `hutcheson_answer`: one sentence each, in English, only for `diverges` and `partly`.
   - `confidence` 0–1. Where the segment is cut and the rest may hold the answer, say so with a lower confidence.
## How to work

Your message lists the batches: for each, an input file `<dir>/in/dNNN.txt` and an output file `<dir>/out/dNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","question","pairs":[{"key","same_question","relation","source_answer","hutcheson_answer","confidence"}]}]}`, every item and every candidate. When all batches are done, reply with one line per batch: items; follows / partly / diverges.
