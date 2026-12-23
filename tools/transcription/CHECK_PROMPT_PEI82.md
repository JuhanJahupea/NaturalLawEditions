# Check of the DTA text of Pufendorf, *Einleitung zu der Historie* (Frankfurt am Main 1682; siglum PEI82) against the page images

Each page of the book is in a page file `/home/user/NaturalLawEditions/work/pufendorf_einleitung/tr/PEI82/s<NNNN>.json`. The text comes from the Deutsches Textarchiv (DTA): two typists keyed every page of this very copy (SLUB Dresden, Hist.univ.A.951-1) independently and their versions were reconciled; a script converted it to the collection's format. It is good: expect about one error in a page, often none. You check the pages of your batch against their images and list the errors in one log file. You do not edit the page files.

First read the rules in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_PEI82.md` (the book, the images, the diplomatic rules, the zones and the markers). The page files follow them. Some things are conventions of the files, not errors; do not change them:
- ä ö ü for both the small e over a vowel and the two dots; r for the round r (except "ꝛc."); ſ and s as printed.
- The line breaks and line-end hyphens "-" as printed; no space before a comma, ";" or ":".
- Roman type (Antiqua) among the Fraktur is not marked; only italic type is marked <i>…</i>.
- "[x?]" is a letter the DTA typists supplied because the print failed to show it; "[?]" a letter they could not read. Check these against the image: if the print shows the letter clearly, write it; if not, leave the mark.
- The marker lines (<<CAP n>>, <<§ n>>, <<P>> and the others). A § whose printed number is out of sequence has the number the sequence requires in its marker and the printed number in the text: do not change either.

What the DTA typists got wrong in other books: letters of the Fraktur confused (ſ/f, t/l/r, n/u, e/c, k/t, ch/ck, B/V/W, I/J, b/h, ß/ſſ), a missing or extra small e over a vowel (ä/a, ö/o, ü/u), the virgule "/" and the comma confused, a word left out or doubled, two words run together or one split, a misprint of the print silently corrected (the print's misprints stay as printed), letters supplied in a damaged place. The side notes are the weak part of this text: the DTA often runs the last two lines of a note together ("in Bri-taunien." for "in Bri-\ntannien.", "quen zumachen." for "quen zu\nmachen.") and misreads more letters there than in the body ("Re-\nbobli-\nquen", "Por-kugal"). Check every note letter by letter and line by line, and whether it stands beside the right body line. The conversion may have put a side note one line off; the running head, page number, catchword and signature can be wrong.

For each scan in your batch:
1. Read the two parts of the page image (`/home/user/NaturalLawEditions/work/pufendorf_einleitung/scans/img/PEI82h/p<NNNN>a.jpg` and `…b.jpg`), then the page file.
2. Compare the file with the image line by line: head, page, every line of body (words, letters, ſ/s, umlauts, punctuation, the virgule, hyphens, italics, capitals, tildes), every side note (its text, line breaks and the body line it starts beside), catch, sig.
3. Record only what the print plainly has and the file does not. Where the image is unclear, record nothing, or record it with "sure": false. Do not correct from the sense or from your knowledge of German or of the work.

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/pufendorf_einleitung/tr/PEI82_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 139, "words": 210, "changes": [{"zone": "body", "line": 3, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "word", "sure": true}], "remark": ""}]}
- changes: zone head, page, body, catch, sig. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the file left out: old "", with line = the number of the line it should follow (0 for the first). A line to delete: new "". Give the changes against the file as it stands.
- margin: ONLY if any side note needs a change (its text, or its line): the complete corrected list for the page, [{"line": k, "text": "..."}]. Leave the key out otherwise.
- kind: "word" (a wrong, missing or extra word or letters), "longs" (ſ/s/f), "umlaut", "punct" (the virgule included), "italic", "hyphen" (line-end hyphen or line break), "supplied" (a [x?] or [?] resolved), "marker", "other".
- sure: true where the image leaves no doubt; false where you are not certain.
- words: the number of words on the page (an estimate). remark: anything the editor should know (a blot, a damaged letter, a misprint you kept), or "".
- A page with no change: "changes": [].
Work through every scan of your batch; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (word <n>, longs <n>, umlaut <n>, punct <n>, italic <n>, hyphen <n>, supplied <n>, marker <n>, other <n>; not sure <n>); margins replaced on <n> pages".
