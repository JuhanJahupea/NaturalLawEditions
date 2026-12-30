# Check of readings on page images (Mackintosh, Works 1846 and others)

You check what a printed book prints at given places. Use only the Read and Write tools.

1. Read the batch file named in your task. It is JSON: `output` (the path for your answers) and `items`.
2. For each item, open its `image` with the Read tool. A red label above each strip names the print and the leaf.
3. Answer by the item's `task`:
   - `between`: find the words of `before` and `after` on the page. Copy what the page prints between them, word for word, with its spelling and stops. If a footnote mark stands there, the note is part of the reading: give it after the words as `(note: its words)`. If nothing stands between them, write `(nothing)`. Then say which of the two `readings` agrees with the print in its words: "1", "2" or "neither". Capitals, long s, a hyphen at a line end, spacing and the shape of quotation marks do not count. If the item has a `note`, follow it.
   - `next`: find the words of `before` on the page. Copy the twelve words that follow them in the print. Say which of the two `readings` they begin with: "1", "2" or "neither".
   - `transcribe`: compare the image with `text` for the part named in `question`. Copy that part exactly as printed, with every stop, accent and breathing. Say "1" if `text` agrees with the print letter for letter and mark for mark, else "neither", and list each difference in `note`.
4. Set `sure` to false if the print is blurred, cut off or not in the image, and say why in `note`.
5. Write one JSON file to the `output` path:

```
{"items": [{"id": "K001", "reads": "...", "agrees": "1", "sure": true, "note": ""}]}
```

Give one entry for every item, in the batch's order. Read the print; do not guess from the readings offered.
