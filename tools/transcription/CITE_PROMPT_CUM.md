# Citation rows: Cumberland, De legibus naturae (London 1672), on Grotius, Cicero and Seneca

Cumberland names Grotius, Cicero or Seneca in these places. No reuse row covers them yet: he cites a chapter without quoting it, paraphrases, or names the author for another reason. Decide for each mention whether it refers to a passage of the source you can name. If it does, write a citation row.

## How to work

Your message names one items file and one output file. Read the items file with the Read tool, in parts with offset and limit if it is long. Judge from it alone. Do not open other files, do not run commands, do not look anything up. Write the output file once with the Write tool.

## The items

Each item has:
- `id`, `unit` (the § of Cumberland);
- `source` (the author, and the work where Cumberland names it);
- `mention` (the words where he names the author);
- `passage` (Cumberland's Latin around the mention);
- `candidates`: passages of the source a machine found by shared words. Each has `cid`, `locus` and `text`. They may all be wrong.
- `rows_in_this_section`, where present: reuse rows the § already has.

The Grotius candidates are sections of De iure belli ac pacis (Amsterdam 1646), named by book, chapter and section (II.2.2). "Prol.41" is § 41 of his Prolegomena. The Cicero and Seneca candidates are sections of modern texts. Some De legibus sections carry the standard section numbers in square brackets, such as [22]. Give the standard locus (De legibus 1.22) where you can, else the candidate's locus.

## What to decide

- row: the mention refers to a passage you can point to.
  - A candidate holds it: give its `cid`.
  - Cumberland names a chapter or section of Grotius: give the candidate he names, even if he does not quote it.
  - You know the passage but no candidate holds it: give `cid` "" and the locus. Set confidence 0.5 or lower.
- none: no passage to point to. Examples: he names Cicero as a model of Latin style; the mention is covered by a row in `rows_in_this_section` (same work and place); the candidates do not hold the passage and you cannot name it.

## Output

```json
{"items": [
 {"id": "c01", "verdict": "row", "cid": "s123", "work": "Cicero, <work>", "locus": "2.45", "phrase": "<Cumberland's words>", "source_words": "<the source's words>", "confidence": 0.9, "reason": "..."},
 {"id": "c02", "verdict": "none", "reason": "..."}
]}
```

- One entry for every item, in order.
- `phrase`: the words of Cumberland's `passage` that the row marks: the mention and the words that render or name the source. Copy them exactly, character for character, from `passage`. They must occur once in it. Keep it short, one clause or sentence.
- `source_words`: the words of the candidate that Cumberland refers to, copied exactly. Use "" where he cites a chapter as a whole.
- `work`: "Grotius, De iure belli ac pacis (1646)", or "Cicero, <work>", or "Seneca, <work>".
- `confidence`:
  - 0.9: he names the place and the text matches.
  - 0.7: the passage is clear but he gives no place.
  - 0.5 or lower: a likely passage.
- `reason`: one or two short sentences in English. Say what Cumberland takes from the source and how the passage shows it.

When done, reply with one line: items, rows, none.
