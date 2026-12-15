# Check of reuse rows in Hutcheson's *Philosophiae moralis institutio compendiaria* (1745)

Hutcheson's *Institutio* (Glasgow 1742; second edition 1745) is a compend of moral philosophy for students: ethics, natural jurisprudence, economics and politics, in sections numbered by chapter. His preface says much of it is taken from Cicero, Aristotle and Pufendorf's *De officio hominis et civis*, and from Gershom Carmichael's supplements and observations on that book. Rows were found by machine, Latin against Latin. Step S: a run of words shared with a section of the source (Carmichael: his own words in his edition of *De officio*, Edinburgh 1724, the preface, the Supplementa and the observations; Pufendorf, *De officio*, Lund 1673; Grotius, *De iure belli ac pacis*, Amsterdam 1646; Cumberland, *De legibus naturae*, London 1672; Cicero and Seneca: modern editions, Perseus and The Latin Library). Letters in braces were supplied; ignore the braces. Step F: near a place where Hutcheson names an author, the section of that author that shares the most words, matched by word stems. The spellings differ (æ, j, v, "quum", accents); quotations often change a word, drop a clause or change the word order. You read the rows again.

Input (one text file, path given): ITEMS, each with its key, step, the *Institutio* unit, label, the number of matched words; Hutcheson's passage in [[ ]] with its context; the source segment (cut at 3,000 characters); the source passage the machine matched.

For each item decide:
- `keep`: the passage quotes or closely paraphrases this passage of the source. Give `label` (verbatim for a quotation, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5-1).
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a legal term or maxim of Roman law, or a line of a third author that both Hutcheson and the source quote, so that Hutcheson may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3-0.45).
- `drop`: no reuse: stock words ("per ipsam rerum naturam", "ex aliquo hominum facto", "sive gratis sive ex causa onerosa"), a definition formula every textbook gives, the same book citation ("Grot. de J. B."), a different point, or a passage that only shares a few words.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
