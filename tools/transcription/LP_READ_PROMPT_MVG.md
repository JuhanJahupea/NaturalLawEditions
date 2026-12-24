# Reading places of Mackintosh's *Letter to William Pitt* (London 1792) on the page images

The edition's text was checked against two OCRs of the one known copy. At the places listed, neither OCR read the text's words. You read them on the page image.

Each ITEM gives OUR TEXT, with the place marked [[…]] (¶ marks the end of a line or paragraph of our text), and one or more IMAGES: crops of the page lines around the place.

For each item, find the place on the image and give exactly what the print has for the marked words: letters, capitals, punctuation inside the stretch. Ignore italics, long s (write s), line breaks and the hyphen of a word divided at the end of a line. If the marked words are a number, a name or a table cell, read it with care. Do not correct the print.

- `same`: true if the print reads as the marked words (ignoring what is listed above), false otherwise.
- Items marked [[PAGE BREAK]] (K1 to K4) are different: the appendix No. IX prints two speeches in two columns side by side, and these items concern the right-hand column (William Pitt's speech). The images are the foot of one page and the head of the next. Say whether the page ends and the next begins exactly at the mark (a word divided there is printed with a hyphen at the foot and its end at the head of the next page). `same`: true if so; else give in `print` the last words of the first page and the first words of the next, separated by " | ".
- `unsure`: what you could not make out, if anything.

## How to work

Read the input file with the Read tool, then each image with the Read tool. Do not run scripts or shell commands and do not open other files. Write the output file once with the Write tool, as JSON:

`{"items": [{"id": "L001", "print": "the print's words", "same": true, "unsure": ""}]}`, one entry per item, in order.

Reply with one line: items, same, different, unsure.
