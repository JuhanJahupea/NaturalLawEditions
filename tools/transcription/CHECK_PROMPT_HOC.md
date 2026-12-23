# Second reading of the transcription of Hutcheson's occasional writings (sigla HLC29, HDJ25, HBL35, HCP35)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/hutcheson_occasional/tr/<VOL>/s<NNNN>.json`. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_HOC.md`: read them first. You check the pages of your list against their images (`/home/user/NaturalLawEditions/work/hutcheson_occasional/img/<VOL>/p<NNNN>.jpg`). You do not edit the page files: you list the corrections in one log file.

The first readers were fast. The book films are grey, with show-through and a strip of the facing page at the edge; the newspaper is a black and white scan with broken letters and white patches. Their known faults on prints of this kind: words modernized, normalized or completed from the sense instead of copied ("publick" made "public", "tho'" made "though", "Mr." made "Mr", a misprint corrected); a long s written ſ (the rules write s) or read as f; capitals of nouns lowered or added; italics misread, left out, or not closed at the line end; small capitals not written as capitals; quotation marks at the line starts left out; letters under a blot or a white patch guessed without a mark; words of the facing-page strip or of the show-through taken into the text; the catchword copied into the body as a last line; a line skipped or written twice (in the newspaper, a line at the cut between two pieces written in both, or in neither); in the newspaper, news or advertisements transcribed as part of a letter; Greek misread.

Markers: check that <<P>> stands before each new paragraph (an indented line, or a line with a large initial) and nowhere else; <<H>> before each heading and each motto; <<NO n>> before the number and date line of each paper (HLC29, HDJ25); <<PREFACE>>, <<LETTER n>> (numbered 1, 2, 3 … in the order of the print) and <<POSTSCRIPT>> in HBL35; <<TEXT>> in HCP35. Add a missing marker as an inserted line; remove a wrong one.

For each scan in your list:
1. Read the image, then the file.
2. Compare the file with the image line by line: head, page, every line of body (words, letters, spelling, capitals, punctuation, apostrophes, quotation marks, line-end hyphens, italics <i>…</i>, Greek, the <<…>> markers), every footnote, catch, sig, kind.
3. Write what the print has, misprints included. Do not complete from the sense or from memory of the text, nor from another edition. Where the print is unreadable or wiped out, write [?] / [...] / [word?].

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/hutcheson_occasional/tr/<VOL>_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 378, "words": 150, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "word"}], "remark": ""}]}
- changes: zone head, page, body, catch, sig, kind. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out: old "", with line = the number of the line it should follow (0 for the first). A line to delete: new "". Give the changes against the file as it stands (the line numbers of the file, not of your corrected text).
- notes: ONLY if any footnote needs a change: the complete corrected list, [{"mark": "*", "text": "..."}]. Leave the key out otherwise.
- kind: "word" (a wrong, missing or extra word or letters), "spelling" (a modernized or normalized spelling, a capital), "punct", "italic", "hyphen" (line-end hyphen or line break), "greek", "marker", "other".
- words: the number of words on the page (an estimate). remark: anything the editor should know, or "".
- A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, spelling <n>, punct <n>, italic <n>, hyphen <n>, greek <n>, marker <n>, other <n>)".
