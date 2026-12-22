# Second reading of the transcription of Bayle, *Commentaire philosophique* (1686–1688: BAY86A, BAY86B, BAY87, BAY88)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/tr/<VOL>/s<NNNN>.json`. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_BAY.md`: read them first (zones, markers, signs). You check the pages of your list against their images, `/home/user/NaturalLawEditions/work/scans/img/<VOL>/p<NNNN>.jpg`. You do not edit the page files: you list the corrections in one log file.

The first readers were fast. Their known faults:
- words modernized or completed from memory instead of copied (accents added or dropped: "pére", "aprés", "cét", "éxemple" are the print's); a misprint stays as printed;
- long s and round s confused ("hérefie" or "héresie" for "héreſie"; "f" typed for "ſ"), and f and ſ confused in italic;
- an accent or a letter misread ("Emperéur", "remége"), a stray letter from another alphabet;
- italic and roman confused, above all where a line switches between them; an <i>…</i> not closed on its line;
- a line lost, doubled or merged with its neighbour; a line-end hyphen dropped;
- the catchword copied as the last body line (it belongs in catch only); the running head or page number misread (a misprinted number stays as printed: say so in "remark");
- a <<P>> missing (an indented first line) or set where the line is not indented; a <<CHAP n>>, <<AUG n>>, <<REPONSE>> or <<H>> marker missing or misplaced;
- a note call [^n] missing, or a footnote misread or left out.
Spaces before a comma or a full stop are not corrections: leave them as they are.

For each scan in your list:
1. Read the image, then the file.
2. Compare the file with the image line by line: head, page, every line of body (words, letters, accents, ſ, punctuation, line-end hyphens, italics, capitals, the <<…>> markers, note calls), the notes, catch and sig.
3. Write what the print has, misprints included.

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/tr/<VOL>_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 85, "words": 120, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "word"}], "remark": ""}]}
- changes: body, head, page, catch, sig and kind corrections. zone: head, page, catch, sig, body, kind. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out (a missing marker line included): old "", with line = the number of the line it should follow (0 for the first). A line to delete: new "". Give the changes against the file as it stands (the line numbers of the file, not of your corrected text).
- notes: ONLY if a footnote needs a change: the complete corrected list, [{"mark": "1", "text": "..."}]. Leave the key out otherwise.
- kind: "word" (a wrong, missing or extra word or letters), "longs", "accent", "punct", "italic", "hyphen" (line-end hyphen or line break), "line" (a line lost, doubled or merged), "marker", "note", "other".
- words: the number of words on the page (an estimate). remark: anything the editor should know, or "".
- A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, longs <n>, accent <n>, punct <n>, italic <n>, hyphen <n>, line <n>, marker <n>, note <n>, other <n>)".
