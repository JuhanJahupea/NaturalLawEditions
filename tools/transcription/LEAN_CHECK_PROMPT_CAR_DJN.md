# Check of reuse rows in Carmichael's *Supplementa et observationes* (1724) against Pufendorf's *De iure naturae et gentium* (1688)

Carmichael printed Pufendorf's *De officio hominis et civis* with his own observations under each section, four Supplementa, a preface and an Appendix of theses. *De officio* is Pufendorf's abridgement of *De iure naturae et gentium*. Carmichael names the larger work often ("J. N. & G.", "majoris Operis") and says that Supplementum III is taken for the most part from its Book II, chapter IV. Only Carmichael's own words were searched. Rows were found by machine, Latin against Latin: a run of words shared with a section of the collection's transcription of the Amsterdam 1688 print. Letters in braces were supplied from another copy; ignore the braces. The spellings differ (æ, j, v, "quum"); quotations often change a word, drop a clause or change the word order. An observation opens with the words of the *De officio* section it comments on: rows on those words were dropped before you, and so were rows that share only a book citation ("Grotium, de J. B. & P").

Input (one text file, path given): ITEMS, each with its key, the Carmichael unit and part, the machine's label, the number of matched words; Carmichael's passage in [[ ]] with its context; the source segment around the matched words, with its chapter title; the source passage the machine matched. A line "ALSO MATCHED ON THESE WORDS" names a row of another of Carmichael's tables (*De officio*, Grotius, Cumberland, Cicero, Seneca) on the same letters.

For each item decide:
- `keep`: Carmichael quotes or closely paraphrases this passage of *De iure naturae et gentium*. Give `label` (verbatim for a quotation, even with small changes; close paraphrase; loose paraphrase) and `confidence` (0.5-1). Where he names a chapter of the work by its title as a reference ("aliud Caput de Pactis Regum promiscuis"), keep with label `citation`.
- `weak`: the words are shared, but the link is uncertain: a phrase several Latin authors use, a proverb, a legal maxim, or a line of a third author (Seneca, Cicero, a poet, a Roman law, Scripture, Grotius) that both Carmichael and Pufendorf quote, so that Carmichael may have it from either. Give `label` (commonplace for those, else the nearest) and `confidence` (0.3-0.45).
- `drop`: no reuse: stock words ("quantum fieri potest", "ex ipsa rei natura", "in statu civili"), a book citation or cross-reference, the subject heading of an observation ("§ V. De defensione sui & rerum"), a different point, or a passage that only shares a few words.

The same words may also stand in *De officio*, which abridges the larger work. That is no reason to drop: judge the row against *De iure naturae et gentium* alone. A row "ALSO MATCHED" in *De officio* is kept here when Carmichael's words follow this passage.

## How to work

Your message lists the batches: for each, an input file `<dir>/kNNN.txt` and an output file `<dir>/out/kNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote.

Output per batch: `{"verdicts": [{"key", "verdict", "label", "confidence", "reason"}]}`, one per item, `key` copied exactly. `reason`: one short sentence. When all batches are done, reply with one line per batch: items, keep / weak / drop.
