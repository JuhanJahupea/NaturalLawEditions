# Check of reuse rows in Carmichael's *Supplementa et observationes* on Pufendorf's *De officio* (1724)

Carmichael printed Pufendorf's *De officio hominis et civis* with his own observations under each section, four Supplementa, a preface and an Appendix of theses. Only Carmichael's own words were searched. He quotes Pufendorf (*De officio*, other sections than the one he comments on), Grotius (*De iure belli ac pacis*, 1646), Cumberland (*De legibus naturae*, 1672), Cicero and Seneca. Rows were found by machine, Latin against Latin. Step S: a run of words shared with a section of the source (Pufendorf, Grotius, Cumberland: the collection's transcriptions of the prints; Cicero and Seneca: modern editions, Perseus and The Latin Library). Letters in braces were supplied from another copy; ignore the braces. Step F: near a place where Carmichael names an author or work, the section of that work that shares the most words, matched by word stems. The spellings differ (æ, j, v, "quum"); quotations often change a word, drop a clause or change the word order. You read the rows again.

Input (one text file, path given): ITEMS, each with its key, step, the Carmichael unit and part, label, the number of matched words; Carmichael's passage in [[ ]] with its context; the source segment (cut at 3,000 characters); the source passage the machine matched.

For each item decide:
- `keep`: Carmichael quotes or closely paraphrases this passage of the source. Give `label` (verbatim for a quotation, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5-1).
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a proverb, or a line of a third author (a poet, a Roman law, a Father, Scripture) that both Carmichael and Grotius quote, so that Carmichael may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3-0.45).
- `drop`: no reuse: stock words ("quantum fieri potest", "ex ipsa rerum natura", "ius naturae et gentium"), the same legal or book citation or cross-reference ("D. de rei vind.", "suprà, Lib. I. Cap. III."), a title, a different point, or a passage that only shares a few words.
A Pufendorf row where Carmichael repeats the words of another section of *De officio* to discuss them is keep. A step F row where Carmichael names the work and the source says the same thing in other words is keep (loose paraphrase) if the sense matches.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
