# Check of the third edition (1800) of Mackintosh's *Discourse* against the second (1799)

A first reader compared the pages of the third edition (London 1800) with the text of the second (1799). You check the first reader on the page images. The input file has three kinds of ITEM. Each ITEM gives its IMAGES: crops of the lines of 1800 (for a change), the page or pages of 1800 (for an addition), or the lines of two copies of 1799 (Z items).

Throughout: write long s as s, join the hyphen of a word divided at a line end, leave out the quotation marks the print repeats at the start of each line, and ignore italics and small capitals. Keep the print's own spelling, accents, capitals and punctuation, and keep its misprints. Do not correct or modernize anything.

## X items: a change of wording

Each gives the 1799 words before the change, what 1799 READS there, and what the FIRST READER says 1800 reads. Find the place on the image and read it letter by letter.

- `y1800`: the words of 1800 that stand where 1799 has the words of 1799 READS, exactly as printed, with the punctuation inside them. Give "" if 1800 has nothing there.
- `agrees`: true if the first reader is right, ignoring punctuation and capitals.
- `same_as_1799`: true if 1800 in fact reads as 1799 (no change of wording).
- If the stretch is wrong (1800 changes more or fewer words than the item shows), say so in `note` and give the 1799 and 1800 words of the whole change there.

## Y items: an addition of 1800

Each gives the FIRST READER's transcription of a note or passage that 1800 adds. Most also give WINCH: the same addition as a modern editor quotes it, and the words where the two differ. Winch modernizes and leaves Mackintosh's references out. The addition may run onto the next page; the images include it.

- `text`: the whole addition, every word from the first to the last, as printed in 1800, with Mackintosh's references and any note of his inside it (write such a note as ⟨note after "words":⟩ followed by its text). Greek: letter by letter, with each accent and breathing as printed; write ligatures as their letters.
- `verdicts`: for each difference listed, what the print has: `{"winch": "...", "first": "...", "print": "...", "sure": true}`. Add any other place where the first reader's text is wrong.

## Z items: a reading of the 1799 edition

The images are two copies of 1799 (copy 1, copy 2). Give what each copy prints for OUR WORDS.

- `print`: the words as printed; `copies_agree`: true or false; `same`: true if the print reads as OUR WORDS.

## How to work

Read the input file with the Read tool, then the images with the Read tool. Do not run scripts or shell commands and do not open other files. Write the output file once with the Write tool, as JSON:

`{"items": [{"id": "X001", "y1800": "", "agrees": true, "same_as_1799": false, "sure": true, "note": ""}, {"id": "Y23", "text": "", "verdicts": [], "sure": true, "note": ""}, {"id": "Z1", "print": "", "copies_agree": true, "same": true, "note": ""}]}`

one entry for each item, in order. Reply with one line: items, first reader right, first reader wrong, unsure.
