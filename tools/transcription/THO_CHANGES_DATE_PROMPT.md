# Readings on the page images: Thomasius, *Institutiones jurisprudentiae divinae*, Halle 1694 and Halle 1730

Christian Thomasius's *Institutiones jurisprudentiae divinae* first appeared in 1688. He revised the second edition (Halle 1694) and the later ones; the seventh edition (Halle 1730) carries his changes. The text is Latin, with some Greek and German.

The base text is the edition of 1688. The places below are places where 1730 differs from 1688, or may differ. For each you read one or two crops of page images and say what the print has. The 1694 crops come from a different copy and print: the lines and the page breaks differ from 1730.

## Input

One text file (path given). For each place (ITEM): its id, its task, and its kind:
- kind `words`: the 1688 words in [[ ]] in the context; kind `insert`: a point [[]] between two 1688 words.
- `context (1688)`: the 1688 text around the place, the place in [[ ]]. A ¶ marks the start of the next § when a place runs over several §§.

The tasks:
- `date`: 1730 differs from 1688 at the place, and `1730 reads` gives the 1730 words (for `insert`, the words 1730 adds; "" means 1730 leaves the bracketed words out). Open `crop 1694` and say whether 1694 reads as 1688, as 1730, or otherwise.
- `read`: open `crop 1730` and say what 1730 prints at the place (as below, `print`). The OCR of two copies of 1730 is given; it is often wrong (long s as f or l, æ as x or z, the ct ligature as & or d); use it only to find the place.
- `read and date`: both: open `crop 1730` and give `print`; then open `crop 1694` and say how 1694 reads.

## Task

Open each crop with the Read tool. Find the place: the context words locate it. Then fill in:

- `print` (tasks `read` and `read and date`; "" for `date`): the 1730 words, exactly as printed. For `words`: the words of 1730 that correspond to the bracketed words, from the first to the last ("" where 1730 leaves them out). For `insert`: the words 1730 adds at that point ("" when none). Keep the print's spelling, accents, capitals and the punctuation between the words; leave out the punctuation before the first word and after the last. Long s as s. Keep æ, œ and & as printed. Join a word broken at a line end with a hyphen. Leave out § numbers and the marks of footnotes, as "(b)". Misprints stay as printed.
- `same` (tasks `read` and `read and date`): true when the 1730 words are the 1688 words, letter for letter, apart from long s, u and v, i and j, accents, capitals, punctuation, æ or ae or e, ligatures, abbreviations written out or made, and word division. Otherwise false. For `date`: false.
- `r1694` (tasks `date` and `read and date`; "" for `read`): "1688" when 1694 prints the 1688 words at the place (spelling aside, in the sense of `same`), "1730" when it prints the 1730 words, "other" when it prints something else. When 1730 is the same as 1688 (`same` true), give "1688" if 1694 has those words too.
- `p1694`: the 1694 words, as printed, when `r1694` is "other"; otherwise "".
- `sure`: false when an image does not let you read the letters and you give your best guess.
- `seen`: false when you cannot find the place on a crop; say which in `note`.
- `note`: short; empty when there is nothing to say. Say there if the place stands in a footnote, a running head or a catchword.

## Output

Write one JSON file to the output path given, once, with the Write tool:

```json
{"items": [{"id": "d0123", "print": "", "same": false, "r1694": "1730", "p1694": "", "sure": true, "seen": true, "note": ""}]}
```

One object per ITEM, in order, `id` copied exactly. Do not run scripts or shell commands, and do not open any other file. Reply with one line: the number of items, of items where 1694 reads as 1688, as 1730 and otherwise, of items not sure and of items not seen.
