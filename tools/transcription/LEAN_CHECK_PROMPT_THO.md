# Check of reuse rows in Thomasius's *Institutiones jurisprudentiae divinae* (1688)

Thomasius's *Institutiones jurisprudentiae divinae* (Frankfurt and Leipzig 1688) is a textbook of natural and divine positive law in three books of numbered §§, with a prefatory Dissertatio. It defends Pufendorf's hypotheses; Books II and III follow the order of Pufendorf's *De officio hominis et civis*, and the Dissertatio says whole points are taken from Pufendorf "without a word changed". Thomasius writes "qv" for "qu". Rows were found by machine, Latin against Latin. Step S: a run of words shared with a section of the source (Pufendorf, *De officio*, Lund 1673, and *Elementorum jurisprudentiae universalis*, Cambridge 1672; Grotius, *De iure belli ac pacis*, Amsterdam 1646; Cicero and Seneca: modern editions, Perseus and The Latin Library). Letters in braces were supplied; ignore the braces. Step F: near a place where Thomasius names an author, the section of that author that shares the most words, matched by word stems. The spellings differ (æ, j, v, qv, "quum", accents); quotations often change a word, drop a clause or change the word order. You read the rows again.

Input (one text file, path given): ITEMS, each with its key, step, the *Institutiones* unit, label, the number of matched words; Thomasius's passage in [[ ]] with its context; the source segment (cut at 3,000 characters); the source passage the machine matched.

For each item decide:
- `keep`: the passage quotes or closely paraphrases this passage of the source. Give `label` (verbatim for a quotation, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5-1).
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a legal term or maxim of Roman law, or a line of a third author that both Thomasius and the source quote, so that Thomasius may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3-0.45).
- `drop`: no reuse: stock words ("per ipsam rerum naturam", "ex aliquo hominum facto", "sive gratis sive ex causa onerosa"), a definition formula every textbook gives, the same book citation ("Grot. de J. B."), a different point, or a passage that only shares a few words.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
