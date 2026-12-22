# Second reading of the transcription of Bellarmine: *De laicis* (Paris 1620; LAI20), *Tractatus de potestate summi pontificis* (Rome 1610; POT10)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/tr/<VOL>/s<NNNN>.json`. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_BEL.md`: read them first (images, signs, markers, zones). You check the pages of your list against their images. You do not edit the page files: you list the corrections in one log file.

Images:
- LAI20: `/home/user/NaturalLawEditions/work/scans/img/LAI20/p<NNNN>_a.jpg`, `_b`, `_c`, `_d` (left column top and bottom, right column top and bottom), and `p<NNNN>_sL.jpg`, `p<NNNN>_sR.jpg`: the band around the cut between the top and bottom halves of the left and of the right column. A line that stands whole in neither half stands whole there: read it there, and check every line at the cut there.
- LAI20 witness: on some pages the scan cuts off the outer edge, with the last letters of the lines of the right column; the first reader wrote "[?]" there or guessed. Your batch list gives, for those pages, the scans of the first edition (Ingolstadt 1588) that hold the same text: `/home/user/NaturalLawEditions/work/scans/img/LAI88W/p<NNNN>_a.jpg` … `_d.jpg`. Find the same lines there and supply the lost letters, where the letters you can see in 1620 agree with 1588. The 1588 text sometimes differs (Bellarmine revised it): never import a word of 1588 where 1620 shows a different one. A letter supplied from 1588 is written plain (no brackets); where 1588 does not settle it, keep "[?]". Say in "remark" which lines were completed from 1588.
- POT10: `/home/user/NaturalLawEditions/work/scans/img/POT10H/p<NNNN>_a.jpg` (upper part) and `_b.jpg` (lower part), full resolution, overlapping by a few lines.

The first readers were fast. Their known faults:
- words modernized, expanded or completed from memory instead of copied; a misprint stays as printed;
- the abbreviation signs misread or left out: a tilde lost ("volutarie" for "volũtarie"), "q;" and "q." confused, ꝑ (per) and ꝓ (pro) confused, ę for æ or the reverse;
- a long s written as round s or f for ſ and the reverse;
- letters misread in small italic ("præſatio" for "prælatio");
- a line lost, doubled or merged with its neighbour at the cut between two images, or a line-end hyphen dropped where the print has one;
- the catchword copied as the last body line; the direction line at the foot of a LAI20 column ("Rob. Bellarm. Card. Tom. 2.") belongs to no zone and is left out;
- a <<P>> or <<CAP n>> or <<SENT>> marker missing or misplaced; italics misread; the column numbers of LAI20 misread (they run 505–556 in order; a misprinted number stays as printed, say so in "remark").

For each scan in your list:
1. Read the images, then the file.
2. Compare the file with the images line by line: head, page, every line of body (words, letters, accents, abbreviation signs, punctuation, line-end hyphens, italics <i>…</i>, capitals, the <<…>> markers), every side note, catch and sig.
3. Write what the print has, misprints included.

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/tr/<VOL>_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 85, "words": 700, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "word"}], "remark": ""}]}
- changes: body, head, page, catch, sig and kind corrections. zone: head, page, catch, sig, body, kind. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out (a missing marker line included): old "", with line = the number of the line it should follow (0 for the first). A line to delete: new "". Give the changes against the file as it stands (the line numbers of the file, not of your corrected text).
- margin: ONLY if a side note needs a change: the complete corrected list, [{"line": k, "text": "..."}], k counted in the corrected body. Leave the key out otherwise.
- kind: "word" (a wrong, missing or extra word or letters), "edge" (letters supplied from the 1588 witness), "abbrev" (an abbreviation sign), "longs", "accent", "punct", "italic", "hyphen" (line-end hyphen or line break), "line" (a line lost, doubled or merged), "marker", "other".
- words: the number of words on the page (an estimate). remark: anything the editor should know, or "".
- A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, edge <n>, abbrev <n>, longs <n>, accent <n>, punct <n>, italic <n>, hyphen <n>, line <n>, marker <n>, other <n>)".
