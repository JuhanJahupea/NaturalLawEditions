# Second reading of the transcription of Heineccius, *Elementa iuris naturae et gentium* (Halle 1738; siglum HEI38)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/tr/HEI38/s<NNNN>.json` by the rules in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_HEI38.md`. Read those rules first. You check the pages of your list against their images. You do not edit the page files: you list the corrections in one log file.

The first readers worked from a reduced image. They read the Latin well, the small type of the notes less well, and the Greek only approximately: many Greek words in the notes are guesses, with [?] marks. Some readers also typed a round s where the print has a long s, and set a catchword as the last line of the body. Your images are sharper.

For each scan in your list:
1. Read the two images of the page at full resolution: `/home/user/NaturalLawEditions/work/scans/img/HEI38h/p<NNNN>a.jpg` (upper part) and `.../p<NNNN>b.jpg` (lower part; the parts overlap by a tenth of the page). Then read the file `/home/user/NaturalLawEditions/work/tr/HEI38/s<NNNN>.json`.
2. Compare them line by line: head, page, every line of body (words, letters, long s ſ against round s, æ/œ, accents, "q;", tildes, ꝰ, punctuation, line-end hyphens, italics <i>…</i>, the <<…>> markers), the margin notes, catch, sig.
3. Note every line that differs from the print. Keep the rules: the print as it stands, misprints included; do not modernize. Greek: read the letters, accents and breathings the print shows, resolving its ligatures and abbreviations ("καὶ", "γὰρ", "ἐστι"; the στ ligature is "στ", the ου ligature "ου"). Where the print is hard to see you may let the words of the quoted author guide your reading of the letters, but write what the print has, not what the author's modern text has. Replace a [?] or [...] of the first reader by the reading wherever the image shows it; keep it where you cannot read the print either.

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/tr/HEI38_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 80, "words": 420, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "greek"}]}]}
- zone: head, page, body, margin, catch, sig. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); for margin, the "line" the note has in the file; 0 for the other zones. old: copy the line (for margin, the note's whole text) exactly from the file; new: the line as the print has it. A body line the reader left out: old "", with line the number of the line it should follow. A margin note the reader left out: old "", with line the body line it stands beside.
- kind: "greek" (a Greek word or letters), "word" (a wrong, missing or extra Latin word or letters), "longs" (ſ/s), "accent", "punct", "italic" (an italic boundary), "hyphen" (line-end hyphen or line break), "marker", "other".
- words: the number of words on the page (an estimate). A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (greek <n>, word <n>, longs <n>, accent <n>, punct <n>, italic <n>, other <n>)".
