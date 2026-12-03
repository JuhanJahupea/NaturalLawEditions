# Reuse of Pufendorf, Grotius and Barbeyrac in Burlamaqui's *Principes du droit politique* (1751)

Jean-Jacques Burlamaqui's *Principes du droit politique* (published 1751, after his death, from his lecture notes) borrows extensively from Jean Barbeyrac's French translations: Pufendorf's *Le droit de la nature et des gens* (DNG) and *Les devoirs de l'homme et du citoyen* (DHC), and Grotius's *Le droit de la guerre et de la paix* (DGP), with Barbeyrac's notes. He often copies them, mostly without naming them. A machine pass has already found the stretches that share long runs of words with these texts. You read a batch of his §§ with candidate source sections and list the reuse the machine did not find: closer or looser paraphrase, condensed passages, specific arguments, definitions, examples and divisions taken from the source, and passages he names.

## Input (JSON, path given)

- `items`: Burlamaqui's §§. `unit` (P2.3.4 = Partie II, chapitre III, § 4; P4.8bis.n = the section on neutrality in Partie IV, ch. VIII), `text` (French, 1751 spelling), `notes` (his footnotes, rare), `korkman`: the loci the Liberty Fund editor (Petter Korkman) names for this § as its source, which no machine row covers ("DNG VII.2 §§9–12" = Pufendorf, DNG Liv. VII ch. II §§ 9–12; "DHC" = Devoirs; "DGP" = Grotius); `found`: the rows the machine already has for this § (segment and Burlamaqui's passage); do not repeat them. `candidates`: segment ids to read; `why`: how each was found (Korkman, shared wording, vocabulary).
- `segments`: {id: {src, locus, notes, text}} (text cut at 3000 characters). `PUF34:<locus>` Pufendorf DNG (Barbeyrac 1734); `DEV56:<locus>` the Devoirs (Barbeyrac, the 1756 printing); `GRO24:<locus>` Grotius (Barbeyrac 1724); an id ending in `|notes` is Barbeyrac's notes to that section, each note opening with its mark.

Read every candidate of every item. The whole segments are in `<DIR>/segments.json` (same ids); read a segment there with python3 when the candidate is cut or a Korkman locus is missing from the batch, and search it for words of the §. Do not read the whole file into your reply.

## What counts

Burlamaqui takes from the passage: he copies it (with small changes), paraphrases it closely or loosely, condenses it, takes a specific definition, division, example, case or argument with its steps, or names it. The same topic, a doctrine every writer states, or stock phrases are not enough. Where Korkman names a locus, look there first; he can be wrong or broad (a whole chapter), and then say so in `units`.

## Each row

- `unit`; `where`: "text" or "note (1)" etc.; `passage`: Burlamaqui's words, copied exactly from the item's text or note: the reused stretch, a clause to a few sentences. One row per continuous stretch.
- `seg`: the segment id; `source_passage`: copied exactly from that segment's text, one continuous stretch.
- `label`: `verbatim` (the same words, small changes), `close paraphrase`, `loose paraphrase` (condensed or rearranged, the same content), `shared argument` (the same specific argument in other words), `citation` (he names or cites the passage), `open disagreement` (he takes it up to reject it).
- `confidence`: 0.3–1 (0.5 or more: a match you would defend).
- `named`: if he names the source for the passage: {"form": "quotation" or "reference", "cue": his words that name it, copied exactly}; else omit.
- `reason`: one sentence.

## Output

Write with python3 a JSON file (path given): `{"rows": [...], "units": [{"unit", "searched": "one line: what you read, what you found, Korkman's locus confirmed or not"}]}`. Before writing, check that every `passage` occurs in its item's text or note and every `source_passage` in its segment's text (whole text in segments.json), as exact substrings; fix any that do not. Keep helper files in your scratch folder (given). Reply with one line: units, rows by source and label.
