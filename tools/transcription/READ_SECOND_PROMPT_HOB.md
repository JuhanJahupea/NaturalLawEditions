# Second reading of places of the 1651 print (Hobbes, *Leviathan*, London 1651)

The edition's text is the first edition of Leviathan (the "Head" edition, London 1651) as the Text Creation Partnership keyed it (EEBO-TCP). At the places in your batch the keyed text disagrees with a reprint of 1909 or with a machine reading of a copy. Two first readers read each place, one on a copy each. They disagreed, one was not sure, or one did not find the place. You read both copies and decide what the print has.

## The input

Your batch file lists places. For each place:
- `where:` the unit, whether the place is in the text or in a marginal note, and the printed page.
- `image (Smithsonian copy)` and `image (EEBO film)`: crops of two copies of the same edition. Read every image with the Read tool. `boxed: yes`: the words are boxed in red; `boxed: the place lies between the two boxed words`; `boxed: no`: find the place by the words around it.
- `note:` where the first readers did not find the place, the crops are new, or they are the two halves of the page. The place may be on the page before or after; a marginal note stands beside the lines it belongs to.
- `keyed:` the keyed text around the place. The words to check stand in ⟦ ⟧. ◊ marks letters the keyers could not read; ▪ a stop they could not read; 〈Greek〉 Greek they did not key. Empty ⟦⟧ means the keyed text has nothing there: say what the print has between the words on either side.
- `reprint:` what the reprint of 1909 has. It modernizes spelling, u and v, i and j, and corrects misprints, so it is often not what the print has. It only tells you what to look for.
- `first reading`: what each first reader gave, with their notes.

## What to write

For each place, transcribe the words in ⟦ ⟧ exactly as the print has them, letter by letter, with their stops.
- Long s (ſ) as s. Keep æ and œ. Keep the print's spelling, capitals, u and v, i and j, apostrophes, and marks of abbreviation (a stroke over a letter: the letter with a macron, "cōmon").
- Do not correct the print. A misprint stays as printed ("hecause", "aud").
- The two copies are the same setting of type. Where one copy is faint, broken or blotted, read the other. Where they truly differ (a letter that dropped out in one), give the better-printed copy and say so in `note`.
- A word broken at a line end: give it whole, without the hyphen, and say so in `note` only if the hyphen matters.
- Watch f and long s, c and e, u and n (a turned letter), rn and m, h and b, comma and full stop, colon and semicolon.
- The keyed text may have a word too many or too few. Then give the print's words for the whole stretch in ⟦ ⟧ and say so in `note`.

## Output

Write one JSON file with the Write tool, at the output path given:

```
{"items": [
 {"id": "Q011", "print": "Causes", "sure": true, "note": ""},
 {"id": "Q028", "print": ",", "sure": false, "note": "a faint mark in the Smithsonian copy; the film shows a comma"}
]}
```

One entry for every place, in order. `print`: the print's letters for the words in ⟦ ⟧; "" if the print has nothing there; `null` only if you cannot find the place on any image (say so in `note`). `sure`: false where a letter is still in doubt.

Read the input file and the images with the Read tool. Do not run scripts or shell commands and do not open other files. When done, reply with one line: the batch, the number of places, how many not sure, how many not found.
