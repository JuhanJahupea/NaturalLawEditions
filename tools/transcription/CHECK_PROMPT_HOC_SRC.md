# Second reading of two source texts of Hutcheson's letters (sigla MAN25, INQ25)

A first reader transcribed each image into a page file, `s<NNNN>.json`. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_HOC_SRC.md`: read them first. You check the page files of your list against the images. You do not edit the page files: you list the corrections in one log file.

Images: your task gives the image of each scan. For INQ25 it is a wider cut, `w<NNNN>.jpg`, that shows the page numbers and side notes the first image cut off; the first reader saw the narrower `p<NNNN>.jpg`. For MAN25 it is `p<NNNN>.jpg`, and `w0164.jpg` for scan 164. Where the wider image shows more of a band's lines (INQ25), the page file still covers only the lines of the first image: do not add lines above or below them, but do correct the page number, the head and the side notes.

The first readers were fast. Their known faults on prints of this kind: words modernized, normalized or completed from the sense instead of copied ("publick" made "public", "tho'" made "though", a misprint corrected); long s read as f, or f as long s; capitals of nouns lowered or added; quotation marks at the line starts left out; letters under a blot guessed without a mark; words of the facing-page strip or of the show-through taken into the text; the catchword copied into the body; a line skipped or written twice; a word left out within a line.

For each scan in your list:
1. Read the image, then the page file.
2. Compare the file with the image line by line: head, page, every line of the body (words, letters, spelling, capitals, punctuation, apostrophes, quotation marks, line-end hyphens), footnotes, side notes, catch, sig, kind. Italics are not marked in these files: ignore them.
3. Write what the print has, misprints included. Do not complete from the sense or from memory of the text. Where the print is unreadable, write [?] / [...] / [word?].

Write ONE file with the Write tool, at the path your task gives:
{"batch": "<batch>", "pages": [{"scan": 105, "words": 280, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "word"}], "remark": ""}]}
- changes: zone head, page, body, catch, sig, kind. line: for body, the 1-based line number in the file's body (count the "\n"-separated lines); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out: old "", with line = the number of the line it should follow (0 for the first). A line to delete: new "". Give the changes against the file as it stands.
- notes: ONLY if a footnote needs a change: the complete corrected list, [{"mark": "*", "text": "..."}]. margin: ONLY if a side note needs a change: the complete corrected list, [{"line": n, "text": "..."}]. Leave the keys out otherwise.
- kind: "word" (a wrong, missing or extra word or letters), "spelling" (a modernized or normalized spelling, a capital), "punct", "hyphen" (line-end hyphen or line break), "other".
- words: the number of words on the page (an estimate). remark: anything the editor should know, or "".
- A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, spelling <n>, punct <n>, hyphen <n>, other <n>)".
