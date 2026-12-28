# Second reading of doubtful places: Cumberland, De legibus naturae (London 1672), and Maxwell's English (London 1727)

Readers transcribed the pages from the scans. Where they could not read a word, they left a mark of doubt: `[?]` (a letter), `[word?]` (a guess), `[...]` (words not read). You read these places again on crops of full-resolution page images.

## How to work

Your message names one items file and one output file. Read the items file with the Read tool. For each item, open every crop it names with the Read tool (they are .jpg images). Judge from the crops and the items file alone. Do not open other files, do not run commands, do not look anything up. Write the output file once with the Write tool.

## The items

Each item has `id`, `copy`, `scan`, `page` and `crops`: absolute paths of line crops.
- CUM72 is the Berkeley copy of 1672.
- CUM72M is the Michigan copy of 1672.
- MAX27 is Maxwell's English of 1727 (York copy).
- For a Latin page the second crop is the same lines in another copy of the same printing: the Michigan copy, or for a Michigan page the EEBO film. Use it where the first copy is blotted, worn or cut. Say if the two copies differ.

An item has one of three forms.

1. `marks`: one or more marks of doubt.
   - Each mark has `id`, `mark`, `context` (the transcription around the mark), and `line` (the transcribed line, for the Latin) or `text` (a longer stretch of the transcription, for the English).
   - The Latin transcription is diplomatic: long s is ſ, line-end hyphens and accents are kept, italics are marked `<i>…</i>`.
   - The English is a reading text: long s as s, hyphens joined.
   - Read the place and give what the print has where the mark stands. Print the letters as they are: do not correct a misprint. If the print itself is wrong, give it as printed and say so in the note.
2. `greek`: a Greek quotation whose text the editor doubted, with `line` (the transcribed lines) and `gloss_note`.
   - Read the Greek as printed, accents and breathings included, with the ligatures resolved.
   - Say whether the transcription matches the print.
   - Say whether the printed Greek is sound or corrupt, and what is wrong if it is corrupt.
3. `transcription`: a whole page of Maxwell's English, with the upper and lower half of the page as crops.
   - Compare the transcription with the page word by word.
   - Left out by design: the running head, the page number, the catchword, the marginal summaries and the footnotes.
   - Long s is s. A hyphen at a line end is joined.

## Output

```json
{"items": [
 {"id": "d01", "marks": [{"id": "d01", "reading": "ut", "certainty": "clear", "copies": "same", "note": "..."}]},
 {"id": "g30", "greek": "ὁ πάνυ", "matches": true, "sound": true, "note": "..."},
 {"id": "p331", "corrections": [{"old": "exact words of the transcription", "new": "the words as printed", "note": "..."}]}
]}
```

- `reading`: the letters or words the print has at the mark. For `[...]`, give the missing words only, not the context.
- `certainty`:
  - "clear": you can read every letter;
  - "probable": most letters are clear and the rest fit;
  - "illegible": the print is lost, torn, blotted or blank. Give then in `reading` what is left, with `[...]` for each lost stretch, and say in `note` what you see.
- `copies` (Latin only): "same", "differ" (say how in `note`), or "second copy unclear".
- `old` must be copied exactly from the transcription, long enough to occur once on the page. Give an empty `corrections` list if the page is right.
- `note`: one or two short sentences, factual.

When done, reply with one line: items read, marks read, how many clear, probable and illegible, and the number of corrections.
