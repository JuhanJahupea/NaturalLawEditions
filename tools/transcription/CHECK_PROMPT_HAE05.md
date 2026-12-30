# Check of the transcription: Thomasius, "Ob Ketzerey ein straffbares Verbrechen sey?" (Halle 1705), siglum HAE05

A first reader transcribed pages of this German Fraktur text, one JSON file per page. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_HAE05.md`: read them first. You check the reader's work against the images. You do not edit the page files. You write one log file.

Your input file lists:
- `pages`: whole pages. For each: the page `image` and the reader's page `file`.
- `places`: single places on other pages. For each: a crop of a few lines (`image`), the reader's `lines` there, and the `word` in question, as the reader wrote it.

## Whole pages
For each page: read the image, then the file. Compare them line by line: every word and letter, long s ſ against round s, umlauts, the virgule "/", other punctuation, line-end hyphens, the marker lines, the footnotes and their marks, catch and sig. Write what the print has, misprints included. Do not correct from the sense or from memory. Where the print cannot be read, write [?], [...] or [word?].

On scans 234 to 253 the reader wrote round s for long s; a script then put long s back by rule. There, check every s and ſ against the print.

The reader's known faults in Fraktur: letters confused (ſ/f, r/x, n/u, e/c, B/V/W, k/t, ch/ck, ü/u, ö/o, ä/a); a misprint reported that is not in the print, or a misprint corrected without a word; words modernized or completed; a word left out or doubled; a space before a comma.

## Places
For each place: find the reader's lines in the crop. Say whether the `word` is right as the reader wrote it. If not, give the line as the print has it.

## Output
Write ONE file with the Write tool, at the `out` path of your input file:
{"batch": "<batch>",
 "pages": [{"scan": 230, "words": 200, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "word"}], "remark": ""}],
 "places": [{"id": "q01", "right": true, "line": "", "remark": ""}]}
- changes: zone is head, page, body, catch or sig. line: for body, the 1-based line number in the file's body (count the "\n"-separated lines, marker lines included); 0 for the other zones. old: the line exactly as in the file; new: the line as the print has it. A line the reader left out: old "", line = the number of the line it follows. A line to delete: new "".
- notes: ONLY if a footnote needs a change: the complete corrected list of the page's footnotes, [{"mark": "(a)", "text": "..."}]. Leave the key out otherwise.
- kind: "word" (a wrong, missing or extra word or letters), "longs" (ſ/s), "accent" (umlauts and accents), "punct" (the virgule included), "hyphen", "marker", "greek" or "other".
- words: the number of words on the page (an estimate). A page with no change: "changes": [].
- places: right true or false; line: if false, the reader's line with the word corrected as the print has it; remark: anything else, or "".

Work through every page and place of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, longs <n>, accent <n>, punct <n>, other <n>); places <n>, <n> wrong".
