# Second reading of the transcription of Pufendorf, *De habitu religionis christianae ad vitam civilem* (Bremen 1687; siglum HAB87)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/tr/HAB87/s<NNNN>.json`. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_HAB87.md`: read them first. You check the pages of your list against their images (`/home/user/NaturalLawEditions/work/scans/img/HAB87/p<NNNN>.jpg`). You do not edit the page files: you list the corrections in one log file.

The first readers were fast and the scans are dark. Their known faults: round s for a printed long s (and the reverse); a tilde (ã, ũ, ẽ) or the -que sign "q;" missed or added; an accent over q in "-q́ue" written where the print has none, or left out where it has one; words modernized, normalized or completed from the sense instead of copied (a misprint stays as printed); letters under a blot guessed without a mark; the catchword copied into the body as a last line; a space before a comma; italics misread; Greek misread; a side note set beside the wrong line, or with its words or line breaks wrong.

For each scan in your list:
1. Read the image, then the file.
2. Compare the file with the image line by line: head, page, every line of body (words, letters, long s ſ against round s, æ/œ, accents, "q;", tildes, punctuation, line-end hyphens, italics <i>…</i>, capitals, Greek, the <<…>> markers), every side note (text, line breaks and line), catch, sig.
3. Write what the print has, misprints included. Do not complete from the sense or from memory of the text. Where the print is unreadable, write [?] / [...] / [word?].

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/tr/HAB87_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 80, "words": 150, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "word"}], "margin": [...], "remark": ""}]}
- changes: zone head, page, body, catch, sig. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out: old "", with line = the number of the line it should follow (0 for the first). A line to delete: new "". Give the changes against the file as it stands (the line numbers of the file, not of your corrected text).
- margin: ONLY if any side note needs a change (its text, or its line once your body changes are made): the complete corrected list, [{"line": k, "text": "..."}], k counted in the corrected body. Leave the key out otherwise.
- kind: "word" (a wrong, missing or extra word or letters), "longs" (ſ/s), "tilde" (a tilde or "q;"), "accent", "punct", "italic", "hyphen" (line-end hyphen or line break), "greek", "marker", "other".
- words: the number of words on the page (an estimate). remark: anything the editor should know, or "".
- A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, longs <n>, tilde <n>, accent <n>, punct <n>, italic <n>, greek <n>, other <n>); margins replaced on <n> pages".
