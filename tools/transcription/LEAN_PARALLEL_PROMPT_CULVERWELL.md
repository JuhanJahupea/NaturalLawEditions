# Parallels: Culverwell's *Discourse of the Light of Nature* (1652) and Suárez's *De legibus* (1612)

Nathanael Culverwell (Emmanuel College, Cambridge; died 1651) preached the *Discourse* as lectures on Proverbs 20.27. Chapters IV to VII give a doctrine of law, of the eternal law, and of the law of nature and its extent; chapter X treats the consent of nations. He follows Francisco Suárez, *Tractatus de legibus ac Deo legislatore* (Coimbra 1612), books I (law in general) and II (eternal law, natural law, the law of nations), at times quoting the Latin, more often giving Suárez's definitions, arguments and distinctions in his own English, and at times disagreeing. The layer being built links each passage of Culverwell to the place in Suárez that treats the same matter, and notes where the two answer a question differently.

## Input (a text file, path given)

Items, one per Culverwell unit: "ITEM n: <unit>" (VI.12 = chapter VI, unit 12), the ENGLISH unit (its Latin quotations in place), then one to four candidate *De legibus* sections: "CANDIDATE <unit>" (II.6.3 = book II, chapter 6, section 3), with the chapter title and the LATIN text. Candidates were chosen by shared word stems and by chapter; many treat other matters.

## For each item and each candidate

1. `parallel`: true if the candidate treats the same matter as some part of the Culverwell unit: the same definition, rule, argument, distinction, objection, authority quoted for the same point, or example. Same general topic alone (both about natural law) is not enough.
2. `rows` (only when parallel): the parallel passages, at most three, in Culverwell's order. Each row:
   - `culverwell`: Culverwell's words, copied exactly from the unit (a sentence or a few; 8 to 80 words; no "..."). Spelling as printed.
   - `latin`: the Suárez words that say the same, copied exactly from the candidate (no "...").
   - `label`: `translation` (Culverwell renders the Latin into English, sentence for sentence), `close paraphrase` (the same thing in free English), `loose paraphrase` (the same point, shorter or rearranged), `shared argument` (the same argument, distinction or authority, developed differently).
   - `confidence` 0.3–1.
3. `relation` (only when parallel): `follows` (the two answer the same way), `partly` (the same answer, but one adds or drops a qualification, exception or ground that changes what the rule does), `diverges` (a different answer, ground or conclusion; Culverwell rejects Suárez's view, or holds the view Suárez rejects). Brevity, examples, order, Culverwell's sermon style and his Scripture are not differences. For `partly` and `diverges` give `question` (the question, one short phrase), `culverwell_answer` and `suarez_answer` (one sentence each, in English), and `confidence` 0–1.

A Latin quotation in Culverwell that is copied from the candidate is not your concern (another pass has it): quote it as a row only when it belongs to a longer parallel.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/pNNN.txt` and an output file `<dir>/out/pNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","pairs":[{"key","parallel","rows":[{"culverwell","latin","label","confidence"}],"relation","question","culverwell_answer","suarez_answer","confidence"}]}]}`, every item and every candidate; `key` is the candidate's unit, copied exactly. When all batches are done, reply with one line per batch: items; parallel pairs; rows; partly / diverges.
