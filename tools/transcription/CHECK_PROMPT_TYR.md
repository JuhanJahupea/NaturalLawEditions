# Check of doubtful readings on the full-size page images: James Tyrrell, *Patriarcha non monarcha* (London 1681)

James Tyrrell's answer to Sir Robert Filmer, printed in London in 1681: English of the seventeenth century, with Latin, French and Greek, and side-notes in the margin. The base text is a keyed transcription of the print (A). Two readers have read each place below on smaller crops: they disagree, or neither was sure, or they could not find the place. You read it again on crops of the full-size scan of the microfilm and decide.

## Input

One text file (path given). Each ITEM gives: its id (`q123`), the unit and whether it stands in the text or a side-note, the leaf; `images`: absolute paths of the crops. A crop is a band of about twelve lines across the whole width of the scan, margins and gutter included (the neighbouring page may show at one side). Where the place was not found by the OCR, the whole page is given in three bands. For Greek there is also a `zoom` of about four lines. Then `context` (the text of A around the place, the place in [[ ]]), `A`, `B` (another transcription, with slips of its own), and the two readers' readings with their notes.

## Task

Open each image with the Read tool. Find the place by its context. Write in `print` the bracketed words exactly as the print has them, by the rules the readers had:
- The same words that A has in brackets, every gap (◊) filled. The print's spelling, capitals, accents and spaces. A word broken at a line end with a hyphen is joined. Punctuation before and after the words is left out; punctuation inside them is kept. Where A's bracket holds only ◊ and the print has only a punctuation mark there, write the mark.
- Long s as s. A swash V for U as V. æ and œ as printed.
- Misprints stay as printed ("Snbjects", "absolue"). You report what is printed, not what is meant.
- Greek: Unicode polytonic Greek (NFC), word for word as printed, breathings and accents as printed where you can see them; ligatures and abbreviations expanded into full letters. Say in `note` what you supplied from the known text.

Decide only from what you see:
- `sure`: true when the image shows the letters.
- `hidden`: true when the gutter, a blot, a fold or the edge of the film hides the letters, so that any reading would rest on sense alone. Then give in `print` the reading the sense requires, and say so in `note`: the script then keeps A's reading and records yours as a suggestion.
- `seen`: false only if you cannot find the place on any image; then give A's reading.

## Output

Write one JSON file to the output path given, once, with the Write tool:

```json
{"items": [{"id": "q123", "print": "Usurper", "sure": true, "hidden": false, "seen": true, "note": ""}]}
```

One object per ITEM, in order, `id` copied exactly. `note`: short; say what you saw (a misprint, a turned letter, a letter under the gutter). Do not run scripts or shell commands, do not open any other file, do not re-read what you wrote. Reply with one line: items, sure, hidden, not seen.
