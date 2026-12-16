# Second reading of the transcription of Grotius, *De jure praedae commentarius*, ed. Hamaker (The Hague 1868; siglum HAM68)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/tr/HAM68/s<NNNN>.json`. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_HAM68.md`: read them first. You check the pages of your list against their images (`/home/user/NaturalLawEditions/work/scans/img/HAM68/p<NNNN>.jpg`). You do not edit the page files: you list the corrections in one log file.

The first readers were fast. Their known faults: Greek accents, breathings and letters misread; words modernized, normalized or completed from memory instead of copied ("Atheniënses" for "Athenienses", "deleamus" for a printed "delcamus": a misprint stays as printed); a footnote call left out, set at the wrong word or given the wrong figure; a note without its call, or a note figure changed to fit the order; a <<P>> missing before an indented paragraph, or set inside a line instead of on its own line; a side note set beside the wrong line; italics misread; letters lost at a cropped edge guessed without a mark.

For each scan in your list:
1. Read the image, then the file.
2. Compare the file with the image line by line: head, page, every line of body (words, letters, accents, punctuation, line-end hyphens, italics <i>…</i>, capitals, Greek letter by letter with accents and breathings, the footnote calls [^n] with their figures and places, the <<…>> markers), every side note (text and line), every footnote (figure and text, Hamaker's brackets).
3. Write what the print has, misprints included. Where the print gives a call figure that does not match its note (a note "3" called as "2", a note with no call), keep what the print has and say so in "remark".
4. A paragraph break inside a printed line is not possible: <<P>> goes on its own line before the indented line.

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/tr/HAM68_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 85, "words": 300, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "greek"}], "notes": [...], "margin": [...], "remark": ""}]}
- changes: body, head, page and kind corrections. zone: head, page, body, kind. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out (a missing <<P>> marker line included): old "", with line = the number of the line it should follow (0 for the first). A line to delete: new "". Give the changes against the file as it stands (the line numbers of the file, not of your corrected text).
- notes: ONLY if any footnote needs a change: the complete corrected list of the page's footnotes, [{"mark": "1", "text": "..."}], in the format of the rules. Leave the key out otherwise.
- margin: ONLY if any side note needs a change (its text, or its line once your body changes are made): the complete corrected list, [{"line": k, "text": "..."}], k counted in the corrected body. Leave the key out otherwise. If you insert or delete body lines on a page with side notes, give the margin list with the shifted line numbers.
- kind: "word" (a wrong, missing or extra word or letters), "greek", "accent", "punct", "italic", "hyphen" (line-end hyphen or line break), "call" (a footnote call), "marker", "other".
- words: the number of words on the page (an estimate). remark: anything the editor should know, or "".
- A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, greek <n>, accent <n>, punct <n>, italic <n>, call <n>, marker <n>, other <n>); notes replaced on <n> pages; margins replaced on <n> pages".
