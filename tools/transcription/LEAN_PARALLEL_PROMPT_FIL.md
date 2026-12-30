# Filmer's *Patriarcha* (1680) and his Latin sources: Bellarmine, *De laicis*, and Suárez, *De legibus*

Sir Robert Filmer wrote *Patriarcha* in English to answer the claim that men are born free and that the people choose their rulers. In chapter I he sets out Cardinal Bellarmine's statement of that claim and answers it out of Bellarmine; in chapter II he answers Suárez on Adam's power. He quotes them in his own English, with "saith he", and names no book or chapter. The layer being built links each passage where Filmer renders or reports Bellarmine or Suárez to the place in the Latin text of the collection, says how closely his English renders the Latin, and notes where Filmer's answer differs from the source.

## Input (a text file, path given)

Items, one per Filmer unit that names Bellarmine or Suárez: "ITEM n: <unit>" (II.4 = chapter II, section 4), the ENGLISH of Filmer (" / " is a paragraph break); then up to four candidate places: "CANDIDATE <unit>" (VI.5 = chapter VI, unit 5 of *De laicis*; III.2.3 = book III, chapter 2, section 3 of *De legibus*), the LATIN, and a modern English translation of the Latin, given for the sense only. Candidates were chosen by shared vocabulary; some treat other matters.

## For each item and each candidate

1. `parallel`: true if Filmer renders, reports or answers a passage of this candidate: the same statement, argument, objection or example. Filmer naming the author for a view the candidate does not hold is not a parallel.
2. `rows` (only when parallel): the parallel passages, at most four, in Filmer's order. Each row:
   - `filmer`: Filmer's words, copied exactly from the ENGLISH (a clause or a few sentences; 6 to 80 words; no "..."; never across a " / ").
   - `latin`: the words of the LATIN that Filmer renders or reports, copied exactly from the LATIN (no "...").
   - `label`: `translation` (Filmer renders the Latin sentence for sentence), `close paraphrase` (the same statement, freely), `loose paraphrase` (the same point, shorter or rearranged), `shared argument` (Filmer reports or takes up the argument in his own words).
   - `rendering` (for `translation` and `close paraphrase`): `faithful` (the English says what the Latin says), `free` (it shortens, expands or rewords without changing what is claimed), `alters` (it changes what is claimed: drops a condition or qualification, adds one, or turns a statement into another). With `alters`, `rendering_note`: one sentence that says what the Latin says and what Filmer's English says.
   - `confidence` 0.3–1.
3. `relation` (only when parallel): `follows` (Filmer accepts the passage and uses it), `partly` (he accepts it but turns it, adding or dropping a qualification that changes what it does), `diverges` (he rejects it or argues to the contrary conclusion). For `partly` and `diverges` give `question` (the question at issue, one short phrase), `filmer_answer` and `source_answer` (one sentence each, in English), and `confidence` 0–1.

Use the modern English only to understand the Latin. Never quote it: `latin` is always copied from the LATIN.

## How to work

Your message lists the batches: for each, an input file `<dir>/in/pNNN.txt` and an output file `<dir>/out/pNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every passage character for character from the input file: the merge script places it in the texts and rejects what it cannot find.

## Output

Per batch: `{"items":[{"unit","pairs":[{"key","parallel","rows":[{"filmer","latin","label","rendering","rendering_note","confidence"}],"relation","question","filmer_answer","source_answer","confidence"}]}]}`, every item and every candidate; `unit` is the item's Filmer unit and `key` the candidate's unit, both copied exactly. When all batches are done, reply with one line per batch: items; parallel pairs; rows; alters; partly / diverges.
