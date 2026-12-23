# Second reading of the transcription of Pufendorf, *De statu imperii Germanici* ("Veronae, apud Franciscum Giulium" 1667; siglum PSI67)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/pufendorf_statu/tr/PSI67/s<NNNN>.json`. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_PSI67.md`: read them first. You check the pages of your list against their images (`/home/user/NaturalLawEditions/work/pufendorf_statu/img/p<NNNN>.jpg`). You do not edit the page files: you list the corrections in one log file.

The first readers were fast; the paper is thin and the other side of the leaf shows through, mirrored, often strongly. Their known faults on books of this kind: round s for a printed long s (and the reverse); a tilde (ã, õ, ũ) or the -que sign "q;" missed or added; words modernized, normalized or completed from the sense instead of copied (a misprint stays as printed: p. 2 "patrem" for "partem"); "ij" and "j" normalized to "ii" and "i"; letters under a blot guessed without a mark; show-through words or a mirrored signature taken for text; letters of the facing page at the edge of the image taken into the line; the catchword copied into the body as a last line; the compositor's hooked line filler kept, where the rules leave it out; a space before a comma; italics misread; accents (ferè, hodiè, à) missed or added.

Markers: `<<EPISTOLA>>` (scan 9), `<<INDEX>>` (scan 29), `<<TEXTUS>>` (scan 31), `<<CAPUT n>>` before each "CAPVT" heading (n = 1–8), `<<§ n>>` before the line where "§. n." is printed (also "§. 1." of each chapter).

For each scan in your list:
1. Read the image, then the file.
2. Compare the file with the image line by line: head, page, every line of body (words, letters, long s ſ against round s, æ/œ, accents, "q;", tildes, punctuation, line-end hyphens, italics <i>…</i>, capitals, the <<…>> markers), catch, sig.
3. Write what the print has, misprints included. Do not complete from the sense or from memory of the text. Where the print is unreadable, write [?] / [...] / [word?].

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/pufendorf_statu/tr/PSI67_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 80, "words": 150, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "word"}], "remark": ""}]}
- changes: zone head, page, body, catch, sig, kind. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out: old "", with line = the number of the line it should follow (0 for the first). A line to delete: new "". Give the changes against the file as it stands (the line numbers of the file, not of your corrected text).
- kind: "word" (a wrong, missing or extra word or letters), "longs" (ſ/s), "tilde" (a tilde or "q;"), "accent", "punct", "italic", "hyphen" (line-end hyphen or line break), "marker", "other".
- words: the number of words on the page (an estimate). remark: anything the editor should know, or "".
- A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, longs <n>, tilde <n>, accent <n>, punct <n>, italic <n>, hyphen <n>, marker <n>, other <n>)".
