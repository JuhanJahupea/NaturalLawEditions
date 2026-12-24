# Check of places of Mackintosh's *Letter to William Pitt* (London 1792) on the page images

A first reader read these places on the page images and found that the print differs from the edition's text, or was unsure. You read them again.

Each ITEM gives OUR TEXT with the place marked [[…]] (¶ marks the end of a line or paragraph of our text), the FIRST READER's reading, and IMAGES of the page lines.

For each item, read the marked stretch on the image, letter by letter, and give exactly what the print has. An item marked [[PAGE BREAK]] concerns the right-hand column of appendix No. IX (two speeches side by side): say whether the page of that column ends and the next begins at the mark; if not, give the last words of the first page and the first words of the next, separated by " | ". Ignore italics, long s (write s), line breaks and the hyphen of a word divided at the end of a line. Do not correct the print: a misprint stays.

## How to work

Read the input file with the Read tool, then each image with the Read tool. Do not run scripts or shell commands and do not open other files. Write the output file once with the Write tool, as JSON:

`{"items": [{"id": "L001", "print": "the print's words", "same": false, "agrees_with_first": true, "sure": true, "note": ""}]}`

`same`: the print reads as our text. Reply with one line: items, same as our text, different, unsure.
