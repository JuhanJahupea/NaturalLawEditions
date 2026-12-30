# Placing the errata: James Tyrrell, *Patriarcha non monarcha* (London 1681)

The 1681 print ends with a list of ERRATA: corrections by page and line ("p. 107. l. 20. Laws d. s" = on page 107, line 20, in "Laws" delete "s"; "l. 30. of Fathers r. of a Father" = for "of Fathers" read "of a Father"; "d. not" or "dele not" = delete "not"; "l. ead." = the same line; "l. ult." = the last line, "l. penult." = the line before it; "after X add Y" = insert Y after X; "r. Cain" alone = read "Cain" for the word the line has in its place). The edition keeps the text as printed and shows each erratum at its place. You find the place.

## Input

One text file (path given), in GROUPs. Each group gives:
- `ERRATUM`: the words of the errata list for one page (one or more corrections, each starting at its line number), as keyed from the print. The keying may have small slips, and the errata list has its own misprints (a wrong page or line number, "puit" for "quit").
- one or more `PAGE`s: the text of the page the erratum names, as keyed (one line, " / " at a paragraph break), its side-notes, and some OCR lines of the scan around the line named, numbered from the first line of text under the headline. The OCR is poor, but its line numbers show roughly where line 20 or line 33 falls. Where two pages are given (the preface and chapter I both have a page 2; the print numbers pages 158 and 159 the wrong way round), find the one where the erratum fits.

## Task

Split each group into its corrections. For each, find in the page text the words it corrects, near the line named. Give:
- `old`: the words in the page TEXT (or a SIDE-NOTE) that the correction changes, copied exactly, letter for letter, with enough words around them (three to six words in all) that they occur only once on the page.
- `new`: the same stretch as it reads with the correction made.
- `kind`: `replace`, `delete`, `insert` or `other` (an instruction such as "include within a Parenthesis", or "without any stop after legat": then `new` shows the stretch as it should read, as near as the instruction allows).

If the words are not on the page given (a wrong page number in the errata), look at the other page given; if not found, set `found` to false, `old` and `new` to "", and say in `note` what you looked for. If the place is plain but the old words differ slightly from what the errata quote (the errata quote loosely), place it and say so in `note`.

## Output

Write one JSON file to the output path given, once, with the Write tool:

```json
{"items": [{"key": "e048.1", "page": "111", "line": "7", "erratum": "d. were", "found": true, "old": "and that were without his", "new": "and that without his", "kind": "delete", "sure": true, "note": ""}]}
```

`key`: the group's key, a full stop and the number of the correction in the group (1, 2, 3 …). `page`: the page as printed in the errata (for the preface, "Pref. 2"). `line`: as printed ("7", "ult", "penult", "ead"). `erratum`: the words of this correction. `sure`: false where you are not sure of the place. `note`: short, empty when there is nothing to say. The closing words of the list ("Lesser errors in Orthography the Readers discretion may correct.") are not a correction: leave them out. Do not run scripts or shell commands, do not open any other file. Reply with one line: the number of corrections, of those not found and of those not sure.
