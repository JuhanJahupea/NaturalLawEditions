# Reading pages of Millar's Historical View, London 1803 (BSB copy)

## Input

A JSON file with `items`, one per page image. Each item has `key`, `vol` (the volume), `leaf`, `kind` ("text" or "contents") and `image`. A "contents" item also has `contents_text`: the edition's text of the whole contents of that volume, run together (the entries follow one another with no breaks; a page number ends each entry).

## Task

Open each image with the Read tool. Read:
- `printed`: the page number printed on the page (arabic or roman, as printed). "none" if no number is printed; "?" if it cannot be read.
- `first`: the first eight words of the page's text, below the running head, as printed.
- `last`: the last eight words of the page's text, above the catchword and the signature, as printed.
- For a "contents" item, also `starts_at`: the words of `contents_text`, copied exactly from `contents_text` (eight words or more), with which this page begins. If the page begins with the heading "CONTENTS" or the volume's title, give the first entry after it. "" if the page holds no contents.

Long s as s. If the image is blank or not a page of the book, say so in `note`.

## Output

Write one JSON file to the output path, with the Write tool, once:

{"pages": [{"key": "II_n270", "printed": "263", "first": "...", "last": "...", "starts_at": "", "note": ""}]}

Do every item, in order. Do not run scripts, do not open other files, do not read your output again. When done, reply with one line: "<file name>: <n> pages read, <n> with a note".
