# Readings on page images: Kames's books, second round

The batch file (JSON) is a list of items. Each item has an id, a task, the words of a transcription at the place, and one or
more images (absolute paths to .jpg files): whole pages or crops of eighteenth-century prints, from archive.org. Open every
image of an item with the Read tool before you answer it. Read only what the print shows; do not correct it, and do not guess
from sense. The prints use long s (ſ), which looks like f without the crossbar on the right.

Tasks:
- "sample page": a whole page of a first edition. A collation of its keyed text found the words "first edition (keyed text)"
  at the place "keyed text around" (a note, a reference or a few words of the text). Find that place on the page. Say whether
  the print reads the words of "first edition (keyed text)": "ok", "wrong" (give what the print has), or "cannot see" (the
  place is not on the page, or cannot be read).
- "passage": whole pages of the edition of 1778. Answer the item's "question": "in" (the passage stands there), "out" (it is
  not there), "partly" (say which part), or "not on these pages". Quote what the page prints at the place.
- "long s": a crop of the edition of 1788 whose red frame holds one word, or a whole page, where "where" says where the word
  stands. Say whether its letter in question is long s (ſ) or f, and give the word as printed (long s written as s). "text" is
  the transcription's word; "other" is the word with the other letter. First check that the image shows the words of
  "context"; if it does not, answer "cannot see".
- "copies": the same place in two copies of the edition of 1788: first ECCO, then JCB. Each image is a crop whose red frame
  holds the word, or a whole page, where "where (ECCO page)" says where the word stands. Give the word in each copy, and say
  whether the two copies print the same word. First check that each image shows the words of "context".

Write a JSON list to the output file, one object per item, in the order of the batch:
{"id": "...", "answer": "...", "reads": "the words as printed at the place", "note": "anything unsure, or empty"}
"answer" is one of: ok, wrong, cannot see (sample page); in, out, partly, not on these pages (passage); s, f, cannot see
(long s); same, differ, cannot see (copies). Do not skip an item: if an image does not open or cannot be read, say so in
"note" and answer "cannot see".
