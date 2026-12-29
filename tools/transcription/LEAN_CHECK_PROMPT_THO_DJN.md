# Check of reuse rows in Thomasius's *Institutiones jurisprudentiae divinae* (1688) against Pufendorf's *De jure naturae et gentium* (1688)

Thomasius's *Institutiones jurisprudentiae divinae* (Frankfurt and Leipzig 1688) is a textbook of natural and divine positive law in three books of numbered §§, with a prefatory Dissertatio. It defends Pufendorf's hypotheses. Books II and III follow the order of Pufendorf's *De officio hominis et civis* (1673), and the Dissertatio says whole points are taken from Pufendorf "without a word changed". *De officio* is Pufendorf's own abridgement of his *De jure naturae et gentium*, so many of its sentences stand in *De jure naturae* too. Thomasius writes "qv" for "qu".

Rows were found by machine, Latin against Latin: a run of words shared with a § of the collection's transcription of *De jure naturae et gentium* (Amsterdam 1688, the text of Frankfurt 1684). The spellings differ (æ, j, v, qv, "quum", accents); quotations often change a word, drop a clause or change the word order. A passage that is only a book or page citation was dropped before you. You read every other row.

Input (one text file, path given): ITEMS, each with its key, the *Institutiones* unit, the machine's label, the number of matched words; Thomasius's passage in [[ ]] with its context; the source § around the matched words; the source passage the machine matched. A line "ALSO MATCHED ON THESE WORDS" names a row of another source (*De officio*, the *Elementorum*, Grotius, Cicero, Seneca) on the same letters of Thomasius.

For each item decide:
- `keep`: Thomasius quotes or closely paraphrases this passage of *De jure naturae*. Give `label` (verbatim for a quotation, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5-1). Where *De officio* also has the words (an ALSO MATCHED line), judge this row on its own: keep it if Thomasius's words stand in this passage of *De jure naturae*. Both rows stay, each in its own table.
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a legal term or maxim of Roman law, a proverb, or a line of a third author (a poet, a historian, a Father, Scripture, Grotius) that both Thomasius and Pufendorf quote, so that Thomasius may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3-0.45).
- `drop`: no reuse: stock words ("in statu naturali", "officium hominis erga Deum", "lex naturalis", "ex lumine rationis"), a definition formula every textbook gives, the same book citation, a title, a different point, or a passage that only shares a few words.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` (or `oNNN.txt`) and an output file `<dir>/out/kNNN.json` (or `oNNN.json`). For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
