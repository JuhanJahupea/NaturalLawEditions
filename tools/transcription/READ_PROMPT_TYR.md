# Readings on the page images: James Tyrrell, *Patriarcha non monarcha* (London 1681)

James Tyrrell's answer to Sir Robert Filmer's *Patriarcha* and his other tracts, printed in London in 1681. English of the seventeenth century, with quotations in Latin, French and Greek and side-notes in the margin. The print uses long s (ſ), which you write as s, and a swash italic V for U at the start of some words ("Vsurper"), which you keep as V.

The base text is a keyed transcription of this print (A). Another transcription of the same print (B) and the OCR were compared with it. At each place below they disagree, or A has a gap (◊: letters or words its keyers could not read; for Greek, A never keys the Greek, so the whole Greek passage is one ◊). You read the place on the page image and say what the print has.

## Input

One text file (path given). It lists crops of page images of the 1681 print (scans of a microfilm). For each crop: its absolute path, then the places on it. Each place (ITEM) has:
- its id (`q123`), where it stands (text or side-note), and its kind: `gap` (A has ◊) or `differ` (A and B disagree); `Greek` when the gap is a Greek passage;
- for Greek, a `zoom`: a second, larger crop of the lines around it;
- `context`: the text of A around the place, the place in [[ ]];
- `A` and `B`: the two readings of the bracketed words. B is not always right; it has slips of its own (f for long s, missing words, split words). The bracketed words in A are whole words.

## Task

Open each crop with the Read tool (and the zoom for Greek). Find the place: the context words locate it; side-notes stand in the margin beside the text. Then write in `print` the bracketed words exactly as the print has them:
- The same words that A has in brackets, no more and no fewer, with every gap filled. Keep the print's spelling, capitals, accents, hyphens inside a word (Common-wealth) and spaces between words. Join a word the print breaks at a line end with a hyphen ("Common-" / "wealth" → "Commonwealth"), unless the hyphen belongs to the word.
- Leave out the punctuation before and after the bracketed words, but keep punctuation inside them (between two of the words) as printed.
- Long s as s. A swash V for U as V. Ligatures as their letters (æ, œ stay as printed).
- Misprints stay: if the print itself reads "absolue" or "Snbjects", write that. You report what is printed, not what is meant.
- Greek: write it in Unicode polytonic Greek (NFC), word for word as printed, with the print's breathings and accents; expand ligatures and abbreviations (ȣ → ου, ϛ → στ, the abbreviated δὲ, καὶ, -ος) into full letters. Where the print is not clear, use your knowledge of the passage (Aristotle's *Politics* and *Ethics* and the New Testament are the usual sources), keep the print's form where you can see it, and say in `note` what you supplied.

Set `sure` to false when the image does not let you see the letters (blot, gutter, faded edge, cut-off margin) and you give your best guess. Set `seen` to false when you cannot find the place on the crop at all; then give A's reading (or B's for a gap) in `print`.

## Output

Write one JSON file to the output path given, once, with the Write tool:

```json
{"items": [{"id": "q123", "print": "Usurper", "sure": true, "seen": true, "note": ""}]}
```

One object per ITEM, in order, `id` copied exactly. `note`: short, empty when there is nothing to say; say there if the print has a misprint, or if a side-note or a word is cut off. Do not run scripts or shell commands, do not open any other file. Reply with one line: the number of items, of items not sure and of items not seen.
