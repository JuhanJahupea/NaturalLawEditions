# Parallels: Hutcheson's *System of Moral Philosophy* (1755) and his *Philosophiae moralis institutio compendiaria* (1745)

Francis Hutcheson taught moral philosophy at Glasgow from 1730. *A System of Moral Philosophy* is his long English treatise, written in the 1730s and printed after his death (Glasgow 1755). The *Institutio* is his Latin compend of the same course for students (Glasgow 1742; second edition 1745): ethics (Liber I), natural jurisprudence (Liber II), economics and politics (Liber III), in numbered sections. The two books follow much the same order. The layer being built links each passage of the *System* to the place in the *Institutio* that treats the same matter, and notes where the two books answer a question differently.

## Input (a text file, path given)

Items, one per *System* section: "ITEM n: <unit>" (II.4.3 = Book II, chapter IV, section III), the ENGLISH section with Hutcheson's notes ("[note *]"), then one to four candidate *Institutio* sections: "CANDIDATE <unit>", the LATIN text with its notes. Candidates were chosen by shared vocabulary or by place; some treat other matters.

## For each item and each candidate

1. `parallel`: true if the candidate treats the same matter as some part of the *System* section: the same definition, rule, argument, distinction or example. Same general topic alone is not enough.
2. `rows` (only when parallel): the parallel passages, at most three, in the order of the *System*. Each row:
   - `system`: the *System* words, copied exactly from the section (a sentence or a few; 8 to 80 words; no "...").
   - `latin`: the *Institutio* words that say the same, copied exactly from the candidate (no "...").
   - `label`: `close paraphrase` (the Latin says the same thing, sentence for sentence, as a free translation would), `loose paraphrase` (the same point in shorter or rearranged form), `shared argument` (the same argument or distinction, developed differently).
   - `confidence` 0.3–1.
3. `relation` (only when parallel): `follows` (the two books answer the same way), `partly` (the same answer, but one book adds or drops a qualification, exception or ground that changes what the rule does), `diverges` (a different answer, ground or conclusion). Brevity, examples and order are not differences. For `partly` and `diverges` give `question` (the question, one short phrase), `system_answer` and `institutio_answer` (one sentence each, in English), and `confidence` 0–1.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/pNNN.txt` and an output file `<dir>/out/pNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

## Output

Per batch: `{"items":[{"unit","pairs":[{"key","parallel","rows":[{"system","latin","label","confidence"}],"relation","question","system_answer","institutio_answer","confidence"}]}]}`, every item and every candidate; `key` is the candidate's unit, copied exactly. When all batches are done, reply with one line per batch: items; parallel pairs; rows; partly / diverges.
