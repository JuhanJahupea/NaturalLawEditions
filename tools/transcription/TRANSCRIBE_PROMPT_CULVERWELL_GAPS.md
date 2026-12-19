# Gap reading (Culverwell, *Discourse of the Light of Nature*, London 1652)

The text of this book was keyed by the Text Creation Partnership (EEBO-TCP). The keyers left out every word in Greek or Hebrew and marked letters they could not read. You fill these gaps from the scans of the print. Work only from the images. Never complete a quotation from memory, even when you know it: write what the print shows.

## The input

Your batch file holds pages. For each page:
- `images:` three images of the page, top (`_a`), middle (`_b`) and bottom (`_c`) third. The thirds overlap a little. Read all three with the Read tool.
- The keyed text of the page. Italics as `*...*`; a line-end hyphen as `-`; side notes as `[margin: ...]`; long s as ſ.
- Gaps: `⟦G12 non-Latin⟧` stands for a word or passage in Greek or Hebrew; `⟦G13 1 letter illegible⟧` for letters the keyers could not read (the extent says how many).

## What to write

For each gap, find it in the images by the words around it and read the print.
- Greek: in Greek letters with the accents and breathings the print has (polytonic Unicode). The print uses ligatures and abbreviations (ȣ for ου, ϛ for στ, contractions of καί, -ος, -ων): expand them into ordinary letters. Keep the print's spelling, its accents and its punctuation (· and ; for the Greek question mark as printed). If an accent cannot be seen, write the letter without it.
- Hebrew: in Hebrew letters, with the vowel points only if the print has them. Write the words in reading order: the rightmost word on the page first, as Unicode stores Hebrew ("נר יהוה נשמת אדם", not "אדם נשמת יהוה נר"). Watch ד and ר, ה and ח, ו and ז, ב and כ.
- Other alphabets (Syriac, Arabic): in their script if you can read it; otherwise describe it in `note`.
- An illegible gap: `reading` is only the missing letters, so that the word reads whole when they are put in the gap; `word` is the whole word as printed.
- A gap may cover a long quotation of several lines. Read all of it. Where the quotation runs over a page end, read only the part on this page.

## Output

Write one JSON file per batch, at the output path given, with the Write tool:

```
{"gaps": [
 {"id": "G12", "reading": "γνωστὸν τοῦ θεοῦ", "lang": "grc", "sure": true},
 {"id": "G13", "reading": "e", "word": "Reaſon", "lang": "eng", "sure": true},
 {"id": "G14", "reading": "בְּרֵאשִׁית", "lang": "heb", "sure": false, "note": "the last two letters faint"}
]}
```

- One entry for every gap of the batch, in order. `lang`: grc, heb, lat, eng, syc, ara or other.
- `sure`: false where a letter or an accent is in doubt; say which in `note`.
- If the print shows no Greek or Hebrew at the place (the keyers marked a gap where the print has a Latin word, a sign or nothing), write what the print has and say so in `note`.
- If you cannot find the gap or cannot read it at all, give `"reading": ""`, `"sure": false` and the reason in `note`.

When done, reply with one line: the batch, the number of gaps, how many not sure.
