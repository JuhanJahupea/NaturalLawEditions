# Reading places of the 1698 print (Sidney, *Discourses Concerning Government*, London 1698)

The edition's text is the 1698 print as the Text Creation Partnership keyed it (EEBO-TCP). At the places in your batch the keyed text disagrees with two other witnesses: a modern edition and a machine reading of the film. You read the print on the page images and say what it has.

## The input

Your batch file lists places. For each place:
- `image:` a crop of the page with the lines of the place. Read it with the Read tool. Where the words were found on the page, they are boxed in red. Where they were not (`boxed: no`), find them by the words around them.
- `keyed:` the keyed text around the place. The words to check stand in ⟦ ⟧. ◊ marks letters the keyers could not read.

## What to write

For each place, transcribe the words in ⟦ ⟧ exactly as the print has them, letter by letter.
- Long s (ſ) as s. Ligatures as their letters. Keep the print's spelling, capitals, apostrophes and abbreviations ("q;" for -que stays "q;").
- Do not correct the print. A misprint stays as printed ("Patriarcha" printed "Patriarcba" is "Patriarcba").
- The filmed copy has corrections in ink in a few places. Transcribe the printed letters. Where ink covers them, give what the print seems to have, set `sure` to false and say in `note` what the ink reads.
- The keyed text may have a word too many or too few at the place. Then give the print's words for the whole stretch in ⟦ ⟧ and say so in `note`.
- Watch f and long s, c and e, u and n, rn and m, 1 and l, and letters that are faint or broken.

## Output

Write one JSON file with the Write tool, at the output path given:

```
{"items": [
 {"id": "Q001", "print": "alledgeth", "sure": true, "note": ""},
 {"id": "Q002", "print": "for", "sure": true, "note": ""},
 {"id": "Q003", "print": "Martius", "sure": false, "note": "the t is broken"}
]}
```

- One entry for every place of the batch, in order.
- `print`: the print's letters for the words in ⟦ ⟧; for a gap, the whole word with the letters filled in.
- `sure`: false where a letter is in doubt; say which in `note`.
- If you cannot find the place on the image, give `"print": ""`, `"sure": false` and say so in `note`.

Read the input file and the images with the Read tool. Do not run scripts or shell commands and do not open other files. When done, reply with one line: the batch, the number of places, how many not sure.
