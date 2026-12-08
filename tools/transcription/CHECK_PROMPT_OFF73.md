# Second reading of the transcription of Pufendorf, *De officio* (Lund 1673; siglum OFF73)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/tr/OFF73/s<NNNN>.json` by the rules in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_OFF73.md`. Read those rules first. You check the pages of your list against their images. You do not edit the page files: you list the corrections in one log file.

For each scan in your list:
1. Read the image `/home/user/NaturalLawEditions/work/scans/img/OFF73/p<NNNN>.jpg` and the file `/home/user/NaturalLawEditions/work/tr/OFF73/s<NNNN>.json`.
2. Compare them line by line: head, page, every line of body (words, letters, long s ſ against round s, æ/œ, accents, "q;", tildes, punctuation, line-end hyphens, italics <i>…</i>, the <<…>> markers), catch, sig.
3. Note every line that differs from the print. Keep the rules: the print as it stands, misprints included; do not modernize; do not complete from the sense or from memory of the text. Where the print is unreadable, write [?] / [...] / [word?].

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/tr/OFF73_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 80, "words": 160, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "word"}]}]}
- zone: head, page, body, catch, sig. line: the 1-based line number in body (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out: old "", with line the number of the line it should follow, kind "word".
- kind: "word" (a wrong, missing or extra word or letters in a word), "longs" (ſ/s), "accent", "punct", "italic" (an italic boundary), "hyphen" (line-end hyphen or line break), "marker", "other".
- words: the number of words on the page (an estimate). A page with no change: "changes": [].
Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, longs <n>, accent <n>, punct <n>, italic <n>, other <n>)".
