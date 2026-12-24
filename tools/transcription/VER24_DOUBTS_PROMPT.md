# Doubtful readings in Grotius, *De veritate religionis christianae*, ed. Le Clerc (The Hague 1724; siglum VER24)

The page transcription of this print still holds marks of doubt, and the second readers left some readings unsettled. You settle them on new crops of the page images. The crops come from the scan's original images (lossless), enlarged twice for the notes and 1.3 times for the text. Several items may share one crop: read it once.

Your batch file lists items. Each item gives:
- ITEM id, scan, page, where (body, or the note's number in the page's list of notes and its printed mark), and kind: "mark" (a mark of doubt) or "remark" (a reading a second reader asked to be checked);
- IMAGE: the crop. Read it with the Read tool;
- QUESTION: what is in doubt;
- FILE TEXT: the transcription around the place, the place itself between ⟦ ⟧. " / " is a line break of the file.

The file's conventions: long s is ſ wherever the print has it, roman or italic; æ, œ and accents as printed; Greek with its accents, breathings and iota subscripts as printed; ligatures and compendia written out in full letters (ου, στ, σθαι, ἐπι; κατὰ, μετὰ, δὲ, γὰρ; an article set as τ with a sign above: τὸν, τῶν, τῆς, τοῦ or τῷ, as the sign shows). Marks of doubt: [?] a letter not read, [word?] a word read from the sense. A misprint stays as printed: give the letters the print has, not the correct word or the quoted author's text.

For each item:
1. Find the place in the crop by the FILE TEXT around it.
2. Read the letters between ⟦ ⟧ as printed. For the italic æ against a: the italic æ of this fount is an a with a small e joined at its right, a little wider and darker than the a; compare the other æ and a of the same crop. For an abbreviated article, look at the sign above the τ and at the grammar; say in the note what the sign is.
3. Give the reading: the exact text that replaces the words between ⟦ ⟧, in the file's conventions, without <i> tags.

status:
- "read": the print shows it; reading has no mark of doubt.
- "unsure": you read it but the print does not settle it; keep [?] for a letter not read, or write [word?] for a word read from the sense.
- "unread": the crop does not show it (worn type, show-through, blot); reading is the file's text between ⟦ ⟧ unchanged.
- "not in crop": the place is not in the crop; reading is the file's text unchanged.

A reading the same as the file's text is a confirmation: give it with status "read".

Write ONE file with the Write tool, at the path the task gives:
{"batch": "<batch>", "items": [{"id": "d001", "reading": "...", "status": "read", "note": "what the print shows, in one sentence"}]}
Every item of the batch gets an entry. Reply with ONE line: "<batch>: <n> items: read <n>, unsure <n>, unread <n>, not in crop <n>; changed <n>".
