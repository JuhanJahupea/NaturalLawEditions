# Pufendorf's *De officio* (1673) and his *De jure naturae et gentium*: reuse

Samuel Pufendorf's *De officio hominis et civis* (Lund 1673) is a compendium of his *De jure naturae et gentium* (DNG, Lund 1672): he condenses the larger work chapter by chapter, often in its own words, and takes some matter from Grotius's *De jure belli ac pacis*. The collection holds the DNG and Grotius only in Jean Barbeyrac's French (DNG 1734, Grotius 1724). A machine pass has already found the stretches where Barbeyrac's French of *De officio* (the *Devoirs*) shares long runs of words with his French of the DNG or Grotius. You read a batch of Latin §§ of *De officio* with candidate sections of the DNG and Grotius in French and list the reuse the machine did not find.

## Input (one text file, path given)

Items, one per Latin unit: "ITEM n: <unit>" (I.5.3 = Liber I, caput 5, § 3; Praef = the preface). PUFENDORF, DE OFFICIO: the Latin. BARBEYRAC'S FRENCH OF THIS §: to help you read the Latin; never quote it. 1716 MARGIN REFERENCES: the DNG loci the English edition of 1716 prints beside this § ("L. N. N. l. 2. c. 3. §5." = DNG Livre II ch. III § 5), which no machine row covers. They number the §§ of 1672; the French numbers those of 1688, which adds §§: the right § is often one to three higher. ALREADY FOUND: the rows the machine has for this unit (do not repeat them). CANDIDATES: the segment keys to read and why each was proposed. Then all SEGMENTs, whole up to 5000 characters: `PUF34:<locus>` the DNG in Barbeyrac's French (1734); `GRO24:<locus>` Grotius in Barbeyrac's French (1724).

## What counts

Pufendorf takes from the passage: he repeats it in fewer words, condenses it, takes the same definition, division, example, case or argument with its steps, or names it. Judge the Latin against the French by sense. The same topic, a doctrine every writer states, or stock phrases are not enough. Where the margin names a locus, look there first.

## Each row

- `unit`; `passage`: Pufendorf's Latin, copied exactly from the LATIN text of the item: the reused stretch, a clause to a few sentences. One row per continuous stretch.
- `seg`: the segment key; `source_passage`: copied exactly from that segment, one continuous stretch.
- `label`: `close paraphrase` (the same content, nearly sentence for sentence), `loose paraphrase` (condensed or rearranged, the same content), `shared argument` (the same specific argument in other words), `citation` (he names or cites the passage), `open disagreement` (he takes it up to reject it).
- `confidence`: 0.3–1 (0.5 or more: a match you would defend).
- `reason`: one sentence.

## How to work

Your message lists the batches: for each, an input file `<dir>/jNNN.txt` and an output file `<dir>/out/jNNN.json`. For each batch: read the input file with the Read tool (in parts with offset and limit if it is long), decide, and write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file: the merge tool places it in the text and rejects what it cannot find. A unit with no reuse gets no row.

## Output

`{"rows": [...]}` per batch. When all batches are done, reply with one line per batch: units, rows by source and label.
