# Reuse of Pufendorf, Grotius and Barbeyrac in Burlamaqui's *Principes du droit politique* (1751)

Jean-Jacques Burlamaqui's *Principes du droit politique* (published 1751, after his death, from his lecture notes) borrows extensively from Jean Barbeyrac's French translations: Pufendorf's *Le droit de la nature et des gens* (DNG) and *Les devoirs de l'homme et du citoyen* (DHC), and Grotius's *Le droit de la guerre et de la paix* (DGP), with Barbeyrac's notes. He often copies them, mostly without naming them. A machine pass has already found the stretches that share long runs of words with these texts. You read a batch of his §§ with candidate source sections and list the reuse the machine did not find: closer or looser paraphrase, condensed passages, specific arguments, definitions, examples and divisions taken from the source, and passages he names.

## Input (a text file, path given)

Items, one per § of Burlamaqui: "ITEM n: <unit>" (P2.3.4 = Partie II, chapitre III, § 4; P4.8bis.n = the section on neutrality in Partie IV, ch. VIII), BURLAMAQUI TEXT, his NOTEs if any, KORKMAN'S LOCI: the loci the Liberty Fund editor (Petter Korkman) names for this § as its source, which no machine row covers ("DNG VII.2 §§9–12" = Pufendorf, DNG Liv. VII ch. II §§ 9–12; "DHC" = Devoirs; "DGP" = Grotius); ALREADY FOUND: the rows the machine has for this § (do not repeat them); CANDIDATES: the segment keys to read and why each was proposed. Then all SEGMENTs, whole up to 8000 characters: `PUF34:<locus>` Pufendorf DNG (Barbeyrac 1734); `DEV56:<locus>` the Devoirs (1756 printing); `GRO24:<locus>` Grotius (Barbeyrac 1724); a key ending in "|notes" is Barbeyrac's notes to that section, each note opening with its mark.

## What counts

Burlamaqui takes from the passage: he copies it (with small changes), paraphrases it closely or loosely, condenses it, takes a specific definition, division, example, case or argument with its steps, or names it. The same topic, a doctrine every writer states, or stock phrases are not enough. Where Korkman names a locus, look there first; he can be wrong or broad (a whole chapter).

## Each row

- `unit`; `where`: "text" or "note (1)" etc.; `passage`: Burlamaqui's words, copied exactly: the reused stretch, a clause to a few sentences. One row per continuous stretch.
- `seg`: the segment key; `source_passage`: copied exactly from that segment, one continuous stretch.
- `label`: `verbatim` (the same words, small changes), `close paraphrase`, `loose paraphrase` (condensed or rearranged, the same content), `shared argument` (the same specific argument in other words), `citation` (he names or cites the passage), `open disagreement` (he takes it up to reject it).
- `confidence`: 0.3–1 (0.5 or more: a match you would defend).
- `named`: if he names the source for the passage: {"form": "quotation" or "reference", "cue": his words that name it, copied exactly}; else omit.
- `reason`: one sentence.

## How to work

Work in as few steps as you can. Read the input file with the Read tool (in parts with offset and limit if it is long). Decide. Then write the output file once with the Write tool, as JSON. Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Copy every quoted passage character for character from the input file (long s, accents, spaces before punctuation): the merge tool places it in the text and rejects what it cannot find. When done, reply with one line: the counts asked for below.

## Output

`{"rows": [...]}`. Reply: units, rows by source and label.
