# Second reading of the transcription of Grotius, *Mare liberum* (Leiden: Elzevir, 1609; siglum MLB09)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/tr/MLB09/s<NNNN>.json`. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_MLB09.md`: read them first. You check the pages of your list against their images (`/home/user/NaturalLawEditions/work/scans/img/MLB09/p<NNNN>.jpg`). You do not edit the page files: you list the corrections in one log file. No OCR of this print is good enough to check it: your reading is the only check, so read every line.

The first readers were fast. Their known faults: round s written where the print has ſ, and the reverse; a tilde abbreviation (ẽ, ũ, õ) expanded or dropped, or set where the print has none; "q;" expanded; u/v and i/j normalized; accents (à, quàm, verò) dropped or added; words modernized, normalized or completed from memory instead of copied (a misprint stays as printed: "adddit"); Greek letters and accents misread; italics misread, above all where a line mixes roman and italic; a <<P>> missing before an indented paragraph (the dedication has several paragraphs); a marginal note set beside the wrong line, or its text misread; letters at the gutter or at a cropped edge guessed without a mark; the catchword or signature misread.

For each scan in your list:
1. Read the image, then the file.
2. Compare the file with the image line by line: head, page, every line of body (words, letters, ſ against s, tildes, q;, u/v, i/j, æ/œ/ę, accents, punctuation, line-end hyphens, italics <i>…</i>, capitals, Greek, the <<…>> markers), every marginal note (text and line), catch, sig.
3. Write what the print has, misprints included.
4. On scan 23 the list of errata at the foot gets a marker line "<<ERRATA>>" before its first line, if the file lacks it.

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/tr/MLB09_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 40, "words": 220, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "longs"}], "margin": [...], "remark": ""}]}
- changes: zone: head, page, body, catch, sig, kind. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out (a missing <<P>> marker line included): old "", with line = the number of the line it should follow (0 for the first). A line to delete: new "". Give the changes against the file as it stands (the line numbers of the file, not of your corrected text).
- margin: ONLY if any marginal note needs a change (its text, or its line once your body changes are made): the complete corrected list, [{"line": k, "text": "..."}], k counted in the corrected body. Leave the key out otherwise. If you insert or delete body lines on a page with marginal notes, give the margin list with the shifted line numbers.
- kind: "word" (a wrong, missing or extra word or letters), "longs" (ſ/s), "tilde" (abbreviations, q;), "uv" (u/v, i/j), "accent", "punct", "italic", "hyphen" (line-end hyphen or line break), "greek", "marker", "other".
- words: the number of words on the page (an estimate). remark: anything the editor should know, or "".
- A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, longs <n>, tilde <n>, uv <n>, accent <n>, punct <n>, italic <n>, greek <n>, marker <n>, other <n>); margins replaced on <n> pages".
