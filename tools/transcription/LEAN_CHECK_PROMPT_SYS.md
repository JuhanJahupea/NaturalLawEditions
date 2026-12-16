# Check of reuse rows in Hutcheson's *A System of Moral Philosophy* (1755)

Francis Hutcheson's *System of Moral Philosophy* (written in the 1730s, printed at Glasgow in 1755) restates in a longer form the doctrine of his earlier books, *An Inquiry into the Original of our Ideas of Beauty and Virtue* (1725; here the second edition, 1726) and *An Essay on the Nature and Conduct of the Passions and Affections* (1728; here the second edition, 1730). Its notes quote Latin authors. Pref is William Leechman's preface on Hutcheson's life and writings. Rows were found by machine. Step S: a run of words shared with a page of the *Inquiry* or the *Essay* (old OCR: long s read as f or ſ, broken words, stray letters), or, in Latin, with a section of Cicero, Seneca, Carmichael's own words in his edition of Pufendorf's *De officio* (1724), *De officio* (1673), Grotius (1646) or Cumberland (1672). You read the rows again.

Input (one text file, path given): ITEMS, each with its key, step, the *System* unit, label, the number of matched words; the *System* passage in [[ ]] with its context; the source segment (cut at 3,000 characters); the source passage the machine matched.

For each item decide:
- `keep`: Hutcheson (or Leechman, in Pref) repeats this passage of the source: a quotation, his own earlier sentence taken over, or a close paraphrase of it on the same point. Give `label` (verbatim for the same words, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5-1).
- `weak`: the words are shared and the point is related, but the link is uncertain: a term of art Hutcheson uses everywhere ("calm desire of private good", "moral sense", "publick good"), a phrase several authors use, or a legal maxim. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3-0.45).
- `drop`: no reuse: stock phrases ("tend to the general good", "the far greater part of", "it may suffice at present to"), a book title or an advertisement, the same words on a different point, or a passage that only shares a few words.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
