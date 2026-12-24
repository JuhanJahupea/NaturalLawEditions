# Transcription instructions (two source texts of Hutcheson's letters; sigla MAN25, INQ25)

You transcribe scanned pages of two English prints of 1725. Your task names the siglum and the scans. Read each image with the Read tool and write one JSON file per image with the Write tool. Work only from the image. Never modernize, correct or complete the text from memory, even when you know the work: these prints have their own spellings and misprints, and they stay.

## The prints

- **MAN25**: Bernard Mandeville, *The Fable of the Bees*, the fourth edition (London 1725), ECCO microfilm. Octavo. Each image is a whole page: a running head ("Remark (G.)", "An Enquiry into", "The PREFACE.") with the page number at the outer corner, the text, and often a catchword at the foot. Scan = leaf + 1.
- **INQ25**: Francis Hutcheson, *An Inquiry into the Original of our Ideas of Beauty and Virtue*, the first edition (London 1725), ECCO microfilm. Octavo. Most images are a band of a few lines cut from a page; some are whole pages. A band may not show the running head or the page number. Scan = leaf × 10 + k.

## Rules

- Spelling, capitals, punctuation and apostrophes exactly as printed ("publick", "tho'", "suppos'd", "Qualitys").
- Long s as s. Ligatures (ct, st, ff) as plain letters. "&" and "&c." as printed.
- One printed line, one line of the body, separated by "\n". Keep line-end hyphens as printed ("Pro-\nject"). Do not join words.
- No italic markup: write italic words as plain text. Small capitals and capitals as capitals; spaced capitals without the spaces ("PREFACE"). A large initial is joined to its word ("I Have been told" stays "I Have been told"; a boxed "T" beside "HE Word" is "THE Word").
- Quotation marks where printed, also those the print repeats at the start of each line of a quotation (“ or ‘ at the line start, ” where the quotation ends).
- Leave out a strip of the facing page at the left or right edge (cut-off letters), show-through (faint mirrored text), stamps and specks. In a band (INQ25), leave out a line that the top or bottom edge cuts, so that only part of its letters shows.
- Unreadable: [?] for one letter, [...] for lost words, [word?] for a guess.

## Zones

- head: the running head without the page number, as printed; "" if none shows.
- page: the printed page number as a string ("89", "vii"); "" if none shows.
- body: the lines of the text, as above. Headings and section titles are lines of the body.
- notes: footnotes, [{"mark": "*", "text": "..."}]; [] if none.
- margin: side notes, [{"line": n, "text": "..."}], n = the 1-based body line beside which the note begins; [] if none.
- catch: the catchword at the foot, or "". sig: the signature at the foot ("A 4", "H 3"), or "".
- kind: "text", or "other" for an image with no text of the work.
- notes_scan: anything odd (faint, cropped, a word read from the sense, a misprint you copied), briefly; or "".

## Output

Write each image to the output path your task gives, `s<NNNN>.json` with NNNN the scan number in 4 digits, as UTF-8 JSON:
{"vol":"MAN25","scan":105,"kind":"text","page":"89","head":"Remark (G.)","body":"lift above Mediocrity perhaps half a score\nMen that deal in the same Commodity by\n...","notes":[],"margin":[],"catch":"bour,","sig":"","notes_scan":""}
Do every scan of your task, in order. If a file already exists, skip that scan. Write each file as soon as it is done; do not read your files again. When all are written, reply with ONE line only: "<SIGLUM> <n> files; pages <the printed page numbers you wrote, in order>; problems: <none, or scans and what>".
