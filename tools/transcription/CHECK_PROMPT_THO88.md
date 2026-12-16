# Second reading of the transcription of Thomasius, *Institutiones jurisprudentiae divinae* (Frankfurt and Leipzig 1688; siglum THO88)

A first reader transcribed each page into `/home/user/NaturalLawEditions/work/tr/THO88/s<NNNN>.json`. The rules are in `/home/user/NaturalLawEditions/tools/transcription/TRANSCRIBE_PROMPT_THO88.md`: read them first. You check the pages of your list against their images. You do not edit the page files: you list the corrections in one log file.

The base is a colour scan of the Munich copy Ph.u. 503 (images `/home/user/NaturalLawEditions/work/scans/img/THO88/p<NNNN>.jpg`). Show-through is heavy on many pages, and on many odd pages the gutter shadow hides the first letters of the lines. You also have a second copy of the same edition, the Munich copy 999/Jur.202 (same setting of type, other scans): your list gives for each scan the image of the same page in that copy (`/home/user/NaturalLawEditions/work/scans/img/THO88J<k>/p<CCCC>.jpg`), where there is one.

The first readers were fast. Their known faults: words completed from context where the gutter hides letters; words modernized or completed from memory instead of copied; round s written where the print has ſ, and the reverse; "posſe" for "poſſe"; qv/qu confused; accents (à, quàm, verò, hîc) dropped or added; Greek letters inside Latin words, or a Cyrillic letter in place of a Latin one; the catchword repeated as the last body line or left in the body; a § number set in the middle of a printed line moved by the reader; misread italics; "9" abbreviations expanded (the print's "hominib9" must be written as printed: "hominibꝰ").

For each scan in your list:
1. Read the base image, then the check-copy image if your list gives one, then the file `/home/user/NaturalLawEditions/work/tr/THO88/s<NNNN>.json`.
2. Compare the file with the base image line by line: head, page, every line of body (words, letters, ſ against s, qv/qu, æ/œ, accents, punctuation, line-end hyphens, italics <i>…</i>, capitals, Greek, the <<…>> markers), catch, sig.
3. Write what the print has, misprints included. Where the base copy is legible, it wins.
4. Where letters or words are hidden in the base copy (gutter, stain, show-through, a cut edge) and the check copy shows them, write them as the check copy prints them, and give the change kind "supplied". Replace the first reader's guesses, [?] and [...] this way. Where neither copy shows the text, keep [?] or [...].
5. A § number printed in the middle of a line: the words before it stay on their own line, then the marker line, then the line from "§." on (the first readers were told to split it this way; keep it).

Write ONE file with the Write tool, `/home/user/NaturalLawEditions/work/tr/THO88_check/<batch>.json`:
{"batch": "<batch>", "pages": [{"scan": 85, "words": 220, "changes": [{"zone": "body", "line": 7, "old": "<the whole line as it stands in the file>", "new": "<the whole corrected line>", "kind": "supplied"}]}]}
- zone: head, page, body, catch, sig, kind. line: for body, the 1-based line number (count the "\n"-separated lines of the file's body, marker lines included); 0 for the other zones. old: copy the line exactly from the file; new: the line as the print has it. A line the reader left out: old "", with line = the number of the line it should follow (0 for the first). A line to delete (a doubled line, a catchword in the body, a stray marker): new "".
- kind: "supplied" (hidden letters read from the check copy), "word" (a wrong, missing or extra word or letters), "longs" (ſ/s), "qv" (qv/qu), "accent", "punct", "italic", "hyphen" (line-end hyphen or line break), "marker", "greek", "other".
- words: the number of words on the page (an estimate). A page with no change: "changes": [].
Work through every scan of your list; write the log once, at the end. Reply with ONE line: "<batch>: <n> pages, <n> changes (supplied <n>, word <n>, longs <n>, qv <n>, accent <n>, punct <n>, italic <n>, other <n>)".
