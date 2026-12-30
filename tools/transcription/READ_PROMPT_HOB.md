# Reading places of the 1651 print (Hobbes, *Leviathan*, London 1651)

The edition's text is the first edition of Leviathan (the "Head" edition, London 1651) as the Text Creation Partnership keyed it (EEBO-TCP). At the places in your batch the keyed text disagrees with two other witnesses: a reprint of 1909 and a machine reading of a copy. You read the print on the page image and say what it has.

## The input

Your batch file lists places. For each place:
- `image:` a crop of the page with the lines of the place. Read it with the Read tool. Where the words were found on the page, they are boxed in red (`boxed: yes`). Where only the words on either side were found, those two words are boxed and the place lies between them. Where nothing was found (`boxed: no`), find the place by the words around it; the crop may then be the whole page.
- `keyed:` the keyed text around the place. The words to check stand in ⟦ ⟧. ◊ marks letters the keyers could not read; ▪ a stop they could not read. Empty ⟦⟧ means the keyed text has nothing there and another witness has a word or a stop: say what the print has between the words on either side.
- `reprint:` what the reprint of 1909 has at the place. It modernizes spelling, u and v, i and j, and corrects misprints, so it is often not what the print has. It only tells you what to look for.
- Some places are in a marginal note; `where:` says so.

## What to write

For each place, transcribe the words in ⟦ ⟧ exactly as the print has them, letter by letter, with their stops.
- Long s (ſ) as s. Keep the ligatures æ and œ as æ and œ. Keep the print's spelling, capitals, u and v, i and j, apostrophes, and the marks of abbreviation (a stroke over a letter: write the letter with a macron, "cōmon").
- Do not correct the print. A misprint stays as printed ("because" printed "hecause" is "hecause"; "and" printed "aud" is "aud").
- Watch f and long s, c and e, u and n, rn and m, h and b, 1 and l, comma and full stop, colon and semicolon, and letters that are faint or broken.
- Where ⟦ ⟧ holds a stop, give the stop as printed (`,` `;` `:` `.`), with the word before it if the keyed text has the word inside ⟦ ⟧.
- The keyed text may have a word too many or too few at the place. Then give the print's words for the whole stretch in ⟦ ⟧ and say so in `note`.

## Output

Write one JSON file with the Write tool, at the output path given:

```
{"items": [
 {"id": "Q001", "print": "Controversies", "sure": true, "note": ""},
 {"id": "Q002", "print": ";", "sure": true, "note": ""},
 {"id": "Q003", "print": "Martyrs", "sure": false, "note": "the t is broken"}
]}
```

- One entry for every place of the batch, in order.
- `print`: the print's letters for the words in ⟦ ⟧; for a gap, the whole word with the letters filled in; for an empty ⟦⟧, the word or stop the print has there, or "" if it has nothing.
- `sure`: false where a letter is in doubt; say which in `note`.
- If you cannot find the place on the image, give `"print": null`, `"sure": false` and say so in `note`.

Read the input file and the images with the Read tool. Do not run scripts or shell commands and do not open other files. When done, reply with one line: the batch, the number of places, how many not sure.
