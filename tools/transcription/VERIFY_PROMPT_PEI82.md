# Verification of proposed corrections to the DTA text of Pufendorf, *Einleitung zu der Historie* (1682; siglum PEI82)

A first reader compared the page files `/home/user/NaturalLawEditions/work/pufendorf_einleitung/tr/PEI82/s<NNNN>.json` (the Deutsches Textarchiv's double-keyed text of the SLUB Dresden copy) with the page images and listed the differences in a check log, `/home/user/NaturalLawEditions/work/pufendorf_einleitung/tr/PEI82_check/<batch>.json`. The DTA text is good and the first reader can be wrong. You decide on every proposed change by looking at the print. You do not edit the page files.

First read `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_PEI82.md` (the rules of the page files) and `/home/user/NaturalLawEditions/tools/transcription/CHECK_PROMPT_PEI82.md` (what the first reader was asked to do and the log format). Then read the check log of your batch.

For each page of the log with one or more changes, or with a "margin" list:
1. Read the page file and the two parts of the image (`/home/user/NaturalLawEditions/work/pufendorf_einleitung/scans/img/PEI82h/p<NNNN>a.jpg` and `…b.jpg`). If a change concerns a single letter, look at that word closely; the full page `/home/user/NaturalLawEditions/work/pufendorf_einleitung/scans/img/PEI82/p<NNNN>.jpg` is at lower resolution and helps only with the layout.
2. For each change give a verdict: "accept" (the print has what "new" says), "reject" (the print has what the file has, or the image does not decide), or "amend" (the file is wrong, but "new" is wrong too; give the right line in "new"). The conventions in CHECK_PROMPT_PEI82.md are not errors: reject changes against them (umlaut for the small e over a vowel, r for the round r, Antiqua not marked, the space after "/", the marker lines, a misprinted § number kept in the text). Reject changes that correct a misprint of the print. Word division: the DTA keys spaces as printed, and narrow Fraktur spaces are easy to miss. Accept a join ("nach dem" → "nachdem") or a split only where the gap, or its absence, is plain in the half-page image; otherwise reject. The DTA writes the ſs ligature as ß: reject changes of ß to ſs.
3. A "margin" list: accept it if it matches the print better than the file's list; amend it if it needs more; leave it out if the file's list is right.
4. Add a change of your own only for an error in a line you are already looking at, with "verdict": "added".
Pages of the log without changes: skip them; do not read their images.

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/pufendorf_einleitung/tr/PEI82_verify/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 139, "changes": [{"zone": "body", "line": 3, "old": "…", "new": "…", "kind": "word", "verdict": "accept"}], "remark": ""}]}
- List every page of the check log that had changes or a margin list, with every change of the log in its order and your verdict on each. Keep "zone", "line", "old" and "kind" as the log has them; "new" as the log has it, or your amended line.
- "margin": only if you accept or amend a margin list: the complete list for the page.
- remark: a word on any page where the image is hard to read or the decision rests on a damaged letter, or "".
Write the file once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes: accept <n>, amend <n>, reject <n>, added <n>; margins <n>".
