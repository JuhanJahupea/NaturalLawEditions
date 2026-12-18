# Second reading of the transcription of Suárez: *De legibus* (Coimbra 1612; LEG12), *Defensio fidei* (Coimbra 1613; DFI13), *De triplici virtute theologica* (Lyon 1621; TRV21)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/tr/<VOL>/s<NNNN>.json`. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_SUAREZ.md`: read them first (images, signs, markers, zones). You check the pages of your list against their images (`/home/user/NaturalLawEditions/work/scans/img/<VOL>/p<NNNN>_a.jpg`, `_b`, `_c`, `_d`; a one-column page has `_a` and `_b` only). A two-column page also has `p<NNNN>_sL.jpg` and `p<NNNN>_sR.jpg`: the band around the cut between the top and bottom halves of the left and of the right column, at the same size; a one-column page has `p<NNNN>_s.jpg`, the band around its cut. A line that stands whole in neither half stands whole there: read it there, and check every line at the cut there. You do not edit the page files: you list the corrections in one log file.

The first readers were fast. Their known faults:
- words modernized, expanded or completed from memory instead of copied ("poterit" for a printed "potetit"; "prohibita" for "probibita"; an abbreviation written out): a misprint stays as printed;
- the abbreviation signs misread or left out: a tilde lost ("volutarie" for "volũtarie"), ꝑ (per) for ꝓ (pro) or the reverse, "q;" for "q́;", ꝰ;
- a long s written as round s ("posſe", "subditos") or f for ſ and the reverse;
- a line lost, doubled or merged with its neighbour at the cut between two images (the bottom of a or c, the top of b or d), or a line-end hyphen dropped where the print has one;
- the catchword at the foot of the right column copied as the last body line;
- a <<§ n>> marker at the wrong line, a paragraph number misread, a <<P>> or <<CAP n>> missing;
- a side note set beside the wrong line or split; italics misread; the running head joined wrongly from the two halves.

For each scan in your list:
1. Read the images, then the file.
2. Compare the file with the images line by line: head, page, every line of body (words, letters, accents, abbreviation signs, punctuation, line-end hyphens, italics <i>…</i>, capitals, the <<…>> markers), every side note (text and line), catch and sig.
3. Write what the print has, misprints included. A paragraph number printed out of order stays as printed; say so in "remark".

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/tr/<VOL>_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 85, "words": 1100, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "word"}], "margin": [...], "remark": ""}]}
- changes: body, head, page, catch, sig and kind corrections. zone: head, page, catch, sig, body, kind. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out (a missing marker line included): old "", with line = the number of the line it should follow (0 for the first). A line to delete: new "". Give the changes against the file as it stands (the line numbers of the file, not of your corrected text).
- margin: ONLY if any side note needs a change (its text, or its line once your body changes are made): the complete corrected list, [{"line": k, "text": "..."}], k counted in the corrected body. Leave the key out otherwise. If you insert or delete body lines on a page with side notes, give the margin list with the shifted line numbers.
- kind: "word" (a wrong, missing or extra word or letters), "abbrev" (an abbreviation sign), "accent", "punct", "italic", "hyphen" (line-end hyphen or line break), "line" (a line lost, doubled or merged), "marker", "other".
- words: the number of words on the page (an estimate). remark: anything the editor should know, or "".
- A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, abbrev <n>, accent <n>, punct <n>, italic <n>, hyphen <n>, line <n>, marker <n>, other <n>); margins replaced on <n> pages".
