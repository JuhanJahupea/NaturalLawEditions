# Readings on page images: Kames's books in their eighteenth-century editions

The batch file (JSON) is a list of items. Each item has an id, a task, the words of a modern transcription at the place, and one or
more images (absolute paths to .jpg files): crops or whole pages of eighteenth-century prints, from archive.org. Open every image
of an item with the Read tool before you answer it. Read only what the print shows; do not correct it, and do not guess from sense.
The prints use long s (ſ), which looks like f without the crossbar on the right; ligatures (ct, st, fi, ff) join letters.

Tasks:
- "words": transcribe the words in the red frame of the crop exactly as printed, long s written as s, spelling and stops as
  printed. Then say whether they are the words given in "text" (same, or how they differ).
- "long s": the red frame holds one word. Say whether its letter in question is long s (ſ) or f, and give the word as printed
  (long s written as s). "text" is the transcription's word; "other" is the word with the other letter.
- "copies": the same place in two copies of one edition (labels "ECCO" and "JCB"). Give the word in the red frame in each copy,
  and say whether the two copies print the same word.
- "passage": whole pages of an earlier edition. Say whether the passage given stands on these pages: "in" (all or nearly all of
  it), "out" (not there), "partly" (say which part), or "not on these pages" (the place where it should stand is not shown).
  Where the item gives earlier words, say the same for them. Quote what the page prints at the place when it differs.
- "page": three whole pages. Say which image shows the printed page number wanted, and give the first line of that page.
- "sample": a crop of the first edition at a place where a collation of its keyed text found a difference from the later text.
  The red frame marks the words of the first edition (for an addition of the later text, the two words between which it would
  stand). Say whether the print reads as "first edition (keyed text)": "ok", "wrong" (give what the print has), or "cannot see".

Write a JSON list to the output file, one object per item, in the order of the batch:
{"id": "...", "answer": "...", "reads": "the words as printed, where the task asks for them", "note": "anything unsure, or empty"}
"answer" is one of: same, differs (words); s, f (long s); same, differ (copies); in, out, partly, not on these pages (passage, with
a second answer for the earlier words after a semicolon, e.g. "out; in"); the image file name (page); ok, wrong, cannot see
(sample). Do not skip an item: if an image does not open or cannot be read, say so in "note" and answer "cannot see".
