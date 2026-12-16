# Second reading of the transcription of Pufendorf's *Elementorum jurisprudentiae universalis* (Cambridge 1672; siglum ELE72)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/tr/ELE72/s<NNNN>.json`. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_ELE72.md`: read them first. You check the pages of your list against their images. You do not edit the page files: you list the corrections in one log file.

The base is a clear colour scan of the Berkeley copy. The first readers were fast. Their known faults: words modernized or completed from memory instead of copied ("transmittenda" for "tranſmittenda", "inquieta" for "irrequieta"); round s written where the print has ſ; "-que" written where the print has "q;" and the reverse; accents (à, quàm, verò, adeóque) dropped or added; a word doubled at a line break ("India-\nrum" written "Indiarum\nrum"); a stray <<P>> or a misnumbered <<§ n>>; letter-spaced capitals left spaced ("D e u s" for "DEUS"); the catchword repeated as the last body line.

For each scan in your list:
1. Read the image `/home/user/NaturalLawEditions/work/scans/img/ELE72/p<NNNN>.jpg`, then the file `/home/user/NaturalLawEditions/work/tr/ELE72/s<NNNN>.json`.
2. Compare the file with the image line by line: head, page, every line of body (words, letters, ſ against s, q; against -que, æ/œ, accents, punctuation, line-end hyphens, italics <i>…</i>, capitals, the <<…>> markers and the order of the summary items), catch, sig.
3. Write what the print has, misprints included.

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/tr/ELE72_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 85, "words": 260, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "word"}]}]}
- zone: head, page, body, catch, sig, kind. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out: old "", with line = the number of the line it should follow (0 for the first). A line to delete (a doubled line, a stray marker): new "".
- kind: "word" (a wrong, missing or extra word or letters), "longs" (ſ/s), "que" (q;/-que), "accent", "punct", "italic", "hyphen" (line-end hyphen or line break), "marker", "greek", "other".
- words: the number of words on the page (an estimate). A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, longs <n>, que <n>, accent <n>, punct <n>, italic <n>, other <n>)".
