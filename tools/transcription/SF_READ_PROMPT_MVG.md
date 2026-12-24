# Second reading of a passage of the *Edinburgh Review* (February 1815, pp. 519–522)

The edition of Mackintosh's *On the State of France in 1815* puts back a passage that later reprints leave out: quotations from Birkbeck and Scott, the Review's comments on them and two footnotes. It was set from the page images once. You read it again, word by word and letter by letter, against the page images of two copies of the same printing.

The input file gives the passage as the edition has it (paragraphs P1 to P11, the two notes) and the crops of the pages in order. Copy 1 is the base; copy 2 helps where copy 1 is unclear.

Report every place where the edition's text differs from the print of copy 1: a word, a letter, a capital, punctuation, a dash, a quotation mark, italics (marked <i>…</i>), a paragraph break, the place of a note call. Ignore the following: long s (none in this print), the space the print sets before ; : ! ?, line breaks, and the hyphen of a word divided at the end of a line. Do not correct the print: where the print has a misprint, the edition keeps it.

Also say, for each compound that the print divides at the end of a line or a page (for example "pains-taking", "poor-rates", "self-willed"), whether the print shows it with a hyphen inside a line anywhere in the passage. And say where "pains-taking" falls (line end, page end, or inside a line).

Part B at the end of the input is a separate short passage from another book: transcribe it as asked there.

## How to work

Read the input file with the Read tool, then each image with the Read tool. Do not run scripts or shell commands and do not open other files. Write the output file once with the Write tool, as JSON:

`{"differences": [{"where": "P3", "edition": "the edition's words", "print": "the print's words", "sure": true, "note": ""}], "divided": [{"word": "pains-taking", "where": "...", "note": "..."}], "price": {"page": "...", "reading": "..."}}`

Give enough words in `edition` that they occur once in that paragraph. If you find no difference, `differences` is empty. Reply with one line: the number of differences, how many sure.
