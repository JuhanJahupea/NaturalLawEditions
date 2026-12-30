# Check of citation rows: Thomasius, *Institutiones jurisprudentiae divinae* (1688), and the places of Grotius and Pufendorf he names

In the *Institutiones jurisprudentiae divinae* (1688) Christian Thomasius names Grotius and Pufendorf often but rarely gives a place. A first reader went through the mentions that the collection's reuse tables do not cover and proposed citation rows: Thomasius's words, the place of Grotius, *De jure belli ac pacis* (1646), or of Pufendorf, *De jure naturae et gentium* (1688), *De officio hominis et civis* (1673) or the *Elementa jurisprudentiae universalis* (1672), and the words of that place. Some rows rest on a candidate passage the first reader saw; others name the place from memory. You check each row against the text of the place.

## Input

One text file (path given). For each row (ITEM):
- its id (`n001`), the § of the Institutiones and the mention (Grotius or Pufendorf, with the words that start it);
- `text`: the § of the Institutiones (long §§ are cut around the mentions, marked […]);
- `first reader`: the row proposed (locus, label, confidence, Thomasius's passage, the source words if any, the reason). Check it; do not trust it;
- `source n001a`, `n001b`, …: the text of the place in the collection's edition (book.chapter.§; "Prol." for Grotius's prolegomena, "Praef." for a preface; ".0" for a chapter's heading, when a chapter is cited whole). A long § is cut to about 4,000 characters around the matter, marked "[cut ...]". For a mention of Pufendorf the same number may be given in more than one of his works; take the one he means, if any.

## Task

For each row decide:

- `verdict`: "keep" when Thomasius speaks of that place (he reports, quotes, paraphrases, follows or attacks what it says, or sends the reader to it) and the source text bears that out; "drop" when the place does not say what he speaks of, when he names the man or the book without a particular place, or when you cannot tell.
- `source_id`: the id of the source you keep (`n001a`); "" for a drop.
- `passage`: Thomasius's words for it, copied exactly from `text` (a clause or a sentence). Correct the first reader's passage if it is too long or misplaced.
- `source`: the words of the source he means, copied exactly from the source text (a clause or a sentence). For a chapter cited whole, its heading.
- `label`: "citation" (he names the work and reports or sends to it, with no shared wording), "close paraphrase", "loose paraphrase", "shared argument" or "verbatim".
- `confidence`: 0 to 1.
- `reason`: one short sentence, in English. For a drop, why.

Copy `passage` and `source` exactly, letter for letter, with the text's spelling and accents: a script places them in the texts and rejects what it cannot find.

## Output

Write one JSON file to the output path given, once, with the Write tool:

```json
{"items": [{"id": "n001", "verdict": "keep", "source_id": "n001a", "passage": "…", "source": "…", "label": "citation", "confidence": 0.8, "reason": "…"}]}
```

One object per ITEM, in order, `id` copied exactly. Do not run scripts or shell commands, and do not open any other file. Reply with one line: the number of items, kept and dropped.
