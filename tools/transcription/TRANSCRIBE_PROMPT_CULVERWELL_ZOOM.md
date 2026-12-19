# Gap reading, second reader (Culverwell, *Discourse of the Light of Nature*, London 1652)

The keyed text of this book (EEBO-TCP) leaves out every word in Greek or Hebrew and marks letters the keyers could not read. A first reader filled these gaps from page images. You read again the gaps the first reader was not sure of, and the long Greek and Hebrew passages, on close crops of the print. Work only from the images. Never complete a quotation from memory, even when you know it: write what the print shows. Where the print has a misprint, keep it.

## The input

For each gap:
- `image:` a crop of the lines around the gap, from the word before it to the word after it. Read it with the Read tool. A few crops show the whole page: find the gap by the context.
- `context:` the keyed text around the gap; the gap is the `⟦G… ⟧` in the middle. Other gaps nearby show as `⟦…⟧` too.
- `first reading:` what the first reader wrote. Check it letter by letter. Do not trust it.

## What to write

- Greek: polytonic Unicode with the accents, breathings and punctuation the print has. Expand ligatures and abbreviations (ȣ ου, ϛ στ, the contractions of καί, -ος, -ων, τὸν written τ̃) into ordinary letters. An accent you cannot see: leave it off.
- Hebrew: Hebrew letters, vowel points only if printed, the words in reading order (the rightmost word first, as Unicode stores Hebrew). Watch ד and ר, ה and ח, ו and ז, ב and כ, ס and ם.
- Other scripts: as printed, or describe them in `note`.
- An illegible gap (`… letter illegible`): `reading` is only the missing letters; `word` the whole word as printed.

## Output

One JSON file per batch, at the output path given, with the Write tool:

```
{"gaps": [
 {"id": "G12", "reading": "γνωστὸν τοῦ θεοῦ", "lang": "grc", "sure": true, "changed": false},
 {"id": "G16", "reading": "נר יהוה נשמת אדם", "lang": "heb", "sure": true, "changed": true, "note": "first reader had the words in reverse order"}
]}
```

- One entry for every gap of the batch, in order. `changed`: true if your reading differs from the first reading in any letter, accent or word order.
- `sure`: false where something stays in doubt; say what in `note`.

When done, reply with one line: the batch, the number of gaps, how many changed, how many still not sure.
