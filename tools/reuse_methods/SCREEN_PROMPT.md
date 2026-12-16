# Detector screen: pairs no table records

Vattel, *Le droit des gens* (1758; text of 1773). Six automatic detectors were run on the whole book against five sources: Barbeyrac's French Pufendorf (*Droit de la nature et des gens*, 1734) and Grotius (*Droit de la guerre et de la paix*, 1724) with his notes, Burlamaqui's *Principes du droit naturel* (1747) and *Principes du droit politique* (1751), and Wolff's *Jus gentium* (1749). The detectors: S (rare shared five-word runs), T (shared vocabulary of the whole section; no passage), B (BLAST on letters), P and Ps (passim, strict and loose), E (LaBSE, multilingual sentence meaning). Each pair below, a section of Vattel and a source locus, was found by two or more detectors, and no row of the project's tables ties them. Earlier tests: most such pairs are stock phrases or chance alignments; many are another link of a chain the tables already record (Burlamaqui copies Barbeyrac's Grotius or Pufendorf; Barbeyrac's note quotes the text; Pufendorf repeats Grotius; Vattel follows Wolff, who follows Grotius).

Input (a text file, path given): for each section of Vattel, its text and the project's rows for it in every table, with each row's source passage; then each pair: its key, the detectors, the passages they aligned, the other loci the detectors found on the same stretch of Vattel, a window of the source text, and for a Burlamaqui unit what it takes from Grotius and Pufendorf.

For each pair, write one item:
- `key`: as given after PAIR.
- `verdict`: "right" if Vattel's passage takes something specific from this locus: its wording, a definition, a division, a list, an example, a rule or an order of points, or names its author for it; "weak" if they share only a stock phrase, a commonplace or a doctrine every writer states; "wrong" if there is no reuse (a chance alignment, or different matter in similar words).
- `nearest`: for "right" and "weak": "this" if this locus's wording is the nearest Vattel's passage has among all the links shown (Vattel's rows and their source passages, the other loci, the Burlamaqui unit's own sources); else the id of the row, or the key of the locus, that is nearer. For "wrong": "".
- `label`: verbatim, close paraphrase, loose paraphrase, shared argument, citation or open disagreement. For "wrong": "".
- `vattel_passage`, `source_passage`: for "right" and "weak", the shared passages, copied character for character from the input (Vattel's section text and the source text window), 5 to 80 words each. For "wrong": "".
- `reason`: one sentence: the words or features that decide.

Judge each pair from the texts given. A pair that a row of another table already explains (the same passage of Vattel, from a nearer source) is "right" or "weak" with `nearest` naming that row, not "this".

## How to work
- Read the input file with the Read tool, in parts with offset and limit if it is long.
- Decide from the texts given. Do not open other files. Do not run scripts.
- Write the output once, with the Write tool, to the output path named in your task. Do not re-read it.
- Reply with one line: items; right / weak / wrong; right and nearest "this".

Output: `{"items": [{"key", "verdict", "nearest", "label", "vattel_passage", "source_passage", "reason"}]}`.
