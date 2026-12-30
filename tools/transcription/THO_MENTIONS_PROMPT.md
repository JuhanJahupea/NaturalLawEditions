# Citation rows: Thomasius, *Institutiones jurisprudentiae divinae* (1688), and the places of Grotius and Pufendorf he names

In the *Institutiones jurisprudentiae divinae* (1688) Christian Thomasius names Grotius and Pufendorf often, but he rarely gives a place (he says in Dissertatio § 22 that he cites no modern author in the text). The collection has reuse tables that pair his passages with the passages of Grotius, *De jure belli ac pacis* (1646), and of Pufendorf, *De jure naturae et gentium* (1688), *De officio hominis et civis* (1673) and the *Elementa jurisprudentiae universalis* (1672), that he quotes or follows. The mentions below have no row yet. For each, you decide whether he speaks of a particular passage of the work, and if he does, which.

## Input

One text file (path given). For each § of the Institutiones (ITEM):
- its id (`m001`) and the §;
- `mention N`: each mention of Grotius or Pufendorf in the §, with the words that start it;
- `text`: the § (long §§ are cut around the mentions, marked […]);
- `rows already in the tables for this §`: rows that exist; do not repeat them;
- `candidate m001k`: up to four passages of the source works, each with its work, its unit (book.chapter.§, "Prol." for Grotius's prolegomena, "Praef." for a preface) and an excerpt of about 700 characters. A script chose them by shared vocabulary; the right passage may be missing.

## Task

For each mention, decide:

- **a row**: Thomasius reports, quotes, paraphrases, follows or attacks a doctrine or wording that stands in a particular passage of the work. Give:
  - `mention`: its number;
  - `candidate`: the id of the candidate that holds the passage (`m001k`), or "" if none of them does;
  - `locus`: the unit of the source (as "I.1.4" or "Prol.11"); if no candidate holds it but you know the place, give the unit here and leave `source` empty;
  - `passage`: Thomasius's words for it, copied exactly from `text` (a clause or a sentence, not the whole §);
  - `source`: the words of the source passage, copied exactly from the candidate's excerpt; "" when no candidate holds it;
  - `label`: "citation" (he names the work and reports what it says, with no shared wording), "close paraphrase", "loose paraphrase" or "shared argument"; "verbatim" only when the words are the same;
  - `confidence`: 0 to 1, how sure you are that this is the passage he means;
  - `reason`: one short sentence.
- **no row**: the mention names the man or the book without a particular passage (his life, his studies, the controversy, his lectures on the book, praise or blame in general), or you cannot tell which passage. Give the mention's number and a short reason.

One mention can have one row, or two when he plainly speaks of two passages. Several mentions can share one row; give it once, under the first. Copy `passage` and `source` exactly, letter for letter, with the text's spelling and accents.

## Output

Write one JSON file to the output path given, once, with the Write tool:

```json
{"items": [{"id": "m001", "rows": [{"mention": 1, "candidate": "m0011", "locus": "I.1.4", "passage": "…", "source": "…", "label": "citation", "confidence": 0.8, "reason": "…"}], "none": [{"mention": 2, "reason": "names his lectures on Grotius"}]}]}
```

One object per ITEM, in order, `id` copied exactly; every mention of the item is either under `rows` or under `none`. Do not run scripts or shell commands, and do not open any other file. Reply with one line: the number of items, of rows, of rows without a candidate, and of mentions with no row.
